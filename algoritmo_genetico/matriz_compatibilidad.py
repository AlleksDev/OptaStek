"""
Matriz de Compatibilidad entre Tecnologías para OPTASTEK

Define puntajes de compatibilidad entre pares de librerías/frameworks.
Puntajes van de 0.0 (incompatible) a 1.0 (perfectamente compatible).

La compatibilidad se basa en:
- Ecosistema compartido (React/Vue/Angular)
- Resolución de dependencias conocidas
- Integración documentada
- Uso frecuente en combinación
"""


class MatrizCompatibilidad:
    """Gestiona compatibilidades entre tecnologías seleccionadas."""

    def __init__(self):
        """Inicializa la matriz de compatibilidad con datos de ecosistema."""
        self.matriz = {}
        self._cargar_compatibilidades()

    def _cargar_compatibilidades(self):
        """
        Carga compatibilidades entre pares de tecnologías.
        Basadas en compatibilidad de ecosistema y prácticas comunes.
        """
        # ECOSISTEMA REACT (muy compatible entre sí)
        compatibilidades = {
            # React + State Management
            ("React", "Redux"): 0.95,
            ("React", "Zustand"): 0.92,
            ("React", "Recoil"): 0.88,
            ("React", "MobX"): 0.85,
            ("React", "Jotai"): 0.90,
            ("React", "XState"): 0.87,
            ("React", "Context API"): 0.93,

            # React + UI Libraries
            ("React", "Tailwind"): 0.95,
            ("React", "Material-UI"): 0.93,
            ("React", "Chakra UI"): 0.94,
            ("React", "Bootstrap"): 0.88,
            ("React", "Ant Design"): 0.90,

            # React + Routing
            ("React", "React Router"): 0.98,
            ("React", "Next Router"): 0.99,  # Next.js es basado en React

            # React + Data Fetching
            ("React", "React Query"): 0.96,
            ("React", "SWR"): 0.94,
            ("React", "Apollo Client"): 0.93,
            ("React", "Axios"): 0.91,

            # ECOSISTEMA VUE (muy compatible entre sí)
            ("Vue.js", "Pinia"): 0.98,  # State management oficial
            ("Vue.js", "Vuex"): 0.96,
            ("Vue.js", "Vue Router"): 0.99,  # Router oficial
            ("Vue.js", "Nuxt Router"): 0.99,
            ("Vue.js", "Tailwind"): 0.94,
            ("Vue.js", "Vuetify"): 0.97,  # UI oficial

            # ECOSISTEMA ANGULAR (muy compatible entre sí)
            ("Angular", "NgRx"): 0.97,
            ("Angular", "Angular Router"): 0.99,

            # INCOMPATIBILIDADES CRÍTICAS
            ("React", "Pinia"): 0.0,  # Pinia es para Vue
            ("React", "Vue Router"): 0.0,
            ("Vue.js", "Redux"): 0.05,  # Redux es para React
            ("Vue.js", "Context API"): 0.0,
            ("Angular", "Redux"): 0.1,
            ("Angular", "Pinia"): 0.0,

            # BACKEND + ORM Compatibilidades
            ("Node.js", "Prisma"): 0.95,
            ("Node.js", "Sequelize"): 0.93,
            ("Node.js", "TypeORM"): 0.92,
            ("Node.js", "Mongoose"): 0.94,
            ("Django", "Django ORM"): 0.99,
            ("Spring Boot", "Hibernate"): 0.97,
            ("Go", "GORM"): 0.96,
            ("Ruby on Rails", "ActiveRecord"): 0.99,

            # BACKEND + Auth
            ("Node.js", "JWT"): 0.95,
            ("Node.js", "Passport"): 0.94,
            ("Node.js", "NextAuth"): 0.96,
            ("Express", "JWT"): 0.96,
            ("Express", "Passport"): 0.95,
            ("NestJS", "JWT"): 0.96,

            # Database Compatibilities
            ("PostgreSQL", "Prisma"): 0.98,
            ("PostgreSQL", "Sequelize"): 0.96,
            ("MySQL", "Sequelize"): 0.97,
            ("MongoDB", "Mongoose"): 0.98,
            ("MongoDB", "Prisma"): 0.95,

            # FRAMEWORKS ESPECÍFICOS (Next.js, Nuxt, etc.)
            ("Next.js", "React"): 1.0,  # Next.js es basado en React
            ("Nuxt", "Vue.js"): 1.0,    # Nuxt es basado en Vue
            ("Next.js", "Redux"): 0.94,
            ("Nuxt", "Pinia"): 0.97,

            # VALIDACIÓN
            ("Node.js", "Zod"): 0.92,
            ("Node.js", "Yup"): 0.90,
            ("Node.js", "Joi"): 0.91,
            ("Express", "Zod"): 0.93,

            # LOGGING
            ("Node.js", "Winston"): 0.94,
            ("Node.js", "Pino"): 0.93,
            ("Node.js", "Morgan"): 0.92,
            ("Express", "Morgan"): 0.96,

            # DATOS + Gráficas
            ("React", "Chart.js"): 0.89,
            ("React", "Recharts"): 0.96,
            ("React", "D3.js"): 0.85,
            ("Vue.js", "Chart.js"): 0.88,

            # WebSocket Compatibilities
            ("Node.js", "Socket.io"): 0.97,
            ("Node.js", "ws"): 0.95,
            ("Express", "Socket.io"): 0.98,

            # ML/AI Integrations
            ("Python", "TensorFlow"): 0.98,
            ("Python", "scikit-learn"): 0.96,
            ("Node.js", "TensorFlow.js"): 0.90,
        }

        # Cargar matriz bidireccional
        for (tech1, tech2), score in compatibilidades.items():
            self.matriz[(tech1, tech2)] = score
            self.matriz[(tech2, tech1)] = score

    def obtener_compatibilidad(self, tech1: str, tech2: str) -> float:
        """
        Obtiene la puntuación de compatibilidad entre dos tecnologías.

        Args:
            tech1: Primera tecnología
            tech2: Segunda tecnología

        Returns:
            float: Puntuación de compatibilidad en rango [0.0, 1.0]
                  0.0 = incompatible
                  0.5 = desconocida (neutral)
                  1.0 = perfectamente compatible
        """
        # Búsqueda directa
        key = (tech1, tech2)
        if key in self.matriz:
            return self.matriz[key]

        # Búsqueda inversa (por si se invirtió el orden)
        key_inversa = (tech2, tech1)
        if key_inversa in self.matriz:
            return self.matriz[key_inversa]

        # Si no se encuentra, devolver valor neutral
        # (las tecnologías desconocidas se asumen como medianamente compatibles)
        return 0.5

    def obtener_todas_compatibilidades(self) -> dict:
        """
        Retorna la matriz completa de compatibilidades.

        Returns:
            dict: Diccionario de compatibilidades {(tech1, tech2): score}
        """
        return self.matriz.copy()

    def validar_ecosistema(self, tecnologias: list) -> tuple:
        """
        Valida la compatibilidad general de un ecosistema de tecnologías.

        Args:
            tecnologias: Lista de nombres de tecnologías seleccionadas

        Returns:
            tuple: (compatibilidad_promedio, lista_conflictos)
                   donde conflictos son pares incompatibles (< 0.3)
        """
        if len(tecnologias) <= 1:
            return 1.0, []

        conflictos = []
        compatibilidades = []

        for i in range(len(tecnologias)):
            for j in range(i + 1, len(tecnologias)):
                score = self.obtener_compatibilidad(tecnologias[i], tecnologias[j])
                compatibilidades.append(score)

                if score < 0.3:  # Conflicto crítico
                    conflictos.append((tecnologias[i], tecnologias[j], score))

        promedio = sum(compatibilidades) / len(compatibilidades) if compatibilidades else 1.0

        return promedio, conflictos
