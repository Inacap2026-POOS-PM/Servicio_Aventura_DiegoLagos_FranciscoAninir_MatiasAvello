# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 8 | 17/12/2026 | Diego Lagos | Aplicar el diseño negro con naranjo a la ventana gráfica y revisar qué falta del acuerdo de mejoras | #11, #12, #32, #33 | `8e0dbe9`, `98f2d27` |

---

## Registros

### 8 · 17/12/2026 · Diseño de la ventana y estado del acuerdo de mejoras (parte 4)

| | |
|---|---|
| **Fecha** | 17/12/2026. |
| **Quién la usó** | Diego Lagos. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Recuperar la prueba del diseño C (negro con naranjo) hecha en una conversación anterior, aplicarlo a la ventana real porque el diseño azul por defecto no nos gustó, revisar el documento de mejoras acordadas y cerrar las issues terminadas. |
| **Qué entregó** | `prueba_ventana_c.py` como archivo aparte (`8e0dbe9`). Después, el diseño aplicado a la ventana que abre `main.py` (`98f2d27`): colores en `presentacion/tema.py`, inicio de sesión en tarjeta, inicio con mosaicos por rol y tablas con filas alternadas. Las vistas y formularios no se reprogramaron: toman los colores del tema. Una tabla de lo hecho y lo pendiente del acuerdo de mejoras. |
| **Qué se cambió o descartó, y por qué** | La IA volvió a mostrar la contraseña con `•`; se corrigió a `*`, como se decidió el 16/12. No se cambió ninguna regla ni servicio. Las mejoras grandes del acuerdo (transporte, estados nuevos, precios históricos) se priorizan después del núcleo obligatorio. |
| **Cómo se probó** | 85 de 85 pruebas en el equipo de Diego (CachyOS, Python 3.14, Tk 8.6) en 82,9 s. Capturas de la ventana real con datos ficticios en una base temporal. |
| **Issue o commit** | `8e0dbe9`, `98f2d27` y el commit que agrega este registro. |

**Validación** (la marca Diego al revisar):

- [ ] Abrí la ventana con `.venv/bin/python main.py` e inicié sesión con los tres roles.
- [ ] Puedo explicar en la defensa por qué los colores están en un solo archivo (`tema.py`).
