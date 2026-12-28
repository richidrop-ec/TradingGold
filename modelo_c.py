"""Modelo C en vivo: revisa las velas de 1h del oro (futuros GC=F) y arma las señales del día.

Reglas (las mismas de la prueba histórica; horas de Bogotá):
  1. FVG de 1h a favor de la EMA50. Hay hueco alcista si el mínimo de la vela 3 queda más de
     $0.30 por encima del máximo de la vela 1 (bajista al revés) y la vela 3 cierra del lado
     de la EMA50 de 1h. Orden límite en el borde del hueco (mínimo/máximo de la vela 3), stop
     $0.50 más allá de la vela 1, objetivo 3R. La orden dura 12 velas y solo cuenta si se llena
     entre las 02:00 y las 16:59. Cuando se llena una, las otras FVG pendientes se cancelan.
  2. Ruptura de PDH/PDL. La primera vela de 1h que cierra fuera del máximo/mínimo de ayer entre
     las 02:00 y las 10:59. Si va a favor de la tendencia diaria (cierre de ayer contra su
     SMA20) se entra al cierre, stop a 0.5 ATR diario y objetivo 3R. Si va en contra, ese día
     no hay ruptura.
  Salida por tiempo: 12 velas después de la entrada. Máximo 2 posiciones a la vez,
  máximo 2 entradas por día (desde las 18:00) y fin del día tras 2 pérdidas cerradas.
  Riesgo: 0.75% del saldo; 0.50% si la cuenta cae 10% desde su máximo; 0.25% si cae 15%.

Uso:
    python modelo_c.py                                  # imprime el plan de hoy
    python modelo_c.py --ahora "2026-12-17 11:20"       # repite otro momento del pasado
    python modelo_c.py --titulo                         # solo el título del aviso de hoy
    python modelo_c.py --salida salida --previas previas.txt   # lo usa el workflow

Variable opcional BASE: diferencia futuros − spot de tu bróker (ej. 43). Si existe, el plan
muestra también los precios aproximados en spot.

No es asesoría financiera: una prueba histórica no garantiza resultados futuros.
"""
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

TZ = "America/Bogota"
HUECO_MIN = 0.3        # tamaño mínimo del FVG, en $
MARGEN_STOP = 0.5      # stop del FVG: $0.50 más allá de la vela 1
RR = 3                 # objetivo en múltiplos del riesgo
ESPERA = 12            # velas que dura la orden límite del FVG
VELAS_SALIDA = 12      # salida por tiempo
STOP_ATR = 0.5         # stop de la ruptura, en ATR diarios
HORAS_FVG = range(2, 17)       # hora de llenado válida (02:00–16:59)
HORAS_RUPTURA = range(2, 11)   # vela de la ruptura (02:00–10:59)
DEMORA = pd.Timedelta(minutes=12)  # margen por el retraso de los datos de Yahoo
UNA_HORA = pd.Timedelta(hours=1)
NO_AVISAR = ("vencida", "llenada fuera de horario (no cuenta)", "cancelada (se llenó otra)")


def ahora_bogota() -> pd.Timestamp:
    return pd.Timestamp.now(tz=TZ).tz_localize(None).floor("min")


def dia_operativo(t):
    """La sesión empieza a las 18:00 de Bogotá: lo de esa noche cuenta para el día siguiente."""
    return (t + pd.Timedelta(hours=6)).normalize()


def descargar() -> pd.DataFrame:
    import yfinance as yf

    df = yf.download("GC=F", period="180d", interval="1h", auto_adjust=False, progress=False)
    if df.empty:
        raise RuntimeError("Yahoo no devolvió datos de GC=F")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.index = pd.to_datetime(df.index, utc=True).tz_convert(TZ).tz_localize(None)
    return df[["Open", "High", "Low", "Close"]].dropna()


def preparar(df: pd.DataFrame, ahora: pd.Timestamp):
    h = df[df.index + UNA_HORA <= ahora - DEMORA].copy()  # solo velas ya cerradas
    h["td"] = dia_operativo(h.index)
    h["ema50"] = h.Close.ewm(span=50).mean()
    d = h.groupby("td").agg(hi=("High", "max"), lo=("Low", "min"), c=("Close", "last"))
    rango = pd.concat([d.hi - d.lo, (d.hi - d.c.shift()).abs(), (d.lo - d.c.shift()).abs()], axis=1).max(axis=1)
    d["atr"] = rango.ewm(alpha=1 / 14, adjust=False).mean().shift(1)
    d["pdh"] = d.hi.shift(1)
    d["pdl"] = d.lo.shift(1)
    d["sma20"] = d.c.rolling(20).mean().shift(1)
    d["cierre_ayer"] = d.c.shift(1)
    d["tendencia"] = np.where(d.cierre_ayer > d.sma20, 1, -1)
    return h, d


