"""Paquete de exportación verificable.

Lleva dentro todo lo necesario para comprobarlo sin la aplicación ni la base de datos:
contenido de la detección, sello, anclajes, historial de estado y la cadena de eventos con
sus hashes. El número de versión de canonicalización viaja dentro para que un paquete
antiguo se siga verificando cuando el contrato evolucione.

Versión 3: añade la misión y la observación de las que salió la detección. El enlace lo cubre
el hash del paquete, no el sello: cambiar lo que cubre el sello invalidaría los ya emitidos.
"""
from __future__ import annotations

from datetime import datetime, timezone

from castuo.common.canonical import CANON_VERSION, normalise, sha256_hex
from castuo.export.seal import detection_canonical_payload

PACKAGE_VERSION = 3


def build_package(*, detection, asset, asset_status, status_history, proposals, reviews,
                  seal, anchors, trace_events, mission=None, observation=None) -> dict:
    """`generated_at` y `package_hash` quedan fuera del hash: no son contenido."""
    if detection.observation_id is not None and (mission is None or observation is None):
        raise ValueError("la detección salió de un vuelo: faltan su misión y su observación")
    content = {
        "canon_version": CANON_VERSION,
        "package_version": PACKAGE_VERSION,
        "detection_id": str(detection.detection_id),
        "detection": normalise(detection_canonical_payload(detection)),
        "detection_observation_id": normalise(detection.observation_id),
        "mission": normalise({
            "mission_id": mission.mission_id, "forest_ref": mission.forest_ref,
            "aircraft": mission.aircraft, "payload": mission.payload.value,
            "planned_agl_m": mission.planned_agl_m, "overlap_pct": mission.overlap_pct,
            "authorization_ref": mission.authorization_ref, "operator": mission.operator,
            "extractor_version": mission.extractor_version,
            "source_event_id": mission.source_event_id, "flown_at": mission.flown_at,
            "schema_version": mission.schema_version, "origen": mission.origen,
        }) if mission is not None else None,
        "observation": normalise({
            "observation_id": observation.observation_id, "mission_id": observation.mission_id,
            "asset_id": observation.asset_id, "unit_ref": observation.unit_ref,
            "descriptors": observation.descriptors, "geometry": observation.geometry,
            "quality": observation.quality,
            "extractor_version": observation.extractor_version,
            "observed_at": observation.observed_at,
            "schema_version": observation.schema_version, "origen": observation.origen,
        }) if observation is not None else None,
        "asset": normalise({
            "asset_id": asset.asset_id, "asset_type": asset.asset_type,
            "geometry": asset.geometry, "owner_ref": asset.owner_ref,
            "initial_status": asset.initial_status, "status": asset_status,
            "source_event_id": asset.source_event_id, "captured_at": asset.captured_at,
            "schema_version": asset.schema_version, "origen": asset.origen,
        }) if asset is not None else None,
        "asset_status_history": [
            normalise({"from_status": e.from_status, "to_status": e.to_status,
                       "actor": e.actor, "reason": e.reason, "origen": e.origen})
            for e in status_history
        ],
        "asset_proposals": [
            normalise({"detection_id": d, "asset_id": a, "origen": o})
            for d, a, o in proposals
        ],
        "reviews": [
            normalise({"review_id": r.review_id, "verdict": r.verdict,
                       "review_type": r.review_type, "actor": r.actor,
                       "seal_id": r.seal_id, "origen": r.origen})
            for r in reviews
        ],
        "seal": normalise({
            "seal_id": seal["seal_id"], "subject_type": seal["subject_type"],
            "subject_id": seal["subject_id"], "canonical_hash": seal["canonical_hash"],
            "seal_kind": seal["seal_kind"], "schema_version": seal["schema_version"],
            "origen": seal["origen"],
        }),
        "seal_anchors": [normalise(a) for a in anchors],
        "trace": [
            normalise({
                "device_id": e.device_id, "sequence_no": e.sequence_no,
                "entity_type": e.entity_type, "entity_id": e.entity_id,
                "event_type": e.event_type, "actor": e.actor,
                "occurred_at": e.occurred_at, "payload_hash": e.payload_hash,
                "event_hash": e.event_hash, "previous_trace_hash": e.previous_trace_hash,
                "schema_version": e.schema_version, "origen": e.origen,
            })
            for e in sorted(trace_events, key=lambda e: (str(e.device_id), e.sequence_no))
        ],
    }
    return {
        **content,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "package_hash": sha256_hex(content),
    }


def package_content(package: dict) -> dict:
    return {k: v for k, v in package.items() if k not in ("package_hash", "generated_at")}
