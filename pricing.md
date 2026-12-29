# PRICING.md

## 1. Variables Editables (Mercado Libre Chile)
| Variable | Valor ref. (a confirmar en simulador ML) | Regla |
| :--- | :--- | :--- |
| Comisión Clásica / Premium | ~16% / ~20% | Según categoría autopartes |
| Costo fijo (`< $19.990`) | Cargo fijo ML por unidad | Aplica bajo `$19.990` |
| Envío gratis (`>= $19.990`) | Aporte vendedor según peso/tramo | Validar tarifa desde Iquique |
| Margen neto objetivo | 20% – 25% sobre Precio ML | Mínimo viable: 15% |

## 2. Fórmulas Operativas
- **Precio Venta Mínimo (Fórmula directa):**
  `Precio ML = (Costo c/IVA + Costo fijo o Envío + Margen objetivo) / (1 - % Comisión ML)`
- **Costo Máximo de Compra en Terreno (Fórmula inversa / Techo c/IVA):**
  `Costo Máximo c/IVA = Precio ML Ref - Comisión ML - Envío/Fijo - Margen Objetivo`
- **Nota fiscal/ML:** Verificar cargo exacto en el simulador oficial de ML antes de publicar. El IVA de venta se compensa con el crédito fiscal de la factura afecta de compra (19%).

## 3. Semáforo en Terreno (Decisión de Compra)
| Estado | Margen neto estimado | Acción |
| :--- | :--- | :--- |
| **Verde** | `>= 22%` | Comprar / Publicar prioritario |
| **Amarillo** | `15% – 21%` | Evaluar kit/pack o negociar costo |
| **Rojo** | `< 15%` o sin factura afecta IVA | Descartar inmediato |
