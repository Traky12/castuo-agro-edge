#!/usr/bin/env python3
"""Recorrido ejecutable de INT-UAV-01…INT-UAV-10 sobre el código que existe hoy.

La matriz de requisitos define diez pruebas de extremo a extremo y las deja en PLAN. Este
guion ejecuta contra PostgreSQL lo que se puede ejecutar y emite, para cada una, la decisión
con el vocabulario de la propia matriz:

- PASS    — se cumplen todos los criterios aplicables.
- FAIL    — se ha ejecutado y al menos un criterio no se cumple.
- BLOCKED — falta una pieza, un permiso o una persona; se dice cuál.

Un FAIL aquí no es un accidente del guion: es una carencia medida. `tests/ensayos` fija la
decisión esperada de cada prueba, de modo que arreglar una carencia obliga a actualizarla.

    python3 ensayos/integracion.py --reiniciar-esquema [--salida fichero.json]

`--reiniciar-esquema` BORRA el esquema `public` de la base configurada. Solo se admite en
una base cuyo nombre termine en `_test`.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from decimal import Decimal

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "src"), str(RAIZ)]

import psycopg  # noqa: E402

from castuo.common.origen import Origen  # noqa: E402
from castuo.detection import service as deteccion  # noqa: E402
from castuo.detection.captura import registrar_captura  # noqa: E402
from castuo.detection.repository import DetectionRepository  # noqa: E402
from castuo.export.package import build_package  # noqa: E402
from castuo.export.seal import SealRepository  # noqa: E402
from castuo.inventory.repository import InventoryRepository  # noqa: E402
from castuo.inventory.status import AssetStatusRepository  # noqa: E402
from castuo.ranking.repository import ContrastRepository  # noqa: E402
from castuo.review.models import (  # noqa: E402
    ACCEPTED_BY_EXPERT, Autoaprobacion, ReviewRepository)
from castuo.storage.connection import connect_app, connect_owner  # noqa: E402
from castuo.traceability import events as ev  # noqa: E402
from castuo.traceability.chain import verify_chain  # noqa: E402
from castuo.traceability.repository import TraceRepository  # noqa: E402
from castuo.uav.models import Payload  # noqa: E402
from castuo.uav.reidentificacion import reidentificar  # noqa: E402
from castuo.uav.repository import MissionRepository, ObservationRepository  # noqa: E402

SEMILLA = 20261222
EXTRACTOR = "ensayo-integracion/0.1.0"


def _prueba(ident, nombre, criterio, comprobaciones, *, bloqueo=None, clase=None) -> dict:
    """`comprobaciones`: lista de (qué, se_cumple). `clase`: software | externo."""
    if bloqueo:
        decision = "BLOCKED"
    else:
        decision = "PASS" if all(ok for _, ok in comprobaciones) else "FAIL"
    return {"id": ident, "prueba": nombre, "criterio": criterio, "decision": decision,
            "bloqueo": bloqueo, "clase_de_bloqueo": clase,
            "comprobaciones": [{"que": q, "cumple": bool(ok)} for q, ok in comprobaciones]}


def _tablas(conn) -> set[str]:
    return {r[0] for r in conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema='public'")}


def _columnas(conn, tabla) -> set[str]:
    return {r[0] for r in conn.execute(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_schema='public' AND table_name=%s", (tabla,))}


def _mision(conn, clave) -> uuid.UUID:
    m, _ = MissionRepository(conn).ingest_mission(
        source_event_id=clave, forest_ref="rodal-ensayo", aircraft="banco de ensayo",
        payload=Payload.P0_RGB, operator=uuid.uuid4(), extractor_version=EXTRACTOR,
        planned_agl_m=Decimal("60"), overlap_pct=Decimal("80"), origen=Origen.SIMULADO)
    return m.mission_id


def int_01(conn) -> dict:
    return _prueba(
        "INT-UAV-01", "Plan frente a ejecución",
        "Plan y ejecución quedan separados y relacionados",
        [("existe la misión con altura y solape previstos",
          {"planned_agl_m", "overlap_pct"} <= _columnas(conn, "uav_mission")),
         ("el plan es una entidad distinta de la ejecución",
          any("plan" in t for t in _tablas(conn)))],
        bloqueo="no hay entidad de plan: lo previsto y lo volado comparten fila en uav_mission",
        clase="software")


def int_05(conn) -> dict:
    rnd = random.Random(SEMILLA)
    obs = ObservationRepository(conn)
    m1, m2 = _mision(conn, "int05-a"), _mision(conn, "int05-b")
    for i in range(30):
        x, y = (i % 6) * 8.0, (i // 6) * 8.0
        for m, p, s in ((m1, "A", 0.0), (m2, "B", 0.25)):
            obs.record(mission_id=m, unit_ref=f"{p}-{i:03d}", descriptors={"i": i},
                       quality=Decimal("0.9"), extractor_version=EXTRACTOR,
                       geometry=f"POINT({x + rnd.gauss(0, s):.4f} {y + rnd.gauss(0, s):.4f})")
    r = reidentificar(obs.by_mission(m1), obs.by_mission(m2), tolerancia_m=1.5)
    asignadas = conn.execute("SELECT count(*) FROM uav_observation WHERE mission_id = ANY(%s) "
                             "AND asset_id IS NOT NULL", ([m1, m2],)).fetchone()[0]
    return _prueba(
        "INT-UAV-05", "Reidentificación",
        "Propuesta automática separada de confirmación humana",
        [("el emparejamiento produce propuesta", len(r.emparejadas) > 0),
         ("la propuesta no asigna identidad por sí sola", asignadas == 0),
         ("existe dónde registrar la confirmación humana",
          any(k in t for t in _tablas(conn) for k in ("match", "reid", "confirm")))],
        bloqueo="no hay entidad donde una persona confirme o rechace el emparejamiento",
        clase="software")


def int_07(conn, abrir) -> dict:
    """Jornada sin red: lote desordenado, con reenvíos y un corte a mitad."""
    rnd = random.Random(SEMILLA)
    mision = _mision(conn, "int07")
    conn.commit()
    lote = [{"unit_ref": f"J-{i:04d}", "descriptors": {"i": i},
             "geometry": f"POINT({i} 0)"} for i in range(400)]
    envio = lote + rnd.sample(lote, 80)          # 80 reenvíos
    rnd.shuffle(envio)                           # y llegan en desorden

    def enviar(c, eventos):
        repo = ObservationRepository(c)
        for e in eventos:
            repo.record(mission_id=mision, quality=Decimal("0.9"),
                        extractor_version=EXTRACTOR, **e)

    corte = abrir()                              # el corte: se cae antes de confirmar
    enviar(corte, envio[:200])
    corte.close()
    tras_corte = conn.execute("SELECT count(*) FROM uav_observation WHERE mission_id=%s",
                              (mision,)).fetchone()[0]
    conn.commit()
    enviar(conn, envio)
    enviar(conn, envio)                          # y se repite entero
    conn.commit()
    filas = conn.execute("SELECT unit_ref, descriptors->>'i' FROM uav_observation "
                         "WHERE mission_id=%s", (mision,)).fetchall()

    # Lo mismo para la detección y la traza: se pierde la respuesta y el cliente reenvía.
    evidencia = {"evidence_id": "int07-ev", "geometry": "POINT(0 0)"}
    aparato, actor = uuid.uuid4(), uuid.uuid4()
    captura = datetime(2026, 12, 1, 9, 30, tzinfo=timezone.utc)      # horas antes de llegar
    for _ in range(2):
        registrar_captura(conn, deteccion.infer(evidencia), evidence_id="int07-ev",
                          captured_at=captura, device_id=aparato, actor=actor)
    conn.commit()
    n_det = conn.execute("SELECT count(*) FROM detection WHERE evidence_id='int07-ev'"
                         ).fetchone()[0]
    cadena = TraceRepository(conn).for_device(aparato)
    verify_chain(cadena)

    return _prueba(
        "INT-UAV-07", "Trabajo sin conexión",
        "Sin pérdida, duplicados ni alteración de secuencia",
        [("un corte antes de confirmar no deja observaciones a medias", tras_corte == 0),
         ("400 observaciones enviadas 960 veces en desorden quedan en 400", len(filas) == 400),
         ("ninguna observación cambia de contenido",
          all(int(u[2:]) == int(i) for u, i in filas)),
         ("la cadena del dispositivo sigue siendo verificable", True),
         ("reenviar una detección no la duplica", n_det == 1),
         ("reenviar una detección no añade otro evento de traza", len(cadena) == 1),
         ("la traza conserva la hora de captura, no la de recepción",
          all(e.occurred_at == captura for e in cadena))])


def int_08(conn) -> tuple[dict, dict]:
    """Los doce pasos de la matriz, con lo que hay."""
    pasos: list[tuple[str, bool]] = []
    actor, revisor, aparato = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    inventario, trazas = InventoryRepository(conn), TraceRepository(conn)
    estados, detecciones = AssetStatusRepository(conn), DetectionRepository(conn)
    sellos, revisiones = SealRepository(conn), ReviewRepository(conn)

    activo, _ = inventario.ingest_asset(source_event_id="int08-parcela", asset_type="parcela",
                                        geometry="POINT(0 0)", origen=Origen.SIMULADO)
    trazas.append(device_id=aparato, entity_type="asset", entity_id=activo.asset_id,
                  event_type=ev.ASSET_INGESTED, actor=actor,
                  payload={"source_event_id": "int08-parcela"})
    pasos.append(("1. parcela creada", True))
    pasos.append(("1. campaña creada", any("campaign" in t for t in _tablas(conn))))

    ContrastRepository(conn).register_protocol(
        scope_ref="int08-parcela", unit_kind="arbol", metric="spearman",
        threshold=Decimal("0.7"), registered_by=actor)
    pasos.append(("2. protocolo y umbral registrados antes del cálculo", True))
    mision = _mision(conn, "int08-mision")
    pasos.append(("3. plan de misión registrado aparte de la ejecución",
                  any("plan" in t for t in _tablas(conn))))
    obs, _ = ObservationRepository(conn).record(
        mission_id=mision, unit_ref="P-001", descriptors={"perimetro_rel": 0.8},
        quality=Decimal("0.9"), extractor_version=EXTRACTOR, geometry="POINT(1 1)")
    pasos.append(("4. descriptor y geometría registrados (simulados; sin imagen)", True))
    pasos.append(("5. original conservado con su huella",
                  any("sha" in c or "hash" in c for c in _columnas(conn, "uav_observation"))))
    pasos.append(("6. calibración registrada y vinculada",
                  any("calib" in t for t in _tablas(conn))))

    evidencia = {"evidence_id": "int08-ev", "geometry": "POINT(1 1)",
                 "observation_id": str(obs.observation_id), "origen": "simulado"}
    det = detecciones.add(deteccion.infer(evidencia), evidence_id="int08-ev",
                          observation_id=obs.observation_id)
    trazas.append(device_id=aparato, entity_type="detection", entity_id=det.detection_id,
                  event_type=ev.DETECTION_CREATED, actor=actor,
                  payload={"result_hash": det.result_hash.hex()})
    pasos.append(("7. detección candidata producida", True))
    detecciones.propose_asset(det.detection_id, activo.asset_id, proposed_by=actor,
                              device_id=aparato)
    pasos.append(("8. detección asociada a la parcela", True))
    enlace = conn.execute("SELECT observation_id FROM detection WHERE detection_id=%s",
                          (det.detection_id,)).fetchone()[0]
    pasos.append(("8. la detección apunta a la observación de la que salió",
                  enlace == obs.observation_id))
    estados.transition(asset_id=activo.asset_id, to_status="validado", actor=revisor,
                       reason="ensayo de integración")
    sello = sellos.seal_detection(det)
    revision = revisiones.add(detection_id=det.detection_id, verdict=ACCEPTED_BY_EXPERT,
                              review_type="expert", actor=revisor, seal_id=sello)
    trazas.append(device_id=aparato, entity_type="review", entity_id=revision.review_id,
                  event_type=ev.REVIEW_RECORDED, actor=revisor,
                  payload={"verdict": revision.verdict})
    pasos.append(("9. revisión humana registrada después del sello", True))

    paquete = build_package(
        detection=detecciones.get(det.detection_id), asset=inventario.get(activo.asset_id),
        asset_status=estados.current(activo.asset_id),
        status_history=estados.history(activo.asset_id),
        proposals=[(det.detection_id, a, "simulado")
                   for a in detecciones.assets_for(det.detection_id)],
        reviews=revisiones.for_detection(det.detection_id), seal=sellos.get(sello),
        anchors=sellos.anchors_for(sello), trace_events=trazas.for_device(aparato),
        mission=MissionRepository(conn).by_id(mision), observation=obs)
    texto = json.dumps(paquete, ensure_ascii=False)
    pasos.append(("10. paquete generado y marcado como simulado",
                  paquete["detection"]["origen"] == "simulado"))
    pasos.append(("10. el paquete contiene la misión", str(mision) in texto))
    pasos.append(("10. el paquete contiene la observación", str(obs.observation_id) in texto))

    def verificar(p) -> int:
        with tempfile.TemporaryDirectory() as d:
            ruta = pathlib.Path(d) / "paquete.json"
            ruta.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
            return subprocess.run([sys.executable, str(RAIZ / "scripts/verify_package.py"),
                                   str(ruta)], capture_output=True).returncode
    pasos.append(("11. el verificador externo acepta el paquete", verificar(paquete) == 0))
    alterado = json.loads(texto)
    alterado["reviews"][0]["actor"] = str(uuid.uuid4())
    pasos.append(("11. el verificador externo rechaza el paquete alterado",
                  verificar(alterado) == 1))
    _, creado = inventario.ingest_asset(source_event_id="int08-parcela", asset_type="parcela",
                                        geometry="POINT(0 0)")
    _, otra = ObservationRepository(conn).record(
        mission_id=mision, unit_ref="P-001", descriptors={"perimetro_rel": 0.8},
        quality=Decimal("0.9"), extractor_version=EXTRACTOR, geometry="POINT(1 1)")
    pasos.append(("12. repetir la ingesta de parcela y observación no duplica",
                  not creado and not otra))
    return _prueba("INT-UAV-08", "Trazabilidad de una observación",
                   "Recorrido de evidencia completo y verificable", pasos), paquete


def int_09(conn) -> dict:
    """La misma persona propone, sella y acepta. Debería rechazarse."""
    una = uuid.uuid4()
    activo, _ = InventoryRepository(conn).ingest_asset(
        source_event_id="int09", asset_type="arbol", geometry="POINT(0 0)")
    d = DetectionRepository(conn).add(
        deteccion.infer({"evidence_id": "int09"}), evidence_id="int09")
    propuesta, _ = DetectionRepository(conn).propose_asset(
        d.detection_id, activo.asset_id, proposed_by=una, device_id=uuid.uuid4())
    autores = [e.actor for e in TraceRepository(conn).for_entity("asset_proposal", propuesta)]
    sello = SealRepository(conn).seal_detection(d)
    try:
        with conn.transaction():
            ReviewRepository(conn).add(
                detection_id=d.detection_id, verdict=ACCEPTED_BY_EXPERT,
                review_type="expert", actor=una, seal_id=sello)
        rechazada = False
    except Autoaprobacion:
        rechazada = True
    # Lo mismo, escrito en la base sin pasar por el código.
    try:
        with conn.transaction(force_rollback=True):
            conn.execute(
                """INSERT INTO review (review_id, detection_id, verdict, review_type, actor,
                                       seal_id, schema_version, origen)
                   VALUES (%s,%s,'accepted_by_expert','expert',%s,%s,1,'simulado')""",
                (uuid.uuid4(), d.detection_id, una, sello))
        en_el_motor = False
    except psycopg.errors.RestrictViolation:
        en_el_motor = True
    return _prueba(
        "INT-UAV-09", "Separación maker-checker", "Rechazo de autoaprobación",
        [("la propuesta registra quién la hace",
          autores == [una]),
         ("aceptar la propia propuesta se rechaza", rechazada),
         ("la base la rechaza también si se escribe sin pasar por el código", en_el_motor)])


SIN_EJECUTAR = [
    ("INT-UAV-02", "Captura sincronizada", "Tiempo y posición asociados sin desfase superior a F0",
     "no hay sensores ni umbral de desfase pactado en F0", "externo"),
    ("INT-UAV-03", "Volcado de jornada", "Transferencia íntegra, verificada y reintentable",
     "no hay componente de volcado ni estación móvil identificada", "software"),
    ("INT-UAV-04", "Detección e inventario", "Candidatos y conteos contrastables con la referencia",
     "no hay conjunto etiquetado; el modelo actual es un sustituto determinista", "externo"),
    ("INT-UAV-06", "Observación sanitaria", "Indicadores sin diagnóstico automático y con revisión",
     "no hay indicadores implementados ni protocolo técnico", "externo"),
    ("INT-UAV-10", "Revisión independiente", "Revisor distinto examina y emite resultado",
     "no hay revisor independiente designado", "externo"),
]


def reiniciar(conn) -> None:
    base = conn.info.dbname
    if not base.endswith("_test"):
        raise SystemExit(f"se niega a reiniciar «{base}»: el nombre no termina en _test")
    conn.execute("DROP SCHEMA public CASCADE")
    conn.execute("CREATE SCHEMA public")
    conn.execute("GRANT USAGE ON SCHEMA public TO castuo_app")
    for ruta in sorted((RAIZ / "migrations").glob("*.sql")):
        conn.execute(ruta.read_text(encoding="utf-8"))
    conn.commit()


def ejecutar(conn, abrir=connect_app) -> tuple[dict, dict]:
    """Devuelve (informe, paquete de INT-UAV-08). El esquema debe estar recién aplicado."""
    pruebas = [int_01(conn), int_05(conn), int_07(conn, abrir)]
    p08, paquete = int_08(conn)
    pruebas += [p08, int_09(conn)]
    pruebas += [_prueba(i, n, c, [], bloqueo=b, clase=k) for i, n, c, b, k in SIN_EJECUTAR]
    pruebas.sort(key=lambda p: p["id"])
    cuenta = {d: sum(p["decision"] == d for p in pruebas) for d in ("PASS", "FAIL", "BLOCKED")}
    comp = [c for p in pruebas for c in p["comprobaciones"]]
    return {"ensayo": "INT-UAV", "origen": "simulado", "semilla": SEMILLA,
            "migraciones": len(list((RAIZ / "migrations").glob("*.sql"))),
            "decisiones": cuenta,
            "comprobaciones": {"total": len(comp), "cumplen": sum(c["cumple"] for c in comp)},
            "pruebas": pruebas}, paquete


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--reiniciar-esquema", action="store_true", required=True,
                   help="borra y recrea el esquema de una base *_test")
    p.add_argument("--salida")
    p.add_argument("--paquete", help="dónde dejar el paquete de INT-UAV-08")
    args = p.parse_args()
    with connect_owner() as dueno:
        reiniciar(dueno)
    with connect_app() as conn:
        informe, paquete = ejecutar(conn)
    for ruta, dato in ((args.salida, informe), (args.paquete, paquete)):
        if ruta:
            with open(ruta, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(dato, fh, ensure_ascii=False, indent=1, sort_keys=True)
                fh.write("\n")
    for x in informe["pruebas"]:
        print(f"{x['id']}  {x['decision']:<8} {x['prueba']}")
        for c in x["comprobaciones"]:
            print(f"      {'si' if c['cumple'] else 'NO'}  {c['que']}")
        if x["bloqueo"]:
            print(f"      bloqueo ({x['clase_de_bloqueo']}): {x['bloqueo']}")
    print(informe["decisiones"], informe["comprobaciones"])
    print("Datos SIMULADOS. No acredita vuelo, campo ni validación.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
