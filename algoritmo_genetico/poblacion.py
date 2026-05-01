import random
from typing import List, Tuple
from .individuo import Individuo
from .evaluador import EvaluadorAptitud


class Poblacion:
    """Contenedor e instanciador de individuos.

    Nota (Fase 3.3): La selección de parejas y el torneo binario fueron
    consolidados en `OperadoresGeneticos` para evitar duplicación de lógica.
    Esta clase ahora se enfoca exclusivamente en la gestión de la población.
    """

    def __init__(self, individuos: List[Individuo]):
        self.individuos = individuos

    @classmethod
    def generar_aleatoria(cls, tamaño: int, dimensiones_y_limites: List[Tuple[int, int]]) -> 'Poblacion':
        individuos = []
        for _ in range(tamaño):
            # dimension tuple: (min, max) para cada locus genético
            cromosoma = [random.randint(lim[0], lim[1]) for lim in dimensiones_y_limites]
            individuos.append(Individuo(cromosoma))
        return cls(individuos)

    def evaluar_todos(self, evaluador: EvaluadorAptitud):
        for ind in self.individuos:
            evaluador.evaluar(ind)

    def mejor_individuo(self) -> Individuo:
        # Se asume maximizacion (mayor fitness)
        return max(self.individuos, key=lambda i: i.aptitud)
