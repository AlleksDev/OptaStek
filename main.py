import random
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple

from algoritmo_genetico import AlgoritmoGenetico
from algoritmo_genetico.data_manager import DataManager
import os

# Catálogo mockeado para mapear índices (1-based) a nombres de tecnologías
# Índices 0-11: Obligatorios | Índices 12-19: Opcionales (0 = no incluir)
CATALOGO_TECNOLOGIAS = {
    # FRONTEND OBLIGATORIOS (5)
    0: ["", "React", "Vue.js", "Angular", "Svelte", "Astro", "SolidJS", "Qwik", "Ember", "Alpine", "Lit"], # 1-10
    1: ["", "Redux", "Zustand", "Pinia", "NgRx", "Vuex", "Recoil", "MobX", "Jotai", "XState", "Valtio", "Akita", "Overmind", "Hookstate", "Effector", "Context API"], # 1-15
    2: ["", "Tailwind", "Material-UI", "Bootstrap", "Chakra UI", "Ant Design", "Bulma", "Semantic UI", "Foundation", "UIKit", "Mantine", "Radix UI", "DaisyUI", "Vuetify", "Quasar", "Element Plus", "PrimeVue", "Blueprint", "Spectre", "Tachyons", "Tailwind Elements"], # 1-20
    3: ["", "React Router", "Vue Router", "Next Router", "Nuxt Router", "Angular Router"], # 1-5
    4: ["", "Axios", "React Query", "SWR", "Apollo Client", "Relay", "URQL", "Fetch API", "Ky"], # 1-8

    # BACKEND OBLIGATORIOS (5)
    5: ["", "Node.js", "Django", "Spring Boot", "Go", "Ruby on Rails", "Flask", "FastAPI", "Express", "NestJS", "Laravel", "Koa", "ASP.NET Core"], # 1-12
    6: ["", "Prisma", "Sequelize", "TypeORM", "Mongoose", "Hibernate", "Entity Framework", "SQLAlchemy", "Django ORM", "ActiveRecord", "GORM"], # 1-10
    7: ["", "JWT", "Passport", "Auth0", "Firebase Auth", "NextAuth", "Keycloak", "Cognito", "Clerk"], # 1-8
    8: ["", "Zod", "Yup", "Joi", "Validator.js", "Class Validator"], # 1-5
    9: ["", "Winston", "Morgan", "Pino", "Bunyan", "Roarr", "Loglevel"], # 1-6

    # INFRAESTRUCTURA OBLIGATORIA (2)
    10: ["", "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Oracle", "SQL Server", "MariaDB", "Cassandra", "DynamoDB", "CouchDB", "Neo4j", "Firebase", "Supabase", "CockroachDB"], # 1-15
    11: ["", "AWS", "Google Cloud", "Azure", "Vercel", "Heroku", "DigitalOcean", "Netlify", "Render"], # 1-8

    # OPCIONALES (8) - 0 = no incluir, 1..N = librería
    12: ["Sin gráficas", "Chart.js", "D3.js", "Plotly", "ECharts", "Recharts", "Nivo", "Highcharts", "Apache Echarts", "Visx"], # 0=sin, 1-10
    13: ["Sin visión", "OpenCV", "TensorFlow.js", "ML5.js", "Tracking.js", "Clmtrackr"], # 0=sin, 1-5
    14: ["Sin mapas", "Leaflet", "Mapbox", "Google Maps", "OpenStreetMap", "Cesium", "Deck.gl"], # 0=sin, 1-7
    15: ["Sin PDF", "PDFKit", "jsPDF", "Puppeteer", "Wkhtmltopdf", "pdfmake", "html2pdf"], # 0=sin, 1-6
    16: ["Sin cola", "RabbitMQ", "Apache Kafka", "AWS SQS", "Redis Pub/Sub", "Bull"], # 0=sin, 1-5
    17: ["Sin ML", "TensorFlow", "scikit-learn", "PyTorch", "Keras", "XGBoost"], # 0=sin, 1-5
    18: ["Sin WebSocket", "Socket.io", "ws", "Pusher", "Firebase Realtime", "Ably", "centrifugo"], # 0=sin, 1-7
    19: ["Sin notificaciones", "Firebase FCM", "OneSignal", "Pushwoosh", "AWS SNS", "Twilio"], # 0=sin, 1-5
}

NOMBRES_CATEGORIAS = [
    # OBLIGATORIOS (12)
    "Framework Frontend", "Gestión de Estado", "Librería UI", "Routing", "Data Fetching",
    "Tecnología Backend", "ORM", "Librería Auth", "Validación", "Logging",
    "Base de Datos", "Plataforma Cloud",
    # OPCIONALES (8)
    "Librería Gráficas", "Visión Artificial", "Librería Mapas", "Exportación PDF",
    "Cola de Mensajes", "ML/AI", "WebSocket", "Notificaciones Push"
]

