#!/usr/bin/env python3
"""Ensayo SIM-02 — cuántas unidades hacen falta para que G2 signifique algo.

El contraste ciego compara el orden del sistema con el del corchero y da un «supera» si la
concordancia alcanza el umbral. Con pocas unidades, dos órdenes sin ninguna relación también
lo alcanzan a veces. Este ensayo calcula con qué frecuencia:

- `azar`: probabilidad de superar el umbral cuando el orden no tiene nada que ver. Exacta
  (todas las permutaciones) hasta 8 unidades; por simulación a partir de ahí.
- `relacion`: probabilidad de superarlo cuando sí hay relación, para varias intensidades.

El umbral 0,70 es el de los ensayos en seco del repositorio. El de G2 es A-05 y se pacta con
el sector. Todo es SIMULADO.

    python3 ensayos/concordancia.py [--replicas 20000] [--salida fichero.json]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys

SEMILLA = 20261222
UNIDADES = (4, 5, 6, 7, 8, 10, 12, 15, 20, 30)
UMBRALES = (0.60, 0.70, 0.80)
RELACIONES = (0.50, 0.70, 0.80, 0.90)      # correlación latente, no la rho muestral
EXACTO_HASTA = 8


def minimo_d2(n: int, umbral: float) -> float:
    """rho = 1 - 6·d2/(n³-n). Superar el umbral equivale a no pasar de este d2."""
    return (1 - umbral) * (n ** 3 - n) / 6 + 1e-9


def azar_exacto(n: int, umbral: float) -> float:
    tope, base = minimo_d2(n, umbral), range(n)
    return sum(sum((i - p) ** 2 for i, p in zip(base, perm)) <= tope
               for perm in itertools.permutations(base)) / math.factorial(n)


def _d2(n: int, relacion: float, rnd: random.Random) -> int:
    ruido = math.sqrt(1 - relacion ** 2)
    x = [rnd.gauss(0, 1) for _ in range(n)]
    y = [relacion * v + ruido * rnd.gauss(0, 1) for v in x]
    rx = {i: r for r, i in enumerate(sorted(range(n), key=x.__getitem__))}
    ry = {i: r for r, i in enumerate(sorted(range(n), key=y.__getitem__))}
    return sum((rx[i] - ry[i]) ** 2 for i in range(n))


def ejecutar(replicas: int = 20_000) -> dict:
    filas = []
    for n in UNIDADES:
        muestras = {}
        for rel in (0.0, *RELACIONES):
            if rel == 0.0 and n <= EXACTO_HASTA:
                continue
            rnd = random.Random(f"{SEMILLA}|{n}|{rel}")
            muestras[rel] = [_d2(n, rel, rnd) for _ in range(replicas)]
        for u in UMBRALES:
            tope = minimo_d2(n, u)
            frec = {rel: sum(d <= tope for d in m) / replicas for rel, m in muestras.items()}
            filas.append({
                "unidades": n, "umbral": u,
                "azar": round(azar_exacto(n, u) if n <= EXACTO_HASTA else frec[0.0], 4),
                "azar_metodo": "exacto" if n <= EXACTO_HASTA else "simulacion",
                "relacion": {str(r): round(frec[r], 4) for r in RELACIONES},
            })
    minimos = {}
    for u in UMBRALES:
        for alfa in (0.05, 0.01):
            minimos[f"umbral {u:.2f}, azar < {alfa:.2f}"] = next(
                (f["unidades"] for f in filas if f["umbral"] == u and f["azar"] < alfa), None)
    return {"ensayo": "SIM-02", "origen": "simulado", "semilla": SEMILLA,
            "replicas": replicas, "metrica": "spearman sin empates",
            "minimo_de_unidades_entre_las_probadas": minimos, "filas": filas}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--replicas", type=int, default=20_000)
    p.add_argument("--salida")
    args = p.parse_args()
    r = ejecutar(args.replicas)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1, sort_keys=True)
            fh.write("\n")
    for f in r["filas"]:
        if f["umbral"] == 0.70:
            print(f"  n={f['unidades']:>2}  azar={f['azar']:.4f} ({f['azar_metodo']})  "
                  f"relacion={f['relacion']}")
    print(r["minimo_de_unidades_entre_las_probadas"])
    print("Datos SIMULADOS. El umbral de G2 se pacta en F0 (A-05).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
