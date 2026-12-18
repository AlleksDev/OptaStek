# OptaStek · Auditoría de interfaz

## Hallazgos y decisiones

| Prioridad | Evidencia inicial | Cambio y acceso actual |
|---|---|---|
| Alta | La búsqueda aparecía en dos barras. En móvil el nombre de vista quedaba truncado. | Una cabecera común con búsqueda, Ctrl K o ⌘ K, tema y navegación plegable. El enlace activo indica la vista. |
| Alta | La portada y el configurador ofrecían las mismas plantillas con consecuencias distintas. | En Optimizador → Usar una plantilla, **Aplicar** rellena el formulario y **Ejecutar** inicia el cálculo. |
| Alta | La cuadrícula de tipos simulaba radios y duplicaba un selector oculto. | Un único selector etiquetado mantiene los 13 valores de sistema y el campo enviado a Flask. |
| Alta | Algunas celdas solo respondían al ratón. Los diálogos permitían salir al fondo con Tab. | Botones dentro de tablas, foco contenido, Escape y retorno al disparador. La búsqueda del catálogo ya no sustituye la fila al perder el foco. |
| Alta | El historial se podía vaciar de inmediato. La importación dependía de una etiqueta con un campo oculto. | Historial → Gestionar historial agrupa respaldo, importación y vaciado. Las eliminaciones piden confirmación. |
| Media | La entrada mezclaba diagrama, teoría, ejemplos y tareas operativas. | Inicio resume la propuesta. La metodología se despliega. Catálogo → Explorar ejemplos mantiene la rotación y el inspector. |
| Media | Los accesos al último proyecto y a la optimización se repetían en la cabecera. | Resultados abre el proyecto seleccionado o el más reciente. El enlace conserva el nombre y la aptitud como título. El optimizador conserva la configuración al navegar. |
| Media | La exportación competía con la comparación y los gráficos dependían de la vista y el puntero. | Resultados → Exportar reúne MD y JSON. PNG permanece en cada gráfica, con una tabla de datos desplegable. Copiar sigue junto al manifiesto. |

## Vistas y componentes

La plantilla principal incluye header, landing, optimizer, report, catalog e history. Las rutas conservan los fragmentos anteriores. El navegador gestiona Atrás y Adelante sin recargar el formulario. El POST clásico de /run mantiene su plantilla results.html.

| Fragmento | Tarea |
|---|---|
| #inicio | Entender las capas, cifras y metodología. Abrir el diagrama original. |
| #optimizador | Configurar usuarios, requisitos, parámetros y pesos o ejecutar una plantilla. |
| #resultados | Cambiar de propuesta, revisar métricas, comparar librerías y descargar informes. |
| #catalogo | Buscar, filtrar, ordenar, inspeccionar y evaluar pares. |
| #historial | Abrir, editar, comparar dos escenarios y gestionar copias locales. |

## Implementación y comprobaciones

- **static/interface.css** define fondos, texto, acento, colores de estado, escala tipográfica fluida, separación base de 8 px, radios de 10, 16 y 22 px y dos niveles de sombra. El naranja cambia de luminosidad según el tema. Los controles principales tienen una altura mínima de 44 px y el foco visible usa un contorno de 3 px.
- **static/style.css** conserva los componentes de trabajo. Los selectores mantienen la semántica HTML y usan apariencia personalizada donde se admite base-select. En otros navegadores el sistema dibuja la lista de opciones.
- **static/interface.js** controla tema local, rutas, menú y teclado. **static/app.js** mantiene el estado de los estudios, el catálogo y las llamadas al motor. Se conservan las claves del historial y los contratos de la API.
- La referencia visual aportada orientó el uso de carbón y naranja. Se consultó el [patrón de selección de WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) para revisar la interacción de teclado. El selector delega la navegación en el navegador.

### Alcance de las pruebas locales

Chrome aislado con Flask local. Se compararon capturas de la entrada anterior y la nueva, y se probaron anchos entre 320 y 1440 px. A 320 px las cinco vistas mantuvieron el ancho de página. Las tablas anchas tienen desplazamiento interno. Se verificaron ambos temas, una ejecución de 55 generaciones, la selección del podio, los dos proyectos del comparador, búsqueda, menú, inspector, Escape, regreso del foco y navegación atrás.

Lighthouse 13.9.0 registró 100/100 en accesibilidad en la portada, una pasada por perfil móvil y escritorio. No hay una puntuación inicial equivalente para medir una variación. Axe no detectó infracciones con las etiquetas WCAG 2 A, AA y 2.1 AA en las cinco vistas muestreadas en ambos temas. Las pruebas automatizadas no acreditan por sí solas la conformidad completa. Quedan pendientes lectores de pantalla, otros motores de navegador y dispositivos táctiles físicos.
