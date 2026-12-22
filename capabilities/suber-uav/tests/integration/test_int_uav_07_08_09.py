"""INT-UAV-07, 08 y 09: lo que se puede cerrar sin migración.

La parte que exige columnas nuevas está en `propuestas/` y se prueba aparte, aplicada
sobre el esquema vigente, sin número de migración hasta comparar los dos repositorios.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import psycopg
import pytest
from fastapi.testclient import TestClient

from castuo.api.app import app
from castuo.api.auth import CABECERA, enrolar
from castuo.detection import service
from castuo.detection.captura import HoraDeCapturaInvalida, registrar_captura
from castuo.detection.repository import DetectionRepository
from castuo.export.package import build_package
from castuo.export.seal import SealRepository
from castuo.inventory.repository import InventoryRepository
from castuo.review.models import (ACCEPTED_BY_EXPERT, Autoaprobacion, AutoriaDesconocida,
                                  ReviewRepository)
from castuo.storage.connection import connect_app
from castuo.traceability.chain import verify_chain
from castuo.traceability.repository import TraceRepository
from castuo.uav.models import Payload
from castuo.uav.repository import MissionRepository, ObservationRepository

pytestmark = pytest.mark.integration

RAIZ = pathlib.Path(__file__).resolve().parents[2]
HORA = datetime(2026, 12, 1, 9, 30, 15, 123456, tzinfo=timezone.utc)
EVIDENCIA = {"evidence_id": "ev-1", "geometry": "POINT(0 0)"}


def _captura(conn, aparato, *, hora=HORA, evidencia=EVIDENCIA, clave="ev-1"):
    return registrar_captura(conn, service.infer(evidencia), evidence_id=clave,
                             captured_at=hora, device_id=aparato, actor=aparato)


# ---------------------------------------------------------------- INT-UAV-07
def test_reenviar_una_captura_no_duplica_ni_deteccion_ni_traza(owner_conn, device_id):
    primera, creada = _captura(owner_conn, device_id)
    segunda, otra = _captura(owner_conn, device_id)
    assert (creada, otra) == (True, False)
    assert primera.detection_id == segunda.detection_id
    cadena = TraceRepository(owner_conn).for_device(device_id)
    assert len(cadena) == 1
    verify_chain(cadena)


def test_la_traza_guarda_la_hora_de_captura(owner_conn, device_id):
    _captura(owner_conn, device_id)
    assert TraceRepository(owner_conn).for_device(device_id)[0].occurred_at == HORA


@pytest.mark.parametrize("cambio", [
    {"hora": HORA + timedelta(microseconds=1)},
    {"clave": "ev-2"},
    {"evidencia": {"evidence_id": "ev-1", "geometry": "POINT(1 0)"}},
])
def test_una_captura_distinta_si_crea_otra_deteccion(owner_conn, device_id, cambio):
    _captura(owner_conn, device_id)
    _, creada = _captura(owner_conn, device_id, **cambio)
    assert creada


def test_la_misma_captura_en_otra_zona_horaria_es_la_misma(owner_conn, device_id):
    _captura(owner_conn, device_id)
    madrid = HORA.astimezone(timezone(timedelta(hours=1)))
    assert not _captura(owner_conn, device_id, hora=madrid)[1]


def test_dos_dispositivos_no_se_pisan(owner_conn):
    assert _captura(owner_conn, uuid.uuid4())[1] and _captura(owner_conn, uuid.uuid4())[1]


def test_reintentos_simultaneos_dejan_una_sola_deteccion(owner_conn, device_id):
    """Con conexiones distintas: el bloqueo del dispositivo tiene que cubrir la búsqueda."""
    owner_conn.commit()

    def enviar(_):
        with connect_app() as conn:
            return _captura(conn, device_id)[1]

    with ThreadPoolExecutor(8) as hilos:
        creadas = list(hilos.map(enviar, range(16)))
    assert creadas.count(True) == 1
    assert owner_conn.execute("SELECT count(*) FROM detection").fetchone()[0] == 1


@pytest.mark.parametrize("hora", [
    datetime(2026, 12, 1, 9, 30), datetime.now(timezone.utc) + timedelta(days=1)])
def test_una_hora_sin_zona_o_futura_se_rechaza(owner_conn, device_id, hora):
    with pytest.raises(HoraDeCapturaInvalida):
        _captura(owner_conn, device_id, hora=hora)
    assert TraceRepository(owner_conn).for_device(device_id) == []


def test_por_http_el_reintento_devuelve_la_misma_deteccion(owner_conn):
    app.state.conn_factory, app.state.close_conn = (lambda: owner_conn), False
    try:
        cliente, (_, clave) = TestClient(app), enrolar(owner_conn, label="pi")
        cuerpo = {"evidence_id": "ev-1", "evidence": EVIDENCIA, "captured_at": HORA.isoformat()}
        a = cliente.post("/v1/detections", json=cuerpo, headers={CABECERA: clave})
        b = cliente.post("/v1/detections", json=cuerpo, headers={CABECERA: clave})
        assert (a.json()["creado"], b.json()["creado"]) == (True, False)
        assert a.json()["detection_id"] == b.json()["detection_id"]
        mala = cliente.post("/v1/detections", headers={CABECERA: clave},
                            json={**cuerpo, "captured_at": "2026-12-01T09:30:00"})
        assert mala.status_code == 422
    finally:
        app.state.conn_factory = None


# ---------------------------------------------------------------- INT-UAV-08
def _paquete(conn, aparato, *, con_vuelo=True):
    mision, _ = MissionRepository(conn).ingest_mission(
        source_event_id="m-1", forest_ref="rodal", aircraft="banco", payload=Payload.P0_RGB,
        operator=uuid.uuid4(), extractor_version="x/1")
    obs, _ = ObservationRepository(conn).record(
        mission_id=mision.mission_id, unit_ref="P-1", descriptors={"perimetro_rel": 0.8},
        quality="0.9", extractor_version="x/1", geometry="POINT(1 1)")
    det, _ = registrar_captura(conn, service.infer(EVIDENCIA), evidence_id="ev-1",
                               captured_at=HORA, device_id=aparato, actor=aparato,
                               observation_id=obs.observation_id)
    sellos = SealRepository(conn)
    sello = sellos.seal_detection(det)
    vuelo = {"mission": mision, "observation": obs} if con_vuelo else {}
    return build_package(
        detection=DetectionRepository(conn).get(det.detection_id), asset=None,
        asset_status=None, status_history=[], proposals=[], reviews=[],
        seal=sellos.get(sello), anchors=[],
        trace_events=TraceRepository(conn).for_device(aparato), **vuelo), mision, obs


def _verificar(tmp_path, paquete):
    ruta = tmp_path / "p.json"
    ruta.write_text(json.dumps(paquete, ensure_ascii=False), encoding="utf-8")
    return subprocess.run([sys.executable, str(RAIZ / "scripts/verify_package.py"), str(ruta)],
                          capture_output=True, text=True)


def _rehacer_hash(paquete):
    from castuo.common.canonical import sha256_hex
    from castuo.export.package import package_content
    return {**paquete, "package_hash": sha256_hex(package_content(paquete))}


def test_el_paquete_lleva_mision_y_observacion_y_se_verifica(tmp_path, owner_conn, device_id):
    paquete, mision, obs = _paquete(owner_conn, device_id)
    assert paquete["mission"]["mission_id"] == str(mision.mission_id)
    assert paquete["observation"]["observation_id"] == str(obs.observation_id)
    r = _verificar(tmp_path, paquete)
    assert r.returncode == 0, r.stdout


@pytest.mark.parametrize("romper, motivo", [
    (lambda p: p["observation"].update(mission_id=str(uuid.uuid4())), "otra misión"),
    (lambda p: p.update(detection_observation_id=str(uuid.uuid4())), "otra observación"),
    (lambda p: p.update(mission=None), "falta la misión"),
    (lambda p: p.update(observation=None), "falta la observación"),
])
def test_el_verificador_detecta_un_vuelo_que_no_encaja(tmp_path, owner_conn, device_id,
                                                       romper, motivo):
    """Con el hash rehecho: lo que falla es el enlace, no la suma."""
    paquete, *_ = _paquete(owner_conn, device_id)
    romper(paquete)
    r = _verificar(tmp_path, _rehacer_hash(paquete))
    assert r.returncode == 1 and motivo in r.stdout


def test_no_se_exporta_una_deteccion_de_vuelo_sin_su_vuelo(owner_conn, device_id):
    with pytest.raises(ValueError, match="observación"):
        _paquete(owner_conn, device_id, con_vuelo=False)


def test_un_paquete_de_la_version_2_sigue_verificando(tmp_path):
    """El paquete publicado antes de este cambio no puede dejar de valer."""
    ruta = RAIZ / "tests/fixtures/paquete_v2.json"
    viejo = json.loads(ruta.read_text(encoding="utf-8"))
    assert viejo["package_version"] == 2
    assert _verificar(tmp_path, viejo).returncode == 0


# ---------------------------------------------------------------- INT-UAV-09
@pytest.fixture
def propuesta(owner_conn, device_id):
    activo, _ = InventoryRepository(owner_conn).ingest_asset(
        source_event_id="a-1", asset_type="arbol", geometry="POINT(0 0)")
    repo = DetectionRepository(owner_conn)
    det = repo.add(service.infer(EVIDENCIA), evidence_id="ev-1")
    sello = SealRepository(owner_conn).seal_detection(det)
    return repo, det, activo, sello


def _aceptar(conn, det, sello, actor, verdict=ACCEPTED_BY_EXPERT, tipo="expert"):
    return ReviewRepository(conn).add(detection_id=det.detection_id, verdict=verdict,
                                      review_type=tipo, actor=actor, seal_id=sello)


def test_quien_propone_no_puede_aceptar(owner_conn, device_id, propuesta):
    repo, det, activo, sello = propuesta
    una, otra = uuid.uuid4(), uuid.uuid4()
    repo.propose_asset(det.detection_id, activo.asset_id, proposed_by=una, device_id=device_id)
    with pytest.raises(Autoaprobacion):
        _aceptar(owner_conn, det, sello, una)
    assert ReviewRepository(owner_conn).for_detection(det.detection_id) == []
    assert _aceptar(owner_conn, det, sello, otra).actor == otra


def test_una_propuesta_sin_autor_no_se_puede_aceptar(owner_conn, propuesta):
    """Sin autor no se puede demostrar que son dos personas."""
    repo, det, activo, sello = propuesta
    repo.propose_asset(det.detection_id, activo.asset_id)
    with pytest.raises(AutoriaDesconocida):
        _aceptar(owner_conn, det, sello, uuid.uuid4())


def test_quien_propone_si_puede_dejar_una_nota_preliminar(owner_conn, device_id, propuesta):
    repo, det, activo, _ = propuesta
    una = uuid.uuid4()
    repo.propose_asset(det.detection_id, activo.asset_id, proposed_by=una, device_id=device_id)
    assert _aceptar(owner_conn, det, None, una, "preliminary", "preliminary")


def test_repetir_la_propuesta_no_repite_el_evento(owner_conn, device_id, propuesta):
    repo, det, activo, _ = propuesta
    una = uuid.uuid4()
    for _ in range(2):
        repo.propose_asset(det.detection_id, activo.asset_id, proposed_by=una,
                           device_id=device_id)
    assert len(TraceRepository(owner_conn).for_device(device_id)) == 1


def test_autor_y_dispositivo_van_juntos(owner_conn, propuesta):
    repo, det, activo, _ = propuesta
    with pytest.raises(ValueError, match="device_id"):
        repo.propose_asset(det.detection_id, activo.asset_id, proposed_by=uuid.uuid4())


# ---------------------------------------------------- propuesta de migración, sin número
@pytest.fixture
def con_propuesta_sql(owner_conn):
    owner_conn.execute((RAIZ / "propuestas/separacion_y_captura.sql").read_text("utf-8"))
    return owner_conn


def _alta(conn):
    activo, _ = InventoryRepository(conn).ingest_asset(
        source_event_id="a-9", asset_type="arbol", geometry="POINT(0 0)")
    det = DetectionRepository(conn).add(service.infer(EVIDENCIA), evidence_id="ev-9")
    return det, activo, SealRepository(conn).seal_detection(det)


def _escribir(conn, det, activo, sello, propone, acepta):
    conn.execute(
        """INSERT INTO asset_proposal (proposal_id, detection_id, asset_id, schema_version,
                                       origen, proposed_by) VALUES (%s,%s,%s,1,'simulado',%s)""",
        (uuid.uuid4(), det.detection_id, activo.asset_id, propone))
    conn.execute(
        """INSERT INTO review (review_id, detection_id, verdict, review_type, actor, seal_id,
                               schema_version, origen)
           VALUES (%s,%s,'accepted_by_expert','expert',%s,%s,1,'simulado')""",
        (uuid.uuid4(), det.detection_id, acepta, sello))


def test_con_la_propuesta_el_motor_rechaza_la_autoaprobacion(con_propuesta_sql):
    una = uuid.uuid4()
    with pytest.raises(psycopg.errors.RestrictViolation, match="CASTUO_MAKER_CHECKER"):
        _escribir(con_propuesta_sql, *_alta(con_propuesta_sql), una, una)


def test_con_la_propuesta_el_motor_rechaza_una_autoria_desconocida(con_propuesta_sql):
    with pytest.raises(psycopg.errors.RestrictViolation, match="CASTUO_MAKER_CHECKER"):
        _escribir(con_propuesta_sql, *_alta(con_propuesta_sql), None, uuid.uuid4())


def test_con_la_propuesta_dos_personas_distintas_pasan(con_propuesta_sql):
    _escribir(con_propuesta_sql, *_alta(con_propuesta_sql), uuid.uuid4(), uuid.uuid4())


def test_con_la_propuesta_la_recepcion_se_guarda_aparte(con_propuesta_sql, device_id):
    _captura(con_propuesta_sql, device_id)
    captura, recepcion = con_propuesta_sql.execute(
        "SELECT occurred_at, received_at FROM trace_event").fetchone()
    assert captura == HORA and recepcion > captura
