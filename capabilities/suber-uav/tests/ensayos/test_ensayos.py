"""Los ensayos también se prueban: un ensayo que mide mal es peor que no tenerlo."""
from __future__ import annotations

import math
import random

import pytest

from castuo.contrast.concordance import spearman
from castuo.storage.connection import connect_app
from castuo.uav.reidentificacion import reidentificar
from ensayos import concordancia, integracion, reidentificacion


class _Obs:
    def __init__(self, unit_ref, xy):
        self.unit_ref, self.geometry = unit_ref, f"POINT({xy[0]:.9f} {xy[1]:.9f})"


# ------------------------------------------------------------------ SIM-01
@pytest.mark.parametrize("semilla", range(8))
@pytest.mark.parametrize("tolerancia", [1.0, 3.0])
def test_el_emparejamiento_del_ensayo_es_el_del_producto(semilla, tolerancia):
    """Si divergieran, el ensayo estaría midiendo otra cosa."""
    rnd = random.Random(semilla)
    pies = reidentificacion.rodal(rnd, 400)
    a = reidentificacion.vuelo(rnd, pies, 1.0)
    b = reidentificacion.vuelo(rnd, pies, 1.0, 1.5, 0.0)
    ensayo = reidentificacion.emparejar_voraz(reidentificacion.candidatos(a, b, tolerancia))
    producto = reidentificar([_Obs(f"{i:04d}", p) for i, p in a.items()],
                             [_Obs(f"{i:04d}", p) for i, p in b.items()],
                             tolerancia_m=tolerancia)
    assert sorted(ensayo) == [(int(e.unit_a), int(e.unit_b)) for e in producto.emparejadas]


def test_el_voraz_no_es_vecino_mutuo():
    """El caso que distingue los dos métodos: A-2 prefiere B-1, que ya está cogido."""
    a, b = {1: (0.0, 0.0), 2: (1.0, 0.0)}, {1: (0.4, 0.0), 2: (2.9, 0.0)}
    pares = reidentificacion.candidatos(a, b, 2.0)
    assert sorted(reidentificacion.emparejar_voraz(pares)) == [(1, 1), (2, 2)]
    assert reidentificacion.emparejar_mutuo(pares) == [(1, 1)]


def test_sin_error_ni_desplazamiento_no_hay_parejas_falsas():
    rnd = random.Random(1)
    pies = reidentificacion.rodal(rnd, 100)
    a, b = reidentificacion.vuelo(rnd, pies, 0.0), reidentificacion.vuelo(rnd, pies, 0.0)
    pares = reidentificacion.emparejar_voraz(reidentificacion.candidatos(a, b, 1.0))
    assert pares and all(i == j for i, j in pares)
    assert len(pares) == len(set(a) & set(b))


def test_el_rodal_respeta_la_separacion_minima():
    pies = reidentificacion.rodal(random.Random(3), 400)
    assert min(math.dist(p, q) for i, p in enumerate(pies) for q in pies[:i]) \
        >= reidentificacion.SEPARACION_MIN_M


# ------------------------------------------------------------------ SIM-02
def test_el_azar_exacto_coincide_con_el_valor_tabulado():
    """n = 5 y rho >= 0,7: 14 permutaciones de 120."""
    assert concordancia.azar_exacto(5, 0.70) == pytest.approx(14 / 120)


@pytest.mark.parametrize("n", [4, 7, 12])
def test_el_corte_en_d2_equivale_a_la_metrica_del_producto(n):
    rnd = random.Random(n)
    for _ in range(200):
        perm = rnd.sample(range(1, n + 1), n)
        sistema = {f"u{i:02d}": i + 1 for i in range(n)}
        experto = {f"u{i:02d}": p for i, p in enumerate(perm)}
        d2 = sum((i + 1 - p) ** 2 for i, p in enumerate(perm))
        for u in concordancia.UMBRALES:
            assert (d2 <= concordancia.minimo_d2(n, u)) == (float(spearman(sistema, experto)) >= u)


def test_los_ensayos_son_reproducibles():
    assert concordancia.ejecutar(50) == concordancia.ejecutar(50)
    assert reidentificacion.ejecutar(1) == reidentificacion.ejecutar(1)


# ------------------------------------------------------------------ INT-UAV
#: Decisión vigente de cada prueba. Cambiarla exige que haya cambiado el código.
DECISIONES = {
    "INT-UAV-01": "BLOCKED", "INT-UAV-02": "BLOCKED", "INT-UAV-03": "BLOCKED",
    "INT-UAV-04": "BLOCKED", "INT-UAV-05": "BLOCKED", "INT-UAV-06": "BLOCKED",
    "INT-UAV-07": "FAIL", "INT-UAV-08": "FAIL", "INT-UAV-09": "FAIL",
    "INT-UAV-10": "BLOCKED",
}


@pytest.mark.integration
def test_el_recorrido_de_integracion_da_las_decisiones_declaradas(app_conn):
    informe, _ = integracion.ejecutar(app_conn, abrir=connect_app)
    assert {p["id"]: p["decision"] for p in informe["pruebas"]} == DECISIONES
    for p in informe["pruebas"]:
        if p["decision"] == "BLOCKED":
            assert p["bloqueo"] and p["clase_de_bloqueo"] in ("software", "externo")


@pytest.mark.integration
def test_lo_que_si_aguanta_una_jornada_sin_red(app_conn):
    informe, _ = integracion.ejecutar(app_conn, abrir=connect_app)
    p07 = next(p for p in informe["pruebas"] if p["id"] == "INT-UAV-07")
    assert [c["cumple"] for c in p07["comprobaciones"]] == [True] * 4 + [False] * 3


def test_el_reinicio_se_niega_fuera_de_una_base_de_pruebas():
    class _Info:
        dbname = "castuo"

    class _Conn:
        info = _Info()

        def execute(self, *_):
            raise AssertionError("no debía ejecutar nada")

    with pytest.raises(SystemExit):
        integracion.reiniciar(_Conn())
