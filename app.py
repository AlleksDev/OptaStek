from datetime import datetime
import math
from typing import Any, Dict, List
import uuid

from flask import Flask, jsonify, redirect, render_template, request, send_from_directory, url_for
import os

from algoritmo_genetico import (
    AlgoritmoGenetico,
    CAPAS_INFO,
    CATALOGO_RICO,
    DATASET_SUMMARY,
    EvaluadorAptitud,
    Individuo,
    LIMITES_GENES_COMPLETO,
    LIMITES_GENES_CORE,
    NOMBRES_CATEGORIAS,
    calcular_compatibilidad_par,
    obtener_info_tec,
    obtener_nombre_tec,
)
from web_utils import graficar_aptitudes_b64, graficar_radar_top_3_b64

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
app = Flask(__name__, static_folder=os.path.join(PUBLIC_DIR, "static"), static_url_path="/static")

# "sugeridos" alimenta la recomendación de requisitos del asistente. No altera la evaluación.
TIPOS_SISTEMA_UI = [
    {"id": "e-commerce", "nombre": "E-Commerce / Tienda Online", "icono": "shopping-bag", "sugeridos": ["alta_disponibilidad", "tiempo_real", "ssr"]},
    {"id": "saas", "nombre": "Plataforma SaaS B2B/B2C", "icono": "cloud", "sugeridos": ["multitenant", "autenticacion_oauth", "typescript"]},
    {"id": "erp", "nombre": "Sistema ERP Empresarial", "icono": "building", "sugeridos": ["alta_disponibilidad", "autenticacion_oauth", "typescript"]},
    {"id": "fintech", "nombre": "Fintech / Banca Digital", "icono": "shield", "sugeridos": ["alta_disponibilidad", "autenticacion_oauth", "typescript"]},
    {"id": "dashboard", "nombre": "Dashboard & Analytics BI", "icono": "bar-chart", "sugeridos": ["tiempo_real", "autenticacion_oauth"]},
    {"id": "marketplace", "nombre": "Marketplace Multi-vendedor", "icono": "globe", "sugeridos": ["alta_disponibilidad", "tiempo_real", "ssr"]},
    {"id": "red_social", "nombre": "Red Social / Comunidad", "icono": "users", "sugeridos": ["alta_disponibilidad", "tiempo_real"]},
    {"id": "crm", "nombre": "Sistema CRM Comercial", "icono": "briefcase", "sugeridos": ["multitenant", "autenticacion_oauth"]},
    {"id": "blog", "nombre": "Blog / CMS Editorial", "icono": "file-text", "sugeridos": ["ssr"]},
    {"id": "productividad", "nombre": "App de Productividad / Colaboración", "icono": "check-square", "sugeridos": ["tiempo_real", "soporte_offline"]},
    {"id": "educativo", "nombre": "Portal Educativo / LMS", "icono": "book-open", "sugeridos": ["ssr", "autenticacion_oauth"]},
    {"id": "tickets", "nombre": "Helpdesk / Sistema de Tickets", "icono": "life-buoy", "sugeridos": ["tiempo_real", "autenticacion_oauth"]},
    {"id": "movil", "nombre": "Backend & PWA Móvil", "icono": "smartphone", "sugeridos": ["tiempo_real", "soporte_offline"]},
]

