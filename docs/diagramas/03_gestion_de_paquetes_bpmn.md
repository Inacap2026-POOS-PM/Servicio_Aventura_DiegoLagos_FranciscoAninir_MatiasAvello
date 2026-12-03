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

## Cálculo del precio (RN02)

Precio por persona = (entradas + gasto variable por persona + parte del gasto fijo) ÷ (1 − margen), redondeado al peso.

**Ejemplo:** las entradas por persona suman $12.000 y los gastos unitarios son $3.000. Con un margen del 25 % sobre el precio de venta: $15.000 ÷ 0,75 = **$20.000 CLP por persona**. Si hay gastos fijos, se reparten entre los pasajeros previstos para cotizar.

## Trazabilidad

RF09–RF18, RN01, RN02, RN06 y RN07. El catálogo de ventas excluye las salidas sin cupos, vencidas o ya iniciadas; el historial las conserva.
