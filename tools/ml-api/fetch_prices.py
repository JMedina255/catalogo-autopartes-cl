#!/usr/bin/env python3
"""Manual price extractor for Mercado Libre Chile (MLC) targeting R01-R07."""

from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

from auth import ENV_PATH, refresh_access_token

ROOT_DIR = Path(__file__).resolve().parents[2]
QUERIES_PATH = Path(__file__).resolve().parent / "queries.json"
REPORT_PATH = ROOT_DIR / "reports" / "resumen_precios.md"
DATA_PATH = ROOT_DIR / "data" / "precios_ml.json"

ML_SEARCH_URL = "https://api.mercadolibre.com/sites/MLC/search"
SEARCH_LIMIT = 40

# Reference pricing assumptions from pricing.md (confirm exact fees in ML simulator).
COMMISSION_RATE = 0.16
TARGET_MARGIN_RATE = 0.22
FIXED_FEE_UNDER_19990 = 1000
FREE_SHIPPING_OVER_19990 = 3500
FREE_SHIPPING_THRESHOLD = 19990


def normalize_text(value: str) -> str:
    """Lowercase and strip diacritics for reliable keyword matching."""
    decomposed = unicodedata.normalize("NFKD", value.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def fetch_mlc_search(query: str, token: str) -> tuple[list[dict], str]:
    """Query MLC search endpoint (condition=new, limit=40) with single 401 refresh."""
    params = {"q": query, "condition": "new", "limit": SEARCH_LIMIT}

    def _call(bearer: str) -> requests.Response:
        return requests.get(
            ML_SEARCH_URL,
            params=params,
            headers={"Authorization": f"Bearer {bearer}", "Accept": "application/json"},
            timeout=20,
        )

    resp = _call(token)
    if resp.status_code == 401:
        try:
            refreshed = refresh_access_token()
        except RuntimeError:
            refreshed = None
        if refreshed:
            token = refreshed
            resp = _call(token)

    if not resp.ok:
        raise RuntimeError(f"Error HTTP {resp.status_code} consultando '{query}': {resp.text[:200]}")
    return resp.json().get("results", []), token


def build_mock_results(item: dict) -> list[dict]:
    """Generate deterministic mock listings including noise to test filtering."""
    base_prices = {
        "R01-A": [29990, 32990, 34990, 37500, 41990],
        "R01-B": [27990, 31500, 33990, 36990, 39990],
        "R02-A": [24990, 28990, 31990, 35990, 42990],
        "R02-B": [21990, 25990, 27990, 31990, 36500],
        "R03-A": [17990, 19990, 22990, 24990, 28990],
        "R03-B": [16990, 19990, 21990, 24500, 27990],
        "R04-A": [23990, 26990, 29990, 34990, 39990],
        "R04-B": [19990, 22990, 25990, 28990, 33990],
        "R05-A": [36990, 41990, 44990, 49990, 54990],
        "R06-A": [34990, 38990, 42990, 47990, 52990],
        "R06-B": [32990, 36990, 39990, 44990, 49990],
        "R07-A": [34990, 39990, 44990, 48990, 55990],
        "R07-B": [17990, 19990, 22990, 25990, 29990],
    }
    sub_id = item["sub_id"]
    prices = base_prices.get(sub_id, [22990, 25990, 28990, 31990, 35990])
    noise_word = item["excluir"][0] if item.get("excluir") else "usado"

    listings = [
        {
            "title": f"{item['repuesto']} {noise_word} liquidacion",
            "price": max(5000, item["precio_min_clp"] - 4000),
            "currency_id": "CLP",
            "permalink": f"https://articulo.mercadolibre.cl/MLC-mock-{sub_id.lower()}-noise",
        }
    ]
    for idx, price in enumerate(prices, start=1):
        listings.append(
            {
                "title": f"{item['repuesto']} Alternativo Calidad OEM #{idx}",
                "price": price,
                "currency_id": "CLP",
                "permalink": f"https://articulo.mercadolibre.cl/MLC-mock-{sub_id.lower()}-{idx}",
            }
        )
    return listings


def filter_listings(raw_results: list[dict], exclude_words: list[str], min_price: int) -> list[dict]:
    """Keep CLP listings above min_price whose title contains no excluded terms."""
    patterns = [
        re.compile(rf"(?<!\w){re.escape(normalize_text(w))}(?!\w)")
        for w in exclude_words
        if w.strip()
    ]
    valid: list[dict] = []
    for row in raw_results:
        title = str(row.get("title") or "")
        price = row.get("price")
        currency = row.get("currency_id", "CLP")
        if currency != "CLP" or not isinstance(price, (int, float)) or price < min_price:
            continue
        norm_title = normalize_text(title)
        if any(pat.search(norm_title) for pat in patterns):
            continue
        valid.append({"title": title, "price_clp": int(round(price)), "permalink": row.get("permalink", "")})
    return valid


def compute_max_buy_cost(median_clp: int) -> int:
    """Compute max purchase cost (c/IVA) per pricing.md inverse formula."""
    if median_clp <= 0:
        return 0
    shipping_or_fixed = (
        FREE_SHIPPING_OVER_19990 if median_clp >= FREE_SHIPPING_THRESHOLD else FIXED_FEE_UNDER_19990
    )
    return max(0, int(round(median_clp * (1 - COMMISSION_RATE - TARGET_MARGIN_RATE) - shipping_or_fixed)))


def summarize_item(item: dict, valid: list[dict]) -> dict:
    """Compute min/median/max, top 3 reference links, and max buy cost."""
    if not valid:
        return {
            "id": item["id"],
            "sub_id": item["sub_id"],
            "repuesto": item["repuesto"],
            "query": item["query"],
            "muestras": 0,
            "min_clp": 0,
            "mediana_clp": 0,
            "max_clp": 0,
            "costo_max_compra_iva_clp": 0,
            "top_3_links": [],
        }
    prices = [x["price_clp"] for x in valid]
    median_clp = int(round(statistics.median(prices)))
    ranked = sorted(valid, key=lambda x: (abs(x["price_clp"] - median_clp), x["price_clp"]))
    return {
        "id": item["id"],
        "sub_id": item["sub_id"],
        "repuesto": item["repuesto"],
        "query": item["query"],
        "muestras": len(valid),
        "min_clp": min(prices),
        "mediana_clp": median_clp,
        "max_clp": max(prices),
        "costo_max_compra_iva_clp": compute_max_buy_cost(median_clp),
        "top_3_links": ranked[:3],
    }


def format_clp(amount: int) -> str:
    return f"${amount:,}".replace(",", ".")


def write_outputs(summaries: list[dict], mode: str, timestamp: str) -> None:
    """Write reports/resumen_precios.md and data/precios_ml.json."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "generated_at": timestamp,
        "mode": mode,
        "assumptions": {
            "commission_rate": COMMISSION_RATE,
            "target_margin_rate": TARGET_MARGIN_RATE,
            "fixed_fee_under_19990_clp": FIXED_FEE_UNDER_19990,
            "free_shipping_over_19990_clp": FREE_SHIPPING_OVER_19990,
        },
        "items": summaries,
    }
    DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Resumen Precios Mercado Libre Chile ({mode.upper()})",
        f"- **Fecha:** {timestamp} | **Supuestos `pricing.md`:** Comisión {int(COMMISSION_RATE*100)}% + Margen {int(TARGET_MARGIN_RATE*100)}% + Envío/Fijo (`${FREE_SHIPPING_OVER_19990}` >= `$19.990` / `${FIXED_FEE_UNDER_19990}` < `$19.990`).",
        "",
        "| Sub-ID | Repuesto | Muestras | Mín. CLP | Mediana CLP | Máx. CLP | Costo Máx. c/IVA | Top Ref. |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for s in summaries:
        top_link = f"[Ver #1]({s['top_3_links'][0]['permalink']})" if s["top_3_links"] else "-"
        lines.append(
            f"| {s['sub_id']} | {s['repuesto']} | {s['muestras']} | "
            f"{format_clp(s['min_clp'])} | **{format_clp(s['mediana_clp'])}** | "
            f"{format_clp(s['max_clp'])} | **{format_clp(s['costo_max_compra_iva_clp'])}** | {top_link} |"
        )
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Extractor manual de precios MLC para R01-R07.")
    parser.add_argument("--mock", action="store_true", help="Ejecuta con datos simulados sin API.")
    args = parser.parse_args()

    load_dotenv(ENV_PATH)
    token = os.getenv("ML_ACCESS_TOKEN", "").strip()
    if not args.mock and not token:
        print("[ERROR] Falta ML_ACCESS_TOKEN en .env. Ejecuta auth.py o usa --mock.", file=sys.stderr)
        return 1

    queries = json.loads(QUERIES_PATH.read_text(encoding="utf-8"))
    summaries: list[dict] = []
    for item in queries:
        if args.mock:
            raw = build_mock_results(item)
        else:
            raw, token = fetch_mlc_search(item["query"], token)
        valid = filter_listings(raw, item.get("excluir", []), int(item.get("precio_min_clp", 0)))
        summaries.append(summarize_item(item, valid))

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    mode = "mock" if args.mock else "live"
    write_outputs(summaries, mode, timestamp)
    print(f"OK ({mode}): {len(summaries)} ítems -> {REPORT_PATH.relative_to(ROOT_DIR)} y {DATA_PATH.relative_to(ROOT_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
