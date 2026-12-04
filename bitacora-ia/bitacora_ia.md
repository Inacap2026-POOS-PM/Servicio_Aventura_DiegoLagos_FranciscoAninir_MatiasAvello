# Bitácora IA

**TI3021 · Programación Orientada a Objeto Seguro · ES4 · Viajes Aventura** · Registro pedido por RNF12 y por la guía de la ES4.

**Equipo:** Diego Lagos · Matías Avello · Francisco Aniñir
**Herramienta:** Claude, modelo Claude Opus 5.5 (en Claude Code para los registros 1 y 2).
**Última actualización:** 04/12/2026

La guía permite usar IA, con tres condiciones: entender lo que entrega, validarlo y justificar qué se usó, qué se cambió y qué se descartó. Este archivo junta en uno solo todos los registros de IA del repositorio. Aquí se anota cada uso.

---

## Origen de esta versión

| Archivo | Quién lo subió | Fecha | Contenido |
|---|---|---|---|
| `docs/bitacora_ia.md` | Diego Lagos (commit `33aa496`, issue #10) | 03/12/2026 | Registros 1 y 2, lista de validación y plantilla |
| `bitacora_ia.md` (raíz) | Matías Avello (commit `f44832d`) | 03/12/2026 | Archivo vacío, sin registros |

El texto de los registros 1 y 2 se mantuvo como estaba. Se agregaron la evidencia en commits, el detalle de las observaciones de calidad, la lista de trabajo sin registro y un registro nuevo (3) por esta consolidación.

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 1 | 29/11/2026 | Diego Lagos | Generar los issues de la parte teórica | #1 a #10 | — (se publicaron como issues) |
| 2 | 03/12/2026 | Diego Lagos | Roles, backlog, carta Gantt, trazabilidad y README | #3, #4, #5, #10 | `dc1afe3`, `7a14ed6`, `bcd2d0f`, `33aa496` |
| 3 | 04/12/2026 | *(completar)* | Unir las bitácoras en un solo archivo | — | — |

---

## Registros

### 1 · 29/11/2026 · Issues de la parte teórica

| | |
|---|---|
| **Quién la usó** | Diego Lagos |
| **Qué se le pidió** | Diego pidió ayuda para generar los issues de la parte teórica. Le entregó como base la guía de la ES4 (`TI3021_U4_ES_GUIA.docx`), la presentación "El caso y el equipo" y las preguntas que se hicieron en clases (la entrevista al cliente, rol que asumió el docente). |
| **Qué entregó** | 10 issues (#1 a #10) con tareas, criterios de aceptación y un responsable, repartidos según los roles del equipo. |
| **Qué decidió el equipo** | El profesor no recibe tareas, porque no es parte del equipo. Por ahora solo se hace la parte teórica: los issues de código se dejaron para después. |
| **Resultado** | Issues publicados en GitHub con el hito "Parte teórica". |
| **Cómo se validó** | No quedó anotado en la bitácora original. *(completar)* |

### 2 · 03/12/2026 · Issues de Diego: #3, #4, #5 y #10

| | |
|---|---|
| **Quién la usó** | Diego Lagos |
| **Qué se le pidió** | Hacer los issues de Diego con la información de la guía y del informe base del equipo, en archivos `.md` para el repositorio. |
| **Qué entregó** | Roles (`docs/planificacion/roles.md`), Product Backlog con 16 historias y plan de sprints (`backlog_y_sprints.md`), carta Gantt en Mermaid con colores y líneas al estilo Excel (`carta_gantt.md`), matriz de trazabilidad con revisión del informe (`docs/trazabilidad_y_revision.md`) y el README actualizado. |
| **Qué corrigió Diego** | Las cuentas son para los **vendedores**, no para los clientes. El sistema vende **paquetes turísticos con guía y traslado**, no pasajes de bus. El Sprint 1 es la organización del equipo, que ya está en marcha. Los roles se mantienen, pero todos pueden trabajar en cualquier parte. La entrega es en `.md` y no se sube nada sin su revisión. Se actualizó la Gantt con la entrega del viernes 18/12 y las clases nuevas del 16/12 y el 17/12. Se pidió que la Gantt tuviera diseño de Excel: se probó una grilla de cuadros de colores, Diego la descartó y se volvió al diagrama de barras con colores y líneas de cuadrícula como en Excel. |
| **Qué se descartó** | La numeración vieja de RF del issue #4 se cambió por la del informe (RF01–RF25). El plan anterior, con persistencia en la C16, se cambió por el del equipo. Se descartó la versión de la Gantt con cuadros de colores. No se exportó la Gantt como imagen. |
| **Qué encontró la IA** | Seis inconsistencias en el informe base, como la carrera de la portada, nombres de casos de uso distintos al diagrama y el uso de "DAO" en vez de repositorios. Están en `docs/trazabilidad_y_revision.md` y se resumen abajo. |
| **Cómo se validó** | Regla de Diego: no se sube nada sin su revisión. La lista de validación del equipo (abajo) sigue sin marcar. |

**Evidencia en el repositorio.** Los cuatro commits cierran sus issues y llevan la marca `Co-Authored-By: Claude Opus 5.5`.

| Commit | Hora (03/12) | Issue | Archivos |
|---|---|---|---|
| `dc1afe3` | 21:42 | #3 | `docs/planificacion/roles.md` |
| `7a14ed6` | 21:52 | #4 | `docs/planificacion/backlog_y_sprints.md` |
| `bcd2d0f` | 22:02 | #5 | `docs/planificacion/carta_gantt.md` |
| `33aa496` | 22:13 | #10 | `docs/trazabilidad_y_revision.md`, `docs/bitacora_ia.md`, `README.md` |

**Las seis inconsistencias que encontró la IA**

| # | Dónde | Problema | Quién corrige |
|---|---|---|---|
| 1 | Portada del informe | Dice "Ingeniería Informática" en vez de **Analista Programador**, y falta el nombre del docente. | Diego |
| 2 | Informe 8.1 y diagrama 01 | Cuatro casos de uso tienen nombres distintos a los del diagrama. | Francisco |
| 3 | Informe 8.2 y Figura 4 | Habla de "DAO", `ConexionBD` y `ServicioAutenticacion`, pero el proyecto usa `Repositorio*`, `ConexionSQL` y `ServicioAcceso`. | Francisco |
| 4 | Clase `Salida` y tabla `salida` | La tabla tiene `entradas_clp` y la clase no. | Matías |
| 5 | Informe, sección 9 | Solo trae los roles; falta la planificación ágil (backlog, sprints y Gantt). | Diego |
| 6 | RF19 | Falta definir el indicador de movilización. | Diego |

**Validación del equipo** (la marca Diego al revisar):

- [ ] Leí cada documento y lo puedo explicar en la defensa.
- [ ] Las fechas de la Gantt coinciden con el calendario real.
- [ ] La Gantt se ve bien en GitHub o en mermaid.live.
- [ ] Los RF del backlog coinciden con el informe.
- [ ] El equipo aprobó el reparto de historias.

### 3 · 04/12/2026 · Bitácora IA en un solo archivo

| | |
|---|---|
| **Quién la usó** | *(completar: integrante)* |
| **Qué se le pidió** | Leer las bitácoras de IA del repositorio y juntarlas en un solo archivo. |
| **Qué entregó** | Este archivo. Revisó `docs/bitacora_ia.md`, el `bitacora_ia.md` de la raíz y el historial de commits para respaldar cada registro. |
| **Qué se cambió o descartó** | No se cambió el texto de los registros 1 y 2. Se agregaron el resumen, la evidencia en commits, el detalle de las seis observaciones y la lista de trabajo sin registro. No se inventaron usos de IA: donde falta información quedó como *(completar)*. |
| **Cómo se probó** | Cada registro se comparó con los commits del repositorio: autor, fecha, archivos y marca `Co-Authored-By`. |

---

## Trabajo sin registro de IA

Estos commits no tienen registro en la bitácora ni la marca de coautoría de IA. RNF12 pide anotar cada uso: si en alguno se usó IA, se agrega un registro con la plantilla; si no, se marca "No".

| Integrante | Fecha | Commits | Trabajo | ¿Se usó IA? |
|---|---|---|---|---|
| Matías Avello | 28/11 | `02b3f4f`, `ab30c3f` | Estructura de carpetas y archivos del proyecto (aún vacíos) | ☐ Sí ☐ No |
| Francisco Aniñir (usuario "Thierry") | 03/12 | `83b4daf`, `9541e04` | Diagramas en Mermaid y su actualización según el informe integrado | ☐ Sí ☐ No |
| Francisco Aniñir (usuario "Thierry") | 03/12 | `ecef1fb` | Explicación del cálculo del precio (RN02) en el BPMN 03 | ☐ Sí ☐ No |

## Pendientes

- [ ] Confirmar si las entradas a los sitios turísticos van en el precio del paquete o se pagan aparte. *Nota:* el commit `ecef1fb` (Francisco, 03/12) ya deja escrito en el BPMN 03 que el precio incluye las entradas de todos los destinos, según RN02. Si el equipo lo aprueba, este punto se cierra.
- [ ] Confirmar en la C16 (04/12) a los responsables del backlog.
- [ ] Preguntar al docente el significado del indicador de movilización de RF19 (observación 6).
- [ ] Completar quién usó la IA en el registro 3 y cómo se validó el registro 1.
- [ ] Marcar la tabla "Trabajo sin registro de IA".
- [ ] Dejar este archivo como `docs/bitacora_ia.md` (el README apunta ahí) y borrar el `bitacora_ia.md` vacío de la raíz.

---

## Plantilla para el próximo uso

| | |
|---|---|
| **Fecha** | |
| **Quién la usó** | |
| **Herramienta y modelo** | |
| **Qué se le pidió** | |
| **Qué entregó** | |
| **Qué se cambió o descartó, y por qué** | |
| **Cómo se probó** | |
| **Issue o commit** | |
