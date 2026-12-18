from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Individuo:
    """
    Representa una solución candidata (stack tecnológico completo) en el algoritmo genético.
    Cada gen del cromosoma codifica el índice de una tecnología dentro de su capa en el catálogo.
    """
    cromosoma: List[int]
    aptitud: Optional[float] = None

    # Variables principales optimizadas [0.0, 1.0]
    compatibilidad: float = 0.0
    mantenimiento: float = 0.0
    talento: float = 0.0
    memoria: float = 0.0
    coincidencia_req: float = 0.0
    popularidad: float = 0.0
    tendencia: float = 0.0
    seguridad: float = 0.0

    # Diagnóstico físico de recursos y complejidad
    ram_servidor_mb: float = 0.0
    heap_cliente_kb: float = 0.0
    conflictos_criticos: int = 0
    penalizacion_sobreingenieria: float = 0.0

    def clonar(self) -> "Individuo":
        return Individuo(cromosoma=self.cromosoma.copy())

    def firma_core(self) -> tuple:
        return tuple(self.cromosoma[:12])

    def to_metrics_dict(self) -> Dict:
        return {
            "aptitud": round(self.aptitud or 0.0, 4),
            "compatibilidad": round(self.compatibilidad, 4),
            "mantenimiento": round(self.mantenimiento, 4),
            "talento": round(self.talento, 4),
            "memoria": round(self.memoria, 4),
            "coincidencia_req": round(self.coincidencia_req, 4),
            "popularidad": round(self.popularidad, 4),
            "tendencia": round(self.tendencia, 4),
            "seguridad": round(self.seguridad, 4),
            "ram_servidor_mb": round(self.ram_servidor_mb, 1),
            "heap_cliente_kb": round(self.heap_cliente_kb, 1),
            "conflictos_criticos": self.conflictos_criticos,
            "penalizacion_sobreingenieria": round(self.penalizacion_sobreingenieria, 4),
        }
