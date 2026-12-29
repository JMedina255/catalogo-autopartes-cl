# Handoff
- **Última sesión:** 2026-12-29
- **Completado:** Implementado extractor manual `tools/ml-api/` (`auth.py` OAuth Chile, `fetch_prices.py` con límite 40 y auto-refresh 401, `queries.json`, `.env.example`, `README.md`), `.gitignore` y validado modo `--mock`.
- **Decisiones vigentes:** Usar Redirect URI `https://github.com/JMedina255/catalogo-autopartes-cl`, filtro `condition=new` + exclusión de ruido y fórmula `pricing.md` (`Costo Máx. c/IVA`).
- **Siguiente paso inmediato (1 sola prioridad):** Esperar aprobación de `monitor-repuestos-local` en DevCenter, cargar `ML_CLIENT_SECRET` en `.env`, correr `auth.py` (`--url` / `--exchange`) y generar el primer `reports/resumen_precios.md` real.
- **Pendientes críticos / riesgos:** Validar puntos de despacho Mercado Envíos desde Iquique y confirmar factura afecta por unidad en locales de la ruta.
- **Archivos modificados:** .gitignore, tools/ml-api/*, roadmap.md, currentstate.md, handoff.md.
