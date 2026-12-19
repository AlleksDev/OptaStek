from typing import Any, Dict, List, Optional
from .catalogo import (
    CAPAS_INFO,
    NOMBRES_CATEGORIAS,
    TecnologiaInfo,
    calcular_compatibilidad_par,
    obtener_info_tec,
)
from .individuo import Individuo

# Perfiles arquitectónicos por tipo de sistema (complejidad UI, volumen de datos y módulos recomendados)
PERFILES_TIPO_SISTEMA: Dict[str, Dict[str, Any]] = {
    "e-commerce": {"comp_ui": 65, "reg_db_k": 45, "graficas": False, "tiempo_real": False, "colas_usr": 2500, "qa": True, "pesado_ok": True},
    "erp": {"comp_ui": 140, "reg_db_k": 120, "graficas": True, "tiempo_real": False, "colas_usr": 1000, "qa": True, "pesado_ok": True},
    "blog": {"comp_ui": 22, "reg_db_k": 8, "graficas": False, "tiempo_real": False, "colas_usr": 25000, "qa": False, "pesado_ok": False},
    "red_social": {"comp_ui": 75, "reg_db_k": 95, "graficas": False, "tiempo_real": True, "colas_usr": 2000, "qa": True, "pesado_ok": True},
    "saas": {"comp_ui": 85, "reg_db_k": 60, "graficas": True, "tiempo_real": False, "colas_usr": 2000, "qa": True, "pesado_ok": True},
    "crm": {"comp_ui": 95, "reg_db_k": 55, "graficas": True, "tiempo_real": False, "colas_usr": 3000, "qa": True, "pesado_ok": True},
    "productividad": {"comp_ui": 60, "reg_db_k": 25, "graficas": False, "tiempo_real": True, "colas_usr": 8000, "qa": True, "pesado_ok": False},
    "marketplace": {"comp_ui": 80, "reg_db_k": 75, "graficas": True, "tiempo_real": True, "colas_usr": 1500, "qa": True, "pesado_ok": True},
    "educativo": {"comp_ui": 50, "reg_db_k": 30, "graficas": False, "tiempo_real": False, "colas_usr": 8000, "qa": False, "pesado_ok": False},
    "dashboard": {"comp_ui": 110, "reg_db_k": 85, "graficas": True, "tiempo_real": True, "colas_usr": 4000, "qa": True, "pesado_ok": True},
    "tickets": {"comp_ui": 40, "reg_db_k": 20, "graficas": False, "tiempo_real": True, "colas_usr": 6000, "qa": False, "pesado_ok": False},
    "movil": {"comp_ui": 45, "reg_db_k": 35, "graficas": False, "tiempo_real": True, "colas_usr": 5000, "qa": True, "pesado_ok": False},
    "fintech": {"comp_ui": 90, "reg_db_k": 110, "graficas": True, "tiempo_real": True, "colas_usr": 800, "qa": True, "pesado_ok": True},
}