PRESETS_PROYECTOS = [
    {
        "id": "ecommerce_scale",
        "nombre": "E-Commerce Escalable",
        "descripcion": "Tienda de alto tráfico con SSR para SEO, inventario en tiempo real y alta disponibilidad.",
        "nombre_proyecto": "Tienda Flagship Omnicanal",
        "tipo_sistema": "e-commerce",
        "usuarios_concurrentes": 12000,
        "generaciones": 55,
        "poblacion": 100,
        "requerimientos": {"alta_disponibilidad": 1, "tiempo_real": 1, "ssr": 1, "typescript": 1, "autenticacion_oauth": 1},
    },
    {
        "id": "saas_multitenant",
        "nombre": "SaaS B2B Multitenant",
        "descripcion": "Arquitectura multi-inquilino con autenticación empresarial OAuth2/SSO y paneles analíticos.",
        "nombre_proyecto": "CloudSuite B2B Multitenant",
        "tipo_sistema": "saas",
        "usuarios_concurrentes": 5000,
        "generaciones": 50,
        "poblacion": 100,
        "requerimientos": {"multitenant": 1, "alta_disponibilidad": 1, "typescript": 1, "autenticacion_oauth": 1, "ssr": 1},
    },
    {
        "id": "blog_ultraligero",
        "nombre": "CMS / Blog Ultraligero",
        "descripcion": "Mínimo consumo de RAM y bundle cliente reducido, priorizando SEO (SSR) y velocidad.",
        "nombre_proyecto": "Portal Editorial TechMedia",
        "tipo_sistema": "blog",
        "usuarios_concurrentes": 600,
        "generaciones": 40,
        "poblacion": 80,
        "requerimientos": {"ssr": 1},
    },
    {
        "id": "fintech_mission_critical",
        "nombre": "Core Fintech Alta Seguridad",
        "descripcion": "Banca o pagos con máxima seguridad, concurrencia estricta, trazabilidad y resiliencia.",
        "nombre_proyecto": "PayFlow Core Transaccional",
        "tipo_sistema": "fintech",
        "usuarios_concurrentes": 25000,
        "generaciones": 60,
        "poblacion": 120,
        "requerimientos": {"alta_disponibilidad": 1, "multitenant": 1, "tiempo_real": 1, "autenticacion_oauth": 1, "typescript": 1},
    },
    {
        "id": "social_graphql_rt",
        "nombre": "Red Social Live + GraphQL",
        "descripcion": "Feed interactivo con suscripciones WebSocket, API GraphQL y soporte offline/PWA.",
        "nombre_proyecto": "PulseNet Comunidad Live",
        "tipo_sistema": "red_social",
        "usuarios_concurrentes": 18000,
        "generaciones": 55,
        "poblacion": 100,
        "requerimientos": {"tiempo_real": 1, "graphql": 1, "soporte_offline": 1, "alta_disponibilidad": 1},
    },
    {
        "id": "bi_analytics_dashboard",
        "nombre": "Dashboard BI & Telemetría",
        "descripcion": "Plataforma analítica con visualización intensiva de datos, streaming en vivo y OAuth2.",
        "nombre_proyecto": "DataPulse BI Analytics",
        "tipo_sistema": "dashboard",
        "usuarios_concurrentes": 7500,
        "generaciones": 50,
        "poblacion": 100,
        "requerimientos": {"tiempo_real": 1, "alta_disponibilidad": 1, "typescript": 1, "autenticacion_oauth": 1},
    },
]


