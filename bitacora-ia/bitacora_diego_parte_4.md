# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 8 | 17/12/2026 | Diego Lagos | Aplicar el diseño negro con naranjo a la ventana gráfica y completar lo que quedaba del acuerdo de mejoras | #11, #12, #22, #23, #32, #33, #34, #35 | `98f2d27`, `bca613c`, `a61b5bc`, `f323cdf`, `60e34ac`, `185a648`, `978b09b`, `4ed21bb`, `c51333a` |

---

## Registros

### 8 · 17/12/2026 · Diseño de la ventana y ampliación del acuerdo de mejoras (parte 4)

| | |
|---|---|
| **Fecha** | 17/12/2026. |
| **Quién la usó** | Diego Lagos. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Recuperar la prueba del diseño C (negro con naranjo) hecha en una conversación anterior, aplicarlo a la ventana real porque el diseño azul por defecto no nos gustó, revisar el documento de mejoras acordadas, cerrar las issues terminadas y, como Matías y Francisco no podían, hacer lo que quedaba. |
| **Qué entregó** | `prueba_ventana_c.py` como archivo aparte (`8e0dbe9`). Después, el diseño aplicado a la ventana que abre `main.py` (`98f2d27`): colores en `presentacion/tema.py`, inicio de sesión en tarjeta, inicio con mosaicos por rol y tablas con filas alternadas. Las vistas y formularios no se reprogramaron: toman los colores del tema. Una tabla de lo hecho y lo pendiente del acuerdo. Después, por bloques con sus pruebas: Clientes, comprobante TXT y Mi perfil (#35), regla de 48 horas (#22), Mis ventas y actividad por vendedor (#23), filtros por destino y precio (#12), estados derivados de las salidas (#34) y la documentación de RF26–RF31, RN09–RN13 y H17–H20. Al final, correcciones de texto para que los documentos describan la ampliación, el indicador de conexión y la regla de 48 horas, y el arreglo del aviso de bloqueo que encontró Francisco: al reabrir la aplicación, una cuenta bloqueada mostraba la cuenta regresiva y un usuario inexistente no, lo que revelaba qué cuentas existen. Por último, la validación de la ventana con los tres roles, que encontró que el inicio del superadministrador no cabía en el alto inicial de 680 px; se corrigió con 5 columnas. Para la entrega: introducción, objetivos, orden del trabajo y conclusiones en el informe, los 10 diagramas como imágenes, capturas del diseño final y el informe en Word y PDF generado desde el Markdown con pandoc y LibreOffice. La revisión del registro de reuniones que preparó Matías: se sumaron las sesiones del 27/11, 16/12 y 17/12 desde las bitácoras y se corrigieron sus enlaces. |
| **Qué se cambió o descartó, y por qué** | La IA volvió a mostrar la contraseña con `•`; se corrigió a `*`, como se decidió el 16/12. El diseño no cambió ninguna regla ni servicio. Al probar, la IA encontró que pasaba el RUT sin guion a los servicios y que el comprobante mostraba la hora UTC como local; se corrigieron. Transporte por salida y guías ampliadas quedan como trabajo futuro: cambian tablas que también están en Supabase. El orden del trabajo y sus fechas se tomaron del backlog, la carta Gantt y las revisiones del docente, sin agregar reuniones ni datos que no estén registrados. |
| **Cómo se probó** | Suite completa tras cada bloque en el equipo de Diego (CachyOS, Python 3.14, Tk 8.6): de 85 a 100 pruebas, todas aprobadas (104 s en `185a648`) y 120 de 120 tras el arreglo del aviso (123 s en `4ed21bb`); la prueba nueva falló antes del arreglo. Ventana real con los tres roles y datos ficticios: 45 comprobaciones correctas; tras corregir el inicio, 120 de 120 (`c51333a`). Se revisaron las 30 páginas del PDF del informe; se corrigieron el índice vacío y el ancho de las columnas de las tablas. Capturas de la ventana real con datos ficticios en una base temporal. Diego cronometró la primera reserva desde un clon nuevo de `cd604a6` (#27): 11 min 30 s; la IA sacó los tiempos del historial de la terminal y de la base local, y redactó el resultado. Para H14, la IA escribió un script que vende con red, sin red y al reconectar usando los servicios de la consola; Diego lo ejecutó con su proyecto de Supabase: 12 de 12 comprobaciones. La vinculación falló primero (403) porque el SQL 06 seguía comentado. |
| **Issue o commit** | `8e0dbe9`, `98f2d27`, `32ba46c`, `bca613c`, `a61b5bc`, `f323cdf`, `60e34ac`, `185a648`, `978b09b`, `4ed21bb`, `c51333a` y los commits de textos que los acompañan. |

**Validación** (la marca Diego al revisar):

- [ ] Abrí la ventana con `.venv/bin/python main.py` e inicié sesión con los tres roles.
- [ ] Puedo explicar en la defensa por qué los colores están en un solo archivo (`tema.py`).
- [ ] Puedo explicar la regla de las 48 horas y por qué el comprobante no muestra el RUT.
