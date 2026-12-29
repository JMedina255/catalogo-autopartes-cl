#!/usr/bin/env python3
"""OAuth helper for Mercado Libre Chile (monitor-repuestos-local)."""

from __future__ import annotations

import argparse
import os
import sys
import urllib.parse
from pathlib import Path

import requests
from dotenv import load_dotenv, set_key

ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT_DIR / ".env"
DEFAULT_REDIRECT_URI = "https://github.com/JMedina255/catalogo-autopartes-cl"
ML_AUTH_URL = "https://auth.mercadolibre.cl/authorization"
ML_TOKEN_URL = "https://api.mercadolibre.com/oauth/token"


def _require_env(*keys: str) -> dict[str, str]:
    load_dotenv(ENV_PATH)
    values = {k: os.getenv(k, "").strip() for k in keys}
    missing = [k for k, v in values.items() if not v]
    if missing:
        raise RuntimeError(f"Faltan variables en .env: {', '.join(missing)}")
    return values


def _save_tokens(access_token: str, refresh_token: str | None) -> None:
    ENV_PATH.touch(exist_ok=True)
    set_key(str(ENV_PATH), "ML_ACCESS_TOKEN", access_token)
    if refresh_token:
        set_key(str(ENV_PATH), "ML_REFRESH_TOKEN", refresh_token)


def _post_token(payload: dict[str, str]) -> dict:
    resp = requests.post(
        ML_TOKEN_URL,
        data=payload,
        headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
        timeout=20,
    )
    if not resp.ok:
        detail = ""
        try:
            err_json = resp.json()
            detail = f" ({err_json.get('error', '')}: {err_json.get('message', '')})"
        except ValueError:
            pass
        raise RuntimeError(f"OAuth fallo HTTP {resp.status_code}{detail}")
    return resp.json()


def build_auth_url() -> str:
    """Return the exact Mercado Libre Chile OAuth authorization URL."""
    load_dotenv(ENV_PATH)
    client_id = os.getenv("ML_CLIENT_ID", "").strip()
    if not client_id:
        raise RuntimeError("Falta ML_CLIENT_ID en .env")
    redirect_uri = os.getenv("ML_REDIRECT_URI", "").strip() or DEFAULT_REDIRECT_URI
    params = urllib.parse.urlencode(
        {"response_type": "code", "client_id": client_id, "redirect_uri": redirect_uri}
    )
    return f"{ML_AUTH_URL}?{params}"


def exchange_code(code: str) -> tuple[str, str | None]:
    """Exchange authorization code for access_token and refresh_token."""
    env = _require_env("ML_CLIENT_ID", "ML_CLIENT_SECRET")
    redirect_uri = os.getenv("ML_REDIRECT_URI", "").strip() or DEFAULT_REDIRECT_URI
    data = _post_token(
        {
            "grant_type": "authorization_code",
            "client_id": env["ML_CLIENT_ID"],
            "client_secret": env["ML_CLIENT_SECRET"],
            "code": code.strip(),
            "redirect_uri": redirect_uri,
        }
    )
    access_token = data["access_token"]
    refresh_token = data.get("refresh_token")
    _save_tokens(access_token, refresh_token)
    os.environ["ML_ACCESS_TOKEN"] = access_token
    if refresh_token:
        os.environ["ML_REFRESH_TOKEN"] = refresh_token
    return access_token, refresh_token


def refresh_access_token() -> str | None:
    """Refresh expired access_token using ML_REFRESH_TOKEN and persist in .env."""
    load_dotenv(ENV_PATH)
    client_id = os.getenv("ML_CLIENT_ID", "").strip()
    client_secret = os.getenv("ML_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("ML_REFRESH_TOKEN", "").strip()
    if not (client_id and client_secret and refresh_token):
        return None
    data = _post_token(
        {
            "grant_type": "refresh_token",
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
        }
    )
    access_token = data["access_token"]
    new_refresh = data.get("refresh_token")
    _save_tokens(access_token, new_refresh)
    os.environ["ML_ACCESS_TOKEN"] = access_token
    if new_refresh:
        os.environ["ML_REFRESH_TOKEN"] = new_refresh
    return access_token


def main() -> int:
    parser = argparse.ArgumentParser(description="Helper OAuth para Mercado Libre Chile.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", action="store_true", help="Imprime URL de autorizacion OAuth.")
    group.add_argument("--exchange", metavar="CODE", help="Intercambia code por tokens en .env.")
    group.add_argument("--refresh", action="store_true", help="Renueva ML_ACCESS_TOKEN en .env.")
    args = parser.parse_args()

    try:
        if args.url:
            print(build_auth_url())
        elif args.exchange:
            _, refresh_token = exchange_code(args.exchange)
            print(f"OK: ML_ACCESS_TOKEN guardado en {ENV_PATH.name} (refresh_token={'si' if refresh_token else 'no'}).")
        elif args.refresh:
            token = refresh_access_token()
            if not token:
                print("[ERROR] Faltan ML_CLIENT_ID, ML_CLIENT_SECRET o ML_REFRESH_TOKEN en .env.", file=sys.stderr)
                return 1
            print(f"OK: ML_ACCESS_TOKEN renovado en {ENV_PATH.name}.")
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