def resultado(h: pd.DataFrame, j0: int, dr: int, entrada: float, stop: float, objetivo: float):
    """Qué pasó con una posición abierta, revisando desde la vela j0 hasta la salida por tiempo."""
    H, L, C, T = h.High.values, h.Low.values, h.Close.values, h.index
    fin = j0 + VELAS_SALIDA
    for j in range(j0, min(fin, len(h))):
        if (L[j] <= stop) if dr == 1 else (H[j] >= stop):
            return "stop", T[j]
        if (H[j] >= objetivo) if dr == 1 else (L[j] <= objetivo):
            return "objetivo", T[j]
    if fin <= len(h):
        return "cierre por tiempo", T[fin - 1] + UNA_HORA
    return "abierta", None


def ordenes_fvg(h: pd.DataFrame) -> list[dict]:
    """Órdenes FVG vela a vela, como se viven en tiempo real: todas las pendientes conviven;
    cuando se llena una (la más antigua primero), las demás se cancelan."""
    H, L, C, T, ema = h.High.values, h.Low.values, h.Close.values, h.index, h.ema50.values
    n, out, pend = len(h), [], []
    for i in range(2, n):
        llena = next((o for o in pend
                      if ((L[i] <= o["entrada"]) if o["dr"] == 1 else (H[i] >= o["entrada"]))), None)
        if llena:
            llena["llenada"] = T[i]
            if T[i].hour not in HORAS_FVG:
                llena["estado"] = "llenada fuera de horario (no cuenta)"
            elif (L[i] <= llena["stop"]) if llena["dr"] == 1 else (H[i] >= llena["stop"]):
                llena["estado"] = "stop"
            else:
                llena["estado"] = resultado(h, i + 1, llena["dr"], llena["entrada"], llena["stop"], llena["objetivo"])[0]
            for o in pend:
                if o is not llena:
                    o["estado"] = "cancelada (se llenó otra)"
            pend = []
        for o in [o for o in pend if i - o["_i"] >= ESPERA]:
            o["estado"] = "vencida"
            pend.remove(o)
        if llena:
            continue
        dr = 1 if L[i] - H[i - 2] > HUECO_MIN else -1 if L[i - 2] - H[i] > HUECO_MIN else 0
        if dr == 0 or np.sign(C[i] - ema[i]) != dr:
            continue
        borde = L[i] if dr == 1 else H[i]
        stop = L[i - 2] - MARGEN_STOP if dr == 1 else H[i - 2] + MARGEN_STOP
        o = dict(tipo="FVG", id=f"FVG-{T[i]:%Y%m%d-%H%M}", formada=T[i] + UNA_HORA, dr=dr, _i=i,
                 entrada=borde, stop=stop, objetivo=borde + dr * RR * abs(borde - stop), estado="pendiente")
        o["vence"] = T[i + ESPERA] + UNA_HORA if i + ESPERA < n else T[i] + UNA_HORA * (ESPERA + 1)
        pend.append(o)
        out.append(o)
    for o in out:
        del o["_i"]
    return out


def ruptura(h: pd.DataFrame, d: pd.DataFrame, td: pd.Timestamp) -> dict | None:
    if td not in d.index or d.loc[td, ["pdh", "pdl", "atr"]].isna().any():
        return None
    x = d.loc[td]
    C, T = h.Close.values, h.index
    for k in np.flatnonzero(h.td.values == td.to_datetime64()):
        if T[k].hour not in HORAS_RUPTURA:
            continue
        dr = 1 if C[k] > x.pdh else -1 if C[k] < x.pdl else 0
        if dr == 0:
            continue
        nivel = "PDH" if dr == 1 else "PDL"
        if dr != x.tendencia:
            return dict(tipo="Ruptura", id=f"RUP-{td:%Y%m%d}", dr=dr, nivel=nivel, hora=T[k] + UNA_HORA,
                        precio=C[k], estado="contra la tendencia: hoy no hay ruptura")
        e = C[k]
        stop = e - dr * STOP_ATR * x.atr
        obj = e + dr * RR * STOP_ATR * x.atr
        return dict(tipo="Ruptura", id=f"RUP-{td:%Y%m%d}", dr=dr, nivel=nivel, hora=T[k] + UNA_HORA,
                    entrada=e, stop=stop, objetivo=obj, estado=resultado(h, k + 1, dr, e, stop, obj)[0])
    return None


# ---------- texto ----------
def precio(v: float, base: float | None) -> str:
    s = f"{v:,.2f}"
    return f"{s} (≈ {v - base:,.2f} spot)" if base else s


