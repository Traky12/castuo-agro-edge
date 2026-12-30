# UAVcor — reglas de trabajo

**Documento:** v1.1 · 2026-12-22 · CASTÚO-SYSTEM  
**Ámbito:** reglas permanentes de la vertical UAVcor y de su primera implementación, SUBER UAV.  
**Estado:** propuesta documental. Su entrada en vigor requiere aceptación explícita del responsable.

Este documento no es el estado del proyecto ni su historial. Una regla escrita no demuestra que exista un mecanismo ni eleva la madurez de una capacidad.

## 0. Autoridad, jerarquía y fuentes

- Las reglas transversales de CASTÚO-SYSTEM prevalecen. Este documento puede añadir restricciones para UAVcor, nunca relajarlas.
- Ante contradicción con el estado maestro vigente, manda el estado maestro. Los resúmenes de continuidad y los documentos históricos no sustituyen esa fuente.
- El registro central de capacidades es la autoridad para madurez, evidencia, acceso y cobertura. Los informes derivados o generados no se editan manualmente.
- No se crea una taxonomía paralela de madurez, gates o evidencias. Se reutilizan las existentes y se documentan sus relaciones sin fusionarlas.
- La referencia CAP-OFFLINE-FIRST-001 aparece en documentación local, pero no consta en el registro central consultado a 2026-12-22. No se le atribuye madurez corporativa hasta que el responsable decida su alta y se regenere la evidencia derivada.
- Si una fuente obligatoria no existe en la rama activa, no se reconstruye de memoria ni se sustituye silenciosamente por una copia archivada: el trabajo que dependa de ella queda BLOCKED.
- Una rama archive, una exportación o un snapshot sirven para consulta histórica; no se presentan como estado vigente.

## 1. Identidad canónica

- **CASTÚO-SYSTEM** es la plataforma general.
- **UAVcor** es la vertical de inteligencia forestal basada en datos UAV.
- **SUBER UAV** es la primera implementación concreta de UAVcor.
- **CMAP** es una rama relacionada y no está fusionada.

Cuatro nombres, cuatro alcances distintos (ADR-048). No son intercambiables.

Fórmula breve permitida en conversación: «UAVcor es la capacidad; SUBER UAV es su primera implementación». No sustituye a la frase canónica completa.

La frase canónica se copia literalmente desde docs/IDENTIDAD_Y_ALCANCE.md §0. No se inventa, resume ni reconstruye. Si ese origen no está disponible en la rama activa, se bloquea la emisión externa que requiera la frase completa hasta recuperar su texto exacto.

No llamar producto comercial a SUBER UAV mientras no exista evidencia de producto, usuarios, operación y comercialización. No renombrar ni fusionar alcances por conveniencia de presentación.

## 2. Afirmaciones y madurez

Para describir un cambio se distinguen estos estados de trabajo:

| Estado | Criterio |
|---|---|
| PLAN | Diseñado o previsto; no implica código ni prueba. |
| IMPLEMENTED | Existe código o mecanismo identificable; no implica prueba satisfactoria. |
| TESTED | Ejecución reproducible sobre un SHA exacto, con entorno, resultado y log. |
| VALIDATED | Contraste adecuado con datos reales y método fijado previamente; se identifica revisor, alcance y limitaciones. |
| BLOCKED | Falta una dependencia, permiso, evidencia, responsable o criterio de aceptación. |

Estos rótulos no sustituyen el modelo corporativo N0–N6, el estado de evidencia, el nivel de acceso ni la cobertura. Cada dimensión conserva su propio campo. N4 respaldado por pruebas/CI no equivale a un piloto real; N5 exige piloto medido; N6 exige operación continua y observabilidad.

- Ninguna precisión, productividad, ahorro, eficacia, calidad, TRL o conformidad se presenta sin una referencia conocida, un método reproducible y evidencia del nivel declarado.
- Toda cifra incluye unidad, muestra, método, fecha, entorno, versión del sensor/modelo y limitaciones.
- El origen del dato es inmutable: real, simulado o histórico. Un valor etiquetado como real no demuestra por sí solo que proceda de una medición material.
- Una ejecución local se declara local y se vincula al SHA. No se presenta como CI.
- Un documento, issue, PR abierto, comentario o manifiesto no equivalen a implementación, ejecución, validación independiente ni aprobación.
- Si una capacidad no figura en el registro central, no se le atribuye madurez o estado corporativo. Se solicita su reconciliación por el procedimiento del registro; no se crea una entrada local paralela.
- No se reutiliza una cifra antigua sin comprobar su fuente, fecha, SHA, alcance y condiciones de reproducción.

