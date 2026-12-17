# 01 · Diagrama de casos de uso

Tres roles con inicio de sesión. El **vendedor** (agente de ventas) opera las reservas. El **administrador** mantiene la oferta y resuelve las cancelaciones totales. El **superadministrador** administra las cuentas y es una especialización del administrador: puede hacer todo lo que hace el administrador, más gestionar usuarios y roles. El cliente de la agencia no tiene cuenta: entrega sus datos al vendedor.

- `«include»`: paso obligatorio del caso base.
- `«extend»`: acción opcional del caso base.
- Línea continua con triángulo hueco: **generalización** entre actores (el superadministrador es un tipo de administrador).

```mermaid
flowchart LR
    VE(["👤 Vendedor"])
    AD(["👤 Administrador"])
    SA(["👤 Superadministrador"])

    subgraph SYS["Sistema Viajes Aventura"]
        direction TB
        CDS(["Consultar destinos y salidas disponibles"])
        FIL(["Filtrar salidas por fecha y cupos"])
        CR(["Confirmar reserva"])
        VDC(["Validar datos del cliente"])
        RPC(["Registrar pago completo"])
        MR(["Modificar reserva o cancelar parte de los cupos"])
        SCT(["Solicitar cancelación total"])
        CH(["Consultar historial"])
        VDR(["Ver detalle de la reserva"])

        IS(["Iniciar sesión"])
        CS(["Cerrar sesión"])

        GPS(["Gestionar paquetes y programar salidas"])
        REU(["Reutilizar salida"])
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
    VE --- FIL
    AD --- FIL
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
    SA -- generalización --> AD

    CR -. «include» .-> VDC
    CR -. «include» .-> RPC
    VDR -. «extend» .-> CH
    REU -. «extend» .-> GPS
    GPS -. «include» .-> CDF
    GPS -. «include» .-> CP
    GPS -. «include» .-> VAG

    classDef vendedor fill:#e8f3ee,stroke:#2f6b55,color:#000
    classDef admin fill:#fff1dc,stroke:#c98a2b,color:#000
    classDef sistema fill:#eaf0f6,stroke:#3d5a73,color:#000
    classDef actor fill:#ffffff,stroke:#1f2d5c,color:#1f2d5c,font-weight:bold

    class CDS,FIL,CR,MR,SCT,CH,IS,CS vendedor
    class GPS,REU,CDF,CP,VAG,GG,GD,RCT,CRR,GU admin
    class VDC,RPC,VDR sistema
    class VE,AD,SA actor
```

**Leyenda:** 🟩 Casos del vendedor y de sesión · 🟧 Casos del administrador y del superadministrador · 🟦 Pasos incluidos o extendidos

### Generalización entre actores

Mermaid no dibuja el triángulo hueco en este tipo de diagrama, así que la flecha "generalización" de arriba se muestra aquí con la notación UML: línea continua con triángulo hueco apuntando al **Administrador**.

```mermaid
classDiagram
    direction BT
    class Administrador {
        <<actor>>
    }
    class Superadministrador {
        <<actor>>
    }
    Administrador <|-- Superadministrador
```

### Descripción de «Confirmar reserva»

1. El vendedor registra al cliente si es nuevo, consulta la oferta y selecciona la salida, los cupos y el medio de pago.
2. El sistema valida los datos del cliente («include» Validar datos del cliente).
3. Antes de guardar, el sistema vuelve a comprobar que todavía hay cupos suficientes. Si un destino se retiró o si otro vendedor tomó los últimos cupos, informa y no confirma la reserva.
4. Una vez confirmados los cupos y el pago completo, se entrega el código de la reserva («include» Registrar pago completo).
5. **Alternativa de H14.** Si aún no se conoce el resultado, el vendedor entrega una referencia de seguimiento y consulta la misma solicitud. Si se confirma, completa el paso 4. Si requiere revisión, informa al cliente y revisa las alternativas disponibles.

## Trazabilidad entre casos de uso y requerimientos

| Caso de uso | Actor | Requerimientos |
|---|---|---|
| Iniciar sesión | Los tres roles | RF01, RNF01–RNF03 |
| Cerrar sesión | Los tres roles | RF02, RNF06 |
| Gestionar usuarios y roles | Superadministrador (además, todo lo del administrador por generalización) | RF03, RF04, RNF06 |
| Gestionar destinos (CRUD) | Administrador | RF05–RF08 |
| Gestionar guías | Administrador | RF09 |
| Gestionar paquetes y programar salidas | Administrador | RF11, RF12, RF15 |
| Combinar destinos, fechas y cupos | Administrador («include») | RF11, RF12 |
| Calcular precio | Administrador («include») | RF13, RF14, RN01, RN02 |
| Verificar agenda del guía | Administrador («include») | RF10, RN07 |
| Reutilizar salida | Administrador («extend») | RF18 |
| Consultar destinos y salidas disponibles | Vendedor | RF08, RF16, RN06 |
| Filtrar salidas por fecha y cupos | Vendedor y administrador | RF17, RN06 |
| Confirmar reserva con pago completo | Vendedor | RF19–RF21, RN03, RN04, RN08 |
| Validar datos del cliente (RUT, correo) | Vendedor («include») | RNF07 |
| Modificar reserva, cancelar cupos o solicitar cancelación total | Vendedor | RF23, RN05 |
| Consultar historial / Ver detalle de la reserva | Vendedor | RF22, RF24 |
| Consultar reservas y rendimiento de la agencia | Administrador | RF24 |
| Resolver cancelación total | Administrador | RF23, RN05 |

Una cancelación parcial autorizada por el vendedor conserva los demás cupos. Si la solicitud dejaría la reserva sin cupos, se trata como total y requiere la decisión del administrador. El reembolso se aplica después de la aprobación.


## Correspondencia con la implementación

| Caso de uso | Operación en el programa |
|---|---|
| Gestionar destinos | `Destino.normalizado()` y `ServicioCatalogo.registrar_destino()`, `modificar_destino()`, `listar_destinos()`, `retirar_destino()`, `eliminar_destino()` |
| Gestionar guías | `Guia.normalizado()`, `ServicioCatalogo.registrar_guia()` y `listar_guias()` |
| Verificar agenda del guía | `RepositorioCatalogo.agenda_guia()` y `Guia.esta_libre()` en la publicación |
| Gestionar paquetes y programar salidas | `ServicioCatalogo.crear_paquete()` y `programar_salida()` |
| Reutilizar salida | `ServicioCatalogo.reutilizar_salida()` conserva el recorrido anterior |
| Consultar destinos y salidas disponibles | `ServicioCatalogo.listar_salidas_vigentes()`, `SalidaCatalogo.se_puede_vender()` y `cupos_disponibles()` |
| Confirmar reserva | `ServicioReservas.confirmar()` en modo local. En modo vinculado, `ServicioReservasRemotas.confirmar()` guarda una solicitud. Solo una respuesta aceptada permite dar la venta por confirmada. |

La corrección de observaciones y las cancelaciones se atienden en modo local. El historial y los reportes usan reservas registradas en el equipo. El vendedor filtra desde Salidas disponibles o con la opción 8 de consola mediante `listar_salidas_vigentes()`. El administrador filtra desde Salidas en la ventana o Paquetes y salidas en la consola con `ServicioCatalogo.filtrar_salidas()`. El superadministrador hereda esta última opción. Los casos de uso describen objetivos. El alcance implementado se detalla por historia en el README.
