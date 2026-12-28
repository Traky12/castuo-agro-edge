# Evidence Bridge (EB-POC-001) — flujo de datos y límites observados

Snapshot de referencia: `castuo-agro-edge/main` `e862cbe1446ba92b1819032dc3c13f23a1b3f3ea`. Revalidar SHA antes de cualquier claim.

```text
fixtures/*.jsonl (sintéticos, read-only)
        |
        v
bridge/ingest.py -------- parsea JSONL; no completa campos ausentes
        |
        v
bridge/validate.py ------ valida schema y formatos de fecha
        |
        v
bridge/provenance.py ---- payload_hash SHA-256 + previous_event_hash
        |
        v
offline/queue_adapter.py  tabla SQLite evidence_bridge_events
        |                   UNIQUE(event_id), INSERT OR IGNORE
        |                   marca synced mutable; cola aislada
        |
        +---- reconcile.py  NOT_IMPLEMENTED
        +---- timeline.py   NOT_IMPLEMENTED
        |
        v
bridge/export_pack.py --- events.jsonl + manifest.json
        |                   EXPORTED_LOCAL_UNREVIEWED
        v
bridge/verify_pack.py --- VALID_LOCAL_INTEGRITY_ONLY
                            promotion BLOCKED; independent_review PENDING
```

## Qué significa el flujo

- La ingesta/validación opera sobre fixtures sintéticas. No demuestra entrada real desde sensores.
- La cola local no está federada ni reconciliada con `BufferDB`/`SyncWorker`; la decisión de cola canónica sigue pendiente.
- La cola no conserva conflicto si el mismo `event_id` llega con payload distinto. `mark_synced()` no es evidencia de ACK remoto.
- `reconcile.py` y `timeline.py` son stubs; la detección de duplicados por origen, huecos, retrasos y timeline no está implementada.
- Exportación y verificación local sí tienen código y tests fuente. Sin ejecución exact-HEAD no se afirma `TESTED` en el snapshot actual.
- `verify_pack.py` comprueba la integridad local del paquete, no identidad de origen, confianza de firmantes, independencia, verdad física o aprobación humana.
- No existe aquí una envoltura E3 e3bundle ni replay externo. El manifiesto de Edge y el manifiesto exterior e3bundle deben mantenerse separados para evitar colisión de `manifest.json`.

No hay flecha de escritura hacia SaaS/QMS, ni actuadores, decisiones de lote o sincronización real. G1/G2 y promoción permanecen bloqueados.
