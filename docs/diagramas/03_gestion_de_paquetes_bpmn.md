# 03 · BPMN — Creación de un paquete y su salida

Administrador con sesión activa. El historial conserva las salidas anteriores, sus precios y sus reservas.

El administrador reutiliza un paquete del historial o crea uno nuevo. Luego define los destinos, las fechas, los cupos, el lugar, el guía, los gastos y el margen. El sistema calcula el precio y comprueba los datos y la agenda del guía. Si algo no es válido, el administrador corrige los datos o cambia el guía. Si todo está bien, se guardan el paquete y la salida con su precio en pesos.

```mermaid
flowchart LR
    subgraph ADM["Administrador"]
        direction LR
        INI((Inicio))
        G1{¿Reutiliza<br/>paquete?}
        T1[Elegir un paquete<br/>del historial]
        T2[Crear base<br/>de paquete]
        T3[Definir destinos, fechas,<br/>cupos, lugar, guía,<br/>gastos y margen]
        T6[Corregir datos o<br/>cambiar guía]
    end

    subgraph SIS["Sistema"]
        direction LR
        T4[Sumar entradas, gastos<br/>y aplicar margen]
        T5[Comprobar datos y<br/>agenda del guía]
        G2{¿Datos<br/>válidos?}
        T7[Guardar paquete y salida<br/>con precio en pesos]
        FIN(((Salida<br/>publicada)))
    end

    INI --> G1
    G1 -- Sí --> T1
    G1 -- No --> T2
    T1 --> T3
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> G2
    G2 -- No --> T6
    T6 --> T3
    G2 -- Sí --> T7
    T7 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#1f2d3d,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN endev
    class G1,G2 gw
```

## ¿Cómo se calcula el precio? (RN02)

> **Regla RN02 (informe):** El precio por persona cubre las entradas y los gastos previstos. Para un margen sobre el precio de venta, dividir el costo unitario por (1 − margen). Redondear al peso. El precio incluye las entradas de todos los destinos del paquete. Antes de confirmar, el vendedor le muestra al cliente el detalle con la entrada de cada destino y el precio final.

### ¿Qué incluye el precio para el cliente?

El precio del paquete **ya incluye las entradas de todos los destinos**. El cliente paga un solo precio al reservar y no tiene que pagar nada extra en los lugares que visita.

Antes de confirmar, el vendedor le muestra al cliente el detalle del paquete:

- Los destinos que se visitan y el precio de la entrada de cada uno.
- El total de entradas incluidas.
- El precio final por persona y el total según la cantidad de cupos.

**Ejemplo del detalle que ve el cliente:**

| Paquete "Ruta del Carbón" · salida 15/01 | |
|---|---|
| Mina de Lota (entrada incluida) | $7.000 |
| Museo de Historia (entrada incluida) | $5.000 |
| Mirador (gratis) | $0 |
| **Precio por persona** (incluye entradas, traslado y colación) | **$20.000** |
| 2 cupos | **$40.000** |

### Paso 1 · Sumar las entradas de los lugares pagados

Cada destino tiene registrado cuánto cuesta su entrada por persona (`entrada_clp`). El sistema suma las entradas de todos los destinos del paquete (RF13). Los destinos gratuitos suman $0.

| Destino del paquete | Entrada por persona |
|---|---|
| Mina de Lota | $7.000 |
| Museo de Historia | $5.000 |
| Mirador (gratis) | $0 |
| **Total entradas** | **$12.000** |

### Paso 2 · Sumar los otros gastos

- **Gastos por persona:** lo que se paga por cada pasajero, como colación o seguro. En el ejemplo: **$3.000**.
- **Parte de los gastos fijos:** lo que se paga igual vaya quien vaya, como el bus o el guía. Se divide por los pasajeros que se esperan. Ejemplo: un bus de $60.000 para 20 pasajeros = $3.000 por persona. En el ejemplo de abajo no hay gastos fijos, así que es **$0**.

**Costo por persona** = $12.000 + $3.000 + $0 = **$15.000**

### Paso 3 · Agregar la ganancia de la agencia

Con un margen de 25 % sobre el precio final, el costo se divide por 0,75:

**Precio** = $15.000 ÷ 0,75 = **$20.000 por persona** (redondeado a pesos enteros)

✅ **Comprobación:** de los $20.000, la agencia gana $5.000 (25 %) y $15.000 pagan las entradas y los gastos.

> **¿Por qué no se suma simplemente el 25 %?** Porque $15.000 + 25 % da $18.750, y ahí la ganancia ($3.750) sería solo el 20 % del precio final, no el 25 %.

## Trazabilidad

RF09–RF18, RN01, RN02, RN06 y RN07. El catálogo de ventas excluye las salidas sin cupos, vencidas o ya iniciadas; el historial las conserva.
