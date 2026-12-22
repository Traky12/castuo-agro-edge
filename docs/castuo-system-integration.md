# CASTÚO-SYSTEM integration boundary

This repository is part of the CASTÚO-SYSTEM ecosystem and receives an adaptation of the binary evolution architecture. The canonical capability is `S-001A` — evidence-preserving local continuity under connectivity loss.

The integration preserves these states: `VALIDATED_LOCAL`, `EVIDENCE_SCOPED`, `HUMAN_REVIEW_PENDING`, `EXTERNAL_VERIFICATION_PENDING`, `PROMOTION_BLOCKED` and `NOT_CLAIMED`. Local execution never implies production, field, N5/N6, federation, provider independence or full sovereignty.

The promotion predicate is conjunctive:

```text
PROMOTE = capability ∧ evidence ∧ replay ∧ security
          ∧ sovereignty ∧ resilience ∧ review ∧ rollback
```

Any unknown, pending or failed mandatory state remains blocking. Private keys, secrets, credentials, PII and production payloads are excluded from this integration.

## Common references

- Canonical contract: `CAP-S001A-OFFLINE-CONTINUITY`.
- Evidence scenario: `S-001A`.
- Current claim boundary: `LOCAL_RESULT_NO_CLAIM`.
- Next gate: independent review, trusted signature ceremony and authorized representative rollback.

## Repository role

**Role:** `edge`
**Description:** Offline-first edge and IoT runtime, buffering and telemetry continuity.

This repository must implement only the controls applicable to this boundary and must link its evidence to a commit or tag.


## UAVcor / SUBER UAV — interoperabilidad con CASTÚO-SYSTEM

Este vertical se mantiene en su repositorio propietario y entrega paquetes de evidencia. No crea una segunda plataforma ni accede directamente a las tablas del núcleo.

### Referencias coordinadas

- Coordinación: [Castuo-system issue #855](https://github.com/Traky12/Castuo-system/issues/855).
- Índice multirrepositorio: [Castuo-system PR #856](https://github.com/Traky12/Castuo-system/pull/856).
- Código y escenarios SUBER UAV: [castuo-agro-edge PR #63](https://github.com/Traky12/castuo-agro-edge/pull/63).
- Reglas permanentes UAVcor: [castuo-agro-edge PR #62](https://github.com/Traky12/castuo-agro-edge/pull/62).
- Exportación Edge → Evidence → E3: [castuo-agro-edge issue #40](https://github.com/Traky12/castuo-agro-edge/issues/40).
- Contrato EvidenceObject 2.0: [schema en castuo-evidence](https://github.com/Traky12/castuo-evidence/blob/master/schemas/evidence-object-2.0.schema.json).
- Verificador offline: [castuo-e3-001 PR #126](https://github.com/Traky12/castuo-e3-001/pull/126).

### Estado técnico observado

- La capacidad sectorial está en `capabilities/suber-uav/`; no se copia al repositorio privado del núcleo.
- `evidence_bridge/bridge/export_pack.py` en `main` (blob `668b86ae112d953bccd250ca4723e9ebe1fef943`) permite exportación determinista local de eventos sintéticos/locales y declara `EXPORTED_LOCAL_UNREVIEWED`; la promoción permanece `BLOCKED`.
- El exportador no acredita conformidad completa con EvidenceObject 2.0 ni el recorrido E3 extremo a extremo.
- En el HEAD de PR #63, `int-uav.json` declara 18/31 comprobaciones, 0 PASS, 3 FAIL y 7 BLOCKED. La CI de ese HEAD no aporta una ejecución completa aprobada.
- La fuente autónoma SUBER UAV v0.12 está localizada en la rama `archive/suber-uav-snapshot` de `castuo-offline-field-operations`; su actualización sigue en [PR #22](https://github.com/Traky12/castuo-offline-field-operations/pull/22).
- `castuo-slice` no se ha localizado entre los repositorios accesibles de esta revisión; las cifras 607 pruebas/21 migraciones no se consideran verificadas.
- La referencia ADR-031 del expediente autónomo no aparece en el índice ADR de `Castuo-system/main`; no se trata como decisión aceptada del núcleo hasta reconciliarla.

### Condiciones de interoperabilidad

1. Edge conserva procedencia, identidad de evento, secuencia y tiempos de captura/recepción; el reintento no crea duplicados.
2. El contrato de evento y EvidenceObject 2.0 se fija por versión y SHA, con vectores positivos y negativos.
3. E3 se ejecuta con versión fijada; integridad/firma no equivalen a verdad del dato, autorización ni aprobación.
4. El núcleo determina el tenant a partir de identidad autenticada; no confía en un tenant aportado por el payload.
5. La recepción, si se implementa, tendrá alcance mínimo y no permitirá acceso directo a la base de datos desde Edge.
6. La propuesta/registro y su aprobación pertenecen a personas distintas. No se permite autoaprobación.
7. No se interpreta ningún resultado sintético como validación de campo.

**Estado:** DOCUMENTED / PLAN. INT-UAV, CI, contrato completo y revisión independiente continúan pendientes. No autoriza vuelo, actividad de campo, despliegue ni promoción.
