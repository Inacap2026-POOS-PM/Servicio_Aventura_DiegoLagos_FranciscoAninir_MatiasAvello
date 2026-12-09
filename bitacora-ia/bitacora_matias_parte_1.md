# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 4 | 28/11/2026 | Matías Avello | Definir quién registra la reserva y qué cuentas necesitan acceso | #2 (relacionadas: #1 y #6) | — |

---

## Registros

### 4 · 04/12/2026 · Alcance inicial y roles de acceso (parte 1)

| | |
|---|---|
| **Fecha** | 28/11/2026 (fecha en que se documentó la conversación inicial). |
| **Quién la usó** | Matías Avello. |
| **Herramienta y modelo** | ChatGPT (OpenAI). La versión del modelo no quedó registrada. |
| **Qué se le pidió** | Le pedí que revisara la guía de la ES4 y las cuatro imágenes de apoyo para planificar el sistema antes de programar. Mi duda era quién inicia sesión cuando un cliente compra un paquete y qué función tendría el superadministrador. |
| **Qué entregó** | Ordenó el alcance en cuatro módulos (destinos, paquetes, reservas y gestión del sistema) y describió quién interviene en la venta. El agente consulta los paquetes disponibles y registra la reserva a nombre del cliente. El administrador gestiona destinos y paquetes y consulta las reservas de la agencia. |
| **Qué se cambió o descartó, y por qué** | En el diagrama de referencia aparecen el agente de ventas y el administrador. Decidí incorporar un tercer rol con inicio de sesión, el superadministrador. La primera cuenta tendrá ese rol para poder crear las demás y asignarles permisos. El cliente queda identificado en su ficha porque quien opera el sistema durante la venta es el agente. |
| **Cómo se probó** | La revisión fue documental. Contrasté el flujo de negocio con el diagrama de casos de uso y revisé un ejemplo de compra de dos cupos. En la reserva deben poder identificarse tanto el cliente que compra como el agente que la registra. La prueba de permisos en la aplicación queda para la implementación. |
| **Issue o commit** | Mi aporte se relaciona con la issue #2 (requerimientos no funcionales) por la definición de acceso y permisos. También sirve de referencia para las issues #1 (requerimientos funcionales) y #6 (casos de uso). |
