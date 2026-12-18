import random
from typing import List, Tuple
from .evaluador import EvaluadorAptitud
from .individuo import Individuo


class Poblacion:
    """Contenedor y gestor de selección sobre un conjunto de individuos."""

    def __init__(self, individuos: List[Individuo]):
        self.individuos = individuos

    @classmethod
    def generar_aleatoria(cls, tamaño: int, dimensiones_y_limites: List[Tuple[int, int]]) -> "Poblacion":
        individuos = []
        for _ in range(tamaño):
            cromosoma = [random.randint(lim[0], lim[1]) for lim in dimensiones_y_limites]
            individuos.append(Individuo(cromosoma))
        return cls(individuos)

    def evaluar_todos(self, evaluador: EvaluadorAptitud) -> None:
        for ind in self.individuos:
            evaluador.evaluar(ind)

    def mejor_individuo(self) -> Individuo:
        return max(self.individuos, key=lambda i: i.aptitud or 0.0)

    def seleccionar_parejas(self, num_parejas: int) -> List[Tuple[Individuo, Individuo]]:
        parejas = []
        for _ in range(num_parejas):
            p1 = self._seleccion_torneo(k=3)
            p2 = self._seleccion_torneo(k=3)
            intentos = 0
            while p2.cromosoma == p1.cromosoma and intentos < 3:
                p2 = self._seleccion_torneo(k=2)
                intentos += 1
            parejas.append((p1, p2))
        return parejas

    def _seleccion_torneo(self, k: int = 3) -> Individuo:
        participantes = random.sample(self.individuos, min(k, len(self.individuos)))
        return max(participantes, key=lambda x: x.aptitud or 0.0)
