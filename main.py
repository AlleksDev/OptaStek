import numpy as np

from algoritmo_genetico import (
    AlgoritmoGenetico,
    CATALOGO_RICO,
    CATALOGO_TECNOLOGIAS,
    DATASET_SUMMARY,
    LIMITES_GENES_COMPLETO,
    NOMBRES_CATEGORIAS,
    obtener_info_tec,
    obtener_nombre_tec,
)


def graficar_radar_top_3(top_3):
    import matplotlib.pyplot as plt
    variables = [
        "Compatibilidad",
        "Popularidad",
        "Mantenimiento",
        "Tendencia",
        "Talento",
        "Coincidencia Req.",
        "Seguridad",
    ]
    num_vars = len(variables)
    angulos = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angulos += angulos[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    for idx, ind in enumerate(top_3):
        valores = [
            ind.compatibilidad,
            ind.popularidad,
            ind.mantenimiento,
            ind.tendencia,
            ind.talento,
            ind.coincidencia_req,
            ind.seguridad,
        ]
        valores += valores[:1]
        ax.plot(angulos, valores, linewidth=2, linestyle="solid", label=f"Top {idx + 1} ({ind.aptitud:.3f})")
        ax.fill(angulos, valores, alpha=0.12)

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_thetagrids(np.degrees(angulos[:-1]), variables)
    ax.set_ylim(0, 1)

    plt.title("Spider Chart de las 7 Variables Optimizadas (OptaStek)", size=14, y=1.08)
    plt.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1))
    plt.tight_layout()
    plt.show()


