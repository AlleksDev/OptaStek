import random
from typing import Tuple, List
from .individuo import Individuo


class OperadoresGeneticos:
    """Clase que encapsula los operadores genéticos del algoritmo."""

    def __init__(self, limites_genes: List[Tuple[int, int]], prob_cruza: float = 0.7,
                 prob_mut_ind: float = 0.25, prob_mut_gen: float = 0.1):
        """
        Inicializa los operadores genéticos con sus probabilidades.

        Args:
            limites_genes: Lista de tuplas con (min, max) para cada gen
            prob_cruza: Probabilidad de que dos individuos se crucen
            prob_mut_ind: Probabilidad de que un individuo mute
            prob_mut_gen: Probabilidad de que cada gen mute (si el individuo muta)
        """
        self._validar_probabilidades(prob_cruza, prob_mut_ind, prob_mut_gen)

        self.limites_genes = limites_genes
        self.prob_cruza = prob_cruza
        self.prob_mut_ind = prob_mut_ind
        self.prob_mut_gen = prob_mut_gen

    def _validar_probabilidades(self, *probabilidades) -> None:
        """Valida que las probabilidades estén en el rango [0, 1]."""
        for prob in probabilidades:
            if not isinstance(prob, (int, float)):
                raise TypeError(f"La probabilidad debe ser un número, se recibió {type(prob).__name__}")
            if not 0 <= prob <= 1:
                raise ValueError(f"La probabilidad debe estar entre 0 y 1, se recibió {prob}")

    def _seleccion_torneo(self, poblacion: List[Individuo], k: int = 3) -> Individuo:
        """Selección por torneo de tamaño k.

        Toma k individuos aleatorios y devuelve el de mejor aptitud.
        Estrategia más estable que ruleta y robusta a outliers.
        """
        participantes = random.sample(poblacion, min(k, len(poblacion)))
        return max(participantes, key=lambda x: x.aptitud if x.aptitud is not None else 0.0)

    def seleccionar_parejas(self, poblacion: List[Individuo], num_parejas: int = None,
                            k_torneo: int = 3) -> List[Tuple[Individuo, Individuo]]:
        """
        Selecciona parejas para reproducción.

        Args:
            poblacion: Lista de individuos disponibles
            num_parejas: Número de parejas a seleccionar. Si es None, recorre
                todas las combinaciones aplicando prob_cruza para emparejar.
            k_torneo: Tamaño del torneo cuando se especifica num_parejas.

        Returns:
            Lista de tuplas (padre1, padre2)
        """
        if not poblacion:
            raise ValueError("La población no puede estar vacía.")

        parejas = []

        if num_parejas is None:
            # Selección por probabilidad de cruza sobre todas las combinaciones
            n = len(poblacion)
            for i in range(n):
                for j in range(i + 1, n):
                    if random.random() < self.prob_cruza:
                        parejas.append((poblacion[i], poblacion[j]))
        else:
            # Selección por torneo (Fase 3.3 - consolidado desde Poblacion)
            for _ in range(num_parejas):
                p1 = self._seleccion_torneo(poblacion, k_torneo)
                p2 = self._seleccion_torneo(poblacion, k_torneo)
                parejas.append((p1, p2))

        if not parejas and len(poblacion) >= 2:
            return [(poblacion[0], poblacion[1])]
        return parejas

    def cruzar(self, padre1: Individuo, padre2: Individuo) -> Tuple[Individuo, Individuo]:
        """
        Cruza uniforme en 1 punto para dos progenitores.

        Args:
            padre1: Primer progenitor
            padre2: Segundo progenitor

        Returns:
            Tupla con dos hijos producto de la cruza
        """
        n_genes = len(padre1.cromosoma)

        if n_genes <= 1:
            raise ValueError("El cromosoma debe tener más de 1 gen para realizar cruza.")

        # Punto de cruza aleatorio
        punto = random.randint(0, n_genes - 1)

        # Generar hijos
        cromosoma_hijo1 = padre1.cromosoma[:punto] + padre2.cromosoma[punto:]
        cromosoma_hijo2 = padre2.cromosoma[:punto] + padre1.cromosoma[punto:]

        return Individuo(cromosoma_hijo1), Individuo(cromosoma_hijo2)

    def mutar(self, individuo: Individuo) -> Individuo:
        """
        Mutación gen por gen usando valores aleatorios del dominio.

        Args:
            individuo: Individuo a mutar

        Returns:
            Nuevo individuo mutado
        """
        # Decidir si el individuo muta
        if random.random() >= self.prob_mut_ind:
            return individuo.clonar()

        cromosoma_mutado = individuo.cromosoma.copy()

        # Mutar cada gen con prob_mut_gen
        for i in range(len(cromosoma_mutado)):
            if random.random() < self.prob_mut_gen:
                min_val, max_val = self.limites_genes[i]
                cromosoma_mutado[i] = random.randint(min_val, max_val)

        return Individuo(cromosoma_mutado)

    def generar_descendencia(self, parejas: List[Tuple[Individuo, Individuo]]) -> List[Individuo]:
        """
        Genera la descendencia a partir de las parejas seleccionadas.

        Args:
            parejas: Lista de parejas de progenitores

        Returns:
            Lista de hijos generados y mutados
        """
        hijos = []

        for padre1, padre2 in parejas:
            # Cruza
            hijo1, hijo2 = self.cruzar(padre1, padre2)

            # Mutación
            hijo1_mutado = self.mutar(hijo1)
            hijo2_mutado = self.mutar(hijo2)

            hijos.extend([hijo1_mutado, hijo2_mutado])

        return hijos
