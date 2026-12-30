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


## UAVcor — software de misión v0.2 (2026-12-30)

**Referencia documental canónica:** [Castuo-system PR #906](https://github.com/Traky12/Castuo-system/pull/906), archivo [UAVCOR-SOFTWARE-MISION-SIMULADOR-V0.2-2026-12-30.md](https://github.com/Traky12/Castuo-system/blob/docs/field-ops-acceptance-2026-12-30/docs/sector/corcho/UAVCOR-SOFTWARE-MISION-SIMULADOR-V0.2-2026-12-30.md).

La especificación v0.2 se incorpora como entrada de requisitos del vertical, no como código Edge. Describe un gemelo simulado, checklist de pre-misión, perfiles P0/cabezal, contingencias, registro de misión y resultados de escenarios reportados. Declara expresamente que no es firmware, que no se ha cargado en una aeronave y que sus 38 reglas siguen propuestas sin ratificar.

### Estado de integración del código

- El ZIP `uavcor_mision_v0.2.zip` no estaba disponible entre los archivos accesibles durante esta actualización. No se ha importado código ni se ha asignado una ruta de implementación.
- El simulador externo es una referencia del promotor; no sustituye al código fuente ni a una reproducción local.
- Las métricas de las 10.000 misiones y las métricas de precisión/observación son resultados reportados, no reproducidos en este repositorio ni contrastados con una aeronave real.
- La integración de código queda BLOCKED hasta recibir el ZIP original, registrar SHA-256, revisar su contenido y dependencias, mapear sus 38 reglas y obtener revisión independiente.
- El Excel `UAVcor_registro_progreso_correcciones_v0.3.xlsx` tampoco estaba disponible para conciliación.

### Condiciones de aceptación antes de cualquier implementación

1. **Recepción y procedencia:** conservar el ZIP original, registrar SHA-256, tamaño, inventario de archivos y versión de herramienta; no ejecutar contenido no inspeccionado.
2. **Trazabilidad de las 38 reglas:** cada regla debe tener ID, condición de entrada, estado observable, acción prevista, condición de parada, responsable humano, evidencia y caso negativo.
3. **Comportamiento seguro:** la carga útil no puede alterar la autoridad del control de vuelo. Ninguna regla de contingencia ni actuación autónoma del paracaídas se considera aprobada por aparecer en la especificación.
4. **Personas y pérdida de enlace:** el riesgo reportado de una persona bajo la aeronave cuando no existe enlace debe figurar en el catálogo, con responsable, evaluación cualificada, mitigación y criterio de parada. No se considera mitigado por añadir un aviso o sensor sin ensayo.
5. **Paracaídas y altura:** la propia especificación informa que el paracaídas no protege por debajo de 25 m. Cualquier operación propuesta en esa zona permanece bloqueada hasta análisis de seguridad independiente y decisión operacional competente.
6. **Simulación reproducible:** fijar SHA del código, versiones, configuración, semillas, escenarios y definición de categorías; comprobar que los resultados son reproducibles y que las cuatro categorías reportadas son mutuamente excluyentes y exhaustivas.
7. **Revisión:** software, mecánica/seguridad y operación UAS requieren revisores competentes distintos del autor/proponente. Nadie puede autoaprobar.
8. **Hardware y campo:** sustituir supuestos por medidas trazables de la aeronave y sensores elegidos; la aceptación de simulador no autoriza carga de firmware, prueba de vuelo ni actividad de campo.

**Estado:** DOCUMENTED / INTAKE_PENDING / SIMULATION_ONLY. No IMPLEMENTED, TESTED ni VALIDATED por esta referencia. Ninguna capacidad, hito o gate cambia. No autoriza compra, fabricación, carga de firmware, vuelo, despliegue ni piloto.
