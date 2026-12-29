# CURRENTSTATE.md

- **Fecha de actualización:** 2026-12-29
- **Fase actual:** Fase 1 - App ML `monitor-repuestos-local` **En Revisión**; `tools/ml-api/` listo para pruebas.
- **Estado legal/tributario:** Empresa constituida en SII; en trámite de habilitación operativa para estándar local (facturación afecta a IVA).
- **Capital disponible:** ~USD $500 (reservado como capital rotativo para compras a pedido mientras Mercado Pago libera fondos).
- **Modelo operativo:** Compra contra pedido en Iquique (cercanía a 5 min de ZOFRI) + despacho vía Mercado Libre.
- **Herramientas y terreno:** `tools/ml-api/` (`auth.py`, `fetch_prices.py`, `queries.json`) validado en `--mock`; `pricing.md`, `catalogo.md` y ruta en `proveedores.md` listos.
- **Bloqueadores activos:**
  - Aprobación de `monitor-repuestos-local` en DevCenter para cargar `ML_CLIENT_SECRET` y autenticar OAuth.
  - Confirmar locales en Iquique con venta por unidad y factura afecta a IVA (19%) y validar Mercado Envíos.
- **Métricas actuales:** Proveedores validados: 0 (8 por visitar) | Productos cotizados: 0/8 (7 listos p/ cotizar) | Publicaciones activas: 0 | Ventas: 0.