def obtener_nombre_tec(categoria_idx, gen_val):
    if categoria_idx in CATALOGO_TECNOLOGIAS and gen_val < len(CATALOGO_TECNOLOGIAS[categoria_idx]):
        return CATALOGO_TECNOLOGIAS[categoria_idx][gen_val]
    return f"Tecnología {gen_val}"

def graficar_radar_top_3(top_3):
    variables = ['Compatibilidad', 'Popularidad', 'Mantenimiento', 'Tendencia', 'Talento', 'Coincidencia Req.', 'Seguridad']
    num_vars = len(variables)
    
    angulos = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angulos += angulos[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

    for idx, ind in enumerate(top_3):
        valores = [
            ind.compatibilidad, ind.popularidad, ind.mantenimiento,
            ind.tendencia, ind.talento, ind.coincidencia_req, ind.seguridad
        ]
        valores += valores[:1]
        ax.plot(angulos, valores, linewidth=2, linestyle='solid', label=f'Top {idx+1} ({ind.aptitud:.3f})')
        ax.fill(angulos, valores, alpha=0.1)

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_thetagrids(np.degrees(angulos[:-1]), variables)
    
    plt.title('Spider Chart de las 7 Variables a Optimizar', size=15, color='black', y=1.1)
    plt.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
    plt.tight_layout()
    plt.show()

def graficar_aptitudes(historial):
    generaciones = [h['generacion'] for h in historial]
    mejores = [h['mejor_aptitud'] for h in historial]
    promedios = [h['promedio'] for h in historial]
    
    plt.figure(figsize=(10,6))
    plt.plot(generaciones, mejores, label='Mejor Aptitud', marker='o')
    plt.plot(generaciones, promedios, label='Promedio Aptitud', linestyle='--')
    
    plt.xlabel('Generación')
    plt.ylabel('Aptitud')
    plt.title('Evolución del stack tecnológico (Optastek)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def imprimir_tabla(historial):
    print("\nTabla de mejores individuos por generación:")
    print(f"{'Generación':>15} | {'Aptitud Mejor':>15} | {'Aptitud Promedio':>20}")
    print('-'*60)
    for h in historial:
        gen = h['generacion']
        mejor = h['mejor_aptitud']
        promedio = h['promedio']
        print(f"{gen:>15} | {mejor:>15.4f} | {promedio:>20.4f}")

def main():
    print("OPTastek: Sistema de Selección Óptima de Stack Tecnológico y Ecosistema de Librerías")
    
    # 1. Capturar Entradas del Proyecto
    print("\n--- Configuración del Proyecto ---")
    tipo_sistema = input("Ingrese el tipo de sistema (ej. e-commerce, ERP, blog): ") or "e-commerce"
    usuarios_concurrentes = int(input("Ingrese el número estimado de usuarios concurrentes: ") or "1000")
    
    print("\nRequerimientos técnicos especiales (escriba 's' para sí, 'n' para no):")
    req_alta_disponibilidad = input("¿Alta disponibilidad? (s/n): ").lower() == 's'
    req_tiempo_real = input("¿Tiempo real (WebSockets)? (s/n): ").lower() == 's'
    req_soporte_offline = input("¿Soporte offline? (s/n): ").lower() == 's'
    req_ssr = input("¿Server-Side Rendering (SSR)? (s/n): ").lower() == 's'
    req_graphql = input("¿Soporte para GraphQL? (s/n): ").lower() == 's'
    req_multitenant = input("¿Arquitectura Multitenant? (s/n): ").lower() == 's'
    
    requerimientos_proyecto = {
        "alta_disponibilidad": 1 if req_alta_disponibilidad else 0,
        "tiempo_real": 1 if req_tiempo_real else 0,
        "soporte_offline": 1 if req_soporte_offline else 0,
        "ssr": 1 if req_ssr else 0,
        "graphql": 1 if req_graphql else 0,
        "multitenant": 1 if req_multitenant else 0
    }
    
    # Parámetros del AG
    print("\n--- Configuración del Algoritmo Genético ---")
    num_generaciones = int(input("Ingrese el número de generaciones: ") or "50")
    tam_poblacion = int(input("Ingrese el tamaño de la población: ") or "100")
    
    # Límites de variables de decisión
    # Cada gen representa un índice en un catálogo. [min, max]
    # OBLIGATORIOS (0-11): min=1 (siempre incluir)
    # OPCIONALES (12-19): min=0 (sin librería), max=N (librería N)
    limites_genes = [
        # Frontend obligatorios (0-4)
        (1, 10),   # 0: Framework
        (1, 15),   # 1: Gestión de Estado
        (1, 20),   # 2: Librería UI
        (1, 5),    # 3: Routing
        (1, 8),    # 4: Data Fetching
        # Backend obligatorios (5-9)
        (1, 12),   # 5: Tecnología Backend
        (1, 10),   # 6: ORM
        (1, 8),    # 7: Librería Auth
        (1, 5),    # 8: Validación
        (1, 6),    # 9: Logging
        # Infraestructura obligatoria (10-11)
        (1, 15),   # 10: Base de Datos
        (1, 8),    # 11: Plataforma Cloud
        # Opcionales (12-19) - 0 = no incluir, 1..N = librería
        (0, 10),   # 12: Librería Gráficas
        (0, 5),    # 13: Visión Artificial
        (0, 7),    # 14: Librería Mapas
        (0, 6),    # 15: Exportación PDF
        (0, 5),    # 16: Cola de Mensajes
        (0, 5),    # 17: ML/AI
        (0, 7),    # 18: WebSocket
        (0, 5)     # 19: Notificaciones Push
    ]
    
    # Inicialización de gestor de datos
    ruta_data = os.path.join(os.path.dirname(__file__), "data")
    data_manager = DataManager(ruta_data)

    # Inicialización del algoritmo
    ag = AlgoritmoGenetico(
        generaciones=num_generaciones,
        tamaño_poblacion=tam_poblacion,
        limites_genes=limites_genes,
        tipo_sistema=tipo_sistema,
        usuarios_concurrentes=usuarios_concurrentes,
        requerimientos=requerimientos_proyecto,
        prob_cruza=0.75,
        prob_mut_ind=0.3,
        prob_mut_gen=0.1,
        data_manager=data_manager,
        catalogo=CATALOGO_TECNOLOGIAS
    )
    
    # Ejecutar el algoritmo
    top_3, historial = ag.ejecutar()
    
    print("\n" + "="*80)
    print(f"SALIDAS ESPERADAS DEL SISTEMA (TOP 3 INDIVIDUOS)")
    print("="*80 + "\n")
    
    # 1. Tabla comparativa
    print("1. TABLA COMPARATIVA DEL STACK TECNOLÓGICO Y LIBRERÍAS DE LOS 3 MEJORES INDIVIDUOS")
    print(f"{'Categoría':<25} | {'1er Lugar':<20} | {'2do Lugar':<20} | {'3er Lugar':<20}")
    print("-" * 95)
    for i, _ in enumerate(top_3[0].cromosoma):
        if i >= len(NOMBRES_CATEGORIAS):
            break
        cat = NOMBRES_CATEGORIAS[i][:25]
        tec_1 = obtener_nombre_tec(i, top_3[0].cromosoma[i])[:20]
        tec_2 = obtener_nombre_tec(i, top_3[1].cromosoma[i])[:20] if len(top_3) > 1 else "-"
        tec_3 = obtener_nombre_tec(i, top_3[2].cromosoma[i])[:20] if len(top_3) > 2 else "-"
        print(f"{cat:<25} | {tec_1:<20} | {tec_2:<20} | {tec_3:<20}")

    print("\n" + "-"*80)
    print("2. REPORTE DE MÉTRICAS GLOBALES POR STACK")
    for idx, ind in enumerate(top_3):
        print(f"🏆 Lugar {idx+1} [Aptitud Total: {ind.aptitud:.4f}]")
        print(f"├─ Compatibilidad:       {ind.compatibilidad:.2f}")
        print(f"├─ Mantenimiento Activo: {ind.mantenimiento:.2f}")
        print(f"├─ Match Requerimientos: {ind.coincidencia_req:.2f}")
        print(f"├─ Talento/Curva:        {ind.talento:.2f}")
        print(f"├─ Popularidad:          {ind.popularidad:.2f}")
        print(f"├─ Evaluador Tendencia:  {ind.tendencia:.2f}")
        print(f"└─ Indice Seguridad:     {ind.seguridad:.2f}")
        print()

    # 3. Reporte de Métricas por cada Librería Seleccionada para los 3 mejores (Simplificado vía Mock-catalogo)
    print("-" * 80)
    print("3. REPORTE CORRELACIONADO DE LIBRERÍAS")
    encabezado = f"{'Individuo':<10} | {'Librería':<18} | {'Pop.':<6} | {'Mante.':<6} | {'Compat.':<7} | {'Trend.':<6}"
    print(encabezado)
    print("-" * len(encabezado))
    import random as r
    for idx, ind in enumerate(top_3):
        for gen_idx, gen_val in enumerate(ind.cromosoma[:5]): # Muestra 5 representativos
            nombre = obtener_nombre_tec(gen_idx, gen_val)[:18]
            # Mocks solo para visualización unitaria (La optimización fue abstracta)
            p = round(ind.popularidad - r.uniform(-0.1, 0.1), 2)
            m = round(ind.mantenimiento - r.uniform(-0.1, 0.1), 2)
            c = round(ind.compatibilidad - r.uniform(-0.1, 0.1), 2)
            t = round(ind.tendencia - r.uniform(-0.1, 0.1), 2)
            print(f"Lugar {idx+1:<4} | {nombre:<18} | {p:<6.2f} | {m:<6.2f} | {c:<7.2f} | {t:<6.2f}")
    
    # Imprimir tablas evolutivas
    imprimir_tabla(historial)
    
    # 4. Gráficas
    print("\n4. DIBUJANDO GRÁFICAS")    
    graficar_aptitudes(historial)
    graficar_radar_top_3(top_3)

if __name__ == "__main__":
    main()
