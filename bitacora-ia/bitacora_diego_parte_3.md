# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 7 | 16/12/2026 | Diego Lagos | Revisar el estado de mis issues, programar la ventana gráfica por rol, comprobar la instalación desde un clon limpio y poner al día README, backlog, diagrama y matriz | #11, #12, #24, #33, #10, #32 | `73778af`, `249e35e` |

---

## Registros

### 7 · 16/12/2026 · Ventana gráfica, clon limpio y estado real del proyecto (parte 3)

| | |
|---|---|
| **Fecha** | 16/12/2026. |
| **Quién la usó** | Diego Lagos. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Revisar el repositorio y las issues para ver qué me faltaba. Después, hacer las partes pendientes sin subirlas, mostrarme cada una con las fuentes que usó y un resumen, para revisarlas antes de publicarlas desde mi cuenta. |
| **Qué entregó** | Un estado de cada issue mía. H10, H11 y H12 (#21, #22, #23) y las pruebas de seguridad de #32 ya estaban programadas y probadas por Matías; la ventana gráfica (#11, #12) era lo único de código pendiente. Programó la ventana: `inicio_sesion.py`, `ventana_principal.py`, `componentes.py` y las vistas por rol, todas sobre los servicios existentes. Agregó 8 pruebas en `tests/test_ventana.py` y las capturas 22 a 25. Comprobó la instalación desde un clon limpio siguiendo el README. Actualizó README, backlog, diagrama de clases y matriz de trazabilidad con el estado real. |
| **Qué se cambió o descartó, y por qué** | No se rehízo nada de lo que ya había programado Matías: solo se registró su resultado. La IA propuso dejar la ventana como opción (`--ventana`) y no como interfaz por defecto, porque la consola tiene todas las operaciones y la ventana solo las consultas; se acepta como propuesta y la decide Diego al revisar. Al revisar sus propias capturas, la IA corrigió dos problemas: la tabla salía blanca sobre el tema oscuro y las columnas del reporte quedaban fuera de la vista (se agregó una barra horizontal). Al grabar un recorrido de prueba aparecieron dos problemas más: el campo de contraseña se veía vacío porque la fuente no tenía el carácter `•` (se cambió por `*`, como la consola en Windows), y en el formulario de cuentas los nombres de los campos desaparecían al limpiarlo (se cambiaron por etiquetas fijas). La redacción de la evidencia del clon limpio se corrigió para no afirmar que Diego tecleó los comandos: se ejecutaron en su equipo, desde esta sesión. Pedí que no se subiera nada sin mi visto bueno. *Diego completa aquí lo que cambie al revisar.* |
| **Cómo se probó** | La suite completa se ejecutó dos veces: con Tkinter (Python 3.12) aprobó 82 de 82, y sin Tkinter (Python 3.14 del equipo, que no tiene el paquete `tk`) ejecutó 82, con 75 aprobadas y las 7 de la ventana omitidas. En una copia clonada desde GitHub (`df4f28f`): entorno virtual, `pip check` sin conflictos, compilación, `--configurar`, inicio y cierre de sesión por consola y 74 pruebas aprobadas; `git status` quedó vacío, así que `.env` y la base no entran al repositorio. Con los cambios aplicados a esa copia: `main.py --ventana` sin Tkinter muestra un aviso y termina con código 1, y con Tkinter abre la ventana. Las capturas se tomaron de la ventana real con datos ficticios en una base temporal. |
| **Issue o commit** | `73778af` (ventana, #11 y #12) y `249e35e` (README, backlog, diagrama y matriz, #24, #33 y #10). |

**Validación** (la marca Diego al revisar):

- [ ] Abrí la ventana en mi equipo (`python main.py --ventana`) e inicié sesión con los tres roles.
- [ ] Puedo explicar en la defensa cómo la ventana decide el menú (`secciones()`) y por qué el servicio vuelve a revisar el permiso.
- [ ] Revisé que el README y el backlog digan lo mismo que el código.