## 3. Captura UAV y capacidades forestales

| Área | Regla permanente | Evidencia para avanzar |
|---|---|---|
| Misión | Registrar aeronave, sensor, payload, operador, piloto, fecha, zona, autorización de referencia, configuración y versiones de firmware y extractor. | Paquete de misión reproducible y revisión de procedencia. |
| Escalera de captura | Respetar P0 RGB → P1 RGB+RTK → P2 multiespectral → P3 LiDAR. No saltar un peldaño por preferencia tecnológica. | Descriptores utilizables y criterio de aceptación del peldaño anterior. |
| Georreferencia | Toda coordenada declara CRS, unidad, fuente, método y limitación. No confundir precisión nominal del equipo con error medido. | Contraste con referencia terrestre y tolerancia predeclarada. |
| Reidentificación | La correspondencia entre misiones es una propuesta calculada con método, versión, geometría, CRS y tolerancia fijados antes del contraste. No asigna por sí sola identidad definitiva a un pie. | Contraste ciego, métricas predefinidas y revisión humana de casos dudosos. |
| Multiespectral | Los indicadores sirven para priorizar inspecciones; no son diagnósticos ni decisiones fitosanitarias. | Datos de referencia independientes, protocolo ciego y umbral sellado antes del análisis. |
| LiDAR | Altura, copa, volumen o geometría son variables estimadas por un método y una versión concretos. No se presentan como existencias o crecimiento medidos sin contraste. | Comparación con mediciones terrestres, incertidumbre y repetibilidad documentadas. |
| CAP y cala | La CAP se mide en campo a 1,30 m. La cala es una medición terrestre de referencia. El calibre no se infiere desde el aire. | Protocolo versionado, unidad, instrumento, fecha, operador y dato de referencia. |
| Clase de calidad | La clase la decide la persona corchera conforme al procedimiento aplicable. La plataforma registra decisión, autoría y versión; no la asigna automáticamente. | Decisión humana y evidencia de la observación o cala relacionada. |
| Ranking | El ranking del sistema se congela y sella antes de cargar el ranking experto. Ningún ranking, asiento o resultado histórico se sobrescribe. | Prueba del orden de sellado, bloqueo de escritura prematura y registro append-only. |
| Trazabilidad | Conservar relaciones comprobadas entre pie, misión, campaña, observación, muestra, pila y lote. La relación puede ser muchos-a-muchos; no inventar un vínculo físico perdido. | Identificadores, eventos y evidencia de cada enlace; las relaciones inferidas se etiquetan como tales. |
| Integridad y exportación | Hash, firma, sello local y anclaje externo son controles distintos. La verificación del paquete debe poder ejecutarse fuera del sistema emisor. | Paquete reproducible, manifiesto, verificador independiente y evidencia de autoridad externa cuando se invoque. |
| Continuidad offline | Capturar sin red, persistir, reiniciar, recuperar, sincronizar y reconciliar son capacidades distintas. Diseñar una cola no demuestra una jornada offline. | Prueba reproducible sin red, tras reinicio y con reintentos, conflictos y recuperación. |

No se promueve una capacidad por el número de tablas, migraciones, pantallas o pruebas aisladas. Se promueve solo el alcance cubierto por la evidencia.

## 4. Medición, datos y reproducibilidad

- Conservar la procedencia original y separar captura, transformación, inferencia, revisión y decisión.
- Cada proceso identifica versiones de esquema, firmware, extractor, modelo y configuración.
- Registrar unidades, CRS, resolución, calibración disponible, condiciones ambientales, reloj, método y referencia de contraste.
- Los umbrales de aceptación se fijan antes de observar los datos con los que se evaluará la capacidad. Los cambios posteriores generan una nueva versión de protocolo y no reescriben el resultado anterior.
- Los contrastes de modelo se hacen a ciegas cuando el procedimiento lo requiera; no se ajusta el umbral para acomodar el resultado observado.
- Los datos sintéticos permanecen inequívocamente etiquetados. No se mezclan con datos reales ni se usan para producir claims de campo.
- La ausencia, degradación, desfase temporal, fallo de calibración o baja calidad de una medición se conserva como incidencia; no se elimina silenciosamente.
- Los datos densos se trasladan o retienen solo cuando el caso de uso lo exige. Por defecto se minimiza el intercambio y se conservan los descriptores necesarios, con vínculo verificable al original.

## 5. Decisión humana y uso de IA

El ciclo obligatorio es:

**condición → regla → propuesta → revisión → aprobación → ejecución humana → verificación**

