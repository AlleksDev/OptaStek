import random
from typing import List, Dict, Any
from .matriz_compatibilidad import MatrizCompatibilidad


class EvaluadorAptitud:
    """Evaluador de aptitud para el Algoritmo Genetico OPTASTEK."""

    def __init__(self, tipo_sistema: str = "", usuarios_concurrentes: int = 100,
                 requerimientos: dict = None, w_compatibilidad: float = 0.3,
                 w_mantenimiento: float = 0.4, w_talento: float = 0.3,
                 data_manager=None, catalogo=None):
        """Inicializa evaluador con pesos segun especificacion."""
        self.tipo_sistema = tipo_sistema
        self.usuarios_concurrentes = usuarios_concurrentes
        self.requerimientos = requerimientos if requerimientos is not None else {}
        self.w_compatibilidad = w_compatibilidad
        self.w_mantenimiento = w_mantenimiento
        self.w_talento = w_talento
        self.data_manager = data_manager
        self.catalogo = catalogo
        self.matriz_compat = MatrizCompatibilidad()

    def _obtener_nombres_cromosoma(self, cromosoma: List[int]) -> List[str]:
        """Obtiene nombres de tecnologias del cromosoma."""
        nombres = []
        if self.catalogo:
            for i, val in enumerate(cromosoma):
                if i in self.catalogo and val < len(self.catalogo[i]):
                    nombres.append(self.catalogo[i][val])
                else:
                    nombres.append("")
        else:
            nombres = [""] * len(cromosoma)
        return nombres

    def evaluar(self, individuo: Any) -> float:
        """Calcula aptitud: w1*C + w2*M + w3*T"""
        if individuo.aptitud is not None:
            return individuo.aptitud

        C = self._calcular_compatibilidad(individuo.cromosoma)
        M = self._calcular_mantenimiento(individuo.cromosoma)
        T = self._calcular_talento(individuo.cromosoma)
        Mem = self._calcular_memoria(individuo.cromosoma)
        Reqs = self._calcular_coincidencia_requerimientos(individuo.cromosoma)

        nombres = self._obtener_nombres_cromosoma(individuo.cromosoma)
        popularidad = self._calcular_popularidad(nombres)
        tendencia = self._calcular_tendencia(nombres)
        seguridad = self._calcular_seguridad(C, M, popularidad)

        individuo.compatibilidad = C
        individuo.mantenimiento = M
        individuo.talento = T
        individuo.memoria = Mem
        individuo.coincidencia_req = Reqs
        individuo.popularidad = popularidad
        individuo.tendencia = tendencia
        individuo.seguridad = seguridad

        aptitud = (self.w_compatibilidad * C) + (self.w_mantenimiento * M) + (self.w_talento * T)
        individuo.aptitud = max(0.0, min(1.0, aptitud))
        return individuo.aptitud

    def _calcular_compatibilidad(self, cromosoma: List[int]) -> float:
        """Calcula compatibilidad usando matriz explicita."""
        n = len(cromosoma)
        if n <= 1:
            return 1.0

        pares_totales = (n * (n - 1)) / 2
        compatibilidad_total = 0.0
        nombres = self._obtener_nombres_cromosoma(cromosoma)

        for i in range(n):
            for j in range(i + 1, n):
                nombre1 = nombres[i] if nombres[i] else f"Tech_{cromosoma[i]}"
                nombre2 = nombres[j] if nombres[j] else f"Tech_{cromosoma[j]}"
                score = self.matriz_compat.obtener_compatibilidad(nombre1, nombre2)
                compatibilidad_total += max(0.0, min(1.0, score))

        return compatibilidad_total / pares_totales

    def _calcular_mantenimiento(self, cromosoma: List[int]) -> float:
        """Calcula mantenimiento activo promedio."""
        n = len(cromosoma)
        if n == 0:
            return 0.0

        nombres = self._obtener_nombres_cromosoma(cromosoma)
        suma_m_lib = 0.0
        max_growth = self.data_manager.get_max_growth() if self.data_manager else 100.0

        for nombre in nombres:
            if not nombre or not self.data_manager:
                suma_m_lib += 0.5
                continue

            metrics = self.data_manager.get_bestofjs_metrics(nombre)
            days_since = metrics["days_since_commit"]
            growth = metrics["monthly_growth"]
            recency_score = max(0.0, 1.0 - (days_since / 365.0))
            growth_score = min(1.0, growth / max_growth) if max_growth > 0 else 0.0
            score = (recency_score * 0.7) + (growth_score * 0.3)
            suma_m_lib += min(1.0, max(0.0, score))

        return suma_m_lib / n

    def _calcular_talento(self, cromosoma: List[int]) -> float:
        """Calcula talento con pesos 0.5, 0.3, 0.2."""
        n = len(cromosoma)
        if n == 0:
            return 0.0

        w_uso, w_demanda, w_admiracion = 0.5, 0.3, 0.2
        nombres = self._obtener_nombres_cromosoma(cromosoma)
        suma_t_lib = 0.0

        for nombre in nombres:
            if not nombre or not self.data_manager:
                suma_t_lib += 0.5
                continue

            metrics = self.data_manager.get_stateofjs_metrics(nombre)
            ratio_uso = metrics.get("usage", 0.0)
            ratio_demanda = metrics.get("interest", 0.0)
            ratio_admiracion = metrics.get("positivity", 0.0)
            t_lib = (w_uso * ratio_uso) + (w_demanda * ratio_demanda) + (w_admiracion * ratio_admiracion)
            suma_t_lib += max(0.0, min(1.0, t_lib))

        return suma_t_lib / n

    def _calcular_memoria(self, cromosoma: List[int]) -> float:
        """Calcula consumo de memoria estimado."""
        techo_ram_servidor_mb = 16384.0
        techo_heap_cliente_kb = 204800.0
        sum_ram_backend = sum([(lib ** 1.5) * 80 for lib in cromosoma[5:12]])
        sum_heap_frontend = sum([(lib ** 1.5) * 1500 for lib in cromosoma[0:5]])
        ram_servidor = 512.0 + sum_ram_backend + (self.usuarios_concurrentes * 2.5)
        heap_cliente = 10000.0 + sum_heap_frontend + (50 * 100)
        score_servidor = max(0.0, 1.0 - (ram_servidor / techo_ram_servidor_mb))
        score_cliente = max(0.0, 1.0 - (heap_cliente / techo_heap_cliente_kb))
        return (0.6 * score_servidor) + (0.4 * score_cliente)

    def _calcular_coincidencia_requerimientos(self, cromosoma: List[int]) -> float:
        """Calcula coincidencia con requerimientos."""
        req_activos = sum(self.requerimientos.values())
        if req_activos == 0:
            return 1.0

        if not self.data_manager:
            suma_cobertura = 0.0
            for req, activo in self.requerimientos.items():
                if activo == 1:
                    divisor = (len(req) % 4) + 2
                    cumple = any(lib % divisor == 0 and lib > 4 for lib in cromosoma)
                    suma_cobertura += 1.0 if cumple else 0.0
            return suma_cobertura / float(req_activos)

        nombres = self._obtener_nombres_cromosoma(cromosoma)
        todas_las_tags = set()
        for nombre in nombres:
            if nombre:
                metrics = self.data_manager.get_bestofjs_metrics(nombre)
                todas_las_tags.update(metrics["tags"])

        mapa_req_tags = {
            "alta_disponibilidad": ["serverless", "cloud", "aws", "azure", "docker", "kubernetes"],
            "tiempo_real": ["realtime", "websocket", "socket", "webrtc", "rtc"],
            "soporte_offline": ["offline", "pwa", "serviceworker", "localstorage"],
            "ssr": ["ssr", "nextjs", "nuxt", "server-side-rendering", "remix"],
            "graphql": ["graphql", "apollo", "relay"],
            "multitenant": ["auth", "database", "sql", "orm", "multi-tenant"]
        }

        suma_cobertura = 0.0
        for req, activo in self.requerimientos.items():
            if activo == 1:
                tags_buscadas = mapa_req_tags.get(req, [])
                if any(t in todas_las_tags for t in tags_buscadas):
                    suma_cobertura += 1.0
                else:
                    cumple = any(lib % ((len(req) % 4) + 2) == 0 and lib > 4 for lib in cromosoma)
                    suma_cobertura += 0.5 if cumple else 0.0

        return suma_cobertura / float(req_activos)

    def _calcular_popularidad(self, nombres: List[str]) -> float:
        """Calcula popularidad basada en 'interest' de stateofjs."""
        suma = 0.0
        contador = 0

        for nombre in nombres:
            if nombre and self.data_manager:
                metrics = self.data_manager.get_stateofjs_metrics(nombre)
                suma += metrics.get("interest", 0.0)
                contador += 1
            elif nombre:
                suma += 0.5
                contador += 1

        if contador == 0:
            return 0.5
        return min(1.0, max(0.0, suma / contador))

    def _calcular_tendencia(self, nombres: List[str]) -> float:
        """Calcula tendencia basada en 'monthly_growth' de bestofjs."""
        suma = 0.0
        contador = 0
        max_growth = self.data_manager.get_max_growth() if self.data_manager else 100.0

        for nombre in nombres:
            if nombre and self.data_manager:
                metrics = self.data_manager.get_bestofjs_metrics(nombre)
                growth = metrics.get("monthly_growth", 0)
                suma += (growth / max_growth) if max_growth > 0 else 0.5
                contador += 1
            elif nombre:
                suma += 0.5
                contador += 1

        if contador == 0:
            return 0.5
        return min(1.0, max(0.0, suma / contador))

    def _calcular_seguridad(self, C: float, M: float, popularidad: float) -> float:
        """Calcula seguridad basada en mantenimiento, popularidad y compatibilidad."""
        return min(1.0, max(0.0, (M * 0.5) + (popularidad * 0.3) + (C * 0.2)))
