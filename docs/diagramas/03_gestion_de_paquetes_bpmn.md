# 03 · BPMN — Gestión de paquetes

Un carril por participante (administrador arriba, sistema abajo). Los rombos son **compuertas exclusivas**: el flujo sigue solo por uno de sus caminos.

El proceso tiene dos partes:

1. **Armar el paquete:** el administrador parte desde un paquete anterior (lo copia) o desde cero, elige los destinos, y el sistema calcula el costo base (suma de las entradas). El administrador define el margen y el sistema calcula el precio final.
2. **Programar la salida:** el administrador define la fecha, el punto de encuentro, el cupo y el guía. Si el guía ya está en otra salida con fechas que se cruzan, debe elegir otro. Si está libre, la salida queda disponible para la venta.

```mermaid
flowchart LR
    subgraph ADM["Administrador"]
        direction LR
        INI((Nuevo<br/>paquete))
        G1{¿Usar un paquete<br/>anterior?}
        T1[Copiar paquete<br/>anterior]
        T2[Ingresar nombre<br/>y descripción]
        G2{" "}
        T3[Seleccionar<br/>destinos]
        T5[Definir margen<br/>de ganancia]
        T8[Definir fechas, punto<br/>de encuentro y cupo]
        T9[Elegir guía]
    end

    subgraph SIS["Sistema"]
        direction LR
        T4[Calcular costo base<br/>suma de entradas]
        T6[Calcular<br/>precio final]
        T7[Guardar paquete]
        T10[Revisar fechas<br/>del guía]
        G3{¿Guía libre en<br/>esas fechas?}
        T11[Validar y guardar<br/>salida]
        FIN(((Salida disponible<br/>para la venta)))
    end

    INI --> G1
    G1 -- Sí --> T1
    G1 -- No --> T2
    T1 --> G2
    T2 --> G2
    G2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> T9
    T9 --> T10
    T10 --> G3
    G3 -- "No: elegir otro guía" --> T9
    G3 -- Sí --> T11
    T11 --> FIN

    classDef start fill:#fff,stroke:#5aa13a,stroke-width:2px
    classDef endev fill:#fff,stroke:#c0392b,stroke-width:3px
    classDef gw fill:#fff3cd,stroke:#e0a800
    class INI start
    class FIN endev
    class G1,G2,G3 gw
```

## Pasos y dónde van en el código

| Paso | Clase / método |
|---|---|
| Copiar paquete anterior | `Paquete.copiar()` |
| Calcular costo base | `Paquete.calcular_costo_base()` (suma de `Destino.costo_entrada`) |
| Calcular precio final | `Paquete.calcular_precio_final()` (costo base + margen) |
| Revisar fechas del guía | `Salida.se_cruza_con()` |
| Guardar paquete y salida | `ServicioCatalogo` → `RepositorioCatalogo` |
