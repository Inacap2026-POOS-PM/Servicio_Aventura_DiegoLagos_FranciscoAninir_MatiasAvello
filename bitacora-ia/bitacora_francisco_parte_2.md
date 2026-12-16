# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 12 | 13/12/2026 | Francisco Aniñir | Programar y probar el cálculo del precio por persona (RN02) | #16 | [2b709ef](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/2b709ef) |
| 13 | 14/12/2026 | Francisco Aniñir | Programar la creación de paquetes y salidas, con revisión de las fechas del guía | #15, #16 (parcial: #14) | [da105f4](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/da105f4) |
| 14 | 14/12/2026 | Francisco Aniñir | Programar la lista de salidas que se pueden vender y el historial de salidas | #17 | [11122ef](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/11122ef) |
| 15 | 14/12/2026 | Francisco Aniñir | Programar la reutilización de salidas, los cambios y retiro de paquetes y los filtros de venta | #18, #15, #17 | [3881279](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/3881279) |

---

## Registros

### 12 · 13/12/2026 · Cálculo del precio por persona (parte 2)

| | |
|---|---|
| **Fecha** | 13/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Programar la issue #16: un método que calcule el precio por persona con la fórmula de RN02. Le pedí que me mostrara el cambio antes de subirlo. |
| **Qué entregó** | El código de `dominio/salida.py`, con la clase `Salida`, las validaciones de gastos y margen y el método `calcular_precio()`. También entregó 6 pruebas en `tests/test_precio.py` y una explicación del cálculo. |
| **Qué se cambió o descartó, y por qué** | No hice cambios al código: lo escribió la IA y yo aprobé subirlo después de leer su explicación. El margen se divide por (1 − margen) en vez de sumarse al costo, porque RN02 lo define como un porcentaje del precio de venta. El resultado se redondea al peso solo al final, para no perder exactitud. En este commit el precio se calculaba, pero todavía no se guardaba en la base; eso quedó listo en la #15. |
| **Cómo se probó** | La IA ejecutó las pruebas en una copia aparte del proyecto y pasaron. Una comprueba el ejemplo de la issue: entradas de $12.000, gastos de $3.000 y margen del 25 % dan $20.000. También cambió la fórmula a propósito por una incorrecta y la prueba falló, como debía. |
| **Issue o commit** | Issue #16; commit [2b709ef](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/2b709ef). |

### 13 · 14/12/2026 · Paquetes, salidas y agenda del guía (parte 2)

| | |
|---|---|
| **Fecha** | 14/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Continuar con la issue #15: crear paquetes con sus destinos y programar sus salidas, sin subir nada hasta que yo lo aprobara. |
| **Qué entregó** | La clase `Paquete` y los métodos `crear_paquete`, `obtener_paquete` y `programar_salida` de `ServicioCatalogo`. El paquete y sus destinos se guardan en una sola transacción. Al programar una salida se suman las entradas de los destinos, se guarda el precio y se revisa que el guía trabaje esos días y no tenga otra salida que se cruce. También entregó 8 pruebas en `tests/test_paquetes_salidas.py`. |
| **Qué se cambió o descartó, y por qué** | No hice cambios al código: lo escribió la IA y yo aprobé subirlo después de leer su explicación. De la #14 se hizo solo la regla obligatoria de las fechas que se cruzan (RF10 y RN07). Quedó fuera registrar guías desde el programa, que es «Debería» (RF09). Hay una diferencia con el diagrama de clases: `agregar_destino()` devuelve un paquete nuevo en vez de `None`, porque la clase no se puede modificar después de creada. |
| **Cómo se probó** | La IA ejecutó las 32 pruebas del proyecto en una copia aparte y pasaron, y las repitió con la versión subida a GitHub. Una prueba provoca un fallo a la mitad del guardado y comprueba que no queda nada en la base. Falta probarlo desde una pantalla, porque todavía no está conectado a ninguna. |
| **Issue o commit** | Issues #15 y #16, y parte de la #14; commit [da105f4](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/da105f4). |

### 14 · 14/12/2026 · Salidas que se pueden vender (parte 2)

| | |
|---|---|
| **Fecha** | 14/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Continuar con la issue #17: mostrar al vendedor solo las salidas que se pueden vender. También le pedí un documento para que Matías y Diego revisaran lo que subí. |
| **Qué entregó** | La clase `SalidaCatalogo` y los métodos `listar_salidas_vigentes`, para el vendedor, e `historial_salidas`, para el administrador y el superadministrador. También entregó 6 pruebas en `tests/test_salidas_vigentes.py` y el documento de revisión en Word, que no está en el repositorio. |
| **Qué se cambió o descartó, y por qué** | No hice cambios al código: lo escribió la IA y yo aprobé subirlo después de leer su explicación. Para contar los cupos se reutilizó `cupos_vendidos()`, que Matías ya tenía en las reservas, y así no hay dos cuentas distintas. El diagrama ponía `cupos_disponibles()` en `Salida`; quedó en una clase aparte para que el vendedor no reciba los costos ni el margen. Falta actualizar el diagrama. |
| **Cómo se probó** | La primera vez fallaron 2 pruebas, porque usaban un correo de cliente que el sistema no acepta. La IA corrigió ese dato y después pasaron las 38 pruebas del proyecto, también con la versión subida a GitHub. Además, quitó o cambió una por una las 4 condiciones para vender y las pruebas fallaron cada vez, como debían. Con 100 salidas y 1.000 reservas, la lista demoró menos de 0,01 segundos en mi computador (RNF11 pide menos de 2). Falta probarlo desde una pantalla. |
| **Issue o commit** | Issue #17; commit [11122ef](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/11122ef). |

### 15 · 14/12/2026 · Reutilizar salidas y gestionar paquetes (parte 2)

| | |
|---|---|
| **Fecha** | 14/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Continuar con la issue #18, para adelantar trabajo, y mostrarme el cambio antes de subirlo. |
| **Qué entregó** | El método `reutilizar_salida`, que publica una salida nueva a partir de una anterior, y los métodos `modificar_paquete`, `retirar_paquete` y `eliminar_paquete` (RF15). También agregó filtros por fecha y cupos a las salidas para vender (RF17) y 7 pruebas. |
| **Qué se cambió o descartó, y por qué** | No hice cambios al código: lo escribió la IA y yo aprobé subirlo después de leer su explicación. La IA corrigió dos errores suyos. Primero me había dicho que el RF15 no tenía responsable, pero es parte de la historia H06, que es mía. Además, en la #17 entregaba solo los nombres de los destinos, y RN02 pide mostrar también la entrada de cada uno. Si un paquete ya tiene salidas, no se pueden cambiar sus destinos, para conservar el recorrido que compró el cliente. |
| **Cómo se probó** | La IA ejecutó las 45 pruebas del proyecto en una copia aparte y pasaron, también con la versión subida a GitHub. Una prueba comprueba que, al reutilizar una salida, la salida anterior, su reserva y su pago no cambian, y que el precio se recalcula de $20.000 a $24.000 cuando sube una entrada. También quitó o cambió a propósito 5 reglas, una por una, y las pruebas fallaron cada vez, como debían. Falta probarlo desde una pantalla. |
| **Issue o commit** | Issues #15, #17 y #18; commit [3881279](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/3881279). |

**Validación** (la marca Francisco al revisar):

- [ ] Leí la bitácora y refleja lo que hice.
- [ ] Ejecuté las pruebas en mi computador y pasaron.
- [ ] Puedo explicar en la defensa el precio, la transacción, la revisión del guía y los cupos libres.