def _generar_artefacto_despliegue(reporte_libs: List[Dict[str, Any]], nombre_proyecto: str) -> Dict[str, str]:
    """Genera snippets reales de inicialización (docker-compose y manifiesto de dependencias) para el stack ganador."""
    por_cat = {item["categoria_idx"]: item for item in reporte_libs if item["activa"]}
    fe = por_cat.get(0, {}).get("nombre", "React")
    be = por_cat.get(5, {}).get("nombre", "Node.js + Express")
    orm = por_cat.get(6, {}).get("nombre", "Prisma")
    db = por_cat.get(10, {}).get("nombre", "PostgreSQL")
    cloud = por_cat.get(11, {}).get("nombre", "AWS")
    cola = por_cat.get(14, {}).get("nombre", "")

    slug = "".join(c if c.isalnum() else "-" for c in nombre_proyecto.lower()).strip("-") or "optastek-app"

    # Seleccionar imagen Docker realista para la BD
    db_service = "  db:\n    image: postgres:16-alpine\n    environment:\n      POSTGRES_DB: app_db\n      POSTGRES_PASSWORD: secret\n    ports:\n      - '5432:5432'"
    if "MySQL" in db or "MariaDB" in db:
        img = "mariadb:11" if "MariaDB" in db else "mysql:8.4"
        db_service = f"  db:\n    image: {img}\n    environment:\n      MYSQL_DATABASE: app_db\n      MYSQL_ROOT_PASSWORD: secret\n    ports:\n      - '3306:3306'"
    elif "MongoDB" in db:
        db_service = "  db:\n    image: mongo:7\n    ports:\n      - '27017:27017'"
    elif "Redis" in db:
        db_service = "  db:\n    image: redis/redis-stack:latest\n    ports:\n      - '6379:6379'"
    elif "SQL Server" in db:
        db_service = "  db:\n    image: mcr.microsoft.com/mssql/server:2022-latest\n    environment:\n      ACCEPT_EULA: 'Y'\n      MSSQL_SA_PASSWORD: 'StrongPassword123!'\n    ports:\n      - '1433:1433'"
    elif "SQLite" in db or "Firestore" in db or "DynamoDB" in db:
        db_service = f"  # Persistencia gestionada / embebida seleccionada: {db}"

    be_image = "node:22-alpine"
    if "Python" in be:
        be_image = "python:3.12-slim"
    elif "Java" in be:
        be_image = "eclipse-temurin:21-jre-alpine"
    elif "Go" in be:
        be_image = "golang:1.23-alpine"
    elif "C#" in be:
        be_image = "mcr.microsoft.com/dotnet/aspnet:9.0"
    elif "PHP" in be:
        be_image = "php:8.3-fpm-alpine"
    elif "Ruby" in be:
        be_image = "ruby:3.3-alpine"

    extra_queue = ""
    if cola:
        if "Redis" in cola or "BullMQ" in cola:
            extra_queue = "\n  redis-queue:\n    image: redis:7-alpine\n    ports:\n      - '6379:6379'"
        elif "RabbitMQ" in cola:
            extra_queue = "\n  rabbitmq:\n    image: rabbitmq:3-management-alpine\n    ports:\n      - '5672:5672'\n      - '15672:15672'"
        elif "Kafka" in cola:
            extra_queue = "\n  kafka:\n    image: apache/kafka:3.8.0\n    ports:\n      - '9092:9092'"

    docker_compose = (
        f"# Generado automáticamente por OptaStek para: {nombre_proyecto}\n"
        f"# Destino Cloud recomendado: {cloud}\n"
        f"services:\n"
        f"  frontend:\n"
        f"    image: node:22-alpine\n"
        f"    working_dir: /app\n"
        f"    # Stack Frontend: {fe}\n"
        f"    ports:\n"
        f"      - '3000:3000'\n\n"
        f"  backend:\n"
        f"    image: {be_image}\n"
        f"    working_dir: /srv\n"
        f"    # Motor Backend: {be} + {orm}\n"
        f"    ports:\n"
        f"      - '8080:8080'\n\n"
        f"{db_service}{extra_queue}\n"
    )

    resumen_capas = "\n".join(
        f"- **{item['categoria']}**: {item['nombre']} ({item['lenguaje']}) — "
        f"Compat: {item['compatibilidad']*100:.0f}% | Mant: {item['mantenimiento']*100:.0f}% | Talento: {item['talento']*100:.0f}%"
        for item in reporte_libs
        if item["activa"]
    )
    markdown_doc = (
        f"# Arquitectura Recomendada: {nombre_proyecto}\n\n"
        f"## Resumen Ejecutivo de Capas\n{resumen_capas}\n"
    )

    return {
        "slug": slug,
        "docker_compose": docker_compose,
        "markdown": markdown_doc,
    }


class ConfiguracionInvalida(ValueError):
    """La petición trae un valor que el motor no puede usar. El mensaje se muestra al usuario."""


CAMPOS_NUMERICOS = {
    # campo: (tipo, valor por defecto, mínimo, máximo, nombre visible)
    "usuarios_concurrentes": (int, 1000, 1, 2_000_000, "usuarios simultáneos"),
    "generaciones": (int, 50, 5, 500, "generaciones"),
    "poblacion": (int, 100, 10, 500, "población"),
    "prob_cruza": (float, 0.75, 0.0, 1.0, "probabilidad de cruza"),
    "prob_mut_ind": (float, 0.30, 0.0, 1.0, "mutación por individuo"),
    "prob_mut_gen": (float, 0.12, 0.0, 1.0, "mutación por gen"),
}


def _leer_numero(payload: Dict[str, Any], campo: str):
    tipo, defecto, minimo, maximo, nombre = CAMPOS_NUMERICOS[campo]
    crudo = payload.get(campo)
    if crudo is None or crudo == "":
        return defecto
    try:
        valor = float(crudo)
        if not math.isfinite(valor):
            raise ValueError
    except (TypeError, ValueError):
        raise ConfiguracionInvalida(f"El valor de {nombre} no es un número.") from None
    return tipo(max(minimo, min(maximo, valor)))


