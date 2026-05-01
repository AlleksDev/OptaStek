import os
from flask import Flask, render_template, request
from algoritmo_genetico import AlgoritmoGenetico
from algoritmo_genetico.data_manager import DataManager
from main import CATALOGO_TECNOLOGIAS, NOMBRES_CATEGORIAS, obtener_nombre_tec
from web_utils import graficar_radar_top_3_b64, graficar_aptitudes_b64

app = Flask(__name__)

# Límites según el catálogo de main.py (20 genes)
LIMITES_GENES = [
    # Frontend obligatorios (0-4)
    (1, 10), (1, 15), (1, 20), (1, 5), (1, 8),
    # Backend obligatorios (5-9)
    (1, 12), (1, 10), (1, 8), (1, 5), (1, 6),
    # Infraestructura obligatoria (10-11)
    (1, 15), (1, 8),
    # Opcionales (12-19)
    (0, 10), (0, 5), (0, 7), (0, 6), (0, 5), (0, 5), (0, 7), (0, 5)
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run_ag():
    # ────────────────────────────────────────────────────────────────
    # PARÁMETROS DEL ALGORITMO GENÉTICO
    # ────────────────────────────────────────────────────────────────
    tipo_sistema = request.form.get('tipo_sistema', 'e-commerce')
    usuarios = int(request.form.get('usuarios_concurrentes', 1000))
    generaciones = int(request.form.get('generaciones', 50))
    poblacion = int(request.form.get('poblacion', 100))
    prob_cruza = float(request.form.get('prob_cruza', 0.75))
    prob_mut_ind = float(request.form.get('prob_mut_ind', 0.3))
    prob_mut_gen = float(request.form.get('prob_mut_gen', 0.1))

    # ────────────────────────────────────────────────────────────────
    # PESOS DE OPTIMIZACIÓN (función de aptitud)
    # ────────────────────────────────────────────────────────────────
    # aptitud = w_memoria*Mem + w_mantenimiento*M + w_talento*T
    w_memoria = float(request.form.get('w_memoria', 0.3))
    w_mantenimiento = float(request.form.get('w_mantenimiento', 0.4))
    w_talento = float(request.form.get('w_talento', 0.3))

    # ────────────────────────────────────────────────────────────────
    # UMBRALES DE RESTRICCIÓN (filtros de descarte)
    # ────────────────────────────────────────────────────────────────
    # Si C < umbral_compat O R < umbral_reqs → individuo descartado
    umbral_compatibilidad = float(request.form.get('umbral_compatibilidad', 0.5))
    umbral_requerimientos = float(request.form.get('umbral_requerimientos', 0.5))

    # Procesar checkboxes de requerimientos
    requerimientos_proyecto = {
        "alta_disponibilidad": 1 if request.form.get('alta_disponibilidad') else 0,
        "tiempo_real": 1 if request.form.get('tiempo_real') else 0,
        "soporte_offline": 1 if request.form.get('soporte_offline') else 0,
        "ssr": 1 if request.form.get('ssr') else 0,
        "graphql": 1 if request.form.get('graphql') else 0,
        "multitenant": 1 if request.form.get('multitenant') else 0
    }

    # Inicializar gestor de datos (necesario para calcular métricas reales)
    ruta_data = os.path.join(os.path.dirname(__file__), "data")
    data_manager = DataManager(ruta_data)

    # Inicializar AG con ARQUITECTURA DE FILTROS
    ag = AlgoritmoGenetico(
        generaciones=generaciones,
        tamaño_poblacion=poblacion,
        limites_genes=LIMITES_GENES,
        tipo_sistema=tipo_sistema,
        usuarios_concurrentes=usuarios,
        requerimientos=requerimientos_proyecto,
        prob_cruza=prob_cruza,
        prob_mut_ind=prob_mut_ind,
        prob_mut_gen=prob_mut_gen,
        # Pesos de optimización
        w_memoria=w_memoria,
        w_mantenimiento=w_mantenimiento,
        w_talento=w_talento,
        # Umbrales de restricción
        umbral_compatibilidad=umbral_compatibilidad,
        umbral_requerimientos=umbral_requerimientos,
        # Data y catálogo
        data_manager=data_manager,
        catalogo=CATALOGO_TECNOLOGIAS
    )

    top_3, historial = ag.ejecutar()

    # Generar graficas en base64 para embeber en HTML
    chart_radar = graficar_radar_top_3_b64(top_3)
    chart_evolucion = graficar_aptitudes_b64(historial)

    # Preparar stack del ganador (decodificado)
    stack_ganador = []
    for i, categoria in enumerate(NOMBRES_CATEGORIAS):
        tecnologia = obtener_nombre_tec(i, top_3[0].cromosoma[i])
        stack_ganador.append({
            "categoria": categoria,
            "tecnologia": tecnologia
        })

    # Preparar tabla comparativa para la plantilla
    tabla_comparativa = []
    for i, categoria in enumerate(NOMBRES_CATEGORIAS):
        tec_1 = obtener_nombre_tec(i, top_3[0].cromosoma[i])
        tec_2 = obtener_nombre_tec(i, top_3[1].cromosoma[i]) if len(top_3) > 1 else "-"
        tec_3 = obtener_nombre_tec(i, top_3[2].cromosoma[i]) if len(top_3) > 2 else "-"

        tabla_comparativa.append({
            "categoria": categoria,
            "lugar_1": tec_1,
            "lugar_2": tec_2,
            "lugar_3": tec_3
        })

    return render_template(
        'results.html',
        top_3=top_3,
        historial=historial,
        stack_ganador=stack_ganador,
        tabla_comparativa=tabla_comparativa,
        chart_radar=chart_radar,
        chart_evolucion=chart_evolucion,
        generaciones=generaciones
    )

if __name__ == '__main__':
    print("Iniciando aplicación Web en http://localhost:5000/")
    app.run(debug=True, port=5000)
