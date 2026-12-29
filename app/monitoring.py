"""
Suivi des analyses : durée, score, succès ou erreur.

Aucune donnée du CV (texte, nom, e-mail, téléphone) n'est enregistrée.
Chaque événement est écrit dans les logs et, si SUPABASE_URL et
SUPABASE_KEY sont définis, dans la table "analyses".
"""

import json
import os
import time

import requests

from app.services.analyzer import analyze_cv


def _supabase():
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_KEY", "")

    if not url or not key:
        return None

    headers = {"apikey": key, "Authorization": f"Bearer {key}"}

    return f"{url}/rest/v1/analyses", headers


def log_event(event: dict) -> None:
    print("MONITORING " + json.dumps(event), flush=True)

    config = _supabase()

    if config is None:
        return

    url, headers = config

    # Une panne du suivi ne doit jamais bloquer une analyse.
    try:
        requests.post(
            url, headers=headers, json=event, timeout=5
        ).raise_for_status()
    except requests.RequestException as error:
        print(f"MONITORING envoi impossible : {type(error).__name__}", flush=True)


def fetch_events(limit: int = 500) -> list[dict]:
    config = _supabase()

    if config is None:
        return []

    url, headers = config

    response = requests.get(
        url,
        headers=headers,
        params={"select": "*", "order": "created_at.desc", "limit": limit},
        timeout=10,
    )
    response.raise_for_status()

    return response.json()


def analyze_and_log(pdf_file, job_description: str, source: str) -> dict:
    start = time.perf_counter()
    event = {"source": source, "success": False}

    try:
        result = analyze_cv(pdf_file, job_description)
        event.update(
            success=True,
            match_score=result["match_score"],
            matched_count=len(result["matched_skills"]),
            missing_count=len(result["missing_skills"]),
        )
        return result

    except Exception as error:
        event["error_type"] = type(error).__name__
        raise

    finally:
        event["duration_ms"] = round((time.perf_counter() - start) * 1000)
        log_event(event)
