# Roles y responsabilidades del equipo

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

El equipo trabaja con un enfoque ágil. Cada integrante tiene roles asignados, pero **los tres programan, revisan y documentan**, y cualquiera puede trabajar en cualquier parte del proyecto. El rol indica quién responde por un tema, no quién lo hace solo. **Los tres hacen la defensa individual**, así que cada uno debe entender la solución completa.

## Integrantes y roles

| Integrante | Usuario GitHub | Roles |
|---|---|---|
| Diego Lagos | `diegolagoslagos5-ctrl` | Líder de proyecto · Responsable de calidad |
| Matías Avello | `K1ngScode` | Responsable de seguridad · Responsable de datos |
| Francisco Aniñir | `franciscosan75223-sys` | Responsable de datos · Responsable de calidad |

## De qué se hace cargo cada rol

| Rol | Se hace cargo de | No significa que… |
|---|---|---|
| **Líder de proyecto** | Plazos, reparto de tareas y comunicación del equipo. | Decida solo: los acuerdos se toman en equipo. |
| **Responsable de datos** | Modelo de datos, base de datos (SQLite y Supabase) y repositorios. | Sea el único que escribe SQL. |
| **Responsable de seguridad** | Hash de contraseñas con bcrypt y sal, manejo de secretos (`.env`), validación de datos, consultas parametrizadas y cifrado de datos personales. | Los demás no revisen seguridad: todos la revisan. |
| **Responsable de calidad** | Que el sistema corra, que se pruebe y que se documente (README, pruebas de aceptación, registro del uso de IA). | Sea quien arregla todo al final. |

## Equivalencia con los roles de Scrum

El equipo no usó los nombres de Scrum, pero sus responsabilidades se cubrieron así:

| Rol de Scrum | Quién lo cumplió | Cómo se notó en el proyecto |
|---|---|---|
| **Product Owner** | El docente, Nilson Guerra, en representación de la agencia | Presentó el caso y la entrevista del cliente (27/11), aprobó el backlog el 11/12 y fijó prioridades: Supabase como «Debería» (04/12) y búsqueda, cancelación y menú por rol primero (#33, 14/12). |
| **Scrum Master** | Diego, como líder de proyecto | Mantuvo el backlog, la carta Gantt y las issues, coordinó las sesiones de seguimiento y llevó las dudas del equipo al docente. |
| **Equipo de desarrollo** | Diego, Matías y Francisco | Los tres programaron, probaron y documentaron sus historias, y revisaron el trabajo de los otros. |

## Tareas del líder de proyecto (según la guía de la ES4)

1. **Coordinar las actividades del equipo:** mantener el Product Backlog y la carta Gantt al día, y repartir los issues.
2. **Gestionar reuniones de seguimiento:** las reuniones fueron las clases de cada semana, donde el docente revisó el avance y el equipo se repartió sus observaciones. Cada sesión queda en el [registro de reuniones](registro_reuniones.md).
3. **Supervisar el cumplimiento de tareas:** revisar el avance de cada issue y avisar cuando algo se atrasa respecto de la [carta Gantt](carta_gantt.md).
4. **Mantener la comunicación con el docente:** llevar las dudas del equipo a la clase. Por ejemplo, el significado del indicador de movilización de RF19.

## Revisión cruzada

La revisión de cambios importantes se distribuye entre los integrantes. La tabla recoge el reparto previsto al inicio del proyecto.

| Quién revisa | Qué revisa |
|---|---|
| Diego | La seguridad de Matías: login, hash, `.env` y cifrado |
| Matías | Las consultas y repositorios de Francisco |
| Francisco | La interfaz y las pruebas de Diego |

### Aportes y revisiones documentadas al 17/12/2026

| Trabajo | Implementación o coordinación | Evidencia de revisión |
|---|---|---|
| H04 · Destinos | Matías, [`732dd24`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/732dd24) | Nilson verificó los criterios y cerró [#13](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/13). |
| H05 · Guías y agenda | Matías implementó el registro y listado. Francisco tiene a cargo la agenda y la revisión. | Francisco confirmó la decisión de implementar RF09 y la protección de los datos en [#14](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/14#issuecomment-7785234045) y [#31](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/31#issuecomment-7785245440). |
| H13 · Menús de catálogo en consola | Matías implementó los menús. Diego coordina las vistas gráficas. | Francisco revisó la selección de salidas, el precio y los permisos en [#30](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/30#issuecomment-7785240783). |
| UML y clases | Francisco mantiene el diagrama y Matías trabaja en la correspondencia con el código. | Francisco dejó la revisión cruzada en [#8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/8#issuecomment-7785225566) y en [`693d113`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/693d113). |
| Seguridad | Diego tiene a cargo [#32](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/32). Matías revisa las pruebas. | Pendiente de dejar constancia de la revisión de Matías. |

### Ensayo de defensa

Según [#29](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/29), cada integrante tiene tres minutos con el archivo abierto. Diego explica el bloqueo tras el tercer fallo, Francisco explica qué ocurre cuando dos ventas compiten por el último cupo y Matías explica la validación y persistencia de un destino. Para cumplir también la revisión de código ajeno, cada uno debe identificar una parte aportada por otro integrante. Al terminar, se registran en la issue las preguntas que faltó responder y cómo se resolvieron.

## Cómo se trabaja en GitHub

- Cada tarea es un **issue** con responsable y etiqueta del criterio (4.1.1 a 4.1.5).
- El commit que cierra una tarea menciona su issue (por ejemplo, `Carta Gantt del proyecto (#5)`).
- Si alguien usa IA para una parte, lo anota en el registro de uso de IA (RNF12): qué se pidió, qué se cambió y cómo se probó.