- La IA y los modelos pueden generar indicadores, cálculos o propuestas. No pueden aprobar un gate, firmar una clase de calidad, ordenar un vuelo, actuar sobre un árbol, emitir una autorización ni ejecutar una intervención.
- Toda salida de modelo guarda identificador y versión del modelo, versión de entradas, origen del dato, hash de entrada/salida, parámetros y limitaciones.
- La propuesta y su revisión son eventos distintos. La decisión humana registra actor, fecha, motivo, evidencia y versión del protocolo.
- Quien propone no aprueba. El aprobador es una persona distinta; varios roles asignados a una misma identidad no crean una segunda persona ni permiten autoaprobación.
- Los ocho roles de aplicación se mantienen sin inventar otros: field_operator, agronomy_technician, quality_reviewer, logistics_commercial, operations_director, organization_admin, platform_admin y auditor. Estos roles no sustituyen la cualificación profesional del corchero, técnico forestal ni piloto UAS.
- La clase de calidad corresponde a la persona corchera. La decisión forestal, sanitaria, analítica, jurídica o de certificación corresponde a la persona competente en ese ámbito.
- Si no existe un segundo actor autorizado, la decisión queda BLOCKED.

## 6. Operación UAS y límites forestales

Antes de cualquier misión real deben estar identificados y revisados: titular y autorización de acceso; operador UAS; piloto y competencia aplicable; aeronave y configuración; categoría y escenario de operación; zona geográfica; evaluación de riesgos; observadores cuando procedan; restricciones de espacio aéreo; meteorología; entorno protegido; tratamiento de imágenes y plan de emergencia.

- La clase de aeronave, incluida C5 o C6, no constituye por sí sola autorización para volar. La operación concreta determina escenario, trámites y condiciones.
- No se vuela ni se captura en campo mientras falten permisos, responsables, criterios previos o controles de seguridad.
- Toda incidencia, cancelación, cambio de ruta o desviación se registra como evento.
- Fuera de alcance por diseño: corte físico, láser de potencia y cualquier actuación sobre el árbol. UAVcor observa, mide, organiza evidencia y propone inspecciones; no acciona ni interviene en el árbol.
- No se traslada una autorización de una parcela, aeronave, piloto, campaña u operación a otra sin comprobar su alcance.

## 7. Integridad, tiempo y cadena de custodia

- Toda corrección es un evento nuevo que referencia al anterior. No se actualizan ni eliminan asientos, resultados, rankings o aprobaciones.
- La cadena de hashes es por dispositivo cuando así lo defina el contrato; no se presenta como orden global de todos los dispositivos.
- La ingesta debe ser idempotente y controlar repetición, reintento, conflicto y replay sin duplicar efectos.
- Distinguir hora declarada por el dispositivo, hora de registro local, hora de recepción del servidor y sello temporal de tercero. Un reloj local no equivale a una autoridad temporal.
- El sello local puede bloquear una transición interna. No equivale a un anclaje RFC 3161 de una autoridad de tiempo.
- Un token autofirmado permite verificar una firma bajo una clave; no acredita confianza externa en quien firma.
- Una firma o un hash comprueban integridad o autenticidad técnica dentro de su política. No demuestran por sí solos verdad material, calibración, identidad física del árbol ni admisibilidad jurídica.
- No se usa blockchain ni un nodo propio como sustituto de controles, autoridad temporal o revisión jurídica.

## 8. Seguridad, privacidad y aislamiento

- Mínimo privilegio, denegación por defecto y aislamiento por organización en cada endpoint, consulta, exportación y referencia de objeto.
- Las identidades personales quedan fuera de las tablas append-only. owner_ref es una referencia seudonimizada; nunca un nombre, correo, documento o identificador personal embebido.
- Minimizar datos de titulares, trabajadores, terceros, matrículas, rostros y viviendas. Definir finalidad, acceso, retención y eliminación antes de recopilar o exportar.
- No se incluyen secretos, tokens, claves privadas, credenciales ni datos personales en código, muestras, issues, logs o paquetes.
- Una credencial que haya estado en Git se considera expuesta: revocar o rotar; borrar el fichero no sanea el historial.
- La exportación aplica control de acceso y minimización. Un paquete verificable no es automáticamente publicable.

## 9. CMAP y restricciones de evolución

