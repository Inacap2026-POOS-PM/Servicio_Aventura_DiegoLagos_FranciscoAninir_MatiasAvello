# Viajes Aventura · Sistema de gestión de paquetes turísticos

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 · INACAP**

Aplicación de escritorio en Python para la agencia **Viajes Aventura**. La agencia vende paquetes turísticos con guía: cada paquete combina uno o más destinos y se programa en salidas con fecha, punto de encuentro, guía y cupos.

Los **vendedores** (agentes de ventas) atienden a los clientes y registran sus reservas. El cliente no tiene cuenta, sino que entrega sus datos al vendedor. El **administrador** mantiene destinos, guías, paquetes y salidas, y el **superadministrador** administra las cuentas. Los datos se guardan en SQLite y se sincronizan con Supabase (PostgreSQL).

## Integrantes y roles

| Integrante | Roles |
|---|---|
| Diego Lagos | Líder de proyecto · Responsable de calidad |
| Matías Avello | Responsable de seguridad · Responsable de datos |
| Francisco Aniñir | Responsable de datos · Responsable de calidad |

Los tres programan, revisan y defienden la solución. El detalle está en [roles y responsabilidades](docs/planificacion/roles.md).

## Documentación

| Tema | Documento |
|---|---|
| Diagramas: casos de uso, clases, BPMN y modelo relacional | [docs/diagramas](docs/diagramas/README.md) |
| Roles y responsabilidades | [docs/planificacion/roles.md](docs/planificacion/roles.md) |
| Product Backlog y plan de sprints | [docs/planificacion/backlog_y_sprints.md](docs/planificacion/backlog_y_sprints.md) |
| Carta Gantt | [docs/planificacion/carta_gantt.md](docs/planificacion/carta_gantt.md) |
| Trazabilidad y revisión de calidad | [docs/trazabilidad_y_revision.md](docs/trazabilidad_y_revision.md) |

## Planificación

| Iteración | Fechas | Objetivo |
|---|---|---|
| Sprint 1 · Organización y diseño | 27/11 – 03/12 | Requerimientos, modelado y planificación |
| Sprint 2 · Implementación | 04/12 – 10/12 | Base de datos, acceso seguro, catálogo y reservas |
| Cierre | 11/12 – 18/12 | Pendientes, pruebas e Informe Técnico Grupal |

**Hitos:** C16 (04/12) parte teórica · C17 (11/12) defensas individuales · clases extra mié 16/12 y jue 17/12 · viernes 18/12: clase y entrega del informe en el AAI, hasta las 23:00.

## Estructura del proyecto

```
presentacion/     Pantallas (CustomTkinter)
aplicacion/       Servicios: acceso, usuarios, catálogo, clientes, reservas, cancelaciones y reportes
dominio/          Clases del negocio: Destino, Paquete, Salida, Reserva, Pago…
infraestructura/  Repositorios, seguridad (bcrypt y cifrado) y sincronización con Supabase
sqlite/           Conexión y esquema de la base local
supabase/sql/     Scripts de las tablas en Supabase
docs/             Diagramas y planificación
```

## Cómo ejecutar

*Por completar en el Sprint 2 (historia H15):* requisitos, instalación de dependencias, configuración del `.env` a partir de `.env.example` y el comando para iniciar.

## Uso de inteligencia artificial

Cada uso de IA se anota en la [bitácora de IA](docs/bitacora_ia.md): qué se pidió, qué se cambió y cómo se probó (RNF12).
