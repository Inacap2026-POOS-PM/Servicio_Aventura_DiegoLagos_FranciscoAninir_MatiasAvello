# Carta Gantt del proyecto

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

La ES4 dura **4 semanas**, de la semana 15 a la 18. Calendario actualizado según la revisión docente del 04/12:

- **C15** vie 27/11 y **C16** vie 04/12.
- **C17 · vie 11/12:** sesión de trabajo y **revisión de avance** (no hay defensas).
- **Última semana:** clases el **miércoles 16/12**, el **jueves 17/12** y el **viernes 18/12**.
- **Viernes 18/12:** defensas individuales y entrega del informe y el código en el AAI, hasta las 23:00.

La [planificación de los sprints](backlog_y_sprints.md) reúne las historias H01–H16. El gráfico conserva las fechas planificadas y la tabla recoge el avance comprobable al 17/12/2026 en [`5f6dc7a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/5f6dc7ab4a6f382b09522b81682d8f4f78d8ae21). Las fechas reales de integración se indican cuando difieren del plan. Los resultados de las reuniones se registran en el backlog.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "Calibri, Carlito, Arial, sans-serif", "titleColor": "#000000", "sectionBkgColor": "#DDEBF7", "altSectionBkgColor": "#FFFFFF", "sectionBkgColor2": "#DDEBF7", "gridColor": "#BFBFBF", "taskBkgColor": "#9BC2E6", "taskBorderColor": "#2F75B5", "taskTextColor": "#000000", "taskTextDarkColor": "#000000", "taskTextOutsideColor": "#000000", "activeTaskBkgColor": "#FFE699", "activeTaskBorderColor": "#BF8F00", "doneTaskBkgColor": "#A9D08E", "doneTaskBorderColor": "#548235", "critBkgColor": "#F8696B", "critBorderColor": "#C00000"}, "themeCSS": ".section { stroke: #BFBFBF; stroke-width: 1px; opacity: 0.7; } .grid .tick line { stroke: #BFBFBF; opacity: 1; } .grid .tick text { fill: #000000; }", "gantt": {"barHeight": 22, "barGap": 6, "fontSize": 12, "sectionFontSize": 13, "leftPadding": 80, "topAxis": true}}}%%
gantt
    title Viajes Aventura · ES4
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    tickInterval 1day
    inclusiveEndDates
    todayMarker off

    section Sprint 1
    Seguimiento en línea 28/11 :milestone, r1, 2026-11-28, 0d
    C15 · guía y entrevista                       :milestone, m15, 2026-11-27, 0d
    Requerimientos (Francisco y Matías)           :done, req, 2026-11-27, 2026-12-02
    Roles del equipo (Diego)                      :done, rol, 2026-11-27, 2026-12-03
    Modelado UML y BPMN (Francisco y Matías)      :done, mod, 2026-11-30, 2026-12-03
    Backlog, sprints y Gantt (Diego)              :done, bkl, 2026-12-02, 2026-12-03

    section Sprint 2
    Seguimiento en línea 05/12 :milestone, r2, 2026-12-05, 0d
    C16 · revisión de la parte teórica            :milestone, m16, 2026-12-04, 0d
    H01-H03 Base SQLite y acceso seguro (Matías)  :done, acc, 2026-12-04, 2026-12-06
    Correcciones docentes hasta terminar (Diego y Francisco) :active, cor, 2026-12-09, 2026-12-17
    H13 Acceso y menú por rol (Diego)      :done, gui, 2026-12-09, 2026-12-10
    H04 Destinos (Matías)                      :done, des, 2026-12-09, 2026-12-10
    H09 Registro de clientes (Matías)             :done, cli, 2026-12-09, 2026-12-10

    section Cierre
    Seguimiento en línea 12/12 :milestone, r3, 2026-12-12, 0d
    C17 · revisión de avance                      :milestone, m17, 2026-12-11, 0d
    H05-H07 Guías y catálogo (Matías y Francisco) :done, cat, 2026-12-11, 2026-12-13
    H09 Reserva con pago (Matías)                 :done, res, 2026-12-11, 2026-12-14
    H13 Vistas y menús (Diego y Matías)                    :active, vis, 2026-12-11, 2026-12-15
    Informe Técnico Grupal (todos)                :crit, inf, 2026-12-12, 2026-12-17
    H08 Salidas para vender (Francisco)           :done, ven, 2026-12-14, 2026-12-15
    H10 Búsqueda e historial (Diego)              :done, his, 2026-12-14, 2026-12-15
    H11 Cancelaciones y devoluciones (Diego)      :done, can, 2026-12-15, 2026-12-16
    H14 Sincronización vinculada (Matías)         :done, sin, 2026-12-15, 2026-12-17
    Clase mié 16/12 · integración                 :milestone, c16b, 2026-12-16, 0d
    H16 Reutilización y filtros (Francisco)          :done, reu, 2026-12-16, 2026-12-16
    H12 Reportes (Diego)                          :done, rep, 2026-12-16, 2026-12-17
    H15 Pruebas de aceptación y README (todos)    :crit, pru, 2026-12-16, 2026-12-17
    Trazabilidad y revisión de calidad (Diego)    :crit, tra, 2026-12-17, 2026-12-17
    Clase jue 17/12 · ensayo de defensas          :milestone, c17b, 2026-12-17, 0d
    Revisión final y entrega (Diego)              :crit, rfin, 2026-12-18, 2026-12-18
    Vie 18/12 · defensas y entrega AAI hasta 23 h :milestone, m18, 2026-12-18, 0d
```

**Colores (como en Excel):** verde = hecho · amarillo = en curso · azul = por hacer · rojo = ruta crítica (si se atrasa, se atrasa la defensa o la entrega) · rombo = clase o entrega.

Cada sprint parte con una clase y termina justo antes de la siguiente.

## Actividades, responsables y dependencias

| Actividad | Responsable | Inicio | Término | Depende de | Estado |
|---|---|---|---|---|---|
| Requerimientos RF, RNF y RN | Francisco y Matías | 27/11 | 02/12 | Guía y entrevista (C15) | Hecho |
| Roles del equipo | Diego | 27/11 | 03/12 | — | Hecho |
| Modelado: casos de uso, BPMN, clases y modelo relacional | Francisco y Matías | 30/11 | 03/12 | Requerimientos | Hecho |
| Product Backlog, plan de sprints y carta Gantt | Diego | 02/12 | 03/12 | Requerimientos | Hecho |
| **Hito C16:** revisión de la parte teórica | Todos | 04/12 | 04/12 | Sprint 1 | Hecho |
| H01–H03 Base SQLite, cuentas y login con bcrypt | Matías | 04/12 | 06/12 | Modelo relacional | Hecho (commit `7e8f44a`) |
| Correcciones docentes: #4 (Diego), #1, #6 y #8 (Francisco) | Diego y Francisco | 09/12 | 17/12 | Revisión del 04/12 | En curso; ver estados en el backlog |
| H13 Acceso y menú por rol | Diego | 09/12 | 10/12 | H03 | Integrado el 16/12. La ventana es la opción predeterminada desde `4b05fd2`. |
| H04 Destinos | Matías | 09/12 | 10/12 | H01 | Hecho |
| H09 Registro de clientes (RUT validado y cifrado) | Matías | 09/12 | 10/12 | H01 | Hecho en modo local (#19 y #20) |
| **Hito C17:** sesión de trabajo y revisión de avance | Todos | 11/12 | 11/12 | Sprint 2 | — |
| H05–H07 Guías, paquetes, salidas y precio | Matías (guías) y Francisco (agenda y paquetes) | 11/12 | 13/12 | H04 | Implementados. Francisco revisó el alta de guías y los menús el 16/12 (#14, #30 y #31). |
| H09 Confirmar reserva con pago completo | Matías | 11/12 | 14/12 | H06–H07 y registro de clientes | Hecho en modo local (#19 y #20) |
| H13 Vistas de administrador, vendedor y superadministrador | Diego (ventana) y Matías (menús de consola) | 11/12 | 15/12 | H03 | Parcial. Acceso, cuentas, consultas, reportes y resolución local de solicitudes en ventana. Ventas y edición de catálogo en consola. |
| Informe Técnico Grupal | Diego (todos aportan) | 12/12 | 17/12 | Parte teórica corregida | [Borrador en revisión](../../Informe/README.md) |
| H08 Salidas vigentes con cupos para vender | Francisco | 14/12 | 15/12 | H06–H07 | Oferta vigente disponible por consola y ventana. |
| H10 Búsqueda e historial de reservas | Diego | 14/12 | 15/12 | H09 | Búsqueda e historial implementados. Los filtros completos se usan por consola. |
| H11 Modificación, cancelaciones y devoluciones | Diego | 15/12 | 16/12 | H09 | Implementada en modo local. La versión vinculada excluye modificaciones y cancelaciones. |
| H14 Solicitud pendiente y confirmación en Supabase (**Debería**) | Matías | 15/12 | 17/12 | H09 | Implementada en modo vinculado. [Evidencias de #26](../evidencias/README.md). |
| **Hito:** clase del miércoles · integración en la interfaz | Todos | 16/12 | 16/12 | — | — |
| H16 Reutilizar recorrido y filtros | Francisco | 16/12 | 16/12 | H06 | Implementados en consola. Se conserva el recorrido anterior. |
| H12 Reportes por período | Diego | 16/12 | 17/12 | H09 y H11 | Implementados por período con información de SQLite. |
| H15 Pruebas de aceptación y README de ejecución | Todos | 16/12 | 17/12 | Historias terminadas | Parcial. Pendientes la venta cronometrada, la verificación del último cambio y el ensayo. |
| Trazabilidad y revisión de calidad (#10) | Diego | 17/12 | 17/12 | Correcciones, historias y pruebas terminadas | Matriz actualizada, revisión final pendiente |
| **Hito:** clase del jueves · ensayo de defensas | Todos | 17/12 | 17/12 | Pruebas | — |
| Revisión final del informe y del código, y subida al AAI | Diego | 18/12 | 18/12 (hasta las 23:00) | Informe y pruebas | Por hacer |
| **Hito:** clase del viernes · defensas individuales y entrega | Todos | 18/12 | 18/12 | Todo lo anterior | — |

## Meta original para la C17 (viernes 11/12)

Metas previstas para el 11/12. El estado posterior figura en la tabla de seguimiento.

1. **Correcciones docentes en avance:** la carta Gantt (#5) ya está al nuevo calendario y cerrada. El backlog separa correcciones cerradas y abiertas. La matriz de trazabilidad (#10) se revisa con cada cambio y se contrasta con el informe al cierre.
2. **Acceso seguro (Matías, hecho):** cuenta inicial, login con bcrypt, bloqueo al tercer fallo y gestión de cuentas.
3. **Acceso gráfico (Diego)**. El 16/12 se integró el inicio de sesión con `ServicioAcceso`. El 17/12 se incorporó el arranque gráfico por defecto y se conservó `--consola` para el flujo completo de venta.
4. **Destinos (Matías):** registrar, modificar, retirar y listar destinos guardados en SQLite.
5. **Clientes (Matías):** registrar un cliente con RUT validado y datos cifrados.

**Revisión de alcance del 17/12.** La regla original condicionaba H14 y RF17 al avance de H09. La venta local está implementada. La sincronización y los filtros se mantienen con prioridad «Debería». El estado de pruebas está en el [README](../../README.md#pruebas-del-sistema).

## Cómo actualizarla

1. Edita las fechas del bloque `mermaid` y de la tabla. Cambia `active` por `done` cuando una actividad termine.
2. Para verla antes de subirla, pega el bloque en <https://mermaid.live>. Desde ahí también se exporta como PNG o SVG si el informe necesita la imagen.
3. Haz commit y push: GitHub la dibuja sola.