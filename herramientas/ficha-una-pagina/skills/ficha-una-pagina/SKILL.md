---
name: ficha-una-pagina
description: Úsala cuando Richar pida resumir cualquier tema "en una página", como ficha, chuleta, hoja de referencia o resumen de una página, sobre todo si pide dos columnas o algo minimalista. Sirve para estrategias de trading, planes, procedimientos, recetas, rutinas de entrenamiento, guías de estudio, viajes, checklists de trabajo o reglas de un juego. Hace una sola página con indicaciones puntuales a la izquierda y datos e imágenes intercalados a la derecha, y entrega la página como artifact más un PNG y un PDF de una hoja.
---

# Ficha de una página

Convierte un tema completo en **una sola página** que se lee de un vistazo, sea cual sea el tema.
Base para copiar: `assets/plantilla.html`. Ejemplos terminados:
- `assets/ejemplo-modelo-c.html`: estrategia de trading del oro (reglas, riesgo, horarios, resultados).
- `assets/ejemplo-cafe.html`: receta de café en prensa francesa (cantidades, tiempos, pasos).

## Lo que pide Richar
- **Una página.** Cabe en 1440×900 sin scroll y en un A4 horizontal.
- **Dos columnas.** Izquierda: qué hacer. Derecha: datos e imágenes intercalados.
- **Todo, absolutamente todo:** nada importante del tema queda fuera de la página.
- **Minimalista:** frases puntuales, palabras sueltas, nada de párrafos.
- **Pocas imágenes:** solo donde explican mejor que el texto; nunca saturar.

## Qué debe contener
Primero identifica el tipo de tema y usa sus bloques. Si un bloque aplica y falta el dato, pídelo o
calcúlalo; nunca lo inventes. Si el tema no está en la tabla, usa los bloques generales.

**Bloques generales (todo tema):**
| Bloque | Qué dice |
|---|---|
| Encabezado | Nombre, ámbito, unidad o zona horaria si aplica, versión (mes-año) |
| Antes de empezar | Qué preparar, revisar o tener a mano |
| Pasos o reglas | Lo que se hace, en orden, con condiciones exactas |
| Cantidades y límites | Números que mandan: tamaños, tiempos, rangos, máximos, mínimos |
| Evitar | Errores concretos y frecuentes |
| Ejemplo | Un caso con números reales y su resultado |
| Referencia | Fuente, supuestos o aviso, en una línea |

**Bloques extra según el tema:**
| Tema | Añade |
|---|---|
| Trading o inversión | Horarios, entradas, stop y objetivo, salida, riesgo %, fórmula del lote, límites diarios, resultados de la prueba, aviso de no asesoría |
| Plan o proyecto | Objetivo, fechas e hitos, responsables, entregables, riesgos, cómo se mide el éxito |
| Procedimiento o checklist | Materiales, pasos numerados, puntos de control, qué hacer si falla |
| Receta | Porciones, ingredientes con cantidades, temperaturas, tiempos, utensilios, ajustes por tamaño |
| Entrenamiento o rutina | Frecuencia, zonas o intensidades, progresión semanal, descanso, señales para parar |
| Estudio o examen | Temas clave, fórmulas o definiciones, ejemplos resueltos, errores típicos |
| Viaje o evento | Fechas, horarios, lugares, presupuesto, lista de equipaje, contactos (sin datos privados) |
| Producto o herramienta | Para qué sirve, configuración, atajos, límites, solución de problemas |

## Cómo escribir
- Viñetas de **3 a 12 palabras**. Una idea por viñeta. Sin párrafos.
- Números y palabras clave en `<b>`. Lo importante o positivo en `.k` (acento); alertas, pérdidas y límites en `.r` (rojo).
- Flechas para reglas: `Si hierve → bajar el fuego`, `En contra → no entrar`.
- Cada dato una sola vez en toda la página.
- La izquierda dice **qué hacer**; la derecha **muestra** (cifras, horarios, diagramas, ejemplo).
- Usa números reales y comprobados. Nunca cifras de relleno.
- Escribe en el idioma de Richar (español) salvo que pida otro.

## Columna derecha: datos e imágenes
Intercala bloques de datos entre imágenes. Elige lo que el tema necesita, en este orden:
1. **Línea de tiempo** en HTML (`.tl`, barras con `left` y `width` en %) si hay horarios, fases o duraciones.
2. **Hasta 2 diagramas SVG** lado a lado (`.two` con `figure`, `viewBox="0 0 260 168"`). Ideas por tema:
   gráfico de velas (trading), objeto o utensilio con medidas (receta, producto), flujo de 3 a 5 pasos
   (procedimiento), curva de carga (entrenamiento), mapa simple de etapas (viaje o proyecto).
   - Proporciones reales: si algo mide el triple, se dibuja el triple.
   - Etiquetas en el lugar, sin leyendas. Colores con `var(--acc)`, `var(--loss)`, `var(--cand)`.
3. **Tabla de ejemplo** `.tabla` (máximo 4 columnas cortas): cálculo, porciones, escala o equivalencias.
4. **Cifras clave** `.figs` (3 a 5) y, si hay periodos o comparaciones, `.bars` (ancho = valor ÷ mayor × 100).
5. **Nota** `.note` con fuente, supuestos o aviso.

Máximo 3 imágenes en total, contando la línea de tiempo. Si el tema no tiene nada que dibujar, usa
solo datos: no fuerces una imagen.

## Piezas de la plantilla
- `.ladder`: escalera de niveles (riesgo, intensidad, tamaños, tazas). La opción normal va con `.on`.
- `.formula`: la regla de cálculo principal en una línea.
- `.no`: sección "Evitar", con guiones rojos.
- `.two`: dos listas o dos figuras lado a lado dentro de una columna.

## Diseño (ya está en la plantilla)
- Tipografías: Spectral para títulos e Inter para el texto. Texto de 13.5 px; nunca menos de 13 px.
- Colores: blanco, tinta #14110f, acento ultramar #1d2bd8, rojo #c1121f solo para alertas. Modo oscuro con los mismos tokens.
- Si Richar pide otro estilo o el tema tiene colores propios (una marca, un equipo), cambia solo los tokens de `:root`.
- Bajo 820 px las columnas se apilan; bajo 420 px las listas dobles pasan a una.

## Pasos
1. Identifica el tipo de tema y arma la lista de bloques con la tabla de arriba.
2. Reúne y comprueba todos los datos. Pregunta lo que falte.
3. Copia `assets/plantilla.html` y llénala. Mira el ejemplo más parecido al tema.
4. Exporta y revisa que quepa:
   ```bash
   node scripts/exportar.js ficha.html ficha
   ```
   Genera `ficha.png` y `ficha.pdf`; dice si cabe en 1440×900 y si el PDF quedó en una hoja.
5. Si no cabe: recorta palabras, une viñetas o quita una imagen. No bajes la letra de 13 px.
6. Mira la captura una vez (escritorio y celular), corrige y publica la página como artifact.
   Entrega también el PNG y el PDF.

## Al entregar
- Di de dónde salen los datos.
- Si algo quedó fuera por espacio, dilo en una línea.
