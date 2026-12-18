# TradingGold
Análisis diario del oro

Genera cada día de semana un reporte descriptivo del oro (futuros `GC=F`) con:
rango y volatilidad (ATR, Bollinger), soporte/resistencia de 60 días, medias móviles
(SMA 20/50/200), RSI(14), MACD y variaciones por periodo.

Los reportes quedan en [`reports/`](reports/); el más reciente es [`reports/ultimo.md`](reports/ultimo.md).

> Es una herramienta de análisis, no da señales de compra/venta ni es asesoría financiera.

## Análisis del diario de trading
`data/diario.csv` guarda el diario compacto (marzo 2026, XAUUSD) y `analisis_diario.py`
genera [`reports/analisis_diario.md`](reports/analisis_diario.md): cumplimiento de reglas,
resultado según plan, número de trades, emoción y VIX, y rachas de días limpios.
Para añadir sesiones nuevas, agrega filas al CSV y ejecuta `python analisis_diario.py`.

## Uso local
```bash
pip install -r requirements.txt
python analisis_oro.py                 # datos reales
python analisis_oro.py --demo          # datos de ejemplo (sin internet)
python analisis_oro.py --ticker XAUUSD=X   # oro spot
```

## Automático
El workflow `.github/workflows/reporte-diario.yml` corre de lunes a viernes
(5:30 p.m. hora de Bogotá), genera el reporte y lo guarda en el repositorio.
También puede lanzarse a mano desde la pestaña **Actions → Run workflow**.

## Escenarios de entrada
`escenarios_oro.py` prueba con reglas fijas, sobre velas de 1h de GC=F (unos 2 años), si cada
escenario tuvo ventaja: ruptura del máximo/mínimo de ayer a favor de la tendencia, retroceso a
un FVG de 1h a favor de la EMA50, barridas, rango asiático y un control al azar. El resultado
queda en [`reports/escenarios.md`](reports/escenarios.md), en R (múltiplos del riesgo).
```bash
python escenarios_oro.py
```

## Modelo C: señales automáticas
`modelo_c.py` aplica en vivo las reglas del modelo C (FVG de 1h a favor de la EMA50 y ruptura
del máximo/mínimo de ayer a favor de la tendencia diaria) sobre velas de 1h de GC=F. Reproduce
exactamente los trades de la prueba histórica.

El workflow `.github/workflows/modelo-c.yml` corre de lunes a viernes cada hora, de 02:15 a
16:15 hora de Bogotá. Cada día abre un issue `Modelo C · AAAA-MM-DD` con los niveles del día y
el estado de las órdenes, y agrega un comentario cada vez que aparece una señal nueva (orden
límite FVG, entrada por ruptura o una orden que hay que cancelar). Los issues de días
anteriores se cierran solos. Para recibir los avisos en el celular: **Watch → All activity**
en el repositorio y notificaciones activadas en la app de GitHub.

Opcional: la variable de repositorio `BASE` (Settings → Secrets and variables → Actions →
Variables) con la diferencia futuros − spot de tu bróker agrega los precios aproximados en spot.

```bash
python modelo_c.py                          # plan y señales de ahora
python modelo_c.py --ahora "2026-12-17 09:20"   # repetir otro momento
```
