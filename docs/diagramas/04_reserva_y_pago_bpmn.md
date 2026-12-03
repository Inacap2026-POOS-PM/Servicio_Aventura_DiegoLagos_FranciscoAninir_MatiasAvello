# 04 · BPMN — Reserva y pago

Un carril por participante (agente arriba, sistema abajo). Los rombos son **compuertas exclusivas**.

1. **Acceso:** el agente inicia sesión y el sistema valida la contraseña con bcrypt. Tras 3 intentos fallidos la cuenta se bloquea.
2. **Reserva:** el sistema muestra solo las salidas disponibles (no vencidas y con cupos). El agente busca al cliente por RUT o lo registra, y elige la salida y la cantidad de personas. El sistema valida los datos y guarda la reserva **dentro de una transacción**: si se superó el cupo hace rollback y el agente elige otra salida; si no, la reserva queda en estado *pendiente de pago*.
3. **Pago:** el agente registra el pago (monto y método). Si cubre el total, la reserva pasa a *confirmada*. Si es un abono, queda con saldo pendiente. En ambos casos se entrega el código y el comprobante al cliente.
4. **Sin conexión:** si Supabase no responde, la operación se guarda en SQLite local y se encola para sincronizarla después.

```mermaid
flowchart LR
    subgraph AGE["Agente"]
        direction LR
        INI((Cliente pide<br/>una reserva))
        T1[Iniciar sesión]
        T4[Buscar o registrar<br/>cliente]
        T5[Elegir salida y<br/>cantidad de personas]
        T10[Registrar pago<br/>monto y método]
        T14[Entregar código<br/>y comprobante]
        FIN(((Reserva<br/>registrada)))
    end

    subgraph SIS["Sistema"]
        direction LR
        T2[Validar credenciales<br/>bcrypt]
        G1{¿Credenciales<br/>válidas?}
        T3[Mostrar salidas<br/>disponibles]
        T6[Validar RUT, correo<br/>y cantidad]
        G2{¿Datos<br/>válidos?}
        T7[Guardar reserva<br/>transacción]
        G3{¿Se superó el<br/>cupo máximo?}
        T8[Rollback e informar<br/>sin cupos]
        T9[Commit: reserva<br/>pendiente de pago]
        T11[Validar monto]
        G4{¿Pago cubre<br/>el total?}
        T12[Reserva<br/>confirmada]
        T13[Reserva con<br/>saldo pendiente]
        G5{¿Hay conexión<br/>con Supabase?}
        T15[Guardar en SQLite<br/>y encolar sincronización]
        T16[Guardar en<br/>Supabase]
    end

    INI --> T1
    T1 --> T2
    T2 --> G1
    G1 -- "No: mostrar error · 3 intentos = bloqueo" --> T1
    G1 -- Sí --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> G2
    G2 -- "No: corregir datos" --> T4
    G2 -- Sí --> T7
    T7 --> G3
    G3 -- Sí --> T8
    T8 -- "elegir otra salida" --> T3
    G3 -- No --> T9
    T9 --> T10
    T10 --> T11
    T11 --> G4
    G4 -- Sí --> T12
    G4 -- "No: abono" --> T13
    T12 --> G5
    T13 --> G5
    G5 -- Sí --> T16
    G5 -- No --> T15
    T16 --> T14
    T15 --> T14
    T14 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#c0392b,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    classDef err fill:#fff,stroke:#c0392b
    class INI start
    class FIN endev
    class G1,G2,G3,G4,G5 gw
    class T8 err
```

## Pasos y dónde van en el código

| Paso | Clase / método |
|---|---|
| Validar credenciales y bloqueo | `ServicioAcceso.iniciar_sesion()` + `Seguridad.verificar()` |
| Mostrar salidas disponibles | `ServicioCatalogo.listar_salidas_disponibles()` |
| Buscar o registrar cliente | `ServicioClientes` |
| Guardar reserva con transacción | `RepositorioReservas.registrar_con_cupos()` |
| Registrar y validar pago | `ServicioReservas.registrar_pago()` + `Pago.validar_monto()` |
| Guardar sin conexión | `Sincronizacion.encolar()` → `ConexionSQL` |
