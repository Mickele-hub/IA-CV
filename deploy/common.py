import os
import sys
from pathlib import Path

import streamlit as st

# Permet d'importer le dossier app/ situé à la racine du dépôt.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def load_secrets() -> None:
    """Recopie les secrets Streamlit dans les variables d'environnement."""
    try:
        for name in ("SUPABASE_URL", "SUPABASE_KEY", "ADMIN_PASSWORD"):
            if name in st.secrets:
                os.environ[name] = str(st.secrets[name])
    except FileNotFoundError:
        pass  # En local, sans fichier secrets.toml.
