import random
import time
from typing import Dict, List, Optional, Tuple

from .catalogo import LIMITES_GENES_COMPLETO
from .evaluador import EvaluadorAptitud
from .individuo import Individuo
from .operadores import OperadoresGeneticos
from .poblacion import Poblacion


def _distancia_hamming(c1: List[int], c2: List[int], hasta: int = 12) -> int:
    limite = min(len(c1), len(c2), hasta)
    return sum(1 for i in range(limite) if c1[i] != c2[i])


class AlgoritmoGenetico:
    """
    Orquestador principal del Algoritmo Genético para OptaStek.
    Incluye preservación de diversidad genética en la poda elitista
    y extracción de un Top 3 de arquitecturas genuinamente distintas.
    """

    def __init__(
        self,
        generaciones: int = 50,
        tamaño_poblacion: int = 100,
        limites_genes: Optional[List[Tuple[int, int]]] = None,
        tipo_sistema: str = "e-commerce",
        usuarios_concurrentes: int = 1000,
        requerimientos: Optional[Dict[str, int]] = None,
        pesos: Optional[Dict[str, float]] = None,
        prob_cruza: float = 0.75,
        prob_mut_ind: float = 0.30,
        prob_mut_gen: float = 0.12,
        verbose: bool = False,
    ):
        self.generaciones = max(1, int(generaciones))
        self.tamaño_poblacion = max(6, int(tamaño_poblacion))
        self.limites_genes = limites_genes if limites_genes is not None else LIMITES_GENES_COMPLETO
        self.verbose = verbose

        self.tipo_sistema = tipo_sistema
        self.usuarios_concurrentes = usuarios_concurrentes
        self.requerimientos = requerimientos if requerimientos is not None else {}

        self.evaluador = EvaluadorAptitud(
            tipo_sistema=self.tipo_sistema,
            usuarios_concurrentes=self.usuarios_concurrentes,
            requerimientos=self.requerimientos,
            pesos=pesos,
        )
        self.operadores = OperadoresGeneticos(
            limites_genes=self.limites_genes,
            prob_cruza=prob_cruza,
            prob_mut_ind=prob_mut_ind,
            prob_mut_gen=prob_mut_gen,
        )

        self.poblacion_actual: Optional[Poblacion] = None
        self.historial: List[Dict] = []
        self.tiempo_ejecucion_ms: float = 0.0

    def inicializar(self) -> None:
        self.poblacion_actual = Poblacion.generar_aleatoria(self.tamaño_poblacion, self.limites_genes)
        self.poblacion_actual.evaluar_todos(self.evaluador)

    def _poda_elitista_con_diversidad(self, candidatos: List[Individuo]) -> List[Individuo]:
        """
        Selecciona los N mejores individuos eliminando clones exactos y aplicando
        control de nicho por par (Frontend, Backend) para preservar múltiples
        ecosistemas competitivos durante la evolución.
        """
        ordenados = sorted(candidatos, key=lambda x: x.aptitud or 0.0, reverse=True)
        vistos = set()
        conteo_nicho: Dict[Tuple[int, int], int] = {}
        max_por_nicho = max(4, self.tamaño_poblacion // 4)

        unicos: List[Individuo] = []
        reserva_nicho: List[Individuo] = []

        for ind in ordenados:
            clave = tuple(ind.cromosoma)
            if clave in vistos:
                continue
            vistos.add(clave)
            nicho = (ind.cromosoma[0], ind.cromosoma[5]) if len(ind.cromosoma) >= 6 else (ind.cromosoma[0], 0)
            if conteo_nicho.get(nicho, 0) < max_por_nicho:
                conteo_nicho[nicho] = conteo_nicho.get(nicho, 0) + 1
                unicos.append(ind)
                if len(unicos) >= self.tamaño_poblacion:
                    return unicos
            else:
                reserva_nicho.append(ind)

        for ind in reserva_nicho:
            if len(unicos) >= self.tamaño_poblacion:
                break
            unicos.append(ind)

        # Si aún faltan individuos para completar N, introducir inmigrantes aleatorios evaluados
        faltantes = self.tamaño_poblacion - len(unicos)
        for _ in range(faltantes):
            crom = [random.randint(lim[0], lim[1]) for lim in self.limites_genes]
            nuevo = Individuo(crom)
            self.evaluador.evaluar(nuevo)
            unicos.append(nuevo)

        return sorted(unicos, key=lambda x: x.aptitud or 0.0, reverse=True)[: self.tamaño_poblacion]

    def _extraer_top_k_diverso(self, candidatos: List[Individuo], k: int = 3, min_dist: int = 4) -> List[Individuo]:
        ordenados = sorted(candidatos, key=lambda x: x.aptitud or 0.0, reverse=True)
        if not ordenados:
            return []

        seleccionados: List[Individuo] = [ordenados[0]]
        firmas = {tuple(ordenados[0].cromosoma)}

        # Intentar primero diversidad de par (Frontend, Backend) y luego relajar distancia de Hamming
        for dist in range(min_dist, 0, -1):
            for ind in ordenados:
                clave = tuple(ind.cromosoma)
                if clave in firmas:
                    continue
                if all(_distancia_hamming(ind.cromosoma, s.cromosoma) >= dist for s in seleccionados):
                    seleccionados.append(ind)
                    firmas.add(clave)
                    if len(seleccionados) == k:
                        return sorted(seleccionados, key=lambda x: x.aptitud or 0.0, reverse=True)

        return sorted(seleccionados, key=lambda x: x.aptitud or 0.0, reverse=True)

    def ejecutar(self) -> Tuple[List[Individuo], List[Dict]]:
        t0 = time.perf_counter()
        self.historial = []
        self.inicializar()

        for gen in range(self.generaciones):
            self.poblacion_actual.evaluar_todos(self.evaluador)
            inds = self.poblacion_actual.individuos
            mejor = self.poblacion_actual.mejor_individuo()
            peor = min(inds, key=lambda i: i.aptitud or 0.0)
            promedio = sum(i.aptitud or 0.0 for i in inds) / len(inds)
            unicos_ratio = len({tuple(i.cromosoma) for i in inds}) / len(inds)

            self.historial.append({
                "generacion": gen + 1,
                "mejor_aptitud": round(mejor.aptitud or 0.0, 5),
                "promedio": round(promedio, 5),
                "peor_aptitud": round(peor.aptitud or 0.0, 5),
                "diversidad": round(unicos_ratio, 4),
                "mejor_individuo": mejor.cromosoma.copy(),
            })

            if self.verbose:
                print(
                    f"Gen {gen + 1:>3}/{self.generaciones} | "
                    f"Mejor: {mejor.aptitud:.4f} | Promedio: {promedio:.4f} | Diversidad: {unicos_ratio:.0%}"
                )

            numero_parejas = max(2, self.tamaño_poblacion // 2)
            parejas = self.poblacion_actual.seleccionar_parejas(numero_parejas)
            descendencia = self.operadores.generar_descendencia(parejas)

            for h in descendencia:
                self.evaluador.evaluar(h)

            poblacion_extendida = inds + descendencia
            sobrevivientes = self._poda_elitista_con_diversidad(poblacion_extendida)
            self.poblacion_actual = Poblacion(sobrevivientes)

        self.tiempo_ejecucion_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        mejores_3 = self._extraer_top_k_diverso(self.poblacion_actual.individuos, k=3, min_dist=4)
        return mejores_3, self.historial
