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

## Tareas del líder de proyecto (según la guía de la ES4)

1. **Coordinar las actividades del equipo:** mantener el Product Backlog y la carta Gantt al día, y repartir los issues.
2. **Gestionar reuniones de seguimiento:** al menos una por semana, distinguiendo el trabajo interno de las revisiones de clase y registrar cada una en [backlog_y_sprints.md](backlog_y_sprints.md#reuniones-de-seguimiento).
3. **Supervisar el cumplimiento de tareas:** revisar el avance de cada issue y avisar cuando algo se atrasa respecto de la [carta Gantt](carta_gantt.md).
4. **Mantener la comunicación con el docente:** llevar las dudas del equipo a la clase. Por ejemplo, el significado del indicador de movilización de RF19.

## Revisión cruzada

Ningún cambio importante entra a `main` sin que otro integrante lo haya revisado.

| Quién revisa | Qué revisa |
|---|---|
| Diego | La seguridad de Matías: login, hash, `.env` y cifrado |
| Matías | Las consultas y repositorios de Francisco |
| Francisco | La interfaz y las pruebas de Diego |

> La tabla indica el reparto de revisión previsto. Falta confirmar los acuerdos individuales. Para el ensayo de #29, Diego explica el bloqueo, Francisco la disputa del último cupo y Matías la validación y persistencia de destinos. Registrar el ensayo después de realizarlo.

## Cómo se trabaja en GitHub

- Cada tarea es un **issue** con responsable y etiqueta del criterio (4.1.1 a 4.1.5).
- El commit que cierra una tarea menciona su issue (por ejemplo, `Carta Gantt del proyecto (#5)`).
- Si alguien usa IA para una parte, lo anota en el registro de uso de IA (RNF12): qué se pidió, qué se cambió y cómo se probó.