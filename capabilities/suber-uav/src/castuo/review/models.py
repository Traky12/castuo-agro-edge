"""Revisión humana: entidad append-only separada de la detección (C-2).

La aceptación experta exige un sello local previo; una revisión preliminar o un rechazo
técnico no, porque bloquearlos impediría registrar el trabajo cotidiano de campo.

Quien propone no acepta (INT-UAV-09). La regla vive en este código: un INSERT directo se la
salta. Bajarla al motor exige una columna, y está escrita en `propuestas/`.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from castuo.common.origen import SCHEMA_VERSION, Origen
from castuo.traceability.events import ASSET_PROPOSED

ACCEPTED_BY_EXPERT = "accepted_by_expert"


class Autoaprobacion(PermissionError):
    """La misma identidad propone y acepta."""


class AutoriaDesconocida(PermissionError):
    """Hay una propuesta sin autor: no se puede demostrar que son dos identidades."""


@dataclass(frozen=True)
class Review:
    review_id: uuid.UUID
    detection_id: uuid.UUID
    verdict: str
    review_type: str
    actor: uuid.UUID
    reviewed_at: datetime
    seal_id: uuid.UUID | None
    schema_version: int
    origen: Origen


class ReviewRepository:
    def __init__(self, conn):
        self.conn = conn

    def add(self, *, detection_id: uuid.UUID, verdict: str, review_type: str,
            actor: uuid.UUID, seal_id: uuid.UUID | None = None,
            origen: Origen = Origen.SIMULADO) -> Review:
        if verdict == ACCEPTED_BY_EXPERT:
            self._exigir_dos_identidades(detection_id, actor)
        review_id = uuid.uuid4()
        row = self.conn.execute(
            """INSERT INTO review (review_id, detection_id, verdict, review_type, actor,
                                   seal_id, schema_version, origen)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING reviewed_at""",
            (review_id, detection_id, verdict, review_type, actor, seal_id,
             SCHEMA_VERSION, origen.value),
        ).fetchone()
        return Review(review_id, detection_id, verdict, review_type, actor, row[0],
                      seal_id, SCHEMA_VERSION, origen)

    def _exigir_dos_identidades(self, detection_id: uuid.UUID, actor: uuid.UUID) -> None:
        autores = [r[0] for r in self.conn.execute(
            """SELECT t.actor FROM asset_proposal p
                 LEFT JOIN trace_event t ON t.entity_type = 'asset_proposal'
                      AND t.entity_id = p.proposal_id AND t.event_type = %s
                WHERE p.detection_id = %s""", (ASSET_PROPOSED, detection_id)).fetchall()]
        if actor in autores:
            raise Autoaprobacion("quien propone el activo no puede aceptar la detección")
        if None in autores:
            raise AutoriaDesconocida("hay una propuesta de activo sin autor registrado")

    def for_detection(self, detection_id: uuid.UUID) -> list[Review]:
        rows = self.conn.execute(
            """SELECT review_id, detection_id, verdict, review_type, actor, reviewed_at,
                      seal_id, schema_version, origen
               FROM review WHERE detection_id = %s ORDER BY reviewed_at""",
            (detection_id,),
        ).fetchall()
        return [Review(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], Origen(r[8]))
                for r in rows]
