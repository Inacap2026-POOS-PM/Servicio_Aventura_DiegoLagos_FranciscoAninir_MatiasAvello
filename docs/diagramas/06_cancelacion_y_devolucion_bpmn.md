# 06 · BPMN — Cancelación y devolución

**Proceso del negocio:** atención de un cliente que quiere cancelar cupos de una reserva confirmada. Participan el **Cliente**, que pide la cancelación y recibe la devolución, el **Agente de ventas**, que busca la reserva y registra la solicitud, y el **Administrador**, que resuelve las solicitudes que requieren aprobación. El proceso rige en una instalación local; en modo vinculado las cancelaciones se rechazan para que SQLite y Supabase no queden distintos.

1. El cliente pide cancelar todos o parte de sus cupos e indica el motivo. El agente busca la reserva por RUT o por código.
2. Si la salida ya comenzó, el agente informa que la reserva no se puede cancelar y la atención termina sin cambios.
3. Si es una cancelación parcial pedida con 48 horas o más de anticipación, el agente la registra de inmediato: se liberan los cupos devueltos y se devuelve su valor al precio contratado, por el mismo medio de pago.
4. Si es una cancelación total, o una parcial con menos de 48 horas de anticipación, el agente deja la solicitud pendiente. Los cupos siguen vigentes mientras el administrador la revisa.
5. El administrador aprueba o rechaza la solicitud. Si la salida ya comenzó, solo puede rechazarla. Al aprobar, se liberan los cupos y se registra la devolución; si se cancelan todos los cupos, la reserva queda cancelada. Al rechazar, la reserva sigue igual.
6. El agente informa el resultado al cliente.

```mermaid
flowchart LR
    subgraph CLI["Cliente"]
        direction LR
        INI((Inicio))
        C1[Pedir la cancelación<br/>con cupos y motivo]
        C2[Recibir la devolución]
        FIN(((Cancelación<br/>registrada)))
        C3[Conservar la reserva]
        F2(((Reserva<br/>sin cambios)))
    end
    subgraph VEN["Agente de ventas"]
        direction LR
        V1[Buscar la reserva<br/>por RUT o código]
        G1{¿La salida<br/>ya comenzó?}
        V2[Informar que no<br/>se puede cancelar]
        F1(((Sin<br/>cancelación)))
        G2{¿Parcial con 48 h<br/>o más de anticipación?}
        V3[Registrar la cancelación,<br/>liberar los cupos y devolver<br/>por el medio original]
        V4[Registrar la solicitud pendiente<br/>Los cupos siguen vigentes]
        V5[Informar la devolución<br/>y los cupos vigentes]
        V6[Informar el rechazo]
    end
    subgraph ADM["Administrador"]
        direction LR
        A1[Revisar la solicitud]
        G3{¿Aprueba?<br/>Si la salida comenzó,<br/>solo rechaza}
        A2[Aprobar, liberar los cupos<br/>y registrar la devolución]
        A3[Rechazar la solicitud]
    end
    INI --> C1 --> V1 --> G1
    G1 -- Sí --> V2 --> F1
    G1 -- No --> G2
    G2 -- Sí --> V3 --> V5
    G2 -- "No: total o menos de 48 h" --> V4 --> A1 --> G3
    G3 -- Sí --> A2 --> V5
    G3 -- No --> A3 --> V6 --> C3 --> F2
    V5 --> C2 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#1f2d3d,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN,F1,F2 endev
    class G1,G2,G3 gw
```

## Condiciones del negocio

- La devolución usa el precio unitario contratado en la venta, aunque después cambien los costos o el margen (RN05 y RN11), y se hace por el mismo medio de pago (RN04).
- Una solicitud pendiente conserva los cupos activos; solo una cancelación aprobada los libera (RN03 y RN05).
- Las 48 horas se cuentan como dos días antes de la fecha de inicio de la salida, porque la salida guarda solo esa fecha.
- Una solicitud creada a tiempo se puede rechazar después del inicio de la salida, pero ya no aprobar.
- Mientras una reserva tiene una solicitud pendiente, no admite otra solicitud ni corrección de observaciones.

## Trazabilidad

H11. RF22, RF23, RN03, RN04, RN05 y RN11. Lo implementa `ServicioCancelaciones` (`aplicacion/servicio_cancelaciones.py`) y lo comprueban las pruebas de `tests/test_postventa.py`, entre ellas `test_parcial_con_48_horas_se_aplica_de_inmediato`, `test_parcial_con_menos_de_48_horas_requiere_aprobacion` y `test_total_no_se_aprueba_despues_del_inicio`.
