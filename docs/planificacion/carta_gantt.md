# Carta Gantt del proyecto

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

La ES4 dura **4 semanas**, de la semana 15 a la 18. Las clases son los viernes: C15 el 27/11, C16 el 04/12 y C17 el 11/12. En la última semana se agregaron clases el **miércoles 16/12** y el **jueves 17/12**, además del viernes 18/12. La entrega del informe es el **viernes 18/12** en el AAI, hasta las 23:00.
Los sprints y las historias (H01–H16) están en [backlog_y_sprints.md](backlog_y_sprints.md).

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
    C15 · guía y entrevista                   :milestone, m15, 2026-11-27, 0d
    Requerimientos (Francisco y Matías)       :done, req, 2026-11-27, 2026-12-02
    Roles del equipo (Diego)                  :active, rol, 2026-11-27, 2026-12-03
    Modelado UML y BPMN (Francisco y Matías)  :done, mod, 2026-11-30, 2026-12-03
    Backlog y sprints (Diego)                 :active, bkl, 2026-12-02, 2026-12-03
    Carta Gantt y revisión (Diego)            :active, gan, 2026-12-03, 2026-12-03

    section Sprint 2
    C16 · parte teórica                       :milestone, m16, 2026-12-04, 0d
    H01 Base SQLite (Matías)                  :crit, bd, 2026-12-04, 2026-12-05
    H13 Interfaz gráfica (Diego)              :gui, 2026-12-04, 2026-12-10
    H02-H03 Acceso seguro (Matías)            :crit, acc, 2026-12-06, 2026-12-08
    H04-H07 Catálogo y precio (Francisco)     :cat, 2026-12-06, 2026-12-08
    H08-H09 Reserva con pago (Matías y Francisco) :crit, res, 2026-12-09, 2026-12-10
    H10 Historial (Diego)                     :his, 2026-12-09, 2026-12-10
    Preparar defensas (todos)                 :def, 2026-12-10, 2026-12-10

    section Cierre
    C17 · defensas                            :milestone, m17, 2026-12-11, 0d
    H11-H12 Cancelaciones y reportes (Diego)  :can, 2026-12-11, 2026-12-14
    H14 Sincronización (Matías)               :sin, 2026-12-11, 2026-12-15
    H16 Filtros y reutilizar (Francisco)      :reu, 2026-12-11, 2026-12-14
    Informe Técnico Grupal (todos)            :crit, inf, 2026-12-12, 2026-12-17
    H15 Pruebas y README (todos)              :pru, 2026-12-14, 2026-12-16
    Clase mié 16/12                           :milestone, c16b, 2026-12-16, 0d
    Clase jue 17/12                           :milestone, c17b, 2026-12-17, 0d
    Revisión final (Diego)                    :crit, rfin, 2026-12-17, 2026-12-17
    Clase vie 18/12 · entrega AAI hasta 23 h  :milestone, m18, 2026-12-18, 0d
```

**Colores (como en Excel):** verde = hecho · amarillo = en curso · azul = por hacer · rojo = ruta crítica (si se atrasa, se atrasa la defensa o la entrega) · rombo = clase o entrega.

Cada sprint parte con una clase y termina justo antes de la siguiente.

## Actividades, responsables y dependencias

| Actividad | Responsable | Inicio | Término | Depende de |
|---|---|---|---|---|
| Requerimientos RF, RNF y RN | Francisco y Matías | 27/11 | 02/12 | Guía y entrevista (C15) |
| Roles del equipo | Diego | 27/11 | 03/12 | — |
| Modelado: casos de uso, BPMN, clases y modelo relacional | Francisco y Matías | 30/11 | 03/12 | Requerimientos |
| Product Backlog y plan de sprints | Diego | 02/12 | 03/12 | Requerimientos |
| Carta Gantt, revisión de calidad y README | Diego | 03/12 | 03/12 | Backlog y modelado |
| **Hito C16:** parte teórica y planificación del Sprint 2 | Todos | 04/12 | 04/12 | Sprint 1 |
| H01 Base SQLite y repositorios | Matías | 04/12 | 05/12 | Modelo relacional |
| H02–H03 Cuentas, login con bcrypt y cierre de sesión | Matías | 06/12 | 08/12 | H01 |
| H04–H07 Destinos, guías, paquetes y cálculo de precio | Francisco | 06/12 | 08/12 | H01 |
| H13 Interfaz gráfica (CustomTkinter) | Diego | 04/12 | 10/12 | Casos de uso |
| H08–H09 Catálogo de salidas y reserva con pago | Francisco y Matías | 09/12 | 10/12 | H03 y H04–H07 |
| H10 Búsqueda e historial de reservas | Diego | 09/12 | 10/12 | H09 |
| Preparar defensas | Todos | 10/12 | 10/12 | Sprint 2 |
| **Hito C17:** defensas individuales | Todos | 11/12 | 11/12 | Sprint 2 |
| H11–H12 Cancelaciones, devoluciones y reportes | Diego | 11/12 | 14/12 | H09 |
| H14 Sincronización con Supabase | Matías | 11/12 | 15/12 | H09 |
| H16 Filtros y reutilizar paquete (Debería) | Francisco | 11/12 | 14/12 | H06 |
| Informe Técnico Grupal | Diego (todos aportan) | 12/12 | 17/12 | Pruebas |
| H15 Pruebas de aceptación y README de ejecución | Todos | 14/12 | 16/12 | Historias terminadas |
| **Hito:** clase del miércoles | Todos | 16/12 | 16/12 | — |
| **Hito:** clase del jueves | Todos | 17/12 | 17/12 | — |
| Revisión final del informe y del código | Diego | 17/12 | 17/12 | Informe y pruebas |
| **Hito:** clase del viernes y entrega en el AAI | Diego | 18/12 | 18/12 (hasta las 23:00) | Revisión final |

## Cómo actualizarla

1. Edita las fechas del bloque `mermaid` y de la tabla. Cambia `active` por `done` cuando una actividad termine.
2. Para verla antes de subirla, pega el bloque en <https://mermaid.live>. Desde ahí también se exporta como PNG o SVG si el informe necesita la imagen.
3. Haz commit y push: GitHub la dibuja sola.