def lado(dr: int) -> str:
    return "Compra" if dr == 1 else "Venta"


def lotes_por_100(dist: float) -> str:
    return f"{100 / (dist * 100):.2f}"


def aviso_fvg(o: dict, base: float | None) -> str:
    dist = abs(o["entrada"] - o["stop"])
    if o["estado"] == "pendiente":
        cab = f"**{lado(o['dr'])} límite (FVG 1h)**: pon la orden ahora."
    else:
        cab = (f"**{lado(o['dr'])} límite (FVG 1h)** que ya se llenó en la vela de las {o['llenada']:%H:%M} "
               f"(estado: {o['estado']}). Si no la tenías puesta, no entres tarde.")
    return (f"{cab}\n"
            f"- Hueco formado al cierre de las {o['formada']:%H:%M}\n"
            f"- Entrada límite: {precio(o['entrada'], base)}\n"
            f"- Stop: {precio(o['stop'], base)} (${dist:.2f})\n"
            f"- Objetivo 3R: {precio(o['objetivo'], base)}\n"
            f"- La orden vence a las {o['vence']:%H:%M}; solo vale si se llena entre 02:00 y 16:59.\n"
            f"- Lotes por cada $100 de riesgo: {lotes_por_100(dist)}\n"
            f"- Si no toca stop ni objetivo, ciérrala unas 12 horas después de la entrada.")


def aviso_ruptura(r: dict, base: float | None) -> str:
    if "entrada" not in r:
        return (f"**Ruptura del {r['nivel']} contra la tendencia** al cierre de las {r['hora']:%H:%M} "
                f"({r['precio']:,.2f}). Según el modelo, hoy no hay entrada por ruptura.")
    dist = abs(r["entrada"] - r["stop"])
    return (f"**{lado(r['dr'])} a mercado (ruptura del {r['nivel']})**: la vela cerró a las {r['hora']:%H:%M} "
            f"en {precio(r['entrada'], base)}.\n"
            f"- Stop: entrada {'−' if r['dr'] == 1 else '+'} ${dist:.2f} → {precio(r['stop'], base)}\n"
            f"- Objetivo 3R: entrada {'+' if r['dr'] == 1 else '−'} ${RR * dist:.2f} → {precio(r['objetivo'], base)}\n"
            f"- Lotes por cada $100 de riesgo: {lotes_por_100(dist)}\n"
            f"- Si entras más tarde, usa las mismas distancias desde tu precio de entrada.\n"
            f"- Si no toca stop ni objetivo, cierra a las {r['hora'] + pd.Timedelta(hours=VELAS_SALIDA):%H:%M}.")


