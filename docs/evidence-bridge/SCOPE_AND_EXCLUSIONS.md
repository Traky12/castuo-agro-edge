EVIDENCE ID: EB-POC-001
STATUS: EXPERIMENTAL / INTERNAL ONLY
REFERENCE SNAPSHOT: castuo-agro-edge main e862cbe1446ba92b1819032dc3c13f23a1b3f3ea (2026-12-28)

# IN SCOPE — PROTOTIPO LOCAL

- Dataset sintético de telemetría con casos normal, desviación ambiental, duplicado, retrasado, corrupto/malformado y hueco de secuencia.
- Validación de esquema para evento, desviación, acción de revisión y manifiesto.
- Procedencia por campo: `PROVIDED`, `GENERATED_BY_BRIDGE`, `DERIVED`, `UNKNOWN`, `NOT_AVAILABLE`.
- Hash encadenado SHA-256 con `payload_hash` y `previous_event_hash`, conforme al algoritmo histórico del PoC.
- Cola SQLite local y separada `evidence_bridge_events`.
- Exportación local de `events.jsonl` y `manifest.json` mediante `export_pack.py`.
- Verificación local del paquete mediante `verify_pack.py`; el resultado esperado se limita a `VALID_LOCAL_INTEGRITY_ONLY`.

# LIMITACIONES DE LA IMPLEMENTACIÓN ACTUAL

- La cola usa `event_id` único e `INSERT OR IGNORE`; no conserva como conflicto el mismo ID con contenido diferente.
- `mark_synced()` actualiza una marca booleana local; no es un recibo inmutable ni demuestra ACK remoto durable.
- La identidad de organización/tenant no está definida por el esquema actual; `operation_scope_id` no demuestra aislamiento multi-tenant.
- `reconcile.py` y `timeline.py` siguen `NOT_IMPLEMENTED`.
- La cola Evidence Bridge está separada de `telemetry_queue` y `BufferDB`/`SyncWorker`; no se ha decidido cuál es la cola canónica.
- El exportador admite hasta 10.000 eventos; el verificador aplica 10 MiB por fichero. La alineación de límites y la atomicidad de exportación están pendientes de pruebas.
- El verificador local no sustituye un replay externo ni una revisión independiente.

# OUT OF SCOPE — ESTA ITERACIÓN

- Integración con `castuo-evidence`/EvidenceObject 2.0.0 o envoltura e3bundle end-to-end.
- Sincronización remota real, ACK autenticado, federación multi-nodo o integración con MQTT/BufferDB/SyncWorker.
- Aislamiento multi-tenant operativo, identidad confiable de dispositivos o custodia de claves reales.
- Reconciliación de duplicados de origen, huecos, retrasos y timeline completo.
- Segundo host, segundo operador o replay externo E3-001.

# SIEMPRE FUERA DE ALCANCE, SALVO PROYECTO APROBADO SEPARADO

- Producción, datos de cliente o CTAEX, credenciales externas o PII.
- Escritura en SaaS de cultivo o QMS real.
- Actuación automática de riego, clima o cualquier proceso físico.
- Aprobación de calidad, liberación/bloqueo/retirada de lote, certificación o dictamen regulatorio.
- Validación GxP/GMP o certificación de cualquier tipo.
- Cualquier afirmación de inmutabilidad absoluta: solo integridad verificable según un perfil declarado y sus límites.

La presencia de código y tests sintéticos no equivale a `TESTED` del HEAD actual, `VALIDATED`, piloto ni producción. Para cada claim probado se requiere SHA exacto, log, exit code, entorno y revisión.
