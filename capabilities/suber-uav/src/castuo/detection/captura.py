"""Registro de una captura hecha sin conexión, repetible sin efectos.

Una inferencia nueva sigue siendo una fila nueva. Lo que no es nuevo es la MISMA captura
reenviada porque se perdió la respuesta: mismo dispositivo, misma hora de captura, misma
evidencia, misma observación y mismo resultado. Eso se reconoce por su evento de traza, que
ya guarda dispositivo y hora, y devuelve la detección que existía.

La hora la declara el dispositivo. Aquí se conserva, no se certifica: que su reloj sea
correcto es otra comprobación (INT-UAV-02).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from castuo.common.hashing import hash_payload
from castuo.detection.models import Detection
from castuo.detection.repository import DetectionRepository
from castuo.storage.transactions import device_chain_lock
from castuo.traceability import events as ev
from castuo.traceability.repository import TraceRepository

#: Margen para relojes que adelantan un poco. Más allá, la hora es un error, no un dato.
ADELANTO_ADMITIDO = timedelta(minutes=5)


class HoraDeCapturaInvalida(ValueError):
    """Sin zona horaria es ambigua; en el futuro es imposible."""


def hora_valida(captured_at: datetime) -> datetime:
    if captured_at.tzinfo is None or captured_at.utcoffset() is None:
        raise HoraDeCapturaInvalida("la hora de captura necesita zona horaria")
    if captured_at > datetime.now(timezone.utc) + ADELANTO_ADMITIDO:
        raise HoraDeCapturaInvalida("la hora de captura está en el futuro")
    return captured_at.astimezone(timezone.utc)


def registrar_captura(conn, result: dict, *, evidence_id: str, captured_at: datetime,
                      device_id: uuid.UUID, actor: uuid.UUID,
                      observation_id: uuid.UUID | None = None) -> tuple[Detection, bool]:
    """Devuelve (detección, creada). Detección y evento se escriben juntos o no se escriben."""
    captured_at = hora_valida(captured_at)
    detecciones = DetectionRepository(conn)
    contenido = {"result_hash": result["result_hash"].hex()}
    # El bloqueo del dispositivo serializa también la búsqueda: dos reintentos simultáneos
    # no pueden ver los dos que todavía no existe.
    with device_chain_lock(conn, device_id):
        previa = conn.execute(
            """SELECT d.detection_id FROM trace_event t
                 JOIN detection d ON d.detection_id = t.entity_id
                WHERE t.device_id = %s AND t.entity_type = 'detection'
                  AND t.event_type = %s AND t.occurred_at = %s AND t.payload_hash = %s
                  AND d.evidence_id = %s AND d.observation_id IS NOT DISTINCT FROM %s""",
            (device_id, ev.DETECTION_CREATED, captured_at, hash_payload(contenido),
             evidence_id, observation_id)).fetchone()
        if previa is not None:
            return detecciones.get(previa[0]), False
        deteccion = detecciones.add(result, evidence_id=evidence_id,
                                    observation_id=observation_id)
        TraceRepository(conn).append(
            device_id=device_id, entity_type="detection", entity_id=deteccion.detection_id,
            event_type=ev.DETECTION_CREATED, actor=actor, payload=contenido,
            origen=result["origen"], occurred_at=captured_at)
    return deteccion, True
