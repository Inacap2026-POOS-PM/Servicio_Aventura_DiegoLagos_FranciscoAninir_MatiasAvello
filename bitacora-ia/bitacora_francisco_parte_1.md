# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 9 | 27/11/2026 | Francisco Aniñir | Pasar a texto el audio de la entrevista al cliente | #1, #2 | — |
| 10 | 03/12/2026 | Francisco Aniñir | Pasar los diagramas del informe a Markdown con Mermaid y explicar mejor el cálculo del precio (RN02) | #6, #7, #8, #9 (relacionada: #2) | [83b4daf](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/83b4daf), [9541e04](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/9541e04), [ecef1fb](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/ecef1fb) |
| 11 | 10/12/2026 | Francisco Aniñir | Corregir el diagrama de casos de uso según la revisión del docente | #6 | [f0b515a](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/f0b515a) |

---

## Registros

### 9 · 27/11/2026 · Transcripción de la entrevista (parte 1)

| | |
|---|---|
| **Fecha** | 27/11/2026 (fecha de la entrevista, clase C15). |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | [TurboScribe](https://turboscribe.ai/es/), servicio web que transcribe audio a texto con IA. La versión del modelo no quedó registrada. |
| **Qué se le pidió** | Pasar a texto el audio de la entrevista al cliente, rol que asumió el docente. |
| **Qué entregó** | La transcripción en texto de la entrevista. |
| **Qué se cambió o descartó, y por qué** | No le hice correcciones. Usé el texto tal como lo entregó la herramienta, junto con mis apuntes de la entrevista. |
| **Cómo se probó** | No hice una revisión completa del texto contra el audio, así que puede tener palabras mal transcritas. |
| **Issue o commit** | Se relaciona con las issues #1 y #2, porque varios requerimientos tienen como origen la entrevista. La transcripción no está en el repositorio. |

### 10 · 03/12/2026 · Diagramas en Markdown y cálculo del precio (parte 1)

| | |
|---|---|
| **Fecha** | 03/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Pasar los diagramas del informe a archivos `.md` para el repositorio y después actualizarlos con el informe integrado que preparó Matías. También pedí que la parte del cálculo del precio (RN02) la pudiera entender una persona que no sabe del tema. |
| **Qué entregó** | Cinco diagramas en Mermaid dentro de `docs/diagramas/`: casos de uso, clases, BPMN de gestión de paquetes, BPMN de reserva y pago, y modelo relacional, más un README con el índice. Para RN02 entregó una explicación en tres pasos (sumar las entradas, sumar los otros gastos y agregar la ganancia) con un ejemplo de $20.000 por persona. |
| **Qué se cambió o descartó, y por qué** | La primera versión seguía el informe antiguo, así que pedí rehacerla con la estructura de Matías. En RN02 pedí que quedara claro que las entradas a los lugares pagados están incluidas en el paquete y que al cliente se le muestra el precio de cada destino. Esa parte no estaba en el informe, por lo que se agregó a la regla. También descarté otros cambios que propuso la IA, como agregar imágenes y archivos de draw.io, porque yo solo necesitaba mejorar la explicación del precio. |
| **Cómo se probó** | La IA dibujó los diagramas en un navegador y no aparecieron errores de Mermaid. También comprobó el ejemplo: $15.000 ÷ 0,75 = $20.000, donde $5.000 son el 25 % de ganancia. Revisé el texto de RN02 antes de subirlo. |
| **Issue o commit** | Issues #6, #7, #8 y #9; commits [83b4daf](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/83b4daf), [9541e04](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/9541e04) y [ecef1fb](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/ecef1fb). Después, Matías actualizó los BPMN y el diagrama de clases según la revisión del docente. |

### 11 · 10/12/2026 · Corrección del diagrama de casos de uso (parte 1)

| | |
|---|---|
| **Fecha** | 10/12/2026. |
| **Quién la usó** | Francisco Aniñir. |
| **Herramienta y modelo** | Claude Code, modelo Claude Opus 5.5 (Anthropic). |
| **Qué se le pidió** | Leer los comentarios del docente en las issues, decirme qué faltaba corregir y preparar los cambios de la issue #6, mostrándomelos antes de subirlos. |
| **Qué entregó** | Un resumen de las correcciones pendientes y el archivo `docs/diagramas/01_casos_de_uso.md` con los tres ajustes pedidos por el docente. |
| **Qué se cambió o descartó, y por qué** | Se quitó "Verificar credenciales con bcrypt y sal", porque es un detalle técnico. "Revalidar cupos" dejó de ser un caso de uso y quedó como un paso en la descripción de "Confirmar reserva". La flecha punteada "hereda" se cambió por una generalización entre Superadministrador y Administrador. Como Mermaid no dibuja el triángulo hueco en ese tipo de diagrama, se agregó uno pequeño aparte con la notación UML correcta. |
| **Cómo se probó** | La IA dibujó los dos diagramas en un navegador sin errores y me mostró una vista previa antes de subir el cambio. El docente aprobó la issue #6 en la revisión del 11/12. |
| **Issue o commit** | Issue #6; commit [f0b515a](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/f0b515a). |

**Validación** (la marca Francisco al revisar):

- [ ] Leí la bitácora y refleja lo que hice.
- [ ] Puedo explicar los diagramas y el cálculo del precio en la defensa.
- [ ] Los diagramas se ven bien en GitHub.
