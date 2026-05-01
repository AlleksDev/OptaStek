import random
from typing import List, Tuple, Dict, Any

from .individuo import Individuo
from .poblacion import Poblacion
from .evaluador import EvaluadorAptitud
from .operadores import OperadoresGeneticos

class AlgoritmoGenetico:
    """
    Orquestador principal del AG para el proyecto Optastek
    """
    def __init__(self,
                 generaciones: int,
                 tamaño_poblacion: int,
                 limites_genes: List[Tuple[int, int]],
                 tipo_sistema: str = "",
                 usuarios_concurrentes: int = 100,
                 requerimientos: Dict[str, int] = None,
                 prob_cruza: float=0.7,
                 prob_mut_ind: float=0.3,
                 prob_mut_gen: float=0.2,
                 w_memoria: float=0.3,
                 w_mantenimiento: float=0.4,
                 w_talento: float=0.3,
                 umbral_compatibilidad: float=0.5,
                 umbral_requerimientos: float=0.5,
                 data_manager=None,
                 catalogo=None):

        self.generaciones = generaciones
        self.tamaño_poblacion = tamaño_poblacion
        self.limites_genes = limites_genes

        self.tipo_sistema = tipo_sistema
        self.usuarios_concurrentes = usuarios_concurrentes
        self.requerimientos = requerimientos if requerimientos is not None else {}

        self.evaluador = EvaluadorAptitud(
            tipo_sistema=self.tipo_sistema,
            usuarios_concurrentes=self.usuarios_concurrentes,
            requerimientos=self.requerimientos,
            w_memoria=w_memoria,
            w_mantenimiento=w_mantenimiento,
            w_talento=w_talento,
            umbral_compatibilidad=umbral_compatibilidad,
            umbral_requerimientos=umbral_requerimientos,
            data_manager=data_manager,
            catalogo=catalogo
        )
        self.operadores = OperadoresGeneticos(
            limites_genes=limites_genes,
            prob_cruza=prob_cruza,
            prob_mut_ind=prob_mut_ind,
            prob_mut_gen=prob_mut_gen
        )

        self.poblacion_actual: Poblacion = None
        self.historial = []

    def inicializar(self):
        self.poblacion_actual = Poblacion.generar_aleatoria(self.tamaño_poblacion, self.limites_genes)
        self.poblacion_actual.evaluar_todos(self.evaluador)

    def _filtrar_y_repoblar(self, poblacion: Poblacion) -> Poblacion:
        """Filtra individuos no factibles y regenera si es necesario.

        Si la población factible queda por debajo del tamaño mínimo,
        genera nuevos individuos aleatorios para completar.
        """
        factibles = [ind for ind in poblacion.individuos if ind.factible]
        descartados = len(poblacion.individuos) - len(factibles)

        if descartados > 0:
            print(f"  ⚠ {descartados} individuos descartados por restricciones")

        # Si no hay suficientes factibles, regenerar para completar
        tamaño_minimo = max(4, self.tamaño_poblacion // 2)
        while len(factibles) < tamaño_minimo:
            nuevos = Poblacion.generar_aleatoria(
                tamaño_minimo - len(factibles),
                self.limites_genes
            )
            nuevos.evaluar_todos(self.evaluador)
            factibles.extend([ind for ind in nuevos.individuos if ind.factible])

            # Safety: evitar bucle infinito si los umbrales son muy restrictivos
            if len(factibles) == 0:
                print("  ⚠ No se encontraron individuos factibles, relajando temporalmente")
                # Usar los mejores no factibles como respaldo
                no_factibles_ordenados = sorted(
                    poblacion.individuos,
                    key=lambda x: x.compatibilidad + x.coincidencia_req,
                    reverse=True
                )
                factibles = no_factibles_ordenados[:tamaño_minimo]
                break

        return Poblacion(factibles)

    def ejecutar(self):
        self.inicializar()

        # Filtrar población inicial
        self.poblacion_actual = self._filtrar_y_repoblar(self.poblacion_actual)

        for gen in range(self.generaciones):
            print(f"--- Generación {gen+1} ---")

            mejor = self.poblacion_actual.mejor_individuo()

            promedio = sum(i.aptitud for i in self.poblacion_actual.individuos) / len(self.poblacion_actual.individuos)

            # Guardamos historial
            self.historial.append({
                'generacion': gen + 1,
                'mejor_aptitud': mejor.aptitud,
                'promedio': promedio,
                'mejor_individuo': mejor.cromosoma,
            })

            # Selección de parejas por torneo (consolidado en OperadoresGeneticos - Fase 3.3)
            numero_parejas = self.tamaño_poblacion // 2
            parejas = self.operadores.seleccionar_parejas(
                self.poblacion_actual.individuos,
                num_parejas=numero_parejas
            )

            # Generar descendencia (cruza y mutación aplicadas en operadores)
            descendencia = self.operadores.generar_descendencia(parejas)

            # Población combinada: padres + hijos
            poblacion_extendida = self.poblacion_actual.individuos + descendencia
            nueva_poblacion_evaluada = Poblacion(poblacion_extendida)
            nueva_poblacion_evaluada.evaluar_todos(self.evaluador)

            # Filtrar no factibles
            nueva_poblacion_evaluada = self._filtrar_y_repoblar(nueva_poblacion_evaluada)

            # Poda elitista: seleccionar los mejores factibles
            individuos_ordenados = sorted(nueva_poblacion_evaluada.individuos, key=lambda x: x.aptitud, reverse=True)
            self.poblacion_actual = Poblacion(individuos_ordenados[:self.tamaño_poblacion])

            print(f"Mejor aptitud: {mejor.aptitud:.6f}, Promedio: {promedio:.6f}")

        # Devolver los tres mejores y el historial
        mejores_3 = sorted(self.poblacion_actual.individuos, key=lambda x: x.aptitud, reverse=True)[:3]
        return mejores_3, self.historial
