"""Alertas de gobernanza: log local siempre, webhook opcional.

Principio del lab: **el monitoreo no depende de ningún servicio pago**.
Toda alerta queda en `alertas.jsonl` (append-only, igual que
`decisiones_promocion.jsonl` de `lab-nivel2-cicd`) sin importar nada más.
Si además configuras la variable de entorno `SLACK_WEBHOOK_URL` (un
webhook entrante de Slack, gratuito en el free tier de cualquier
workspace), la alerta también se intenta enviar ahí -- pero un fallo de
red o un webhook no configurado nunca debe romper el pipeline de
monitoreo, por eso todo el envío está en un `try/except` silencioso.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

RUTA_ALERTAS = Path(__file__).resolve().parent.parent / "alertas.jsonl"

NIVELES_VALIDOS = {"info", "advertencia", "critico"}


def enviar_alerta(mensaje: str, nivel: str = "info", contexto: dict | None = None) -> dict:
    """Registra una alerta localmente y, si está configurado, la reenvía
    a un webhook de Slack. Siempre devuelve el registro de la alerta,
    incluso si el webhook falla."""
    if nivel not in NIVELES_VALIDOS:
        raise ValueError(f"Nivel de alerta inválido: {nivel!r} (válidos: {NIVELES_VALIDOS})")

    registro = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "nivel": nivel,
        "mensaje": mensaje,
        "contexto": contexto or {},
    }

    with open(RUTA_ALERTAS, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    emoji = {"info": "ℹ️", "advertencia": "⚠️", "critico": "🚨"}[nivel]
    print(f"{emoji} [{nivel.upper()}] {mensaje}")

    _intentar_webhook_slack(registro)
    return registro


def _intentar_webhook_slack(registro: dict) -> None:
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return  # No configurado -- esto es la ruta normal en el lab local, no un error.
    try:
        texto = f"[{registro['nivel'].upper()}] {registro['mensaje']}"
        requests.post(webhook_url, json={"text": texto}, timeout=5)
    except requests.RequestException as exc:
        # Una alerta que no se pudo reenviar a Slack sigue viva en el log
        # local -- nunca se pierde, y nunca tumba el pipeline.
        print(f"(no se pudo enviar la alerta a Slack: {exc})")
