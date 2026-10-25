**Especificación del movimiento**

## **Objetivo:** Definir las animaciones de la interfaz web de Sentinels, indicando el elemento exacto, el comportamiento, la duración y la curva de movimiento. El objetivo es que la implementación mantenga un comportamiento consistente en las pantallas y que Jessica pueda utilizar esta especificación como referencia para programarlas.

| Pantalla | ¿Qué se anima? | ¿Cómo se mueve? | Duración  | Curva | Fuente (APA 7\) |
| ----- | ----- | :---: | :---: | :---: | ----- |
| Lista de proyectos  | Esqueleto de carga mientras espera los datos de la API  | Permanece estático  | Sin animación  | No aplica  | Sentinels (2026, sección 10, «Movimiento»).  |
| Tablero de hallazgos  | Esqueleto de carga de tarjetas y tabla  | Permanece estático  | Sin animación  | No aplica  | Sentinels (2026, sección 10, «Movimiento»).  |
| Detalle del hallazgo  | Esqueleto de carga de los bloques de información   | Permanece estático  | Sin animación  | No aplica  | Sentinels (2026, sección 10, «Movimiento»).  |
| Tablero de hallazgos  | Tarjetas de resumen «Hallazgos» y «Por regla», al terminar la carga  | Opacidad de 0 a 1 y escala de 0.97 a 1  | 220 ms (duracion-base)  | \--ease-salida  | Sentinels (2026, sección 10, «Movimiento»).  |
| Tablero de hallazgos  | Contenedor de la tabla, al terminar la carga  | Opacidad de 0 a 1 y escala de 0.97 a 1  | 220 ms  (duracion-base)  | \--ease-salida  | Sentinels (2026, sección 10, «Movimiento»).  |
| Detalle del hallazgo  | Contenedor principal del detalle, al abrir la pantalla  | Opacidad de 0 a 1 y escala de 0.97 a 1  | 220 ms  (duracion-base)  | \--ease-salida  | Sentinels (2026, sección 10, «Movimiento»).  |
| Menú de navegación  | Panel del menú, al abrirse desde su disparador  | Opacidad de 0 a 1 y escala de 0.97 a 1  | 220 ms  (duracion-base)  | \--ease-salida  | Sentinels (2026, sección 10, «Movimiento»).  |
| Menú de navegación  | Panel del menú, al cerrarse  | Solo opacidad de 1 a 0, sin escala  | 150 ms (duracion-rapida)  | \--ease-marca  | Sentinels (2026, sección 10, «Movimiento»).  |
| Botones | Botones, al presionarse con puntero  | Escala de 1 a 0.98 mientras se mantiene la presión  | 150 ms (duracion-rapida)  | \--ease-marca  | Sentinels (2026, sección 10, «Movimiento»).  |

   
**Nota:**  
El botón solo se reduce de escala al presionarse con puntero; no debe aplicar este efecto a la navegación con teclado.   
El menú entra con opacidad y escala, pero sale únicamente con opacidad. 

## **Elementos que no se animan y reducción del movimiento**

### **Elementos sin animación**

De acuerdo con la sección 10 del sistema de diseño, los siguientes elementos no deben incorporar animaciones decorativas:

* **Tira de conteos:** los indicadores de severidad Crítica, Alta, Media y Baja permanecen estáticos.  
* **Ordenamiento y filtrado:** las filas de la tabla cambian según el resultado solicitado, sin animar su posición.  
* **Cambio de tema:** el cambio entre modo claro y oscuro se aplica sin transición animada.  
* **Texto «Analizando…»:** el texto permanece estático; únicamente gira el ícono indicador.  
* **Esqueletos de carga:** los bloques que representan el contenido pendiente permanecen estáticos.  
* **Textos, mensajes de error y conteos:** aparecen directamente, sin desplazamientos, escalas ni efectos decorativos.

### **Preferencia de movimiento reducido**

La interfaz debe respetar la preferencia de accesibilidad del usuario mediante prefers-reduced-motion.  
Cuando esta preferencia esté activada:

* Se eliminan los efectos de escala y los desplazamientos animados.  
* Se elimina el giro del ícono de carga.  
* En las transiciones de aparición que se conserven, únicamente se permite un cambio de opacidad.  
* Los elementos definidos como estáticos continúan sin animación.

**Referencias**  
**Sentinels. (2026). Sistema de diseño (sección 10, «Movimiento») \[design/sistema.md\]. [https\://github.com/luisfernandomtzg/sentinels](https://github.com/luisfernandomtzg/sentinels?utm_source=chatgpt.com)** 

