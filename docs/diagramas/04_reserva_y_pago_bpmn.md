# 04 · BPMN — Reserva y pago completo

**Proceso del negocio:** atención y venta de un viaje en la agencia. Participan el **Cliente**, que solicita el viaje, elige la salida, entrega sus datos y paga, y el **Agente de ventas**, que consulta la oferta, confirma cupos, recibe el pago, registra la reserva y entrega el comprobante. El cliente no necesita una cuenta en la aplicación.

1. El cliente solicita un viaje indicando sus necesidades y cantidad de personas. El agente consulta las salidas disponibles y presenta las alternativas, el detalle de las entradas incluidas y el precio final.
2. El cliente elige la salida y la cantidad de cupos. Si no acepta la oferta, termina la atención sin reserva. Si acepta, el agente confirma la disponibilidad. Si no hay cupos suficientes, informa y ofrece otra salida; la atención termina sin reserva para esa salida y puede iniciarse una nueva solicitud.
3. El cliente entrega sus datos; el agente los registra y solicita el pago total. El cliente realiza el pago y el agente comprueba que sea completo y que todavía existan cupos suficientes para confirmar la venta. Si alguna condición no se cumple, informa que no se confirma la reserva y devuelve íntegramente cualquier importe recibido por el mismo medio de pago, cuando corresponda. No se descuentan cupos.
4. Si el resultado está pendiente, el agente entrega una referencia y consulta el estado antes de continuar. Con cupos suficientes y pago completo, el agente confirma y registra la reserva, entrega el comprobante y el cliente lo recibe. La venta conserva la identidad del vendedor que la registró.

```mermaid
flowchart LR
    subgraph CLI["Cliente"]
        direction LR
        INI((Inicio))
        C1[Solicitar viaje y cupos]
        C2[Elegir salida y cupos]
        G1{¿Acepta<br/>la oferta?}
        F1(((Sin reserva)))
        C3[Entregar datos]
        C4[Realizar pago]
        C5[Recibir comprobante]
        FIN(((Fin)))
    end
    subgraph VEN["Agente de ventas"]
        direction LR
        V1[Consultar oferta y presentar<br/>alternativas y precio]
        V2[Confirmar disponibilidad<br/>de cupos]
        G2{¿Hay cupos<br/>suficientes?}
        V3[Informar falta de cupos<br/>y ofrecer otra salida]
        F2(((Sin reserva)))
        V4[Registrar datos y<br/>solicitar pago total]
        V5[Recibir pago y comprobar cupos]
        G4{¿Resultado disponible?}
        V8[Entregar referencia y consultar estado]
        G3{¿Pago completo, precio vigente<br/>y cupos suficientes?}
        V6[Informar el motivo y revisar alternativas<br/>Devolver lo recibido si corresponde]
        F3(((Sin reserva)))
        V7[Confirmar la reserva y entregar comprobante]
    end
    INI --> C1 --> V1 --> C2 --> G1
    G1 -- No --> F1
    G1 -- Sí --> V2 --> G2
    G2 -- No --> V3 --> F2
    G2 -- Sí --> C3 --> V4 --> C4 --> V5 --> G4
    G4 -- Pendiente --> V8 --> G4
    G4 -- Sí --> G3
    G3 -- No --> V6 --> F3
    G3 -- Sí --> V7 --> C5 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#1f2d3d,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN,F1,F2,F3 endev
    class G1,G2,G3,G4 gw
```

## Condiciones del negocio

- En una instalación vinculada, el pago y la reserva se acreditan al recibir la confirmación de Supabase. Ante un cambio de precio o falta de cupos, el estado pasa a `requiere_revision`. El vendedor consulta la misma referencia antes de ofrecer otra alternativa. En una instalación local, SQLite confirma la operación en el equipo.

- Solo se ofrecen salidas publicadas, futuras y con cupos de paquetes activos con todos sus destinos disponibles (RF07 y RN06). Al confirmar se revalida el recorrido. Una venta anterior no se elimina por retirar un destino. El precio incluye las entradas de todos los destinos; se informa el precio por persona y el total antes de confirmar (RN02).
- Solo se confirma una reserva con pago completo y cupos suficientes (RN04). Si dos clientes solicitan el último cupo, tiene prioridad quien confirme primero su compra. Una reserva no confirmada no descuenta cupos (RN03 y RN04). La disponibilidad debe mantenerse al confirmar la venta; si deja de existir, no se confirma la reserva.
- El comprobante acredita la reserva confirmada. El pago solo se acepta definitivamente como parte de una venta confirmada. Si la venta no se concreta por pago incompleto o falta de cupos, se devuelve íntegramente cualquier importe recibido por el medio original; la agencia no registra una reserva confirmada ni descuenta cupos. Los pagos y las devoluciones se registran internamente en pesos chilenos, sin pasarela externa. La reserva conserva el vendedor original (RN08).

## Trazabilidad

H09 y H14. RF16, RF19–RF21, RN02–RN04, RN06 y RN08. El inicio de sesión y los mecanismos internos de seguridad, persistencia, concurrencia y continuidad se documentan en los [requerimientos no funcionales](../requerimientos/02_requerimientos_no_funcionales.md), los [casos de uso](01_casos_de_uso.md) y las [clases](02_diagrama_de_clases.md), según corresponda; no son actividades de este proceso comercial.
