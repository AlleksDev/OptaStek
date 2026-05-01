import random
from typing import List, Dict, Any
from .matriz_compatibilidad import MatrizCompatibilidad


class EvaluadorAptitud:
    """Evaluador de aptitud para el Algoritmo Genetico OPTASTEK con ARQUITECTURA DE FILTROS.

    ARQUITECTURA:
    ═════════════
    1. FILTROS (restricciones): Si fallan → aptitud = 0, individuo descartado
       - Compatibilidad (C): C >= umbral_compatibilidad
       - Requerimientos (R): R >= umbral_requerimientos

    2. VARIABLES DE OPTIMIZACIÓN: Solo si ambos filtros pasan
       - Memoria (Mem): Consumo de memoria del stack
       - Mantenimiento (M): Nivel de mantenimiento activo promedio
       - Talento (T): Oferta de talento disponible

    FÓRMULA DE APTITUD:
    ══════════════════
    IF C < umbral_compat OR R < umbral_reqs:
        aptitud = 0.0 (DESCARTADO)
    ELSE:
        aptitud = w_memoria*Mem + w_mantenimiento*M + w_talento*T
    """

    def __init__(self, tipo_sistema: str = "", usuarios_concurrentes: int = 100,
                 requerimientos: dict = None,
                 w_memoria: float = 0.3, w_mantenimiento: float = 0.4,
                 w_talento: float = 0.3,
                 umbral_compatibilidad: float = 0.5,
                 umbral_requerimientos: float = 0.5,
                 data_manager=None, catalogo=None):
        """Inicializa evaluador con pesos de optimización y umbrales de restricción.

        PARÁMETROS DE OPTIMIZACIÓN (incluidos en aptitud):
            w_memoria: Peso para consumo de memoria (default 0.3)
            w_mantenimiento: Peso para mantenimiento activo (default 0.4)
            w_talento: Peso para oferta de talento (default 0.3)
            → Sum debe ≈ 1.0

        PARÁMETROS DE RESTRICCIÓN (filtros de descarte):
            umbral_compatibilidad: Mínimo de compatibilidad entre libs (default 0.5)
            umbral_requerimientos: Mínimo de cobertura de reqs (default 0.5)
            → Si alguno falla, individuo se descarta (aptitud = 0)
        """
        self.tipo_sistema = tipo_sistema
        self.usuarios_concurrentes = usuarios_concurrentes
        self.requerimientos = requerimientos if requerimientos is not None else {}

        # PESOS DE OPTIMIZACIÓN: aptitud = w_mem*Mem + w_mant*M + w_tal*T
        self.w_memoria = w_memoria
        self.w_mantenimiento = w_mantenimiento
        self.w_talento = w_talento

        # Verificar que los pesos sumen ~1.0
        peso_total = self.w_memoria + self.w_mantenimiento + self.w_talento
        if not (0.95 <= peso_total <= 1.05):
            print(f"⚠️  Advertencia: Pesos suman {peso_total:.2f}, esperado ≈1.0")

        # UMBRALES DE RESTRICCIÓN (filtros de descarte)
        self.umbral_compatibilidad = umbral_compatibilidad
        self.umbral_requerimientos = umbral_requerimientos

        self.data_manager = data_manager
        self.catalogo = catalogo
        self.matriz_compat = MatrizCompatibilidad()

        # Caches para memoización (Fase 3.1)
        self._cache_compatibilidad: Dict[tuple, float] = {}
        self._cache_talento: Dict[str, float] = {}
        self._cache_mantenimiento: Dict[str, float] = {}
        self._cache_nombres: Dict[tuple, List[str]] = {}

    def limpiar_caches(self) -> None:
        """Limpia todas las caches del evaluador.

        Útil cuando cambian los datos subyacentes (data_manager o catálogo)
        durante la ejecución y los valores cacheados ya no son válidos.
        """
        self._cache_compatibilidad.clear()
        self._cache_talento.clear()
        self._cache_mantenimiento.clear()
        self._cache_nombres.clear()

    def _obtener_nombres_cromosoma(self, cromosoma: List[int]) -> List[str]:
        """Obtiene nombres de tecnologias del cromosoma con memoización."""
        clave = tuple(cromosoma)
        if clave in self._cache_nombres:
            return self._cache_nombres[clave]

        nombres = []
        if self.catalogo:
            for i, val in enumerate(cromosoma):
                if i in self.catalogo and val < len(self.catalogo[i]):
                    nombres.append(self.catalogo[i][val])
                else:
                    nombres.append("")
        else:
            nombres = [""] * len(cromosoma)

        self._cache_nombres[clave] = nombres
        return nombres

    def evaluar(self, individuo: Any) -> float:
        """Evalúa un individuo en dos fases (ARQUITECTURA DE FILTROS).

        ╔═══════════════════════════════════════════════════════════════╗
        ║ FASE 1: RESTRICCIONES (filtros de descarte)                  ║
        ║   Si C < umbral_compat O R < umbral_reqs:                    ║
        ║      → factible=False, aptitud=0.0, razon_descarte set       ║
        ╚═══════════════════════════════════════════════════════════════╝

        ╔═══════════════════════════════════════════════════════════════╗
        ║ FASE 2: FUNCIÓN DE APTITUD (solo si pasa filtros)           ║
        ║   aptitud = w_memoria*Mem + w_mantenimiento*M + w_talento*T ║
        ╚═══════════════════════════════════════════════════════════════╝
        """
        if individuo.aptitud is not None:
            return individuo.aptitud

        # PASO 1: Calcular TODAS las métricas (filtros + optimización + radar)
        C = self._calcular_compatibilidad(individuo.cromosoma)
        Reqs = self._calcular_coincidencia_requerimientos(individuo.cromosoma)
        M = self._calcular_mantenimiento(individuo.cromosoma)
        T = self._calcular_talento(individuo.cromosoma)
        Mem = self._calcular_memoria(individuo.cromosoma)

        nombres = self._obtener_nombres_cromosoma(individuo.cromosoma)
        popularidad = self._calcular_popularidad(nombres)
        tendencia = self._calcular_tendencia(nombres)
        seguridad = self._calcular_seguridad(C, M, popularidad)

        # PASO 2: Guardar todas las métricas en el individuo
        individuo.compatibilidad = C          # FILTRO
        individuo.coincidencia_req = Reqs     # FILTRO
        individuo.mantenimiento = M           # OPTIMIZACIÓN
        individuo.talento = T                 # OPTIMIZACIÓN
        individuo.memoria = Mem               # OPTIMIZACIÓN
        individuo.popularidad = popularidad   # RADAR
        individuo.tendencia = tendencia       # RADAR
        individuo.seguridad = seguridad       # RADAR

        # PASO 3: FASE 1 — Aplicar FILTROS de descarte
        if C < self.umbral_compatibilidad:
            individuo.factible = False
            individuo.razon_descarte = f"Compatibilidad insuficiente ({C:.3f} < {self.umbral_compatibilidad:.3f})"
            individuo.aptitud = 0.0
            return individuo.aptitud

        if Reqs < self.umbral_requerimientos:
            individuo.factible = False
            individuo.razon_descarte = f"Requerimientos no cubiertos ({Reqs:.3f} < {self.umbral_requerimientos:.3f})"
            individuo.aptitud = 0.0
            return individuo.aptitud

        # PASO 4: FASE 2 — Función de aptitud (variables de optimización)
        individuo.factible = True
        individuo.razon_descarte = None
        aptitud = (
            (self.w_memoria * Mem) +
            (self.w_mantenimiento * M) +
            (self.w_talento * T)
        )
        individuo.aptitud = max(0.0, min(1.0, aptitud))
        return individuo.aptitud

    def _calcular_compatibilidad_par(self, tech1: str, tech2: str) -> float:
        """Compatibilidad entre dos tecnologías con memoización (Fase 3.1).

        Usa una clave ordenada para que (A, B) y (B, A) compartan caché.
        """
        clave = tuple(sorted([tech1, tech2]))

        if clave in self._cache_compatibilidad:
            return self._cache_compatibilidad[clave]

        score = self.matriz_compat.obtener_compatibilidad(tech1, tech2)
        score_normalizado = max(0.0, min(1.0, score))
        self._cache_compatibilidad[clave] = score_normalizado
        return score_normalizado

    def _calcular_compatibilidad(self, cromosoma: List[int]) -> float:
        """
        FILTRO: Calcula compatibilidad entre pares de librerías.

        Si C < umbral_compatibilidad → individuo se descarta (aptitud = 0)
        """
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
                compatibilidad_total += self._calcular_compatibilidad_par(nombre1, nombre2)

        return compatibilidad_total / pares_totales

    def _mantenimiento_lib(self, nombre: str, max_growth: float) -> float:
        """Mantenimiento por tecnología individual según spec.

        Spec: m_lib = (score_commit + score_releases + score_issues) / 3

        Como el CSV de bestofjs no incluye frecuencia_releases ni issues,
        se aproximan con los datos disponibles:
          - score_commit   = max(0, 1 - dias_ultimo_commit / 365)
          - score_releases ≈ min(1, monthly_growth / max_growth)  (proxy: crecimiento activo)
          - score_issues   ≈ min(1, stars / max_stars)  (proxy: comunidad activa que resuelve issues)
        """
        if not nombre or not self.data_manager:
            return 0.5

        if nombre in self._cache_mantenimiento:
            return self._cache_mantenimiento[nombre]

        metrics = self.data_manager.get_bestofjs_metrics(nombre)
        days_since = metrics["days_since_commit"]
        growth = metrics["monthly_growth"]
        stars = metrics["stars"]

        # Subcomponente 1: Frescura de commits (spec: max(0, 1 - dias/365))
        score_commit = max(0.0, 1.0 - (days_since / 365.0))

        # Subcomponente 2: Frecuencia de releases (spec: min(1, freq/12))
        # Proxy: monthly_growth normalizado como indicador de actividad de releases
        score_releases = min(1.0, max(0.0, growth / max_growth)) if max_growth > 0 else 0.0

        # Subcomponente 3: Ratio issues cerrados (spec: cerrados/totales)
        # Proxy: stars normalizadas como indicador de comunidad activa
        max_stars = self.data_manager.get_max_stars()
        score_issues = min(1.0, stars / max_stars) if max_stars > 0 else 0.0

        # Spec: m_lib = (score_commit + score_releases + score_issues) / 3
        score = (score_commit + score_releases + score_issues) / 3.0
        score_normalizado = min(1.0, max(0.0, score))

        self._cache_mantenimiento[nombre] = score_normalizado
        return score_normalizado

    def _calcular_mantenimiento(self, cromosoma: List[int]) -> float:
        """
        VARIABLE DE OPTIMIZACIÓN (M): Mantenimiento activo promedio.

        Spec: M = Σ m_lib_i / n
        Peso en función de aptitud: w_mantenimiento (default 0.4)
        """
        n = len(cromosoma)
        if n == 0:
            return 0.0

        nombres = self._obtener_nombres_cromosoma(cromosoma)
        max_growth = self.data_manager.get_max_growth() if self.data_manager else 100.0

        suma_m_lib = sum(self._mantenimiento_lib(nombre, max_growth) for nombre in nombres)
        return suma_m_lib / n

    def _talento_lib(self, nombre: str) -> float:
        """Talento por tecnología individual con memoización (Fase 3.1).

        Si la tech no está en StateOfJS (ej. PostgreSQL, Node.js, librerías
        de infraestructura), pero sí es reconocida en BestOfJS, se usa un
        fallback neutral (0.5) en vez de 0 para no penalizar injustamente.
        """
        if not nombre or not self.data_manager:
            return 0.5

        if nombre in self._cache_talento:
            return self._cache_talento[nombre]

        w_uso, w_demanda, w_admiracion = 0.5, 0.3, 0.2
        metrics = self.data_manager.get_stateofjs_metrics(nombre)

        # Si no hay datos de stateofjs (todos en 0), verificar si al menos está en bestofjs
        if metrics.get("usage", 0) == 0 and metrics.get("interest", 0) == 0 and metrics.get("positivity", 0) == 0:
            bofs = self.data_manager.get_bestofjs_metrics(nombre)
            # Tech conocida en bestofjs pero sin datos stateofjs → fallback neutral
            if bofs.get("stars", 0) > 0 or bofs.get("monthly_growth", 0) != 0 or bofs.get("days_since_commit", 365) < 365:
                score = 0.5
                self._cache_talento[nombre] = score
                return score

        ratio_uso = metrics.get("usage", 0.0)
        ratio_demanda = metrics.get("interest", 0.0)
        ratio_admiracion = metrics.get("positivity", 0.0)
        t_lib = (w_uso * ratio_uso) + (w_demanda * ratio_demanda) + (w_admiracion * ratio_admiracion)
        t_lib_normalizado = max(0.0, min(1.0, t_lib))

        self._cache_talento[nombre] = t_lib_normalizado
        return t_lib_normalizado

    def _calcular_talento(self, cromosoma: List[int]) -> float:
        """
        VARIABLE DE OPTIMIZACIÓN (T): Oferta de talento disponible.

        Pesos: 0.5 (uso actual) + 0.3 (demanda futura) + 0.2 (admiración)
        Peso en función de aptitud: w_talento (default 0.3)
        """
        n = len(cromosoma)
        if n == 0:
            return 0.0

        nombres = self._obtener_nombres_cromosoma(cromosoma)
        suma_t_lib = sum(self._talento_lib(nombre) for nombre in nombres)
        return suma_t_lib / n

    # ── Tablas de consumo de memoria por tecnología (MB para servidor, KB para cliente) ──
    # Valores estimados reales de ram_idle y heap_idle para la fórmula del spec.
    RAM_IDLE_BACKEND = {
        # Runtimes / Frameworks backend: ram_idle en MB
        "Node.js": 50, "Express": 60, "NestJS": 90, "Fastify": 45, "Koa": 40,
        "Django": 120, "Flask": 70, "FastAPI": 55, "Spring Boot": 250,
        "Go": 15, "Ruby on Rails": 150, "Laravel": 130, "ASP.NET Core": 100,
        # ORMs
        "Prisma": 35, "Sequelize": 25, "TypeORM": 30, "Mongoose": 20,
        "Hibernate": 60, "Entity Framework": 50, "SQLAlchemy": 20,
        "Django ORM": 10, "ActiveRecord": 15, "GORM": 10,
        # Auth
        "JWT": 2, "Passport": 10, "Auth0": 5, "Firebase Auth": 8,
        "NextAuth": 12, "Keycloak": 200, "Cognito": 5, "Clerk": 5,
        # Validación
        "Zod": 3, "Yup": 4, "Joi": 5, "Validator.js": 3, "Class Validator": 4,
        # Logging
        "Winston": 5, "Morgan": 3, "Pino": 2, "Bunyan": 4, "Roarr": 2, "Loglevel": 1,
    }
    RAM_PER_USER_BACKEND = {
        "Node.js": 2.5, "Express": 2.5, "NestJS": 3.0, "Fastify": 2.0, "Koa": 2.0,
        "Django": 5.0, "Flask": 4.0, "FastAPI": 2.5, "Spring Boot": 8.0,
        "Go": 1.0, "Ruby on Rails": 6.0, "Laravel": 5.0, "ASP.NET Core": 4.0,
    }
    RAM_IDLE_DB = {
        "PostgreSQL": 100, "MySQL": 80, "MongoDB": 150, "Redis": 30,
        "SQLite": 5, "Oracle": 500, "SQL Server": 400, "MariaDB": 80,
        "Cassandra": 300, "DynamoDB": 0, "CouchDB": 100, "Neo4j": 200,
        "Firebase": 0, "Supabase": 0, "CockroachDB": 250,
    }
    HEAP_IDLE_FRONTEND = {
        # Frameworks: heap_idle en KB
        "React": 1200, "Vue.js": 800, "Angular": 2500, "Svelte": 300,
        "Astro": 200, "SolidJS": 400, "Qwik": 150, "Ember": 2000, "Alpine": 100, "Lit": 250,
        # State management
        "Redux": 300, "Zustand": 50, "Pinia": 60, "NgRx": 400, "Vuex": 80,
        "Recoil": 200, "MobX": 250, "Jotai": 40, "XState": 150,
        "Valtio": 30, "Akita": 100, "Overmind": 120, "Hookstate": 30,
        "Effector": 80, "Context API": 0,
        # UI libs
        "Tailwind": 0, "Material-UI": 800, "Bootstrap": 300, "Chakra UI": 600,
        "Ant Design": 1200, "Bulma": 100, "Semantic UI": 400, "Foundation": 200,
        "UIKit": 150, "Mantine": 500, "Radix UI": 200, "DaisyUI": 50,
        "Vuetify": 700, "Quasar": 600, "Element Plus": 500, "PrimeVue": 400,
        "Blueprint": 350, "Spectre": 50, "Tachyons": 10, "Tailwind Elements": 80,
        # Routing
        "React Router": 100, "Vue Router": 60, "Next Router": 150,
        "Nuxt Router": 100, "Angular Router": 200,
        # Data fetching
        "Axios": 80, "React Query": 200, "SWR": 100, "Apollo Client": 500,
        "Relay": 400, "URQL": 150, "Fetch API": 0, "Ky": 30,
    }
    HEAP_PER_COMPONENT = {
        "React": 8, "Vue.js": 6, "Angular": 12, "Svelte": 3,
        "Astro": 2, "SolidJS": 4, "Qwik": 2, "Ember": 10, "Alpine": 2, "Lit": 3,
    }

    def _calcular_memoria(self, cromosoma: List[int]) -> float:
        """VARIABLE DE OPTIMIZACIÓN (Mem): Consumo de memoria estimado según spec.

        Spec:
          ram_servidor = ram_idle[backend] + Σ ram_idle[lib_backend_i]
                       + (usuarios_concurrentes × ram_por_usuario[backend])
          ram_db       = ram_idle[db]
          ram_total    = ram_servidor + ram_db
          heap_cliente = heap_idle[framework] + Σ heap_idle[lib_frontend_i]
                       + (componentes_promedio × heap_por_componente[framework])

          score_servidor = 1 - min(1, ram_total / techo_ram)
          score_cliente  = 1 - min(1, heap_cliente / techo_heap)
          Mem = w_servidor * score_servidor + w_cliente * score_cliente
        """
        techo_ram_servidor_mb = 16384.0  # 16 GB
        techo_heap_cliente_kb = 204800.0  # 200 MB
        componentes_promedio_ui = 50  # número típico de componentes en una SPA

        nombres = self._obtener_nombres_cromosoma(cromosoma)

        # ── RAM servidor (backend: genes 5-9, cloud: gen 11) ──
        # Identificar el runtime/framework principal de backend (gen 5)
        nombre_backend = nombres[5] if len(nombres) > 5 else ""
        ram_idle_backend = self.RAM_IDLE_BACKEND.get(nombre_backend, 80)
        ram_per_user = self.RAM_PER_USER_BACKEND.get(nombre_backend, 3.0)

        # Sumar ram_idle de libs backend auxiliares (ORM=6, Auth=7, Validación=8, Logging=9)
        sum_ram_libs_backend = 0.0
        for idx in [6, 7, 8, 9]:
            if idx < len(nombres) and nombres[idx]:
                sum_ram_libs_backend += self.RAM_IDLE_BACKEND.get(nombres[idx], 10)

        ram_servidor = ram_idle_backend + sum_ram_libs_backend + (self.usuarios_concurrentes * ram_per_user)

        # ── RAM DB (gen 10) ──
        nombre_db = nombres[10] if len(nombres) > 10 else ""
        ram_db = self.RAM_IDLE_DB.get(nombre_db, 100)

        ram_total_servidor = ram_servidor + ram_db

        # ── Heap cliente (frontend: genes 0-4) ──
        nombre_framework = nombres[0] if len(nombres) > 0 else ""
        heap_idle_framework = self.HEAP_IDLE_FRONTEND.get(nombre_framework, 500)
        heap_per_comp = self.HEAP_PER_COMPONENT.get(nombre_framework, 6)

        sum_heap_libs_frontend = 0.0
        for idx in [1, 2, 3, 4]:  # Estado, UI, Routing, Fetching
            if idx < len(nombres) and nombres[idx]:
                sum_heap_libs_frontend += self.HEAP_IDLE_FRONTEND.get(nombres[idx], 100)

        heap_cliente = heap_idle_framework + sum_heap_libs_frontend + (componentes_promedio_ui * heap_per_comp)

        # ── Scores normalizados (spec) ──
        score_servidor = max(0.0, 1.0 - min(1.0, ram_total_servidor / techo_ram_servidor_mb))
        score_cliente = max(0.0, 1.0 - min(1.0, heap_cliente / techo_heap_cliente_kb))

        # Spec: C_mem = w_servidor * score_servidor + w_cliente * score_cliente
        return (0.6 * score_servidor) + (0.4 * score_cliente)

    def _calcular_coincidencia_requerimientos(self, cromosoma: List[int]) -> float:
        """
        FILTRO: Calcula coincidencia con requerimientos técnicos del proyecto.

        Si R < umbral_requerimientos → individuo se descarta (aptitud = 0)
        """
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
        """Calcula popularidad basada en 'interest' de stateofjs.

        Para techs sin datos en StateOfJS (infraestructura, DBs, etc.)
        que sí existen en BestOfJS, se usa fallback neutral (0.5).
        """
        suma = 0.0
        contador = 0

        for nombre in nombres:
            if nombre and self.data_manager:
                metrics = self.data_manager.get_stateofjs_metrics(nombre)
                interest = metrics.get("interest", 0.0)
                # Si no hay datos de stateofjs, usar fallback bestofjs
                if interest == 0.0 and metrics.get("usage", 0) == 0:
                    bofs = self.data_manager.get_bestofjs_metrics(nombre)
                    if bofs.get("stars", 0) > 0 or bofs.get("monthly_growth", 0) != 0 or bofs.get("days_since_commit", 365) < 365:
                        interest = 0.5  # Tech reconocida pero fuera del scope de StateOfJS
                suma += interest
                contador += 1
            elif nombre:
                suma += 0.5
                contador += 1

        if contador == 0:
            return 0.5
        return min(1.0, max(0.0, suma / contador))

    def _calcular_tendencia(self, nombres: List[str]) -> float:
        """Calcula tendencia basada en 'monthly_growth' de bestofjs.

        Growths negativos (tecnologías en declive) se tratan como 0
        para no penalizar el promedio del stack con scores negativos.
        El score refleja cuánto crecimiento positivo aporta cada tech.
        """
        suma = 0.0
        contador = 0
        max_growth = self.data_manager.get_max_growth() if self.data_manager else 100.0

        for nombre in nombres:
            if nombre and self.data_manager:
                metrics = self.data_manager.get_bestofjs_metrics(nombre)
                # Clampeamos a 0 para evitar scores negativos por techs en declive
                growth = max(0.0, metrics.get("monthly_growth", 0))
                score = (growth / max_growth) if max_growth > 0 else 0.0
                suma += score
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