def plan(h, d, td, rup, fvgs, ahora, base) -> str:
    x = d.loc[td]
    tend = "alcista" if x.tendencia == 1 else "bajista"
    dist = STOP_ATR * x.atr
    ult = h.iloc[-1]
    if x.tendencia == 1:
        busca = f"compra si una vela de 1h cierra **por encima del PDH {precio(x.pdh, base)}**"
    else:
        busca = f"venta si una vela de 1h cierra **por debajo del PDL {precio(x.pdl, base)}**"
    L = [
        f"_Actualizado {ahora:%Y-%m-%d %H:%M} (Bogotá) con velas de 1h de GC=F hasta las "
        f"{h.index[-1] + UNA_HORA:%H:%M}._",
        "",
        "## Niveles de hoy",
        "| | |", "|---|---|",
        f"| Máximo de ayer (PDH) | {precio(x.pdh, base)} |",
        f"| Mínimo de ayer (PDL) | {precio(x.pdl, base)} |",
        f"| ATR diario | ${x.atr:.2f} |",
        f"| Tendencia diaria | {tend} (cierre de ayer {x.cierre_ayer:,.2f} vs SMA20 {x.sma20:,.2f}) |",
        f"| Último cierre 1h / EMA50 | {ult.Close:,.2f} / {ult.ema50:,.2f} |",
        "",
        "## Ruptura (02:00–10:59)",
        f"Busca {busca}. Stop a ${dist:.2f}, objetivo a ${RR * dist:.2f}, "
        f"{lotes_por_100(dist)} lotes por cada $100 de riesgo. Una sola ruptura por día; "
        "si la primera ruptura va contra la tendencia, ese día no hay entrada.",
        "",
    ]
    if rup:
        L.append(f"**Estado:** {rup['estado']} — {rup['nivel']} roto al cierre de las {rup['hora']:%H:%M}.")
    else:
        L.append("**Estado:** sin ruptura todavía." if ahora.hour < 11 else "**Estado:** no hubo ruptura hoy.")
    L += ["", "## Órdenes FVG de hoy"]
    if fvgs:
        L += ["| Formada | Lado | Entrada | Stop | Objetivo | Vence | Estado |", "|---|---|---|---|---|---|---|"]
        for o in fvgs:
            L.append(f"| {o['formada']:%H:%M} | {lado(o['dr'])} | {o['entrada']:,.2f} | {o['stop']:,.2f} | "
                     f"{o['objetivo']:,.2f} | {o['vence']:%H:%M} | {o['estado']} |")
    else:
        L.append("Ninguna por ahora.")
    L += [
        "",
        "## Recordatorio",
        "- Máximo 2 posiciones abiertas a la vez: si ya tienes 2, no tomes la siguiente señal.",
        "- Máximo 2 entradas por día (desde las 18:00). Con 2 pérdidas cerradas en el día, no más entradas.",
        "- Riesgo por trade: 0.75% del saldo; 0.50% si la cuenta cae 10% desde su máximo; 0.25% si cae 15%. "
        "Lote = riesgo en $ ÷ (distancia del stop × 100).",
        "- Precios de futuros GC=F. En tu bróker (spot) usa las mismas distancias de stop y objetivo.",
        "",
        "_Generado por `modelo_c.py`. No es asesoría financiera._",
    ]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ahora", help="momento a revisar, hora de Bogotá (por defecto, ahora)")
    ap.add_argument("--titulo", action="store_true", help="solo imprime el título del aviso de hoy")
    ap.add_argument("--salida", help="carpeta donde escribir plan.md y nuevas.md")
    ap.add_argument("--previas", help="texto de los avisos ya publicados hoy")
    a = ap.parse_args()

    ahora = pd.Timestamp(a.ahora) if a.ahora else ahora_bogota()
    td = dia_operativo(ahora)
    titulo = f"Modelo C · {td:%Y-%m-%d}"
    if a.titulo:
        print(titulo)
        return
    base = float(os.environ["BASE"]) if os.environ.get("BASE", "").strip() else None

    h, d = preparar(descargar(), ahora)
    if td in d.index:
        inicio = td - pd.Timedelta(hours=6)  # 18:00 del día anterior
        fvgs = [o for o in ordenes_fvg(h) if o["formada"] > inicio or o["estado"] == "pendiente"]
        rup = ruptura(h, d, td)
        texto_plan = plan(h, d, td, rup, fvgs, ahora, base)
    else:  # festivo, mercado cerrado o datos atrasados
        fvgs, rup = [], None
        texto_plan = (f"_Actualizado {ahora:%Y-%m-%d %H:%M} (Bogotá)._\n\nTodavía no hay velas de 1h de este día "
                      "(mercado cerrado o datos atrasados). No hay señales.")

    previas = Path(a.previas).read_text(encoding="utf-8") if a.previas and Path(a.previas).exists() else ""
    avisadas = set(re.findall(r"<!-- senal:([\w-]+) -->", previas))
    pendientes_avisadas = set(re.findall(r"<!-- pendiente:([\w-]+) -->", previas))
    canceladas = set(re.findall(r"<!-- cancelada:([\w-]+) -->", previas))

    nuevas = []
    if rup and rup["id"] not in avisadas:
        nuevas.append(f"<!-- senal:{rup['id']} -->\n" + aviso_ruptura(rup, base))
    for o in fvgs:
        if o["id"] in avisadas or o["estado"] in NO_AVISAR:
            continue
        marca = f"<!-- senal:{o['id']} -->" + (f"<!-- pendiente:{o['id']} -->" if o["estado"] == "pendiente" else "")
        nuevas.append(marca + "\n" + aviso_fvg(o, base))
    ids = {o["id"] for o in fvgs if not o["estado"].startswith("cancelada")}
    for oid in sorted(pendientes_avisadas - ids - canceladas):
        nuevas.append(f"<!-- cancelada:{oid} -->\n**Cancela la orden {oid}**: se llenó otra orden FVG "
                      "antes que esta, así que el modelo ya no la toma.")
    texto_nuevas = "\n\n---\n\n".join(nuevas)

    if a.salida:
        out = Path(a.salida)
        out.mkdir(parents=True, exist_ok=True)
        (out / "titulo.txt").write_text(titulo + "\n", encoding="utf-8")
        (out / "plan.md").write_text(texto_plan + "\n", encoding="utf-8")
        (out / "nuevas.md").write_text(texto_nuevas + ("\n" if texto_nuevas else ""), encoding="utf-8")
    print(f"# {titulo}\n\n{texto_plan}")
    if texto_nuevas:
        print(f"\n# Avisos nuevos\n\n{texto_nuevas}")


if __name__ == "__main__":
    main()
