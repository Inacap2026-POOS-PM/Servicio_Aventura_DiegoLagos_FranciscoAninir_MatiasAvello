# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 16 | 17/12/2026 | Francisco Aniñir | Revisar la documentación de la ampliación del 17/12 antes de subirla, compararla con GitHub y con el código, y corregir lo que no coincidía | #24, #25 | Los commits de la tabla del registro 16 |

---

## Registros

### 16 · 17/12/2026 · Revisión y corrección de la documentación del 17/12 (parte 3)

| | |
|---|---|
| **Fecha** | 17/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude, en la aplicación de Claude con un entorno de trabajo, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Revisar antes de subirlo el parche de textos del equipo con la ampliación del 17/12 (README, informe, backlog, trazabilidad y diagrama de clases): compararlo con lo que estaba en GitHub y con el código, corregir lo que no coincidiera y dejarlo listo para subir. |
| **Qué entregó** | Primero, la comparación: el parche aplicaba limpio sobre `de3b8c6`, aunque `main` había avanzado desde la base del parche (`59b7a00`). Después, una lista de diferencias entre los textos y el código, con sus correcciones (ver la tabla de commits). Por último, los archivos de cada commit en carpetas separadas, listos para subirlos desde la página web de GitHub, con una guía paso a paso. |
| **Qué se cambió o descartó, y por qué** | El parche se sube sin cambios en un commit aparte, con su autor como coautor (`Co-authored-by`); mi parte en ese commit fue revisarlo antes de subirlo. La IA encontró que la frase «cancelación total o parcial a menos de 48 horas» se podía leer como si la total también dependiera de las 48 horas. En `ServicioCancelaciones.cancelar()` la total siempre espera aprobación y la parcial solo cuando faltan menos de dos días, así que se reescribió. También se dejó escrito que las 48 horas se cuentan como dos días, porque la salida guarda solo la fecha de inicio. El parche actualizaba el párrafo de la ventana en cuatro archivos, pero le faltaban tres, que se alinearon. Como `98903f6` ya cambió el texto del menú de consola a «Gestionar solicitudes de cancelación», la tabla de menús del README se alineó con ese texto, y se agregó que, si la salida ya comenzó, administración solo puede rechazar la solicitud. Las correcciones las redactó la IA a partir de la comparación con el código; mi revisión antes de subirlas queda en la validación de abajo. El indicador de conexión (`de3b8c6`) tiene pruebas, pero todavía no está descrito en el README ni en el informe. Al revisar `202a9cd` (aviso de intentos en la ventana), la IA encontró que, al volver a abrir la aplicación, una cuenta que ya estaba bloqueada muestra «Acceso bloqueado temporalmente» al primer intento, mientras que un usuario inexistente muestra «Usuario o contraseña incorrectos». Así se puede saber qué cuentas existen, lo que contradice la justificación del informe. Ese código no se cambió en esta revisión y queda pendiente para el responsable de seguridad. |
| **Cómo se probó** | La IA aplicó los commits sobre una copia nueva de `main` cada vez que `main` avanzó: en `de3b8c6`, en `202a9cd` y en `98903f6`. Usó Linux con Python 3.12, Tk 8.6 y pantalla virtual (Xvfb): cada vez el proyecto compiló y pasaron todas las pruebas, ninguna omitida (114 en las dos primeras y 119 en la última). Sin pantalla se omiten 15, como dice el README. También comprobó que subir las carpetas deja los mismos archivos que esos commits. El caso de la cuenta bloqueada se comprobó con una prueba aparte, que no está en el repositorio: tras reiniciar, `segundos_bloqueo()` devolvió 300 para la cuenta real y 0 para el usuario inexistente. Cada reemplazo de texto se hizo con un script que se detiene si no encuentra la frase original, y se buscó que no quedara ninguna frase antigua. Falta que yo ejecute las pruebas en mi computador. |
| **Issue o commit** | Issues #24 y #25; los commits de la tabla siguiente. |

**Commits de esta revisión** (los subo yo; los identificadores se asignan al subirlos):

| Commit | Qué cambia | Mi parte |
|---|---|---|
| Actualizar README, backlog, trazabilidad, diagrama e informe con la ampliación del 17/12 (#8, #24, #25, #33) | Describe en cinco documentos lo que agregó la ampliación: clientes, comprobante TXT, Mis ventas, Mi perfil, actividad de vendedores y la regla de 48 horas. El diagrama de clases suma los filtros por destino y precio. El informe justifica por qué solo el personal tiene cuenta. | Lo revisé antes de subirlo; el texto es del parche del equipo |
| Corregir cifras de pruebas y la regla de 48 horas, y agregar RF26–RF31, RN09–RN13 y H17–H20 al informe (#24, #25) | La cifra de pruebas pasa de 100 a 119 (15 necesitan pantalla). Se aclara la regla de 48 horas. El informe suma RF26–RF31, RN09–RN13 y H17–H20, marcados como cambio de alcance sin aprobación docente. El README suma H17–H20 y la tabla de menús de consola usa el nombre actual de la opción. Se quitan frases que daban por pendiente una ejecución que ya existía y se alinean tres archivos que no estaban en el parche. | Lo pedí y revisé; lo redactó la IA |
| Agregar la bitácora IA de Francisco parte 3 con la revisión de los textos (#24) | Este registro y su fila en la bitácora consolidada. | Lo pedí y revisé; lo redactó la IA |

**Validación** (la marca Francisco al revisar):

- [ ] Leí los cambios antes de subirlos y reflejan lo que revisé.
- [ ] Ejecuté las pruebas en mi computador y pasaron.
- [ ] Puedo explicar en la defensa la regla de las 48 horas y por qué una solicitud pendiente no descuenta cupos.
