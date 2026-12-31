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

## Segunda revisión

Inicio explica las decisiones de integración, capacidad y mantenimiento. El ejemplo de la tienda abre los requisitos precargados sin lanzar el cálculo. La interfaz usa Plus Jakarta Sans con cifras tabulares y bordes neutros. Las etiquetas de estado permanecen junto a los datos.

El optimizador mantiene la acción fija al pie y reserva su altura para que los controles sigan accesibles. Los parámetros y pesos están plegados inicialmente y se despliegan si falla la validación de un campo interno.

## Implementación y comprobaciones

- **static/interface.css** define fondos, texto, acento, colores de estado, escala tipográfica fluida, separación base de 8 px, radios de 10, 16 y 22 px y dos niveles de sombra. El naranja cambia de luminosidad según el tema. Los controles principales tienen una altura mínima de 44 px y el foco visible usa un contorno de 3 px.
- **static/style.css** conserva los componentes de trabajo. El componente de **static/search-select.js** añade búsqueda a los cinco selectores. Cada campo conserva el valor del select original para el formulario. Las flechas recorren las coincidencias, Enter confirma y Escape cancela.
- **static/interface.js** controla tema local, rutas, menú y teclado. **static/app.js** mantiene el estado de los estudios, el catálogo y las llamadas al motor. Se conservan las claves del historial y los contratos de la API.
- La referencia visual aportada orientó el uso de carbón y naranja. Se consultó el [patrón de selección de WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) para revisar la interacción de teclado.

### Alcance de las pruebas locales

Chrome aislado con Flask local. Se compararon capturas de la entrada anterior y la nueva, y se probaron anchos entre 320 y 1440 px. A 320 px las cinco vistas mantuvieron el ancho de página. Las tablas anchas tienen desplazamiento interno. Se verificaron ambos temas, una ejecución de 55 generaciones, la selección del podio, los dos proyectos del comparador, búsqueda, menú, inspector, Escape, regreso del foco y navegación atrás.

En la primera revisión, Lighthouse 13.9.0 registró 100/100 en accesibilidad en la portada, una pasada por perfil móvil y escritorio. No hay una puntuación inicial equivalente para medir una variación. Axe no detectó infracciones con las etiquetas WCAG 2 A, AA y 2.1 AA en las cinco vistas muestreadas en ambos temas. Las pruebas automatizadas no acreditan por sí solas la conformidad completa. Quedan pendientes lectores de pantalla, otros motores de navegador y dispositivos táctiles físicos.

## Tercera revisión

Auditoría sobre capturas a 390 y 1366 px, con foco en formularios, móvil y movimiento. Sustituye lo descrito arriba sobre la tabla del catálogo, el selector de podio y los paneles del optimizador.

| Prioridad | Evidencia | Cambio |
|---|---|---|
| Alta | El catálogo mostraba 138 filas (22,562 px de alto a 390 px) y la tabla se cortaba. | 12 elementos por página, 8 en teléfono. Tarjetas por debajo de 1200 px y tabla sin scroll horizontal por encima. |
| Alta | El optimizador mostraba todo a la vez y solo avisaba con los mensajes del navegador. | Asistente de tres pasos con errores junto al campo, requisitos sugeridos por tipo de sistema, resumen editable y borrador que sobrevive a una recarga. |
| Alta | «Ajustar parámetros» no cargaba el proyecto abierto. «Editar» perdía los pesos. | Ambos cargan la configuración completa. |
| Alta | Una probabilidad de 0 se enviaba como el valor por defecto. | Se respeta el 0. |
| Alta | Un valor no numérico producía un error 500. | La API responde 400 con un mensaje que la interfaz muestra. |
| Alta | El identificador de un proyecto importado se insertaba en atributos onclick. | Eventos delegados y validación de cada proyecto antes de guardarlo. |
| Media | Resultados tenía dos selectores de posición y 11,112 px de alto en móvil. | Un único selector de propuesta y cinco pestañas. Las tablas se apilan en móvil. |
| Media | Diálogos, menús y desplegables aparecían o desaparecían de golpe. | Entrada y salida animadas, con variante de solo opacidad si se pide menos movimiento. |
| Media | Las gráficas usaban colores oscuros en el tema claro. | Toman los colores del tema activo. |
| Media | Eliminar un proyecto abría un aviso del navegador. | Se elimina con opción de deshacer. Vaciar el historial pide confirmación dentro de la app. |

### Archivos

- **static/motion.css** reúne curvas, duraciones y transiciones. Se animan opacity y transform, salvo la altura de los desplegables y los errores de campo.
- **static/optimizer.js**, **catalog.js**, **results.js** e **history.js** se separan de app.js, que conserva la navegación, el inspector, la paleta y las gráficas.
- `TIPOS_SISTEMA_UI` incluye `sugeridos`. Es una recomendación de la interfaz y no cambia la evaluación genética.

### Comprobaciones

Chromium con Flask local. Sin desbordamiento horizontal de página en las cinco vistas ni en las pestañas de Resultados a 320, 360, 768, 844, 1024 y 1920 px. Axe no detectó infracciones WCAG 2.2 A y AA en las vistas, los pasos, las pestañas y los diálogos, en ambos temas a 390 y 1366 px. Siguen pendientes los lectores de pantalla, Safari, Firefox y dispositivos táctiles físicos.

## Cuarta revisión

Segunda pasada sobre la misma línea gráfica, centrada en escala, jerarquía y movimiento. La franja de métricas y el catálogo descritos arriba cambian según esta tabla.

| Evidencia | Cambio |
|---|---|
| Unos 25 tamaños de texto, casi todos entre 11 y 14 px, y espacios sin patrón. | Siete tamaños de interfaz desde 13 px y espacios en base 4 px. Los tokens están al inicio de interface.css. |
| Resultados repetía la puntuación en dos filas de tarjetas. | Las propuestas mandan y las métricas pasan a una sola franja. |
| Tarjetas dentro de tarjetas en Arquitectura, Catálogo y tablas apiladas. | Se elimina el contenedor cuando su contenido ya son tarjetas. |
| La barra inferior tapaba el resumen del optimizador. | Resumen en dos columnas. Cabe completo a 1440 por 900 px. |
| Filas del catálogo de hasta cuatro líneas por la columna de evidencia. | Un dato principal y uno de apoyo. La fuente completa sigue en la ficha. |

### Movimiento

| Dónde | Antes | Ahora |
|---|---|---|
| Menús y listas de selección | Keyframes sin salida, imposibles de revertir. | Transiciones con @starting-style: se dan la vuelta desde su posición actual. |
| Fondo de la ficha y los diálogos | Absorbía los clics mientras se cerraba. | Deja pasar los clics desde el primer instante. |
| Ctrl K y filtrado del catálogo | Se animaban con cada uso. | Inmediatos. |
| Filas del catálogo | Una animación por fila, visible a medias en las capturas. | El bloque completo, solo al cambiar de página. |
| Gráfica de evolución | Se redibujaba al abrir la pestaña. | Aparece completa. |
| Vistas y pestañas | Fundidos anidados de 220 a 260 ms. | Un fundido de 150 ms. |
| Esqueleto de carga | Aparecía siempre. | Espera 200 ms para no parpadear. |

Queda por comprobar en un teléfono real la sensación de los menús y de la ficha lateral.
