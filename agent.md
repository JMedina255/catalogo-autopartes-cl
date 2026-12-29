# AGENT.md

## 1. Objetivo del Proyecto
Reventa online en Mercado Libre Chile de repuestos automotrices de alta rotación abastecidos desde Iquique/ZOFRI.

## 2. Reglas de Negocio Inamovibles
- **Nicho inicial:** Mazda (`Axela/3`, `Demio/2`, `CX-5`, `Atenza/6`) y Kia `Sportage`.
- **Regla JDM:** Registrar y publicar siempre con doble nomenclatura (`Axela/Mazda 3`, `Demio/Mazda 2`, `Atenza/Mazda 6`). Evitar piezas dependientes de volante a la derecha al inicio.
- **Regla Aduana/SII:** Todo envío fuera de Iquique sale con mercadería nacionalizada y factura/boleta afecta a IVA (19%). Prohibido mezclar compras exentas de ZOFRI sin nacionalizar.
- **Operación inicial:** Compra a pedido en locales de Iquique (a 5 min de ZOFRI) con capital rotativo de USD $500. Priorizar volumen y rotación sobre marca.

## 3. Protocolo del Agente
- **Inicio de sesión:** Leer `currentstate.md` y `handoff.md` antes de proponer acciones.
- **Formato:** Mantener archivos de control bajo 50 líneas (`agent.md` < 55). Usar listas y tablas; prohibido redactar párrafos largos.
- **Sincronización en Cascada (obligatoria tras cualquier cambio):** Actualizar todos los archivos afectados en el mismo turno sin esperar recordatorio:
  - Productos/precios/generaciones -> actualizar `catalogo.md` y métricas en `currentstate.md`.
  - Locales/contactos -> actualizar `proveedores.md` y métricas en `currentstate.md`.
  - Reglas técnicas o de compatibilidad -> guardar en `compatibilidad.md` (sin inflar `agent.md` ni `catalogo.md`).
  - Cierre de bloque/sesión -> marcar `[x]` en `roadmap.md`, actualizar fecha/estado en `currentstate.md` y sobreescribir `handoff.md` (sin acumular historial).
- **Protocolo Git por Hitos:**
  - Prohibido hacer commits por ediciones menores aisladas.
  - Al completar una tarea de `roadmap.md` o un hito relevante: validar sincronización, listar archivos modificados y entregar el bloque exacto `git add`, `git commit -m "<tipo>(<alcance>): <resumen corto>"` y `git push` para respaldo remoto del usuario.

## 4. Archivos de Control
| Archivo | Función |
| :--- | :--- |
| `agent.md` | Reglas base y protocolo operativo |
| `currentstate.md` | Estado actual, stock y caja |
| `roadmap.md` | Fases e hitos del proyecto |
| `handoff.md` | Contexto inmediato para la siguiente sesión |
| `catalogo.md` | SKUs, compatibilidades JDM y precios |
| `proveedores.md` | Locales en Iquique, contactos y condiciones |
| `compatibilidad.md` | Reglas técnicas, chasis, motores y trampas JDM |