- CMAP permanece separado. No se fusiona ni se reutiliza su modelo hasta cerrar las cinco dimensiones de docs/RECONCILIACION_CMAP.md mediante evidencia y decisión registrada.
- No construir UC-06 (análisis geoespacial) antes de G1, salvo decisión explícita, documentada y aprobada; no producir mapas sobre datos sintéticos como si fueran resultados forestales.
- No implementar Android todavía. No integrar Trazalia todavía. No usar blockchain.
- No permitir sobrescribir rankings. No cargar el ranking experto antes del sello del ranking del sistema.
- No se amplía el alcance de intervención sobre el árbol. Las decisiones de siembra, tratamiento, riego, descorche, retirada o certificación quedan fuera de ejecución automática por UAVcor.
- No se crean nuevas capacidades, entidades, migraciones o nombres para dar apariencia de avance. Primero se identifica el hueco, se comprueba que no existe ya y se aprueba su necesidad.

## 10. Método de cambio y verificación

Antes de tocar archivos, declarar: objetivo, repositorio, rama y SHA base; lista exacta de rutas; criterio de aceptación; responsable; aprobador distinto; dependencias; riesgos; pruebas; rollback; y archivos que no se modificarán.

- Leer solo las capas necesarias; no cargar el repositorio entero por defecto.
- Comprobar archivos, ramas y PR abiertos para evitar duplicidades.
- Diagnosticar causa raíz antes de parchear. Un job que termina en menos de cinco segundos se trata como incidencia de infraestructura hasta demostrar que ejecutó pasos reales.
- Trabajar en rama aislada. No modificar main, fusionar, desplegar, publicar ni activar automatizaciones sin autorización expresa y evidencia.
- Los PR con CI no disponible se mantienen en Draft. La revisión propia no sustituye la revisión independiente requerida.
- Una regla crítica debe tener mecanismo verificable: script, restricción en base de datos o prueba. Si el mecanismo no existe, la regla se marca PENDING_ENFORCEMENT; no se presenta como control implantado.
- No se declaran comandos ejecutados si no existen en la rama y ruta inspeccionadas. En el árbol de esta capacidad, los comandos comprobables son:

~~~bash
cd capabilities/suber-uav
python3 scripts/check_lexico.py .
python3 -m pytest
~~~

check_coherencia.py y empaquetar.py solo se invocan cuando esos archivos existan en la rama activa y se haya verificado su contrato. No se improvisan rutas ni resultados.

- Tras el cambio, actualizar el documento de continuidad vigente. Si no está presente en la rama activa, registrar BLOCKED y no crear un segundo estado maestro por iniciativa propia.
- No tocar README.md ni LICENSE como parte de una ampliación de reglas. Los cambios masivos de finales de línea quedan fuera del commit.
- Antes de exportar o hacer push, regenerar el manifiesto SHA-256 del alcance: rutas relativas, SHA por archivo, número de archivos y un solo agregado global. Excluir el manifiesto de su propio hash. Cualquier modificación posterior obliga a regenerarlo.

## 11. Comunicación y cierre de trabajo

- Toda comunicación externa separa hecho, declaración interna, propuesta, hipótesis y pendiente. Se enlaza la fuente y el SHA cuando sea técnicamente posible.
- No atribuir apoyo, validación, autorización, aval, titularidad ni acuerdo a una entidad o persona sin evidencia documental vigente y permiso de comunicación.
- No presentar una demo sintética como piloto, una revisión documental como auditoría independiente ni una firma técnica como certificación.
- Al terminar un trabajo informar: archivos y SHA afectados; cambios realizados; pruebas ejecutadas con entorno, commit y resultado; controles no ejecutados; riesgos residuales; decisiones tomadas; bloqueos; y siguiente acción con responsable y criterio de aceptación.
- Si la tarea solo produce documentación, declararla documental. No elevar por ello la madurez de la capacidad ni modificar el estado maestro.

## 12. Lectura por capas

Siempre, antes de iniciar una tarea UAVcor:

1. Este documento.
2. docs/ESTADO_UAVCOR_ACTUAL.md.
3. docs/CONTINUIDAD_UAVCOR.md.

Según el alcance: integridad → PROTOCOLO_INTEGRIDAD.md, ESPECIFICACION_C15.md; capacidades → CAPACIDADES.md, migraciones y pruebas de dominio; G1 → PREPARACION_G1.md, MARCO_REGULATORIO.md, MODELO_DATOS_SECTORIAL.md; negocio → IDENTIDAD_Y_ALCANCE.md, ACTIVOS_REUTILIZABLES.md, MODELO_NEGOCIO.md.

Si cualquiera de estas fuentes no existe en la rama activa, el trabajo dependiente de ella se marca BLOCKED hasta ubicar la fuente vigente o recibir una decisión explícita del responsable. Una copia de archivo no resuelve la ausencia.

---

**Regla final:** dato antes que afirmación; evidencia antes que promoción; decisión humana antes que ejecución; y ninguna capacidad se declara más madura que su prueba más fuerte.