---
name: ficha-una-pagina
description: Úsala cuando Richar pida resumir una estrategia de trading, un plan o un procedimiento "en una página", como ficha, hoja de referencia o chuleta, con dos columnas y estilo minimalista. Columna izquierda con indicaciones puntuales; columna derecha con datos e imágenes intercalados. Entrega la página como artifact, más un PNG y un PDF de una sola hoja.
---

# Ficha de una página

Convierte una estrategia o procedimiento completo en **una sola página** que se lee de un vistazo.
Ejemplo terminado: `assets/ejemplo-modelo-c.html` (estrategia del oro, modelo C). Base para copiar:
`assets/plantilla.html`.

## Lo que pide Richar
- **Una página.** Cabe en 1440×900 sin scroll y en un A4 horizontal.
- **Dos columnas.** Izquierda: qué hacer. Derecha: datos e imágenes intercalados.
- **Todo, absolutamente todo:** nada importante queda fuera de la página.
- **Minimalista:** frases puntuales, palabras sueltas, nada de párrafos.
- **Pocas imágenes:** solo donde explican mejor que el texto; nunca saturar.

## Contenido obligatorio
Repasa esta lista antes de escribir. Si un punto aplica y falta el dato, pídelo o calcúlalo; no lo inventes.

| Bloque | Qué debe decir |
|---|---|
| Encabezado | Nombre, activo o ámbito, marco de tiempo, zona horaria, versión (mes-año) |
| Preparación | Qué mirar o marcar antes de empezar y a qué hora |
| Entradas o pasos | Condición exacta, dónde entrar, stop, objetivo, vigencia, horario válido |
| Salida | Todas las formas de salir (stop, objetivo, tiempo); qué no tocar |
| Límites | Máximo a la vez, máximo por día, cuándo parar |
| Riesgo y tamaño | % de riesgo y sus ajustes, fórmula del lote o tamaño, redondeo y mínimo |
| Rangos y niveles | Horarios, rangos de precio, distancias típicas actuales |
| No hacer | Errores concretos a evitar, salidos de datos o del historial |
| Ejemplo numérico | Un caso con cuenta, riesgo, stop y resultado del cálculo |
| Resultados | 3 a 5 cifras clave, barras por periodo, periodo y muestra |
| Aviso | Fuente de los datos, supuestos y "no es asesoría financiera" cuando aplique |

## Cómo escribir
- Viñetas de **3 a 12 palabras**. Una idea por viñeta. Sin párrafos.
- Números y palabras clave en `<b>`. Objetivos y lo bueno en `.k` (acento azul); stops y pérdidas en `.r` (rojo).
- Flechas para reglas: `En contra → hoy no hay ruptura`.
- Cada dato una sola vez en toda la página.
- La izquierda dice **qué hacer**; la derecha **muestra** (cifras, horarios, diagramas, ejemplo).
- Usa los números reales del análisis, comprobados. Nunca cifras de relleno.

## Columna derecha: datos e imágenes
Intercala un bloque de datos entre imágenes. Orden recomendado:
1. **Horario** como línea de tiempo en HTML (`.tl`, barras con `left` y `width` en %).
2. **Hasta 2 diagramas SVG** lado a lado (`.two` con `figure`). `viewBox="0 0 260 168"`.
   - Proporciones reales: si el objetivo es 3R, la distancia al objetivo mide 3 veces la del stop.
   - Etiquetas en el lugar, sin leyendas. Colores con `var(--acc)`, `var(--loss)`, `var(--cand)`.
3. **Ejemplo numérico** en tabla `.lot` (4 columnas cortas).
4. **Resultados:** `.figs` con 3 a 5 cifras, `.bars` por periodo (ancho = valor ÷ mayor × 100), dos listas cortas y `.note` con fuente y aviso.

Máximo 3 imágenes en total, contando la línea de tiempo.

## Diseño (ya está en la plantilla)
- Tipografías: Spectral para títulos y Inter para el texto. Texto de 13.5 px; nunca menos de 13 px.
- Colores: blanco, tinta #14110f, acento ultramar #1d2bd8, rojo #c1121f solo para pérdidas y stops. Modo oscuro con los mismos tokens.
- Escalera de riesgo con `.ladder`, la opción normal resaltada con `.on`.
- Bajo 820 px las columnas se apilan; bajo 420 px las listas dobles pasan a una.

## Pasos
1. Reúne y comprueba todos los datos del cuadro de contenido obligatorio.
2. Copia `assets/plantilla.html` y llénala. Mira `assets/ejemplo-modelo-c.html` como referencia.
3. Exporta y revisa que quepa:
   ```bash
   node scripts/exportar.js ficha.html ficha
   ```
   Genera `ficha.png` y `ficha.pdf`; dice si cabe en 1440×900 y en cuántas hojas quedó el PDF.
4. Si no cabe: recorta palabras, une viñetas o quita una imagen. No bajes la letra de 13 px.
5. Mira la captura una vez (escritorio y celular), corrige y publica la página como artifact.
   Entrega también el PNG y el PDF.

## Al entregar
- Di qué periodo y datos respaldan las cifras.
- Si algo quedó fuera por espacio, dilo en una línea.
