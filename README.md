# OPTASTEK: SISTEMA DE SELECCIÓN ÓPTIMA DE STACK TECNOLÓGICO Y ECOSISTEMA DE LIBRERÍAS MEDIANTE ALGORITMOS GENÉTICOS

En el desarrollo de software moderno, un proyecto no solo requiere elegir un stack tecnológico base (frontend, backend, base de datos, cloud), sino también un ecosistema de librerías y dependencias que acompañan a cada tecnología. Un proyecto puede usar decenas de librerías: gestión de estado, routing, UI, fetching, autenticación, validación de formularios, entre muchas otras. Esto ocurre tantoen el frontend como en el backend, donde un proyecto puede combinar librerías de ORM, autenticación, logging, validación, seguridad, caché, sin mencionar las librerías especializadas para ciertas soluciones que deben decidirse para cad proyecto específico.
Cada librería tiene características propias: nivel de mantenimiento activo, popularidad, compatibilidad con otras librerías del mismo ecosistema, curva de aprendizaje, tamaño del bundle, frecuencia de actualizaciones y vulnerabilidades conocidas. Elegir una combinación de librerías incorrecta puede generar conflictos de versiones, dependencias abandonadas, problemas de seguridad o incompatibilidades que solo se detectan en etapas avanzadas del desarrollo.

DESCRIPCIÓN:
El proyecto consiste en desarrollar un sistema basado en algoritmos genéticos que, a partir de los requerimientos técnicos de un proyecto de software (tipo de sistema, escala de usuarios, necesidades de escalabilidad y disponibilidad), selecciona la combinación óptima de tecnologías base y librerías para cada capa del sistema: frontend (framework y librerías necesarias), backend (tecnología + librerías), base de datos. El sistema evalúa cada combinación con base en métricas objetivas extraídas de un catálogo estructurado, buscando maximizar la compatibilidad, popularidad, mantenimiento activo y adecuación a las necesidades del proyecto.

## VARIABLES DE DECISIÓN:
- Lenguaje y Framework de Frontend
- Librerías a utilizar en el Frontend
- Tecnología de Backend
- Librerías a utilizar en el Backend
- Motor de base de datos seleccionado
- Plataforma cloud seleccionada

## VARIABLES A OPTIMIZAR:
- Nivel de mantenimiento activo promedio de las librerías seleccionadas
- Oferta de talento con dominio en las tecnologías y librerías seleccionadas
- Consumo de memoria del sistema

## OBJETIVOS DE OPTIMIZACIÓN:
- Maximizar el nivel de mantenimiento activo promedio
- Maximizar la oferta de talento disponible para el ecosistema seleccionado
- Minimizar el consumo de memoria del sistema

## BASE DE CONOCIMIENTO:
- Catálogo de frameworks de frontend y backend con sus métricas y popularidad
- Catálogo de librerías para Frontend y Backend con capacidades técnicas y métricas
- Matriz de compatibilidad entre tecnologías

## ENTRADAS AL SISTEMA:
- Tipo de sistema
- Número estimado de usuarios concurrentes
- Requerimientos técnicos especiales (alta disponibilidad, tiempo real, soporte offline, SSR, GraphQL, multitenant, etc.)

## SALIDAS DEL SISTEMA:
- Gráfica de evolución de la aptitud a lo largo de las generaciones
- Tabla comparativa de los tres mejores individuos, listando para cada uno: framework frontend, librerías frontend por categoría, tecnología backend, librerías backend por categoría, base de datos y plataforma cloud
- Gráfica de araña (radar) de los tres mejores individuos, comparando las siete variables optimizadas: compatibilidad, popularidad, mantenimiento, tendencia, talento, coincidencia con requerimientos y seguridad
- Reporte de métricas por librería para cada uno de los tres mejores individuos: tabla con nombre de la librería, categoría, popularidad, mantenimiento, compatibilidad, vulnerabilidades conocidas y tendencia"