def graficar_aptitudes(historial):
    import matplotlib.pyplot as plt
    generaciones = [h["generacion"] for h in historial]
    mejores = [h["mejor_aptitud"] for h in historial]
    promedios = [h["promedio"] for h in historial]

    plt.figure(figsize=(10, 6))
    plt.plot(generaciones, mejores, label="Mejor Aptitud", marker="o", markersize=4)
    plt.plot(generaciones, promedios, label="Promedio Aptitud", linestyle="--")
    plt.xlabel("Generación")
    plt.ylabel("Aptitud")
    plt.title("Evolución del Stack Tecnológico (OptaStek)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def imprimir_tabla(historial):
    print("\nTabla evolutiva por generación:")
    print(f"{'Generación':>12} | {'Mejor Aptitud':>15} | {'Promedio':>15} | {'Diversidad':>12}")
    print("-" * 64)
    for h in historial:
        print(
            f"{h['generacion']:>12} | {h['mejor_aptitud']:>15.4f} | "
            f"{h['promedio']:>15.4f} | {h.get('diversidad', 1.0):>11.0%}"
        )


def main():
    print("OptaStek: Sistema de Selección Óptima de Stack Tecnológico y Ecosistema de Librerías")
    print(
        f"Base de conocimientos activa: {sum(len(v) for v in CATALOGO_RICO.values())} opciones | "
        f"BestOfJS: {DATASET_SUMMARY['bestofjs_count']} repos | "
        f"Stack Overflow Survey: {DATASET_SUMMARY['stackoverflow_respondents']} encuestados"
    )

    print("\n--- Configuración del Proyecto ---")
    tipo_sistema = input("Ingrese el tipo de sistema (ej. e-commerce, erp, blog, saas, fintech): ") or "e-commerce"
    usuarios_concurrentes = int(input("Ingrese el número estimado de usuarios concurrentes [1000]: ") or "1000")

    print("\nRequerimientos técnicos especiales ('s' para sí, 'n' para no):")
    requerimientos_proyecto = {
        "alta_disponibilidad": 1 if input("¿Alta disponibilidad? (s/n): ").lower() == "s" else 0,
        "tiempo_real": 1 if input("¿Tiempo real (WebSockets)? (s/n): ").lower() == "s" else 0,
        "soporte_offline": 1 if input("¿Soporte offline? (s/n): ").lower() == "s" else 0,
        "ssr": 1 if input("¿Server-Side Rendering (SSR)? (s/n): ").lower() == "s" else 0,
        "graphql": 1 if input("¿Soporte para GraphQL? (s/n): ").lower() == "s" else 0,
        "multitenant": 1 if input("¿Arquitectura Multitenant? (s/n): ").lower() == "s" else 0,
        "typescript": 1 if input("¿Tipado estricto TypeScript? (s/n): ").lower() == "s" else 0,
        "autenticacion_oauth": 1 if input("¿SSO / OAuth2 / OIDC? (s/n): ").lower() == "s" else 0,
    }

    print("\n--- Parámetros del Algoritmo Genético ---")
    num_generaciones = int(input("Ingrese el número de generaciones [50]: ") or "50")
    tam_poblacion = int(input("Ingrese el tamaño de la población [100]: ") or "100")

    ag = AlgoritmoGenetico(
        generaciones=num_generaciones,
        tamaño_poblacion=tam_poblacion,
        limites_genes=LIMITES_GENES_COMPLETO,
        tipo_sistema=tipo_sistema,
        usuarios_concurrentes=usuarios_concurrentes,
        requerimientos=requerimientos_proyecto,
        prob_cruza=0.75,
        prob_mut_ind=0.30,
        prob_mut_gen=0.12,
        verbose=True,
    )

    top_3, historial = ag.ejecutar()

    print("\n" + "=" * 95)
    print(f"RESULTADOS ÓPTIMOS ENCONTRADOS EN {ag.tiempo_ejecucion_ms:.1f} ms")
    print("=" * 95 + "\n")

    print("1. TABLA COMPARATIVA DE LOS 3 MEJORES STACKS")
    print(f"{'Categoría':<26} | {'1er Lugar':<24} | {'2do Lugar':<24} | {'3er Lugar':<24}")
    print("-" * 106)
    for i, cat_nombre in enumerate(NOMBRES_CATEGORIAS):
        if i >= len(top_3[0].cromosoma):
            break
        t1 = obtener_nombre_tec(i, top_3[0].cromosoma[i])[:24]
        t2 = obtener_nombre_tec(i, top_3[1].cromosoma[i])[:24] if len(top_3) > 1 else "-"
        t3 = obtener_nombre_tec(i, top_3[2].cromosoma[i])[:24] if len(top_3) > 2 else "-"
        print(f"{cat_nombre[:26]:<26} | {t1:<24} | {t2:<24} | {t3:<24}")

    print("\n" + "-" * 95)
    print("2. REPORTE DE MÉTRICAS GLOBALES POR STACK")
    for idx, ind in enumerate(top_3):
        print(
            f"Lugar {idx + 1} [Aptitud: {ind.aptitud:.4f}] | "
            f"RAM Servidor+BD: {ind.ram_servidor_mb:.0f} MB | Heap Cliente: {ind.heap_cliente_kb:.0f} KB"
        )
        print(
            f"  Compatibilidad: {ind.compatibilidad:.2f} | Mantenimiento: {ind.mantenimiento:.2f} | "
            f"Requerimientos: {ind.coincidencia_req:.2f} | Talento: {ind.talento:.2f} | "
            f"Memoria: {ind.memoria:.2f} | Popularidad: {ind.popularidad:.2f} | "
            f"Tendencia: {ind.tendencia:.2f} | Seguridad: {ind.seguridad:.2f}"
        )

    print("\n" + "-" * 95)
    print("3. REPORTE REAL DE MÉTRICAS POR LIBRERÍA (DATOS DEL DATASET)")
    encabezado = (
        f"{'Stack':<7} | {'Categoría':<22} | {'Tecnología':<24} | "
        f"{'Pop.':<5} | {'Mant.':<5} | {'Comp.':<5} | {'Vuln.':<5} | {'Tend.':<5}"
    )
    print(encabezado)
    print("-" * len(encabezado))
    for idx, ind in enumerate(top_3):
        reporte = ag.evaluador.generar_reporte_individuo(ind)
        for item in reporte:
            if not item["activa"]:
                continue
            print(
                f"Top {idx + 1:<3} | {item['categoria'][:22]:<22} | {item['nombre'][:24]:<24} | "
                f"{item['popularidad']:<5.2f} | {item['mantenimiento']:<5.2f} | "
                f"{item['compatibilidad']:<5.2f} | {item['vulnerabilidades']:<5d} | {item['tendencia']:<5.2f}"
            )

    imprimir_tabla(historial)
    graficar_aptitudes(historial)
    graficar_radar_top_3(top_3)


if __name__ == "__main__":
    main()