def _leer_pesos(payload: Dict[str, Any]):
    pesos = payload.get("pesos")
    if not isinstance(pesos, dict) or not pesos:
        return None
    try:
        limpios = {k: float(v) for k, v in pesos.items() if v is not None}
        if not all(math.isfinite(v) for v in limpios.values()):
            raise ValueError
    except (TypeError, ValueError):
        raise ConfiguracionInvalida("Los pesos de los criterios deben ser números.") from None
    if limpios and not any(v > 0 for v in limpios.values()):
        raise ConfiguracionInvalida("Al menos un criterio debe tener un peso mayor que cero.")
    return limpios


def _ejecutar_optimizacion(payload: Dict[str, Any]) -> Dict[str, Any]:
    nombre_proyecto = str(payload.get("nombre_proyecto") or "").strip()[:80] or "Proyecto sin título"
    tipo_sistema = str(payload.get("tipo_sistema") or "e-commerce").lower()
    usuarios = _leer_numero(payload, "usuarios_concurrentes")
    generaciones = _leer_numero(payload, "generaciones")
    poblacion = _leer_numero(payload, "poblacion")
    prob_cruza = _leer_numero(payload, "prob_cruza")
    prob_mut_ind = _leer_numero(payload, "prob_mut_ind")
    prob_mut_gen = _leer_numero(payload, "prob_mut_gen")
    incluir_opcionales = bool(payload.get("incluir_opcionales", True))

    reqs_raw = payload.get("requerimientos")
    if not isinstance(reqs_raw, dict):
        reqs_raw = {}
    llaves_req = [
        "alta_disponibilidad",
        "tiempo_real",
        "soporte_offline",
        "ssr",
        "graphql",
        "multitenant",
        "typescript",
        "autenticacion_oauth",
    ]
    requerimientos_proyecto = {k: (1 if reqs_raw.get(k) else 0) for k in llaves_req}

    pesos_usuario = _leer_pesos(payload)
    limites = LIMITES_GENES_COMPLETO if incluir_opcionales else LIMITES_GENES_CORE

    ag = AlgoritmoGenetico(
        generaciones=generaciones,
        tamaño_poblacion=poblacion,
        limites_genes=limites,
        tipo_sistema=tipo_sistema,
        usuarios_concurrentes=usuarios,
        requerimientos=requerimientos_proyecto,
        pesos=pesos_usuario,
        prob_cruza=prob_cruza,
        prob_mut_ind=prob_mut_ind,
        prob_mut_gen=prob_mut_gen,
        verbose=False,
    )

    top_3, historial = ag.ejecutar()

    top_3_serializado = []
    for idx, ind in enumerate(top_3):
        reporte_libs = ag.evaluador.generar_reporte_individuo(ind)
        artefactos = _generar_artefacto_despliegue(reporte_libs, f"{nombre_proyecto} (Top {idx + 1})")
        top_3_serializado.append({
            "lugar": idx + 1,
            "cromosoma": ind.cromosoma,
            "metrics": ind.to_metrics_dict(),
            "librerias": reporte_libs,
            "artefactos": artefactos,
        })

    tabla_comparativa = []
    num_capas = len(limites)
    for i in range(num_capas):
        info_1 = obtener_info_tec(i, top_3[0].cromosoma[i])
        info_2 = obtener_info_tec(i, top_3[1].cromosoma[i]) if len(top_3) > 1 else None
        info_3 = obtener_info_tec(i, top_3[2].cromosoma[i]) if len(top_3) > 2 else None
        tabla_comparativa.append({
            "categoria_idx": i,
            "grupo": CAPAS_INFO[i]["grupo"],
            "opcional": CAPAS_INFO[i]["opcional"],
            "categoria": NOMBRES_CATEGORIAS[i],
            "id_1": top_3[0].cromosoma[i],
            "lugar_1": info_1.nombre if info_1 else "-",
            "icono_1": info_1.icono_url if info_1 else "",
            "color_1": info_1.color_marca if info_1 else "#38bdf8",
            "id_2": top_3[1].cromosoma[i] if len(top_3) > 1 else 0,
            "lugar_2": info_2.nombre if info_2 else "-",
            "icono_2": info_2.icono_url if info_2 else "",
            "color_2": info_2.color_marca if info_2 else "#38bdf8",
            "id_3": top_3[2].cromosoma[i] if len(top_3) > 2 else 0,
            "lugar_3": info_3.nombre if info_3 else "-",
            "icono_3": info_3.icono_url if info_3 else "",
            "color_3": info_3.color_marca if info_3 else "#38bdf8",
        })

    # Encontrar generación de convergencia (99.5% del fitness final alcanzado)
    mejor_final = historial[-1]["mejor_aptitud"] if historial else 0.0
    gen_convergencia = generaciones
    for h in historial:
        if h["mejor_aptitud"] >= mejor_final * 0.995:
            gen_convergencia = h["generacion"]
            break

    return {
        "id": str(uuid.uuid4())[:8],
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "nombre_proyecto": nombre_proyecto,
        "tiempo_ejecucion_ms": ag.tiempo_ejecucion_ms,
        "gen_convergencia": gen_convergencia,
        "config": {
            "nombre_proyecto": nombre_proyecto,
            "tipo_sistema": tipo_sistema,
            "usuarios_concurrentes": usuarios,
            "generaciones": generaciones,
            "poblacion": poblacion,
            "prob_cruza": prob_cruza,
            "prob_mut_ind": prob_mut_ind,
            "prob_mut_gen": prob_mut_gen,
            "incluir_opcionales": incluir_opcionales,
            "requerimientos": requerimientos_proyecto,
            "pesos": {k: round(v, 4) for k, v in ag.evaluador.pesos.items()},
        },
        "top_3": top_3_serializado,
        "tabla_comparativa": tabla_comparativa,
        "historial": historial,
        "_raw_top_3": top_3,
    }


