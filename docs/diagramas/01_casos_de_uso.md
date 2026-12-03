# 01 · Diagrama de casos de uso

Tres roles con inicio de sesión. El **vendedor** (agente de ventas) opera las reservas. El **administrador** mantiene la oferta y resuelve las cancelaciones totales. El **superadministrador** administra las cuentas y hereda los permisos del administrador. El cliente de la agencia no tiene cuenta: entrega sus datos al vendedor.

- `«include»`: paso obligatorio del caso base.
- `«extend»`: acción opcional del caso base.

```mermaid
flowchart LR
    VE(["👤 Vendedor"])
    AD(["👤 Administrador"])
    SA(["👤 Superadministrador"])

    subgraph SYS["Sistema Viajes Aventura"]
        direction TB
        CDS(["Consultar destinos y salidas disponibles"])
        CR(["Confirmar reserva"])
        RC(["Revalidar cupos"])
        VDC(["Validar datos del cliente"])
        RPC(["Registrar pago completo"])
        MR(["Modificar reserva o cancelar parte de los cupos"])
        SCT(["Solicitar cancelación total"])
        CH(["Consultar historial"])
        VDR(["Ver detalle de la reserva"])

        IS(["Iniciar sesión"])
        VCR(["Verificar credenciales con bcrypt y sal"])
        CS(["Cerrar sesión"])

        GPS(["Gestionar paquetes y programar salidas"])
        REU(["Reutilizar paquete"])
        CDF(["Combinar destinos, fechas y cupos"])
        CP(["Calcular precio"])
        VAG(["Verificar agenda del guía"])
        GG(["Gestionar guías"])
        GD(["Gestionar destinos"])
        RCT(["Resolver cancelación total"])
        CRR(["Consultar reservas y rendimiento"])

        GU(["Gestionar usuarios y roles"])
    end

    VE --- CDS
    VE --- CR
    VE --- MR
    VE --- SCT
    VE --- CH
    VE --- IS
    VE --- CS

    AD --- GPS
    AD --- GG
    AD --- GD
    AD --- RCT
    AD --- CRR
    AD --- IS
    AD --- CS

    SA --- GU
    SA -. hereda .-> AD

    CR -. «include» .-> RC
    CR -. «include» .-> VDC
    CR -. «include» .-> RPC
    VDR -. «extend» .-> CH
    IS -. «include» .-> VCR
    REU -. «extend» .-> GPS
    GPS -. «include» .-> CDF
    GPS -. «include» .-> CP
    GPS -. «include» .-> VAG

    classDef vendedor fill:#e8f3ee,stroke:#2f6b55,color:#000
    classDef admin fill:#fff1dc,stroke:#c98a2b,color:#000
    classDef sistema fill:#eaf0f6,stroke:#3d5a73,color:#000
    classDef actor fill:#ffffff,stroke:#1f2d5c,color:#1f2d5c,font-weight:bold

    class CDS,CR,MR,SCT,CH,IS,CS vendedor
    class GPS,REU,CDF,CP,VAG,GG,GD,RCT,CRR,GU admin
    class RC,VDC,RPC,VDR,VCR sistema
    class VE,AD,SA actor
```

**Leyenda:** 🟩 Casos del vendedor y de sesión · 🟧 Casos del administrador y del superadministrador · 🟦 Pasos incluidos o extendidos

## Trazabilidad entre casos de uso y requerimientos

| Caso de uso | Actor | Requerimientos |
|---|---|---|
| Iniciar sesión y verificar contraseña con bcrypt y sal | Los tres roles | RF01, RNF01–RNF03 |
| Cerrar sesión | Los tres roles | RF02, RNF06 |
| Gestionar usuarios y roles | Superadministrador | RF03, RF04, RNF06 |
| Gestionar destinos (CRUD) | Administrador | RF05–RF08 |
| Gestionar guías | Administrador | RF09 |
| Gestionar paquetes y programar salidas | Administrador | RF11, RF12, RF15 |
| Combinar destinos, fechas y cupos | Administrador («include») | RF11, RF12 |
| Calcular precio | Administrador («include») | RF13, RF14, RN01, RN02 |
| Verificar agenda y asignar guía a la salida | Administrador («include») | RF10, RN07 |
| Reutilizar paquete del historial | Administrador («extend») | RF18 |
| Consultar destinos y salidas disponibles | Vendedor | RF08, RF16, RF17, RN06 |
| Confirmar reserva con pago completo | Vendedor | RF19–RF21, RN03, RN04, RN08 |
| Revalidar cupos | Vendedor («include») | RF20, RN03, RN04 |
| Validar datos del cliente (RUT, correo) | Vendedor («include») | RNF07 |
| Modificar reserva, cancelar cupos o solicitar cancelación total | Vendedor | RF23, RN05 |
| Consultar historial / Ver detalle de la reserva | Vendedor | RF22, RF24 |
| Consultar reservas y rendimiento de la agencia | Administrador | RF24 |
| Resolver cancelación total | Administrador | RF23, RN05 |

Una cancelación parcial autorizada por el vendedor conserva los demás cupos. Si la solicitud dejaría la reserva sin cupos, se trata como total y requiere la decisión del administrador. El reembolso se aplica después de la aprobación.