class EvaluadorAptitud:
    """
    Evalúa la aptitud multi-objetivo de un individuo usando los datos reales del catálogo:
    - Compatibilidad entre ecosistemas (matriz de compatibilidad + penalización por conflictos)
    - Coincidencia con requerimientos técnicos y afinidad con tipo de sistema
    - Consumo de memoria en servidor/BD y cliente (RAM MB + Heap KB)
    - Nivel de mantenimiento activo promedio (commits, releases, issues)
    - Oferta de talento en el mercado (uso, demanda, admiración en encuestas)
    - Popularidad, Tendencia y Seguridad
    - Penalización por sobreingeniería / bloatware
    """

    def __init__(
        self,
        tipo_sistema: str = "e-commerce",
        usuarios_concurrentes: int = 1000,
        requerimientos: Optional[Dict[str, int]] = None,
        pesos: Optional[Dict[str, float]] = None,
        w_compatibilidad: float = 0.22,
        w_reqs: float = 0.18,
        w_mantenimiento: float = 0.14,
        w_talento: float = 0.14,
        w_memoria: float = 0.12,
        w_popularidad: float = 0.07,
        w_tendencia: float = 0.06,
        w_seguridad: float = 0.07,
    ):
        self.tipo_sistema = (tipo_sistema or "e-commerce").lower()
        self.perfil = PERFILES_TIPO_SISTEMA.get(self.tipo_sistema, PERFILES_TIPO_SISTEMA["e-commerce"])
        self.usuarios_concurrentes = max(1, int(usuarios_concurrentes))
        self.requerimientos = requerimientos if requerimientos is not None else {}

        raw_pesos = {
            "compatibilidad": w_compatibilidad,
            "coincidencia_req": w_reqs,
            "mantenimiento": w_mantenimiento,
            "talento": w_talento,
            "memoria": w_memoria,
            "popularidad": w_popularidad,
            "tendencia": w_tendencia,
            "seguridad": w_seguridad,
        }
        if pesos:
            for k, v in pesos.items():
                if k in raw_pesos and v is not None:
                    raw_pesos[k] = max(0.0, float(v))

        suma_pesos = sum(raw_pesos.values()) or 1.0
        self.pesos = {k: v / suma_pesos for k, v in raw_pesos.items()}

    def _decodificar_activas(self, cromosoma: List[int]) -> List[TecnologiaInfo]:
        activas: List[TecnologiaInfo] = []
        for idx, val in enumerate(cromosoma):
            info = obtener_info_tec(idx, val)
            if info and info.ecosistema != "none":
                activas.append(info)
        return activas

    def evaluar(self, individuo: Individuo) -> float:
        if individuo.aptitud is not None:
            return individuo.aptitud

        activas = self._decodificar_activas(individuo.cromosoma)
        if not activas:
            individuo.aptitud = 0.0
            return 0.0

        # 1. Compatibilidad entre pares + detección de conflictos críticos
        C, conflictos = self._calcular_compatibilidad(activas)

        # 2. Promedios reales desde el dataset sobre las tecnologías activas
        n_act = len(activas)
        M = sum(t.mantenimiento for t in activas) / n_act
        T = sum(t.talento for t in activas) / n_act
        P = sum(t.popularidad for t in activas) / n_act
        Tr = sum(t.tendencia for t in activas) / n_act
        S = sum(t.seguridad for t in activas) / n_act

        # 3. Consumo de memoria (Servidor + BD + Cliente)
        Mem, ram_mb, heap_kb = self._calcular_memoria(individuo.cromosoma, activas)

        # 4. Coincidencia con requerimientos y tipo de sistema
        Reqs = self._calcular_coincidencia_requerimientos(individuo.cromosoma, activas)

        # 5. Penalización por sobreingeniería / complejidad innecesaria
        penalizacion = self._calcular_penalizacion_sobreingenieria(individuo.cromosoma, activas)

        individuo.compatibilidad = C
        individuo.mantenimiento = M
        individuo.talento = T
        individuo.memoria = Mem
        individuo.coincidencia_req = Reqs
        individuo.popularidad = P
        individuo.tendencia = Tr
        individuo.seguridad = S
        individuo.ram_servidor_mb = ram_mb
        individuo.heap_cliente_kb = heap_kb
        individuo.conflictos_criticos = conflictos
        individuo.penalizacion_sobreingenieria = penalizacion

        aptitud_bruta = (
            self.pesos["compatibilidad"] * C
            + self.pesos["coincidencia_req"] * Reqs
            + self.pesos["mantenimiento"] * M
            + self.pesos["talento"] * T
            + self.pesos["memoria"] * Mem
            + self.pesos["popularidad"] * P
            + self.pesos["tendencia"] * Tr
            + self.pesos["seguridad"] * S
        )

        individuo.aptitud = max(0.01, min(1.0, aptitud_bruta - penalizacion))
        return individuo.aptitud

    def _calcular_compatibilidad(self, activas: List[TecnologiaInfo]) -> tuple:
        n = len(activas)
        if n <= 1:
            return 1.0, 0

        pares_totales = (n * (n - 1)) / 2.0
        suma_compat = 0.0
        conflictos_criticos = 0

        for i in range(n):
            for j in range(i + 1, n):
                c_ij = calcular_compatibilidad_par(activas[i], activas[j])
                suma_compat += c_ij
                if c_ij < 0.30:
                    conflictos_criticos += 1

        promedio_pares = suma_compat / pares_totales
        # Cada conflicto crítico de ecosistema reduce multiplicativamente la viabilidad arquitectónica
        factor_penalizacion = 0.84 ** conflictos_criticos
        return max(0.02, min(1.0, promedio_pares * factor_penalizacion)), conflictos_criticos

    def _calcular_memoria(self, cromosoma: List[int], activas: List[TecnologiaInfo]) -> tuple:
        """
        Implementa las ecuaciones de consumo de recursos de Variables a optimizar.md:
        - ram_servidor = ram_idle[backend] + sum(ram_idle[libs_be]) + (usuarios_concurrentes * ram_por_usuario)
        - ram_db = ram_idle[db] + (registros_activos_k * factor_registro_db)
        - heap_cliente_kb = heap_idle[fe] + sum(heap_idle[libs_fe]) + (componentes_ui * heap_por_componente)
        """
        comp_ui = float(self.perfil["comp_ui"])
        # Escalar registros activos según concurrencia y perfil del sistema
        registros_k = float(self.perfil["reg_db_k"]) * (1.0 + (self.usuarios_concurrentes / 5000.0))

        ram_servidor = 0.0
        ram_db = 0.0
        heap_cliente_kb = 0.0

        for t in activas:
            if t.categoria_idx == 10:  # Base de datos
                ram_db += t.ram_idle_mb + (registros_k * t.ram_por_usuario_mb * 10.0)
            else:
                if t.ram_idle_mb > 0 or t.ram_por_usuario_mb > 0:
                    # En Variables a optimizar.md, la concurrencia por usuario impacta directamente al motor Backend (capa 5)
                    # y con factor compartido (25%) a librerías middleware en memoria de proceso
                    factor_usr = 1.0 if t.categoria_idx == 5 else 0.25
                    ram_servidor += t.ram_idle_mb + (self.usuarios_concurrentes * t.ram_por_usuario_mb * factor_usr)
                if t.heap_idle_kb > 0 or t.heap_por_componente_kb > 0:
                    factor_comp = 1.0 if t.categoria_idx in (0, 2) else 0.35
                    heap_cliente_kb += t.heap_idle_kb + (comp_ui * t.heap_por_componente_kb * factor_comp)

        ram_total_servidor = ram_servidor + ram_db

        # Techos dinámicos proporcionales a la escala operativa del proyecto
        techo_ram_servidor_mb = max(1400.0, 1100.0 + (self.usuarios_concurrentes * 0.48))
        techo_heap_cliente_kb = max(650.0, 480.0 + (comp_ui * 9.5))

        score_servidor = max(0.0, 1.0 - min(1.0, ram_total_servidor / techo_ram_servidor_mb))
        score_cliente = max(0.0, 1.0 - min(1.0, heap_cliente_kb / techo_heap_cliente_kb))

        # Mayor peso al servidor cuando la concurrencia es alta
        w_servidor = 0.68 if self.usuarios_concurrentes >= 5000 else 0.58
        w_cliente = 1.0 - w_servidor
        score_mem = (w_servidor * score_servidor) + (w_cliente * score_cliente)
        return score_mem, ram_total_servidor, heap_cliente_kb

    def _calcular_coincidencia_requerimientos(self, cromosoma: List[int], activas: List[TecnologiaInfo]) -> float:
        por_cat: Dict[int, TecnologiaInfo] = {t.categoria_idx: t for t in activas}
        todas_caps = set()
        for t in activas:
            todas_caps |= t.capacidades

        # 1. Cobertura de requerimientos técnicos explícitos activados por el usuario
        reqs_activos = [k for k, v in self.requerimientos.items() if v == 1]
        score_reqs_explicitos = 1.0

        if reqs_activos:
            puntos_req = 0.0
            for req in reqs_activos:
                if req == "ssr":
                    fe = por_cat.get(0)
                    rt = por_cat.get(3)
                    if fe and "ssr" in fe.capacidades:
                        puntos_req += 1.0 if (rt and "ssr" in rt.capacidades) else 0.85
                    elif "ssr" in todas_caps:
                        puntos_req += 0.25
                elif req == "graphql":
                    df = por_cat.get(4)
                    be = por_cat.get(5)
                    tiene_cliente_gql = df is not None and "graphql" in df.capacidades
                    tiene_server_gql = (be is not None and "graphql" in be.capacidades) or (
                        por_cat.get(10) is not None and "graphql" in por_cat[10].capacidades
                    )
                    if tiene_cliente_gql and tiene_server_gql:
                        puntos_req += 1.0
                    elif tiene_cliente_gql or tiene_server_gql:
                        puntos_req += 0.55
                elif req == "tiempo_real":
                    tiene_ws_mod = 13 in por_cat
                    tiene_be_rt = any("tiempo_real" in por_cat[c].capacidades for c in (5, 10) if c in por_cat)
                    if tiene_ws_mod and tiene_be_rt:
                        puntos_req += 1.0
                    elif tiene_ws_mod or tiene_be_rt:
                        puntos_req += 0.72
                elif req == "alta_disponibilidad":
                    capas_ha = sum(1 for c in (5, 10, 11) if c in por_cat and "alta_disponibilidad" in por_cat[c].capacidades)
                    puntos_req += min(1.0, capas_ha / 2.5)
                elif req == "multitenant":
                    capas_mt = sum(1 for c in (5, 6, 7, 10) if c in por_cat and "multitenant" in por_cat[c].capacidades)
                    puntos_req += min(1.0, capas_mt / 2.0)
                elif req == "soporte_offline":
                    capas_off = sum(1 for c in (0, 1, 4, 10) if c in por_cat and "soporte_offline" in por_cat[c].capacidades)
                    puntos_req += min(1.0, capas_off / 1.5)
                else:
                    puntos_req += 1.0 if req in todas_caps else 0.0

            score_reqs_explicitos = puntos_req / len(reqs_activos)

        # 2. Afinidad arquitectónica con el Tipo de Sistema seleccionado
        capas_clave = [0, 1, 2, 4, 5, 6, 7, 10, 11]
        pesos_capa = {0: 2.0, 5: 2.0, 10: 1.5, 11: 1.2}
        aciertos_sistema = 0.0
        total_evaluadas = 0.0
        for c_idx in capas_clave:
            if c_idx in por_cat:
                peso_c = pesos_capa.get(c_idx, 1.0)
                total_evaluadas += peso_c
                if self.tipo_sistema in por_cat[c_idx].afinidad_sistemas:
                    aciertos_sistema += peso_c
                else:
                    aciertos_sistema += 0.12 * peso_c

        # Módulos opcionales esperados por el tipo de sistema o la escala de concurrencia
        if len(cromosoma) > 12:
            if self.perfil["graficas"]:
                peso_graf = 1.8 if self.tipo_sistema in ("dashboard", "erp") else 1.2
                total_evaluadas += peso_graf
                aciertos_sistema += peso_graf if 12 in por_cat else 0.0
            if self.perfil["tiempo_real"] or self.requerimientos.get("tiempo_real") == 1:
                total_evaluadas += 1.2
                aciertos_sistema += 1.2 if (13 in por_cat or "tiempo_real" in todas_caps) else 0.15
            if self.usuarios_concurrentes >= self.perfil["colas_usr"]:
                total_evaluadas += 1.2
                aciertos_sistema += 1.2 if 14 in por_cat else 0.20
            if self.perfil["qa"] or self.usuarios_concurrentes >= 3000:
                total_evaluadas += 1.0
                aciertos_sistema += 1.0 if 15 in por_cat else 0.30

        score_afinidad = (aciertos_sistema / total_evaluadas) if total_evaluadas > 0 else 0.75

        if reqs_activos:
            return (0.52 * score_reqs_explicitos) + (0.48 * score_afinidad)
        return score_afinidad

    def _calcular_penalizacion_sobreingenieria(self, cromosoma: List[int], activas: List[TecnologiaInfo]) -> float:
        """
        Penaliza bloatware y sobreingeniería cuando se incluyen módulos pesados
        innecesarios para la escala y naturaleza del proyecto.
        """
        penalizacion = 0.0
        por_cat = {t.categoria_idx: t for t in activas}

        # Librería de gráficas pesada en sistemas que no son analíticos
        if 12 in por_cat and not self.perfil["graficas"] and self.requerimientos.get("graficas", 0) == 0:
            penalizacion += 0.025

        # WebSockets dedicados cuando ni el sistema ni los requerimientos piden tiempo real
        if 13 in por_cat and not self.perfil["tiempo_real"] and self.requerimientos.get("tiempo_real", 0) == 0:
            penalizacion += 0.03

        # Cola de mensajes distribuida en proyectos pequeños sin alta disponibilidad
        if 14 in por_cat and self.usuarios_concurrentes < self.perfil["colas_usr"] and self.requerimientos.get("alta_disponibilidad", 0) == 0:
            penalizacion += 0.055 if "Kafka" in por_cat[14].nombre else 0.025

        # Infraestructura empresarial sobredimensionada para proyectos pequeños (< 1,500 usuarios)
        if not self.perfil["pesado_ok"] and self.usuarios_concurrentes < 1500:
            for t in activas:
                if t.ram_idle_mb >= 350:
                    penalizacion += 0.035

        return min(0.18, penalizacion)

    def generar_reporte_individuo(self, individuo: Individuo) -> List[Dict[str, Any]]:
        """
        Genera el reporte detallado por cada tecnología del stack (cumpliendo README.md):
        nombre, categoría, popularidad, mantenimiento, compatibilidad promedio en el stack,
        vulnerabilidades conocidas, tendencia, talento, memoria y fuente del dataset.
        """
        self.evaluar(individuo)
        activas = self._decodificar_activas(individuo.cromosoma)
        mapa_activas = {t.categoria_idx: t for t in activas}

        reporte: List[Dict[str, Any]] = []
        for cat_idx, gen_val in enumerate(individuo.cromosoma):
            info = obtener_info_tec(cat_idx, gen_val)
            if not info:
                continue

            if info.ecosistema == "none":
                compat_individual = 1.0
            else:
                otros = [o for o in activas if o.categoria_idx != cat_idx]
                compat_individual = (
                    sum(calcular_compatibilidad_par(info, o) for o in otros) / len(otros)
                    if otros
                    else 1.0
                )

            reporte.append({
                "categoria_idx": cat_idx,
                "grupo": CAPAS_INFO[cat_idx]["grupo"] if cat_idx < len(CAPAS_INFO) else "Extra",
                "opcional": CAPAS_INFO[cat_idx]["opcional"] if cat_idx < len(CAPAS_INFO) else True,
                "activa": info.ecosistema != "none",
                "categoria": NOMBRES_CATEGORIAS[cat_idx] if cat_idx < len(NOMBRES_CATEGORIAS) else f"Capa {cat_idx}",
                "nombre": info.nombre,
                "lenguaje": info.lenguaje,
                "ecosistema": info.ecosistema,
                "url": info.url,
                "icono_url": info.icono_url,
                "color_marca": info.color_marca,
                "capacidades": sorted(list(info.capacidades)),
                "descripcion": info.descripcion,
                "popularidad": round(info.popularidad, 4),
                "mantenimiento": round(info.mantenimiento, 4),
                "compatibilidad": round(compat_individual, 4),
                "talento": round(info.talento, 4),
                "tendencia": round(info.tendencia, 4),
                "seguridad": round(info.seguridad, 4),
                "vulnerabilidades": info.vulnerabilidades_conocidas,
                "estrellas_github": info.estrellas_github,
                "so_usada": info.so_usada,
                "ultimo_commit": info.ultimo_commit,
                "ram_idle_mb": info.ram_idle_mb,
                "heap_idle_kb": info.heap_idle_kb,
                "fuente_datos": info.fuente_datos,
            })
        return reporte
