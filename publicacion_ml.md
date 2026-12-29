# PUBLICACION_ML.md

## 1. Estándar de Imágenes (`assets/productos/<Sub-ID>/`)
| Posición | Requisito | Fuente permitida |
| :--- | :--- | :--- |
| **Portada (Foto 1)** | `1200x1200 px`, fondo blanco puro, sin texto ni marcas de agua | Catálogo oficial fabricante o foto en mesón sin fondo |
| **Fotos 2–3** | Reales de la pieza: pines, conector, medidas y caja | Foto propia en terreno / local Iquique |

- **Almacenamiento:** Carpeta `assets/` ignorada en `.gitignore` para no versionar imágenes locales pesadas.

## 2. Estructura de Título (Máx. 60 caracteres)
- **Fórmula:** `[Repuesto] + [Doble Nomenclatura JDM/Chile] + [Chasis/Motor] + [Años]`
- **Ejemplo 1 (53 car.):** `Kit Filtros Mazda Axela 3 Cx5 Atenza 6 Skyactiv 13-18`
- **Ejemplo 2 (53 car.):** `Bobina Encendido Mazda Demio 2 Axela 3 Skyactiv 13-18`

## 3. Checklist de Publicación Manual (Primeros 5–8 SKUs)
- [ ] **Estabilidad previa:** SKU en estado `"Listo p/ publicar"` (`2` proveedores + OEM + factura IVA en `catalogo.md`).
- [ ] **Categoría correcta:** Seleccionar categoría exacta de autopartes y completar ficha técnica (`OEM`, marca).
- [ ] **Tabla nativa de compatibilidades:** Cargar chasis, motor y años exactos de `compatibilidad.md` (no mezclar `MZR`/`Skyactiv` ni `EPB`/manual).
- [ ] **Simulador ML:** Validar comisión exacta y tarifa de envío real desde Iquique antes de activar.
- [ ] **Stock visible:** Máximo `1–2` unidades activas en la publicación.
- [ ] **Nota obligatoria en descripción:** `"CONFIRMAR COMPATIBILIDAD CON PATENTE O VIN (CHASIS) ANTES DE COMPRAR."`
