# 03 · BPMN — Creación de un paquete y su salida

**Proceso del negocio:** preparación de una oferta turística por el **Administrador**, con participación del **Guía** para confirmar su disponibilidad. El guía participa en la coordinación del viaje y no requiere una cuenta en la aplicación. El historial conserva las salidas anteriores, sus precios y sus reservas.

1. El administrador decide si toma una salida anterior como base o diseña un paquete nuevo. Selecciona o revisa los destinos disponibles y sus entradas. Define las fechas, el punto de encuentro y la capacidad de la salida.
2. Consulta la disponibilidad de un guía. El guía comunica su disponibilidad; si no está disponible para las fechas o existe otra asignación simultánea, el administrador ajusta las fechas o consulta a otro guía. Si está disponible, lo asigna a la salida.
3. El administrador calcula el precio por persona considerando las entradas, gastos y margen sobre la venta. Revisa las condiciones comerciales; si requieren ajustes, vuelve a revisar la propuesta. Si son correctas, publica la salida para su venta.
4. Reutilizar un recorrido conserva los datos de las ventas anteriores. Las fechas pueden cambiar manteniendo los demás datos vigentes, previa revisión de guía, capacidad y precio.

```mermaid
flowchart LR
    subgraph ADM["Administrador"]
        direction LR
        INI((Inicio))
        G1{"¿Reutilizar una salida?"}
        T1["Elegir una salida anterior del historial"]
        T2[Diseñar paquete nuevo]
        T3[Seleccionar o revisar<br/>destinos y entradas]
        T4[Definir fechas, punto<br/>de encuentro y cupos]
        T5[Consultar disponibilidad<br/>del guía]
        G2{¿Guía<br/>disponible?}
        T6[Ajustar fechas o<br/>consultar otro guía]
        T7[Asignar guía]
        T8[Calcular gastos, entradas,<br/>margen y precio]
        G3{¿Condiciones<br/>correctas?}
        T9[Ajustar propuesta]
        T10[Publicar salida<br/>para la venta]
        FIN(((Salida publicada)))
    end
    subgraph GUI["Guía"]
        direction LR
        T11[Comunicar disponibilidad<br/>para las fechas]
    end
    INI --> G1
    G1 -- Sí --> T1 --> T3
    G1 -- No --> T2 --> T3
    T3 --> T4 --> T5 --> T11 --> G2
    G2 -- No --> T6 --> T4
    G2 -- Sí --> T7 --> T8 --> G3
    G3 -- No --> T9 --> T3
    G3 -- Sí --> T10 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#1f2d3d,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN endev
    class G1,G2,G3 gw
```

## ¿Cómo se calcula el precio? (RN02)

> **Regla RN02 (informe):** El precio por persona cubre las entradas y los gastos previstos. Para un margen sobre el precio de venta, dividir el costo unitario por (1 − margen). Redondear al peso. El precio incluye las entradas de todos los destinos del paquete. Antes de confirmar, el vendedor le muestra al cliente el detalle con la entrada de cada destino y el precio final.

### ¿Qué incluye el precio para el cliente?

El precio del paquete **ya incluye las entradas de todos los destinos**. El cliente paga un solo precio al reservar y no tiene que pagar entradas adicionales en los lugares que visita.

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

La salida conserva en `entradas_clp` la suma de entradas al publicarse y en `precio_clp` el precio por persona. La ficha muestra las tarifas actuales de los destinos como referencia. El sistema no guarda el desglose histórico por destino. Si se reutiliza el recorrido, la nueva salida toma las tarifas vigentes.

### Paso 1 · Sumar las entradas de los lugares pagados

Cada destino tiene un costo de entrada por persona. Se suman las entradas de todos los destinos del paquete (RF13). Los destinos gratuitos suman $0.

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

### Paso 3 · Aplicar el margen sobre el precio final

Con un margen de 25 % sobre el precio final, el costo se divide por 0,75:

**Precio** = $15.000 ÷ 0,75 = **$20.000 por persona** (redondeado a pesos enteros)

✅ **Comprobación:** de los $20.000, el margen previsto por persona es de $5.000 (25 %) y $15.000 pagan las entradas y los gastos.

> **¿Por qué no se suma simplemente el 25 %?** Porque $15.000 + 25 % da $18.750, y ahí la ganancia ($3.750) sería solo el 20 % del precio final, no el 25 %.

## Trazabilidad

RF07, RF08, RF10–RF14, RF18. RN01, RN02, RN06 y RN07. El catálogo de ventas excluye las salidas sin cupos, vencidas, ya iniciadas o con un destino retirado. El historial las conserva. La gestión del catálogo y los controles internos se detallan en los [requerimientos funcionales](../requerimientos/01_requerimientos_funcionales.md), los [casos de uso](01_casos_de_uso.md) y las [clases](02_diagrama_de_clases.md).
