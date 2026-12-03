# 01 · Diagrama de casos de uso

Tres actores, que corresponden a las vistas de `presentacion/`:

| Actor | Vista | Qué hace |
|---|---|---|
| **Agente** | `vista_agente.py`, `vista_reservas.py`, `vista_cancelaciones.py` | Atiende a los clientes: reservas, pagos y cancelaciones. |
| **Administrador** | `vista_administrador.py`, `vista_reportes.py` | Gestiona el catálogo (destinos, paquetes y salidas) y revisa los reportes. |
| **Superadministrador** | `vista_superadministrador.py` | Hereda todo lo del administrador y además gestiona los usuarios. |

El cliente de la agencia no es actor porque no usa el sistema: el agente registra sus datos (`formulario_cliente.py`).

- `«include»`: paso obligatorio (registrar una reserva siempre verifica los cupos).
- `«extend»`: paso opcional (reutilizar un paquete anterior al crear uno nuevo).

```mermaid
flowchart LR
    AG(["👤 Agente"])
    AD(["👤 Administrador"])
    SA(["👤 Superadministrador"])

    subgraph SYS["Sistema «Servicio Aventura»"]
        direction TB
        IS(["Iniciar sesión"])
        VC(["Validar credenciales (bcrypt)"])

        CC(["Consultar catálogo de salidas"])
        GC(["Registrar / buscar cliente"])
        VD(["Validar datos del cliente (RUT, correo)"])
        RR(["Registrar reserva"])
        VCU(["Verificar cupos disponibles"])
        RP(["Registrar pago"])
        CR(["Cancelar reserva"])
        CD(["Calcular devolución"])
        RD(["Registrar devolución"])
        CH(["Consultar reservas"])

        GD(["Gestionar destinos (CRUD)"])
        GP(["Gestionar paquetes (CRUD)"])
        CCP(["Calcular costo y precio"])
        REU(["Reutilizar paquete anterior"])
        PS(["Programar salidas"])
        AGU(["Asignar guía sin choque de fechas"])
        VR(["Ver reportes"])

        GU(["Gestionar usuarios y roles"])
    end

    AG --- IS
    AG --- CC
    AG --- GC
    AG --- RR
    AG --- RP
    AG --- CR
    AG --- CH

    AD --- IS
    AD --- GD
    AD --- GP
    AD --- PS
    AD --- VR

    SA --- GU
    SA -. hereda .-> AD

    IS -. «include» .-> VC
    GC -. «include» .-> VD
    RR -. «include» .-> VCU
    RR -. «include» .-> GC
    CR -. «include» .-> CD
    RD -. «extend» .-> CR
    GP -. «include» .-> CCP
    REU -. «extend» .-> GP
    PS -. «include» .-> AGU

    classDef catalogo fill:#fff3cd,stroke:#e0a800,color:#000
    classDef reservas fill:#e2f0d9,stroke:#5aa13a,color:#000
    classDef cancel fill:#f8d7d5,stroke:#c0392b,color:#000
    classDef seguridad fill:#dde3ef,stroke:#1f2d5c,color:#000
    classDef actor fill:#ffffff,stroke:#1f2d5c,color:#1f2d5c,font-weight:bold

    class CC,GD,GP,CCP,REU,PS,AGU catalogo
    class GC,VD,RR,VCU,RP,CH,VR reservas
    class CR,CD,RD cancel
    class IS,VC,GU seguridad
    class AG,AD,SA actor
```

**Leyenda:** 🟨 Catálogo (destinos, paquetes, salidas) · 🟩 Clientes, reservas y pagos · 🟥 Cancelaciones y devoluciones · 🟦 Acceso y usuarios

## Casos de uso por servicio

| Caso de uso | Actor | Servicio (`aplicacion/`) |
|---|---|---|
| Iniciar sesión / Validar credenciales | Todos | `servicio_acceso.py` |
| Gestionar usuarios y roles | Superadministrador | `servicio_usuarios.py` |
| Gestionar destinos, paquetes y salidas | Administrador | `servicio_catalogo.py` |
| Calcular costo y precio · Reutilizar paquete · Asignar guía | Administrador | `servicio_catalogo.py` |
| Consultar catálogo de salidas | Agente | `servicio_catalogo.py` |
| Registrar / buscar cliente · Validar datos | Agente | `servicio_clientes.py` |
| Registrar reserva · Verificar cupos · Registrar pago · Consultar reservas | Agente | `servicio_reservas.py` |
| Cancelar reserva · Calcular / registrar devolución | Agente | `servicio_cancelaciones.py` |
| Ver reportes | Administrador | `servicio_reportes.py` |
