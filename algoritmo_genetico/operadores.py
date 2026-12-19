import random
from typing import List, Tuple
from .individuo import Individuo


class OperadoresGeneticos:
    """Encapsula los operadores de cruza y mutación del algoritmo genético."""

    def __init__(
        self,
        limites_genes: List[Tuple[int, int]],
        prob_cruza: float = 0.75,
        prob_mut_ind: float = 0.30,
        prob_mut_gen: float = 0.12,
    ):
        self._validar_probabilidades(prob_cruza, prob_mut_ind, prob_mut_gen)
        self.limites_genes = limites_genes
        self.prob_cruza = prob_cruza
        self.prob_mut_ind = prob_mut_ind
        self.prob_mut_gen = prob_mut_gen

    def _validar_probabilidades(self, *probabilidades) -> None:
        for prob in probabilidades:
            if not isinstance(prob, (int, float)):
                raise TypeError(f"La probabilidad debe ser un número, se recibió {type(prob).__name__}")
            if not 0.0 <= prob <= 1.0:
                raise ValueError(f"La probabilidad debe estar entre 0 y 1, se recibió {prob}")

    def cruzar(self, padre1: Individuo, padre2: Individuo) -> Tuple[Individuo, Individuo]:
        """
        Aplica cruza respetando prob_cruza.
        Combina cruza en 1 punto válido (1..n-1) y cruza por bloques arquitectónicos
        (Frontend [0:5], Backend [5:10], Infraestructura [10:12], Opcionales [12:])
        para preservar sinergias intra-capa mientras explora combinaciones completas.
        """
        n_genes = len(padre1.cromosoma)
        if n_genes <= 1:
            raise ValueError("El cromosoma debe tener más de 1 gen para realizar cruza.")

        if random.random() >= self.prob_cruza:
            return padre1.clonar(), padre2.clonar()

        if n_genes >= 12 and random.random() < 0.5:
            # Cruza uniforme por bloques de arquitectura (Frontend / Backend / Infra / Opcionales)
            bloques = [(0, 5), (5, 10), (10, 12)]
            if n_genes > 12:
                bloques.append((12, n_genes))
            c1 = padre1.cromosoma.copy()
            c2 = padre2.cromosoma.copy()
            for ini, fin in bloques:
                if random.random() < 0.5:
                    c1[ini:fin], c2[ini:fin] = c2[ini:fin], c1[ini:fin]
            return Individuo(c1), Individuo(c2)

        # Cruza clásica en 1 punto interior [1, n_genes - 1]
        punto = random.randint(1, n_genes - 1)
        cromosoma_hijo1 = padre1.cromosoma[:punto] + padre2.cromosoma[punto:]
        cromosoma_hijo2 = padre2.cromosoma[:punto] + padre1.cromosoma[punto:]
        return Individuo(cromosoma_hijo1), Individuo(cromosoma_hijo2)

    def mutar(self, individuo: Individuo) -> Individuo:
        """Mutación gen por gen dentro de los límites válidos del catálogo."""
        if random.random() >= self.prob_mut_ind:
            return individuo.clonar()

        cromosoma_mutado = individuo.cromosoma.copy()
        muto_alguno = False

        for i in range(len(cromosoma_mutado)):
            if random.random() < self.prob_mut_gen:
                min_val, max_val = self.limites_genes[i]
                if max_val > min_val:
                    nuevo = random.randint(min_val, max_val)
                    if nuevo == cromosoma_mutado[i]:
                        nuevo = min_val + ((nuevo - min_val + 1) % (max_val - min_val + 1))
                    cromosoma_mutado[i] = nuevo
                    muto_alguno = True

        # Garantizar al menos 1 gen genuinamente mutado cuando el individuo fue elegido para mutar
        if not muto_alguno and cromosoma_mutado:
            idx = random.randrange(len(cromosoma_mutado))
            min_val, max_val = self.limites_genes[idx]
            if max_val > min_val:
                nuevo = random.randint(min_val, max_val)
                if nuevo == cromosoma_mutado[idx]:
                    nuevo = min_val + ((nuevo - min_val + 1) % (max_val - min_val + 1))
                cromosoma_mutado[idx] = nuevo

        return Individuo(cromosoma_mutado)

    def generar_descendencia(self, parejas: List[Tuple[Individuo, Individuo]]) -> List[Individuo]:
        hijos: List[Individuo] = []
        for padre1, padre2 in parejas:
            hijo1, hijo2 = self.cruzar(padre1, padre2)
            hijos.append(self.mutar(hijo1))
            hijos.append(self.mutar(hijo2))
        return hijos
