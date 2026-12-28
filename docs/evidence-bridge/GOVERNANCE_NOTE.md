# Evidence Bridge (EB-POC-001) — nota de gobernanza

## Qué es

`evidence_bridge/` es un PoC técnico interno y aislado para explorar la captura, procedencia y exportación local de telemetría y desviaciones de cultivo, usando exclusivamente fixtures sintéticas. No sustituye a un SaaS de cultivo, un QMS, un laboratorio, una autoridad sanitaria ni un revisor humano.

## Por qué vive en `castuo-agro-edge`

- `Castuo-system` mantiene la autoridad técnica, los contratos transversales y las decisiones de promoción.
- `castuo-evidence` mantiene esquemas/paquetes de evidencia y sus límites de procedencia.
- `castuo-e3-001` proporciona verificación offline de paquetes y un protocolo separado de replay externo S-001A.
- `castuo-agro-edge` contiene la ingesta y continuidad edge. `evidence_bridge/` está aislado; no debe asumirse que sea la cola canónica del gateway MQTT ni que esté federado con `BufferDB`/`SyncWorker`.

## Estado observado del código

Snapshot de referencia: `main` en `e862cbe1446ba92b1819032dc3c13f23a1b3f3ea` (2026-12-28). Antes de promover un claim, volver a comprobar el SHA de HEAD y la evidencia del mismo SHA.

| Área | Estado observado | Límite |
|---|---|---|
| Esquemas, ingesta, validación y procedencia por evento | Código presente | Fixtures y payloads sintéticos; no validación de campo. |
| Cola SQLite `evidence_bridge_events` | Código presente | Cola separada; idempotencia básica por `event_id`; no conserva conflictos de payload distinto ni ACK append-only. |
| `export_pack.py` | Código presente | Exportación local de `events.jsonl` + `manifest.json`; resultado `EXPORTED_LOCAL_UNREVIEWED`. |
| `verify_pack.py` | Código presente | Integridad local; resultado `VALID_LOCAL_INTEGRITY_ONLY`; no identidad ni independencia externa. |
| `reconcile.py` / `timeline.py` | `NOT_IMPLEMENTED` | Duplicados de origen, gaps, retrasos y timeline pendiente. |
| Integración con MQTT/BufferDB/SyncWorker | `PENDING` | No hay decisión de cola canónica ni prueba de sincronización E2E. |
| Integración con EvidenceObject 2.0.0 y e3bundle | `PENDING` | Sin wrapper interoperable exact-HEAD demostrado. |

## Pruebas y madurez

Existen fuentes de tests sintéticos en `tests/unit/evidence_bridge/` para ingesta, procedencia, cola y paquete local. La presencia de dichos tests no prueba que se hayan ejecutado con éxito en el HEAD actual. Un estado `TESTED` requiere run/log con SHA exacto, entorno, comandos, exit code y revisión.

- `IMPLEMENTED_LOCAL`: solo para funciones cuyo código está presente en el SHA indicado.
- `TESTED`: solo cuando exista resultado reproducible del mismo SHA.
- `VALIDATED`, `PILOT` y `OPERATIONAL`: no reclamados.

El verificador local informa `VALID_LOCAL_INTEGRITY_ONLY`, `promotion=BLOCKED` e `independent_review=PENDING`. Este resultado no es certificación, replay externo ni validación de contenido físico.

## Límites

- Solo fixtures/datos sintéticos no personales en esta iteración.
- Sin escritura a SaaS/QMS, actuadores, decisiones de lote, sincronización externa, producción ni datos CTAEX/cliente.
- Sin afirmaciones de aislamiento multi-tenant, confianza de firmantes o operación de campo.
- El hash demuestra consistencia de bytes según el perfil; no demuestra verdad, identidad civil, hora fiable ni aprobación.

## Decisiones pendientes

1. Ratificar contrato transversal Edge → Evidence → e3bundle en el Core y asignar implementador y revisor distintos.
2. Decidir qué cola offline es canónica frente a MQTT/BufferDB/SyncWorker.
3. Diseñar conflicto durable, recibos append-only, tenant context, perfil de hash versionado y límites de recursos.
4. Actualizar los módulos `reconcile.py` y `timeline.py` solo tras aprobación del alcance y pruebas negativas.
5. Mantener la decisión de promoción en Core, con maker-checker humano.

La fusión o promoción de cualquier cambio es una decisión humana y separada de la existencia del código.
