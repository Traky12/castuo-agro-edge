#!/usr/bin/env python3
"""Ensayo SIM-01 — qué ve y qué no ve la métrica de reencuentro del gate G1.

En un rodal simulado se conoce la verdad: qué pie es cuál en los dos vuelos. Eso permite
medir algo que en campo no se puede leer de la propia métrica, y es cuántos de los pies
«reencontrados» son en realidad **otro** pie.

Se comparan dos emparejamientos sobre los mismos rodales:

- `voraz`  — el que implementa hoy `castuo.uav.reidentificacion` (pares por distancia
  creciente, sin repetir). `tests/ensayos` comprueba que coincide con esa función.
- `mutuo`  — vecino mutuo más cercano, que es lo que describe la documentación del módulo.

Todo es SIMULADO. Densidades, errores y desplazamientos son un barrido, no medidas de
ningún monte ni de ningún aparato. El resultado sirve para diseñar el protocolo F0, no para
fijar su umbral.

    python3 ensayos/reidentificacion.py [--replicas 200] [--salida fichero.json]
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys

SEMILLA = 20261222
PIES = 100                       # pies por rodal simulado
SEPARACION_MIN_M = 2.0           # dos pies no pueden estar más cerca que esto
PERDIDA = 0.05                   # probabilidad de que un vuelo no vea un pie
DENSIDADES = (50, 100, 200, 400)               # pies/ha
SIGMAS = (0.05, 0.25, 0.50, 1.00, 1.50, 2.00)  # error por eje y por vuelo, metros
DESPLAZAMIENTOS = (0.0, 1.0, 2.0)              # error común a todo un vuelo, metros
TOLERANCIAS = (1.0, 2.0, 3.0)                  # metros


def rodal(rnd: random.Random, densidad: float) -> list[tuple[float, float]]:
    """Pies al azar con separación mínima, en un cuadrado de la superficie que toca."""
    lado = math.sqrt(PIES / densidad * 10_000)
    celdas: dict[tuple[int, int], list[tuple[float, float]]] = {}
    pies: list[tuple[float, float]] = []
    while len(pies) < PIES:
        x, y = rnd.uniform(0, lado), rnd.uniform(0, lado)
        cx, cy = int(x // SEPARACION_MIN_M), int(y // SEPARACION_MIN_M)
        if any(math.hypot(x - px, y - py) < SEPARACION_MIN_M
               for i in (-1, 0, 1) for j in (-1, 0, 1)
               for px, py in celdas.get((cx + i, cy + j), ())):
            continue
        celdas.setdefault((cx, cy), []).append((x, y))
        pies.append((x, y))
    return pies


def vuelo(rnd: random.Random, pies, sigma: float, dx: float = 0.0, dy: float = 0.0):
    """{pie: posición observada}. Un pie no visto no aparece."""
    return {i: (x + dx + rnd.gauss(0, sigma), y + dy + rnd.gauss(0, sigma))
            for i, (x, y) in enumerate(pies) if rnd.random() >= PERDIDA}


def candidatos(a: dict, b: dict, radio: float) -> list[tuple[float, int, int]]:
    """Pares a menos de `radio`, por distancia creciente."""
    celdas: dict[tuple[int, int], list[int]] = {}
    for j, (x, y) in b.items():
        celdas.setdefault((int(x // radio), int(y // radio)), []).append(j)
    pares = []
    for i, (x, y) in a.items():
        cx, cy = int(x // radio), int(y // radio)
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                for j in celdas.get((cx + u, cy + v), ()):
                    d = math.hypot(x - b[j][0], y - b[j][1])
                    if d <= radio:
                        pares.append((d, i, j))
    pares.sort()
    return pares


def emparejar_voraz(pares) -> list[tuple[int, int]]:
    ua, ub, salida = set(), set(), []
    for _, i, j in pares:
        if i not in ua and j not in ub:
            ua.add(i)
            ub.add(j)
            salida.append((i, j))
    return salida


def emparejar_mutuo(pares) -> list[tuple[int, int]]:
    mejor_a: dict[int, int] = {}
    mejor_b: dict[int, int] = {}
    for _, i, j in pares:            # ya ordenados por distancia
        mejor_a.setdefault(i, j)
        mejor_b.setdefault(j, i)
    return [(i, j) for i, j in mejor_a.items() if mejor_b[j] == i]


METODOS = {"voraz": emparejar_voraz, "mutuo": emparejar_mutuo}


def simular(replicas: int) -> list[dict]:
    filas = []
    for densidad in DENSIDADES:
        for sigma in SIGMAS:
            for desp in DESPLAZAMIENTOS:
                rnd = random.Random(f"{SEMILLA}|{densidad}|{sigma}|{desp}")
                suma = {(t, m): [0, 0, 0] for t in TOLERANCIAS for m in METODOS}
                for _ in range(replicas):
                    pies = rodal(rnd, densidad)
                    ang = rnd.uniform(0, 2 * math.pi)
                    a = vuelo(rnd, pies, sigma)
                    b = vuelo(rnd, pies, sigma, desp * math.cos(ang), desp * math.sin(ang))
                    todos = candidatos(a, b, max(TOLERANCIAS))
                    for t in TOLERANCIAS:
                        dentro = [p for p in todos if p[0] <= t]
                        for m, f in METODOS.items():
                            pares = f(dentro)
                            s = suma[t, m]
                            s[0] += len(a)
                            s[1] += len(pares)
                            s[2] += sum(i == j for i, j in pares)
                for (t, m), (total, hechos, buenos) in suma.items():
                    filas.append({
                        "densidad_pies_ha": densidad, "sigma_m": sigma,
                        "desplazamiento_m": desp, "tolerancia_m": t, "metodo": m,
                        "tasa_aparente": round(hechos / total, 4),
                        "tasa_correcta": round(buenos / total, 4),
                        "falsos_entre_emparejados":
                            round(1 - buenos / hechos, 4) if hechos else None,
                    })
    return filas


def resumen(filas: list[dict]) -> dict:
    """Lo que interesa para F0: ¿puede la métrica parecer buena y estar equivocada?"""
    voraz = [f for f in filas if f["metodo"] == "voraz"]
    enganosas = [f for f in voraz
                 if f["tasa_aparente"] >= 0.80 and f["falsos_entre_emparejados"] >= 0.10]
    peor = max(voraz, key=lambda f: (f["tasa_aparente"] >= 0.80,
                                     f["falsos_entre_emparejados"] or 0))
    clave = ("densidad_pies_ha", "sigma_m", "desplazamiento_m", "tolerancia_m")
    mutuo = {tuple(f[k] for k in clave): f for f in filas if f["metodo"] == "mutuo"}
    dif = [(f["falsos_entre_emparejados"] or 0)
           - (mutuo[tuple(f[k] for k in clave)]["falsos_entre_emparejados"] or 0)
           for f in voraz]
    cor = [f["tasa_correcta"] - mutuo[tuple(f[k] for k in clave)]["tasa_correcta"]
           for f in voraz]
    return {
        "combinaciones": len(voraz),
        "combinaciones_enganosas": len(enganosas),
        "criterio_enganosa": "tasa aparente >= 0.80 con >= 10 de cada 100 parejas falsas",
        "peor_caso_con_tasa_aparente_alta": peor,
        "mutuo_reduce_falsos_en": sum(d > 0 for d in dif),
        "reduccion_maxima_de_falsos_con_mutuo": round(max(dif), 4),
        "perdida_maxima_de_aciertos_con_mutuo": round(max(cor), 4),
    }


def ejecutar(replicas: int = 200) -> dict:
    filas = simular(replicas)
    return {
        "ensayo": "SIM-01", "origen": "simulado", "semilla": SEMILLA, "replicas": replicas,
        "supuestos": {"pies_por_rodal": PIES, "separacion_min_m": SEPARACION_MIN_M,
                      "perdida_por_vuelo": PERDIDA,
                      "error": "gaussiano isotropo e independiente por pie, mas "
                               "desplazamiento comun por vuelo"},
        "resumen": resumen(filas), "filas": filas,
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--replicas", type=int, default=200)
    p.add_argument("--salida")
    args = p.parse_args()
    r = ejecutar(args.replicas)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1, sort_keys=True)
            fh.write("\n")
    json.dump(r["resumen"], sys.stdout, ensure_ascii=False, indent=2)
    print("\nDatos SIMULADOS. No fija ningún umbral de G1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
