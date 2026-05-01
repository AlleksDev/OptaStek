from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Individuo:
    """
    Representa una solución candidata (stack tecnológico) en el algoritmo genético.

    Atributos:
        cromosoma: Lista de índices que representan las tecnologías/librerías seleccionadas.
                   Cada posición corresponde a una categoría (framework, ORM, etc.)

        aptitud: Valor de fitness global del individuo.
                 Fórmula: aptitud = w1*Mem + w2*M + w3*T

        factible: Si el individuo pasa las restricciones mínimas.
                  Un individuo no factible tiene aptitud = 0.0 y se descarta.

    RESTRICCIONES (filtros de descarte — NO en aptitud):
        compatibilidad: Compatibilidad promedio entre pares de librerías (C)
                       Si C < umbral → individuo descartado (factible=False)
        coincidencia_req: Coincidencia con requerimientos del proyecto (R)
                         Si R < umbral → individuo descartado (factible=False)

    VARIABLES DE OPTIMIZACIÓN (incluidas en la aptitud):
        memoria: Consumo de memoria del stack (Mem)
                Rango: [0.0, 1.0] donde 1.0 es menor consumo (mejor)
        mantenimiento: Nivel de mantenimiento activo promedio (M)
                      Rango: [0.0, 1.0] donde 1.0 es muy activo
        talento: Oferta de talento disponible (T)
                Rango: [0.0, 1.0] donde 1.0 es alta disponibilidad

    VARIABLES DE RADAR (7 métricas para visualización):
        popularidad: Popularidad general en la comunidad
                    Rango: [0.0, 1.0]
        tendencia: Tendencia de crecimiento de adopción
                  Rango: [0.0, 1.0]
        seguridad: Seguridad general (basada en mantenimiento + popularidad)
                  Rango: [0.0, 1.0]
    """
    cromosoma: List[int]
    aptitud: Optional[float] = None
    factible: bool = True  # Si pasa las restricciones (C >= umbral, R >= umbral)
    razon_descarte: Optional[str] = None  # Razón por la que fue descartado (si aplica)

    # Métricas de optimización (incluidas en aptitud)
    memoria: float = 0.0        # Mem (consumo de memoria - menor es mejor)
    mantenimiento: float = 0.0  # M   (mantenimiento activo promedio)
    talento: float = 0.0        # T   (oferta de talento)

    # Métricas de restricción (actúan como FILTRO, NO en aptitud)
    compatibilidad: float = 0.0   # C - filtro: si < umbral → se descarta
    coincidencia_req: float = 0.0 # R - filtro: si < umbral → se descarta

    # Variables de Radar (7 métricas para visualización)
    popularidad: float = 0.0
    tendencia: float = 0.0
    seguridad: float = 0.0

    def clonar(self) -> 'Individuo':
        """
        Crea un clon profundo de este individuo.
        El cromosoma se copia para evitar referencias compartidas.
        """
        return Individuo(
            cromosoma=self.cromosoma.copy()
        )
