import os
import json
import csv
from datetime import datetime

class DataManager:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.bestofjs_data = {}
        self.stateofjs_data = {}

        # Cache global de métricas (Fase 3.2 - Precarga de Datos)
        # Evita resolver sinónimos y prefijos repetidamente
        self._cache_metrics = {}

        # Cache de valores agregados (max_stars, max_growth)
        self._cache_max_stars = None
        self._cache_max_growth = None

        self.synonyms = {
            # Frontend frameworks
            "React":        ["react"],
            "Vue.js":       ["vuejs", "vue.js", "vue"],
            "Angular":      ["angular", "angularjs"],
            "Svelte":       ["svelte"],
            "SolidJS":      ["solid", "solidjs"],
            "Qwik":         ["qwik"],
            "Astro":        ["astro"],
            "Alpine":       ["alpinejs", "alpine", "alpine.js"],
            "Lit":          ["litelement", "lit", "lit-element"],
            "Ember":        ["ember", "ember.js", "emberjs"],
            # Meta-frameworks / Routing
            "Next Router":  ["nextjs", "next.js", "next"],
            "Nuxt Router":  ["nuxt", "nuxtjs"],
            "Angular Router": ["angular router", "angular"],
            "Vue Router":   ["vue router", "vue-router"],
            "React Router": ["react router", "react-router"],
            "SvelteKit":    ["sveltekit"],
            "Remix":        ["remix"],
            "Gatsby":       ["gatsby"],
            # State management
            "Redux":        ["redux"],
            "Zustand":      ["zustand"],
            "Pinia":        ["pinia"],
            "NgRx":         ["ngrx"],
            "Vuex":         ["vuex"],
            "Recoil":       ["recoil"],
            "MobX":         ["mobx"],
            "Jotai":        ["jotai"],
            "XState":       ["xstate"],
            # UI libraries
            "Tailwind":     ["tailwindcss", "tailwind", "tailwind css"],
            "Material-UI":  ["material-ui", "mui", "material ui"],
            "Bootstrap":    ["bootstrap"],
            "Chakra UI":    ["chakra ui", "chakra-ui", "chakra"],
            "Ant Design":   ["antd", "ant design", "ant-design"],
            "Mantine":      ["mantine"],
            "Radix UI":     ["radix", "radix-ui", "radix ui"],
            "DaisyUI":      ["daisyui"],
            "Vuetify":      ["vuetify"],
            "Quasar":       ["quasar"],
            # Data fetching
            "Axios":        ["axios"],
            "React Query":  ["react query", "react-query", "tanstack query", "tanstack"],
            "SWR":          ["swr"],
            "Apollo Client": ["apollo", "apollo client", "apollo-client"],
            "Relay":        ["relay"],
            # Backend
            "Node.js":      ["node.js", "nodejs", "node"],
            "Express":      ["express", "expressjs", "express.js"],
            "NestJS":       ["nestjs", "nest"],
            "Fastify":      ["fastify"],
            "Koa":          ["koa"],
            "Django":       ["django"],
            "FastAPI":      ["fastapi"],
            "Flask":        ["flask"],
            "Spring Boot":  ["springboot", "spring boot", "spring-boot"],
            # ORM / DB
            "Prisma":       ["prisma"],
            "Sequelize":    ["sequelize"],
            "TypeORM":      ["typeorm"],
            "Mongoose":     ["mongoose"],
            "PostgreSQL":   ["postgresql", "postgres", "postgres.js", "pglite"],
            "MongoDB":      ["mongodb", "mongo"],
            "MySQL":        ["mysql"],
            "Redis":        ["redis"],
            "SQLite":       ["sqlite"],
            "Firebase":     ["firebase"],
            "Supabase":     ["supabase"],
            # Auth
            "NextAuth":     ["nextauth", "nextauth.js", "next-auth"],
            "Passport":     ["passport", "passport.js"],
            "Auth0":        ["auth0"],
            "Clerk":        ["clerk"],
            # Tools
            "Vite":         ["vite"],
            "Webpack":      ["webpack"],
            "TypeScript":   ["typescript"],
            "GraphQL":      ["graphql"],
            # Infra / Cloud
            "AWS":          ["aws", "amazon web services"],
            "Google Cloud": ["googlecloud", "google cloud", "gcp"],
            "Azure":        ["azure"],
            "Vercel":       ["vercel"],
            "Heroku":       ["heroku"],
            "Netlify":      ["netlify"],
            # WebSockets
            "Socket.io":    ["socketio", "socket.io"],
            # ML
            "TensorFlow":       ["tensorflow"],
            "TensorFlow.js":    ["tensorflowjs", "tensorflow.js"],
        }

        self._load_bestofjs()
        self._load_stateofjs()
        self.precargar_todos_los_datos()

    def precargar_todos_los_datos(self) -> None:
        """Precarga todas las métricas en memoria una sola vez (Fase 3.2).

        Indexa los datos por clave 'fuente:nombre' para acceso O(1)
        durante la evaluación del algoritmo genético, evitando búsquedas
        repetidas con resolución de sinónimos.
        """
        # Indexar bestofjs
        for tech_name, metrics in self.bestofjs_data.items():
            self._cache_metrics[f"bestofjs:{tech_name}"] = metrics

        # Indexar stateofjs
        for tech_name, metrics in self.stateofjs_data.items():
            self._cache_metrics[f"stateofjs:{tech_name}"] = metrics

        # Pre-computar valores agregados que se consultan a menudo
        self._cache_max_stars = self._compute_max_stars()
        self._cache_max_growth = self._compute_max_growth()

    def _normalize_name(self, name: str) -> str:
        return name.lower().strip()

    def _load_bestofjs(self):
        csv_path = os.path.join(self.data_dir, "bestofjs.csv")
        if not os.path.exists(csv_path):
            print(f"Advertencia: No se encontró {csv_path}")
            return

        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    name = self._normalize_name(row.get('name', ''))

                    try:
                        stars = float(row.get('stars', 0) or 0)
                    except ValueError:
                        stars = 0

                    try:
                        growth = float(row.get('monthly_growth', 0) or 0)
                    except ValueError:
                        growth = 0

                    last_commit_str = row.get('last_commit', '')
                    days_since_commit = 365
                    if last_commit_str:
                        try:
                            commit_date = datetime.strptime(last_commit_str, "%Y-%m-%d")
                            days_since_commit = (datetime.now() - commit_date).days
                        except ValueError:
                            pass

                    tags_str = row.get('tags', '[]')
                    tags_str = tags_str.replace('[', '').replace(']', '').replace("'", "").replace('"', '')
                    tags = [t.strip().lower() for t in tags_str.split(',') if t.strip()]

                    self.bestofjs_data[name] = {
                        "stars": stars,
                        "monthly_growth": growth,
                        "days_since_commit": max(0, days_since_commit),
                        "tags": tags
                    }
        except Exception as e:
            print(f"Error cargando bestofjs.csv: {e}")

    def _load_stateofjs(self):
        json_path = os.path.join(self.data_dir, "stateofjs.json")
        if not os.path.exists(json_path):
            print(f"Advertencia: No se encontró {json_path}")
            return

        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for item in data:
                    if 'data' in item and isinstance(item['data'], list):
                        for tech in item['data']:
                            if 'id' in tech:
                                tid = self._normalize_name(tech['id'])
                                ratios = tech.get('responses', {}).get('currentEdition', {}).get('ratios', {})
                                self.stateofjs_data[tid] = {
                                    "usage": ratios.get('usage', 0),
                                    "awareness": ratios.get('awareness', 0),
                                    "positivity": ratios.get('positivity', 0),
                                    "interest": ratios.get('interest', 0)
                                }
        except Exception as e:
            print(f"Error cargando stateofjs.json: {e}")

    def get_tech_names_to_check(self, cat_name: str) -> list:
        """Genera lista de variantes de nombre para buscar en los datasets.

        Resolución BIDIRECCIONAL:
        1. Si el nombre del catálogo coincide con una clave canónica del mapa,
           agrega todos sus sinónimos.
        2. Si el nombre del catálogo ES un sinónimo de alguna clave canónica,
           agrega esa clave y el resto de sus sinónimos.
        Esto resuelve casos como: 'Vue.js' → 'vuejs', 'Node.js' → 'node',
        'Next Router' → 'nextjs', etc.
        """
        norm_name = self._normalize_name(cat_name)
        names = [norm_name]

        for key, syns in self.synonyms.items():
            norm_key = self._normalize_name(key)
            # Dirección 1: el nombre ES la clave canónica
            if norm_name == norm_key:
                names.extend(syns)
                break
            # Dirección 2: el nombre ES uno de los sinónimos → agrega clave + demás sinónimos
            if norm_name in [self._normalize_name(s) for s in syns]:
                names.append(norm_key)
                names.extend(syns)
                break

        # Eliminar duplicados preservando orden
        seen = set()
        unique = []
        for n in names:
            if n not in seen:
                seen.add(n)
                unique.append(n)
        return unique

    def get_bestofjs_metrics(self, tech_name: str) -> dict:
        default = {"stars": 0, "monthly_growth": 0, "days_since_commit": 365, "tags": []}
        if not tech_name:
            return default

        # Cache lookup primero (Fase 3.2)
        cache_key = f"resolved_bestofjs:{tech_name}"
        if cache_key in self._cache_metrics:
            return self._cache_metrics[cache_key]

        names = self.get_tech_names_to_check(tech_name)
        for name in names:
            if name in self.bestofjs_data:
                resultado = self.bestofjs_data[name]
                self._cache_metrics[cache_key] = resultado
                return resultado

        for name in names:
            for key, val in self.bestofjs_data.items():
                if key.startswith(name) or name.startswith(key):
                    self._cache_metrics[cache_key] = val
                    return val

        # Cachear miss para evitar repetir la búsqueda
        self._cache_metrics[cache_key] = default
        return default

    def get_stateofjs_metrics(self, tech_name: str) -> dict:
        default = {"usage": 0, "awareness": 0, "positivity": 0, "interest": 0}
        if not tech_name:
            return default

        # Cache lookup primero (Fase 3.2)
        cache_key = f"resolved_stateofjs:{tech_name}"
        if cache_key in self._cache_metrics:
            return self._cache_metrics[cache_key]

        names = self.get_tech_names_to_check(tech_name)
        for name in names:
            if name in self.stateofjs_data:
                resultado = self.stateofjs_data[name]
                self._cache_metrics[cache_key] = resultado
                return resultado

        # Cachear miss
        self._cache_metrics[cache_key] = default
        return default

    def _compute_max_stars(self) -> float:
        if not self.bestofjs_data:
            return 1000.0
        return max(max((m["stars"] for m in self.bestofjs_data.values()), default=1), 1)

    def _compute_max_growth(self) -> float:
        """Calcula el máximo de monthly_growth considerando solo valores positivos."""
        if not self.bestofjs_data:
            return 100.0
        positive_growths = [m["monthly_growth"] for m in self.bestofjs_data.values() if m["monthly_growth"] > 0]
        return max(max(positive_growths, default=1), 1)

    def get_max_stars(self) -> float:
        # Devuelve valor precargado (Fase 3.2)
        if self._cache_max_stars is None:
            self._cache_max_stars = self._compute_max_stars()
        return self._cache_max_stars

    def get_max_growth(self) -> float:
        # Devuelve valor precargado (Fase 3.2)
        if self._cache_max_growth is None:
            self._cache_max_growth = self._compute_max_growth()
        return self._cache_max_growth
