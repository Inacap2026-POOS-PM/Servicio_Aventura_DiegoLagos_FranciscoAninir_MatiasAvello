# 04 · BPMN — Reserva y pago completo

Agente de ventas. Una reserva corresponde a una salida y a un cliente. Hay un carril por participante: **Vendedor** arriba y **Sistema** abajo.

1. **Acceso:** el vendedor ingresa sus credenciales. Si fallan, el sistema registra el fallo y bloquea la cuenta al tercer intento consecutivo.
2. **Elección:** el sistema lista solo las salidas vigentes con cupos. El vendedor elige una, revisa el precio en pesos e ingresa al cliente, la cantidad y el medio de pago.
3. **Confirmación:** el sistema inicia la transacción y revalida los cupos. Si no alcanzan, revierte e informa. Si alcanzan, guarda el pago, la reserva y la operación pendiente de sincronizar. El código se muestra **solo después del commit**.
4. **Último cupo:** si dos vendedores piden el último cupo, gana la primera transacción que confirma. La segunda revalida, ve que no alcanza, revierte y muestra otras alternativas.

```mermaid
flowchart LR
    subgraph VEN["Vendedor"]
        direction LR
        INI((Inicio))
        T1[Ingresar<br/>credenciales]
        T5[Elegir salida y revisar<br/>precio en pesos]
        T6[Ingresar cliente, cantidad<br/>y medio de pago]
        T14[Consultar historial<br/>de reservas]
        FIN(((Fin)))
    end

    subgraph SIS["Sistema"]
        direction LR
        T2[Verificar<br/>credenciales]
        G1{¿Acceso<br/>válido?}
        T3[Registrar fallo y aplicar<br/>bloqueo si corresponde]
        G2{¿Cuenta<br/>bloqueada?}
        DEN(((Acceso<br/>denegado)))
        T4[Listar salidas vigentes<br/>con cupos]
        T7[Validar cliente, cantidad<br/>y medio de pago]
        T8[Iniciar transacción y<br/>revalidar cupos]
        G3{¿Alcanzan?}
        T9[Revertir e informar<br/>cupos insuficientes]
        T10[Guardar pago, reserva<br/>y operación pendiente]
        G4{¿Guardado<br/>correcto?}
        T11[Revertir e informar<br/>que no se confirmó]
        SIN(((Sin<br/>reserva)))
        T12[Confirmar cambios<br/>y mostrar código]
    end

    INI --> T1
    T1 --> T2
    T2 --> G1
    G1 -- No --> T3
    T3 --> G2
    G2 -- Sí --> DEN
    G2 -- "No · reintentar" --> T1
    G1 -- Sí --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> G3
    G3 -- No --> T9
    T9 --> T4
    G3 -- Sí --> T10
    T10 --> G4
    G4 -- No --> T11
    T11 --> SIN
    G4 -- Sí --> T12
    T12 --> T14
    T14 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#1f2d3d,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN,DEN,SIN endev
    class G1,G2,G3,G4 gw
```

## Sin conexión

La venta se confirma igual en SQLite, porque es la base autorizada para escribir. La operación pendiente queda guardada con un ID único en la misma transacción. Al volver la red, `Sincronizacion` la envía a Supabase, que la aplica una sola vez aunque se reintente. El mensaje para el vendedor es: *"Reserva confirmada. Se enviará a la agencia cuando vuelva la conexión."*

## Trazabilidad

RF01, RF16, RF19–RF21, RF24 y RN03–RN06. El bloqueo de acceso se activa tras tres fallos consecutivos y el aviso de inicio de sesión no revela si la cuenta existe.
