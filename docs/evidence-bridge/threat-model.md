# Evidence Bridge (EB-POC-001) — modelo de amenazas y controles pendientes

El análisis corresponde al PoC sintético y local. Un control de código presente no equivale a mitigación validada en un entorno real.

| # | Amenaza | Control observado | Brecha / criterio pendiente |
|---|---|---|---|
| 1 | Payload alterado tras la ingesta | `verify_event_hash` recalcula `payload_hash`; `verify_pack.py` recalcula hashes del paquete local. | Ejecutar tests exact-HEAD; segundo host/revisor independiente no demostrado. |
| 2 | Reenvío duplicado del origen | La cola tiene UNIQUE(event_id) e `INSERT OR IGNORE`. | No compara digest ni preserva colisión de mismo ID con contenido distinto; `reconcile.py` no implementado. |
| 3 | Evento retrasado | Se conservan `occurred_at` y `received_at`. | Clasificación por umbral y reconciliación no implementadas. |
| 4 | Hueco/pérdida de secuencia | `sequence_number` puede estar presente. | `reconcile.py` no implementado; fixture [1,2,4] se valida individualmente sin detectar gap. |
| 5 | JSON malformado/campo requerido ausente | JSON Schema y validación de fecha rechazan entradas inválidas. | Mantener cobertura por perfil/versiones; no inferir campos ni corregir datos silenciosamente. |
| 6 | Caída de red | Cola SQLite local Evidence Bridge. | Separada de `BufferDB`/`SyncWorker`; cola canónica no decidida; `mark_synced()` es mutable y no demuestra ACK remoto. |
| 7 | Revisión o aprobación no autorizada | El PoC no aprueba eventos ni lotes. | No hay modelo de roles en este PoC; uso fuera de laboratorio requiere Core maker-checker. |
| 8 | Fuga de secretos/PII | Fixtures observadas son sintéticas. | Mantener secret scanning y minimización; no incorporar claves privadas, tokens o datos de cliente/CTAEX. |
| 9 | Mezcla de organizaciones | No se reclama multi-tenant en el esquema actual. | `org_id`/tenant context ausente; no conectar múltiples organizaciones hasta probar aislamiento y fail-closed. |
| 10 | Path traversal/symlink | Export usa nombres de fichero fijos; verificador rechaza symlink de manifest/events. | Test explícito de raíz symlink, entradas/rutas y límites del filesystem pendientes. |
| 11 | Paquete parcial tras fallo | El destino nuevo evita sobrescribir un paquete existente. | Escritura secuencial; staging + rename atómico y fallo inyectado pendientes. |
| 12 | DoS por recurso/tamaño | Verificador limita ficheros a 10 MiB y exportador cuenta hasta 10.000 eventos. | Límites no alineados ni medidos; acordar tamaño por evento/paquete y probar límites. |
| 13 | Hashes/formats no interoperables | Algoritmo histórico local definido por módulo. | Edge provenance, Edge manifest y e3bundle usan serializadores distintos; JCS no implementado ni verificado. |
| 14 | Confusión de manifests | Edge usa manifest.json; e3bundle reserva ese nombre y signatures.json. | Envoltura exterior propuesta con Edge manifest dentro de subdirectorio/nombre alternativo; no implementada. |

## No-go boundaries

- No escrituras a SaaS/QMS, actuadores o procesos físicos.
- No decisiones de liberar, bloquear, retirar, certificar o comunicar lotes automáticamente.
- No confianza de firma con trust store vacío ni generación de identidades ficticias.
- No operación de campo, producción o conformidad certificada.
- Datos sintéticos y checks locales no constituyen independencia ni validación externa.
