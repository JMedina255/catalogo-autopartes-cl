# Extractor Manual MLC (`tools/ml-api`)

Consulta precios en Mercado Libre Chile (`R01–R07`) para llevar referencia a terreno.

## 1. Instalación y `.env`
```bash
python -m venv .venv   # Activar: .venv\Scripts\activate (Win) | source .venv/bin/activate
pip install requests python-dotenv
cp tools/ml-api/.env.example .env
```
Completa `ML_CLIENT_ID` y `ML_CLIENT_SECRET` en `.env`.

## 2. Autorización OAuth (una vez / cada 6h)
```bash
python tools/ml-api/auth.py --url
python tools/ml-api/auth.py --exchange <CODE>
python tools/ml-api/auth.py --refresh
```

## 3. Ejecución
```bash
python tools/ml-api/fetch_prices.py --mock   # Prueba sin token
python tools/ml-api/fetch_prices.py          # Consulta real API MLC
```
Salidas: `reports/resumen_precios.md` y `data/precios_ml.json`.
