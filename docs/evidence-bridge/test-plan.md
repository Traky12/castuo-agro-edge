# Evidence Bridge (EB-POC-001) — plan de pruebas y cobertura

## Tests fuente presentes

| Ruta de test | Cobertura definida | Límite |
|---|---|---|
| `tests/unit/evidence_bridge/test_ingest.py` | Fixtures normales, desviación, duplicado individual, timestamps retrasados y JSON/campos inválidos. | Duplicados y gaps no se reconcilian; el caso `[1,2,4]` se valida sin detectar hueco. |
| `tests/unit/evidence_bridge/test_provenance.py` | Hash, tampering, hash ausente, cadena y splice. | No prueba JCS ni integración con e3bundle. |
| `tests/unit/evidence_bridge/test_offline_continuity.py` | Enqueue/pending, reintento del mismo evento idéntico y marca `synced`. | No prueba mismo event_id con contenido distinto, cuarentena ni recibos append-only. |
| `tests/unit/evidence_bridge/test_portable_pack.py` | Export/verify local, mutación de evento/manifiesto, duplicado dentro del paquete, orden, scope, source SHA, zona horaria, no-overwrite y paquete ausente. | No cubre E3 wrapper, trust store, tenant, JCS, symlink raíz, atomicidad o límite 10 MiB. |

La existencia de estos ficheros acredita tests definidos, no su ejecución. Registrar por cada ejecución: SHA completo, fecha, entorno, versiones, comando, stdout/stderr sanitizados, exit code, artefactos y revisor. Sin esos datos, `TESTED=NOT_VERIFIED`.

## Nuevos tests obligatorios antes de integrar

| ID | Caso | Resultado esperado |
|---|---|---|
| T-01 | Mismo event_id + mismo digest | Idempotencia sin segunda fila. |
| T-02 | Mismo event_id + digest distinto | Conflicto durable en cuarentena; nunca `INSERT OR IGNORE` silencioso. |
| T-03 | Mismo source_system/source_event_id | Reconciliación explícita cuando se implemente `reconcile.py`. |
| T-04 | Secuencia con gap, reorder o predecessor incorrecto | Gap/conflicto detectado y no declarado como cadena completa. |
| T-05 | Restart/interrupción de proceso y commit SQLite | Recuperación coherente; ninguna escritura parcial se declara duradera. |
| T-06 | Recibos de sync y ACK | Append-only; ACK autenticado solo ante persistencia durable confirmada. |
| T-07 | Cruce de tenant/scope/device | Rechazo fail-closed; no filtrado cruzado. |
| T-08 | Symlink del directorio raíz y de cada fichero | Rechazo explícito. |
| T-09 | Fallo entre escritura de events y manifest | No queda paquete final parcial; temp cleanup y promoción atómica verificados. |
| T-10 | Tamaño justo debajo, en y encima de límite | Exportador y verificador aplican límites idénticos y documentados. |
| T-11 | Wrapper de e3bundle | Manifiesto Edge renombrado/anidado; único `manifest.json` exterior; todos los ficheros incluidos. |
| T-12 | Alteración, extra, missing, signature invalid/untrusted | Verificación estricta falla cerrada; no confundir integridad con confianza. |
| T-13 | Replay desde segundo host | Resultado reproducible por persona distinta con SHA y artefacto congelados. |

## Gate de ejecución

- No interpretar tests fuente como PASS.
- No aceptar CI `startup_failure` con cero jobs como ejecución de pruebas.
- No afirmar `VALIDATED`, campo, producción o independencia por pruebas sintéticas locales.
- No merge, sync remoto, release o despliegue mientras falten owner, revisor distinto, CI exact-HEAD y criterios de aceptación.
