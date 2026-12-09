# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 6 | 09/12/2026 | Diego Lagos | Revisar el avance del repositorio, simular el plan hasta la entrega, actualizar la carta Gantt y crear los issues de código | #5 (cerrada), #10 (nuevas: #11 a #26) | [bb69f40](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bb69f40) |

---

## Registros

### 6 · 09/12/2026 · Revisión del avance, carta Gantt e issues de código (parte 2)

| | |
|---|---|
| **Fecha** | 09/12/2026. |
| **Quién la usó** | Diego Lagos. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Revisar todo el repositorio: qué me falta a mí y qué les falta a mis compañeros que yo necesite después. Simular qué debería estar listo para la revisión del viernes 11/12 y lo que queda hasta la entrega del viernes 18/12, con las clases nuevas del miércoles 16/12 y el jueves 17/12. Con eso, corregir la carta Gantt y crear los issues de lo que falta en el código. |
| **Qué entregó** | Un estado de cada issue (#1 a #10) contrastando los comentarios del docente del 04/12 con los archivos del repositorio. Una revisión del código de H01–H03, que ya está hecho, y de los archivos que siguen vacíos. Una simulación día a día hasta el 18/12 con la meta de la C17. La carta Gantt y su tabla actualizadas al nuevo calendario. 16 issues de código (#11 a #26) basados en las historias H04–H16 del backlog, con dos hitos nuevos: revisión del 11/12 y entrega del 18/12. |
| **Qué se cambió o descartó, y por qué** | La IA propuso cerrar #1 y #4 y dar las correcciones por terminadas el 10/12. Lo cambié: las correcciones siguen abiertas hasta terminar todo el trabajo, y la trazabilidad (#10) se actualiza al final, cuando todo lo relacionado esté terminado. También propuso pasarle parte de mi carga a Matías (H11). Lo descarté: los issues son una referencia y, si alguien necesita ayuda, la pide. El archivo antiguo de issues de código (29/11) se descartó porque H01–H03 ya estaban hechas y no coincidía con el backlog. Pedí que no se modificara ningún issue antiguo, solo que se subieran los nuevos. Aclaré que las cuentas son solo para el personal de la agencia (vendedores, administradores y superadministrador), no para los clientes que compran, y que Supabase es opcional (solo si da el tiempo) mientras SQLite es obligatorio. La issue #5 solo pedía corregir las fechas, así que se cerró después de subir la carta Gantt nueva. |
| **Cómo se probó** | El código de H01–H03 se ejecutó en una copia aparte, en un entorno virtual: se creó el superadministrador, se inició sesión y se creó un vendedor sin errores. Los issues se simularon antes de publicarlos para revisar los responsables y los hitos. Después de publicarlos se comprobó que los issues #1 a #10 conservaban su fecha de última modificación, o sea, que no se tocaron. La carta Gantt no se pudo dibujar en el equipo; queda revisar que GitHub la muestre bien. Se detectó que al equipo le falta el paquete `tk` del sistema para ejecutar la interfaz con CustomTkinter (H13). |
| **Issue o commit** | Carta Gantt y backlog en el commit [bb69f40](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bb69f40) (#5). Issues nuevas #11 a #26. |

**Validación** (la marca Diego al revisar):

- [ ] La carta Gantt se ve bien en GitHub.
- [ ] Puedo explicar la simulación y las dependencias entre historias en la defensa.
- [ ] Cada compañero revisó sus issues nuevos.