@app.errorhandler(ConfiguracionInvalida)
def configuracion_invalida(error):
    return jsonify({"error": str(error)}), 400


@app.route("/")
def index():
    total_opciones = sum(1 for c in CATALOGO_RICO.values() for t in c.values() if t.ecosistema != "none")
    return render_template(
        "index.html",
        tipos_sistema=TIPOS_SISTEMA_UI,
        presets=PRESETS_PROYECTOS,
        dataset_summary=DATASET_SUMMARY,
        total_opciones=total_opciones,
        total_capas=len(NOMBRES_CATEGORIAS),
    )


@app.route("/favicon.ico")
def favicon():
    return redirect(url_for("static", filename="logo.svg"), code=307)


@app.route("/diagram_problem.png")
def serve_diagram():
    return send_from_directory(PUBLIC_DIR, "diagram_problem.png")


@app.route("/api/examples", methods=["GET"])
def api_examples():
    """Genera 2 proyectos de ejemplo evaluados con datos reales para inicializar el historial local del usuario."""
    ejemplos_cfg = [
        {
            "id": "demo-ecom",
            "es_ejemplo": True,
            "fecha": "Ejemplo Precargado",
            "nombre_proyecto": "Demo: E-Commerce Omnicanal",
            "tipo_sistema": "e-commerce",
            "usuarios_concurrentes": 8500,
            "generaciones": 40,
            "poblacion": 70,
            "requerimientos": {"alta_disponibilidad": 1, "ssr": 1, "tiempo_real": 1, "typescript": 1},
        },
        {
            "id": "demo-blog",
            "es_ejemplo": True,
            "fecha": "Ejemplo Precargado",
            "nombre_proyecto": "Demo: Blog Técnico Ultraligero",
            "tipo_sistema": "blog",
            "usuarios_concurrentes": 500,
            "generaciones": 35,
            "poblacion": 60,
            "requerimientos": {"ssr": 1},
        },
    ]
    salida = []
    for cfg in ejemplos_cfg:
        res = _ejecutar_optimizacion(cfg)
        res.pop("_raw_top_3", None)
        res["id"] = cfg["id"]
        res["es_ejemplo"] = True
        res["fecha"] = cfg["fecha"]
        salida.append(res)
    return jsonify(salida)


