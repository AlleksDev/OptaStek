# Individuo

**individuo** \= \[

  //frontend  
  i\_framework,        \# 1..N  (nunca 0\)  
  i\_estado,           \# 1..N  
  i\_ui,               \# 1..N  
  i\_routing,          \# 1..N  
  i\_fetching,         \# 1..N

  // backend  
  i\_backend,          \# 1..N  
  i\_orm,              \# 1..N  
  i\_auth,             \# 1..N  
  i\_validacion,       \# 1..N  
  i\_logging,          \# 1..N

  // infraestructura  
  i\_db,               \# 1..N  
  i\_cloud,            \# 1..N

  // opcionales   
  i\_graficas,         \# 0 \= sin librería de gráficas  
  i\_vision\_artificial,\# 0 \= sin visión artificial  
  i\_mapas,            \# 0 \= sin mapas  
  i\_exportacion\_pdf,  \# 0 \= sin exportación PDF  
  i\_cola\_mensajes,    \# 0 \= sin cola de mensajes  
  i\_ml,               \# 0 \= sin ML  
  i\_websocket,        \# 0 \= sin websocket  
  i\_notificaciones,   \# 0 \= sin notificaciones push

\]

# Restricciones

* **Compatibilidad entre las librerías seleccionadas**

m \= Matriz de compatibilidad  
pares\_totales \= n\*(n-1)/2        (donde n \= número de librerías en el individuo)

compatibilidad\_total \= Σ m\[lib\_i\]\[lib\_j\]  para todo par (i,j)

***C \= compatibilidad\_total / pares\_totales***        // Aqui ya queda normalizado

* Nivel de coincidencia entre las capacidades del stack y los requerimientos técnicos del proyecto

requerimientos\_proyecto \= {  
  "ssr":              1,  
  "tiempo\_real":      0,  
  "graphql":          1,  
  "typescript":       1,  
  "offline":          0,  
  "multitenant":      1,  
  "alta\_disponibilidad": 1,  
  "autenticacion\_oauth": 0  
}

capacidades\[libreria\] \= {  
  "ssr":              1,  
  "tiempo\_real":      0,  
  "graphql":          1,  
  "typescript":       1,  
  "offline":          1,  
  "multitenant":      0,  
  "alta\_disponibilidad": 1,  
  "autenticacion\_oauth": 0  
}

req\_activos \= Σ requerimientos\[k\]        (total de requerimientos que el usuario activó)

coincidencias\_lib \= Σ (requerimientos\[k\] AND capacidades\[lib\]\[k\])   para todo k

R\_lib \= coincidencias\_lib / req\_activos

para cada requerimiento k activo:  
    cobertura\[k\] \= max(capacidades\[lib\_i\]\[k\])   para toda lib\_i en el individuo

# Variables a optimizar

* **Consumo de memoria del sistema**

ram\_servidor \= ram\_idle\[backend\] \+ Σ ram\_idle\[lib\_backend\_i\]  
             \+ (usuarios\_concurrentes × ram\_por\_usuario\[backend\])  
ram\_db \= ram\_idle\[db\] \+ (registros\_activos\_db × ram\_por\_registro\_activo\[db\] / 1024\)

ram\_total\_servidor \= ram\_servidor \+ ram\_db

heap\_cliente\_kb \= heap\_idle\[framework\] \+ Σ heap\_idle\[lib\_frontend\_i\]  
                \+ (componentes\_promedio\_ui × heap\_por\_componente\[framework\])

score\_servidor \= 1 \- min(1, ram\_total\_servidor / techo\_ram\_servidor\_mb) //Esto es para que este nomralizada

score\_cliente  \= 1 \- min(1, heap\_cliente\_kb / techo\_heap\_cliente\_kb) // Aquí también

**C \= (w\_servidor × score\_servidor) \+ (w\_cliente × score\_cliente)** // Pesos por definir

* **Nivel de mantenimiento activo promedio de las librerías seleccionadas**

score\_commit     \= max(0, 1 \- dias\_ultimo\_commit / 365\)  
score\_releases   \= min(1, frecuencia\_releases / 12\)  
score\_issues     \= Issues\_cerrados / issues\_totales

***m\_lib \= (score\_commit \+ score\_releases \+ score\_issues) / 3***   // por libreria

***M \= Σ M\_lib\_i / n***        //promedio sobre todas las librerías del individuo

* **Oferta de talento con dominio en las tecnologías y librerías seleccionadas**

w\_uso       \= 0.5    \# lo más importante es que ya haya gente que la usa  
w\_demanda   \= 0.3    \# segundo más importante, hay gente que quiere aprenderla  
w\_admiracion \= 0.2   \# indica retención, la gente que la usa quiere seguir usándola

usada\[lib\]   \= cantidad de personas que han trabajado con la librería  
quiere\[lib\]  \= cantidad de respondentes que quiere trabajar con la librería  
admira\[lib\]  \= cantidad de respondentes que admira la librería  
total        \= total de personas que respondieron la encuesta

ratio\_uso\[lib\]      \= usada\[lib\] / total        \# adopción real actual  
ratio\_demanda\[lib\]  \= quiere\[lib\] / total       \# tendencia futura  
ratio\_admiracion\[lib\] \= admira\[lib\] / total     \# satisfacción con la tecnología

T\_lib \= (w\_uso \* ratio\_uso\[lib\]) \+ (w\_demanda \* ratio\_demanda\[lib\]) \+ (w\_admiracion \* ratio\_admiracion\[lib\])   
***T \= Σ T\_lib\_i / n***        // promedio sobre todas las librerías del individuo

***R \= Σ cobertura\[k\] / req\_activos***

***aptitud \= w1\*C \+ w2\*M \+ w3\*T*** 