@app.route("/api/catalog", methods=["GET"])
def api_catalog():
    catalogo_lista = []
    for cat_idx, items in CATALOGO_RICO.items():
        for gen_id, info in items.items():
            if info.ecosistema == "none":
                continue
            d = info.to_dict()
            d["grupo"] = CAPAS_INFO[cat_idx]["grupo"]
            d["opcional"] = CAPAS_INFO[cat_idx]["opcional"]
            catalogo_lista.append(d)

    return jsonify({
        "summary": DATASET_SUMMARY,
        "capas": CAPAS_INFO,
        "tecnologias": catalogo_lista,
    })


@app.route("/api/compatibility", methods=["GET"])
def api_compatibility():
    cat_a = request.args.get("cat_a", 0, type=int)
    id_a = request.args.get("id_a", 1, type=int)
    cat_b = request.args.get("cat_b", 5, type=int)
    id_b = request.args.get("id_b", 1, type=int)

    tec_a = obtener_info_tec(cat_a, id_a)
    tec_b = obtener_info_tec(cat_b, id_b)
    if not tec_a or not tec_b:
        return jsonify({"error": "Tecnologías no encontradas"}), 404

    score = calcular_compatibilidad_par(tec_a, tec_b)
    if score >= 0.90:
        nivel = "Sinergia Nativa / Óptima"
    elif score >= 0.70:
        nivel = "Compatible Estándar"
    elif score >= 0.35:
        nivel = "Fricción Arquitectónica"
    else:
        nivel = "Incompatible (Conflicto de Ecosistema)"

    return jsonify({
        "tec_a": tec_a.nombre,
        "icono_a": tec_a.icono_url,
        "color_a": tec_a.color_marca,
        "tec_b": tec_b.nombre,
        "icono_b": tec_b.icono_url,
        "color_b": tec_b.color_marca,
        "score": round(score, 4),
        "nivel": nivel,
    })


@app.route("/api/optimize", methods=["POST"])
def api_optimize():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise ConfiguracionInvalida("La configuración recibida no se puede leer.")
    resultado = _ejecutar_optimizacion(payload)
    resultado.pop("_raw_top_3", None)
    return jsonify(resultado)


@app.route("/run", methods=["POST"])
def run_ag():
    """Ruta clásica de respaldo por formulario HTML POST."""
    reqs = {
        k: (1 if request.form.get(k) else 0)
        for k in (
            "alta_disponibilidad",
            "tiempo_real",
            "soporte_offline",
            "ssr",
            "graphql",
            "multitenant",
            "typescript",
            "autenticacion_oauth",
        )
    }
    payload = {
        "nombre_proyecto": request.form.get("nombre_proyecto") or f"Proyecto {request.form.get('tipo_sistema', 'e-commerce').title()}",
        "tipo_sistema": request.form.get("tipo_sistema", "e-commerce"),
        "usuarios_concurrentes": request.form.get("usuarios_concurrentes"),
        "generaciones": request.form.get("generaciones"),
        "poblacion": request.form.get("poblacion"),
        "prob_cruza": request.form.get("prob_cruza"),
        "prob_mut_ind": request.form.get("prob_mut_ind"),
        "prob_mut_gen": request.form.get("prob_mut_gen"),
        "requerimientos": reqs,
    }
    res = _ejecutar_optimizacion(payload)
    raw_top_3 = res.pop("_raw_top_3")

    chart_radar = graficar_radar_top_3_b64(raw_top_3)
    chart_evolucion = graficar_aptitudes_b64(res["historial"])
    stack_ganador = [
        {"categoria": item["categoria"], "tecnologia": item["nombre"]}
        for item in res["top_3"][0]["librerias"]
        if item["activa"]
    ]

    return render_template(
        "results.html",
        top_3=raw_top_3,
        resultado_json=res,
        historial=res["historial"],
        stack_ganador=stack_ganador,
        tabla_comparativa=res["tabla_comparativa"],
        chart_radar=chart_radar,
        chart_evolucion=chart_evolucion,
        generaciones=res["config"]["generaciones"],
    )


if __name__ == "__main__":
    print("Iniciando OptaStek Web en http://localhost:5000/")
    app.run(debug=True, port=5000)
