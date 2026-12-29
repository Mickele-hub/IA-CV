from pathlib import Path
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parents[2]
FINETUNED_MODEL_PATH = BASE_DIR / "models" / "embedding_model"

# Modèle fine-tuné publié sur Hugging Face, utilisé quand les
# poids ne sont pas présents en local (ils sont exclus de git).
HUB_MODEL_NAME = "Mickele-hub/cv-ai-embedding-model"

_model = None


def get_model_source() -> str:
    """
    Dossier local si les poids y sont, sinon le dépôt Hugging Face.
    Le dossier seul ne suffit pas : git le contient sans les poids.
    """

    if (FINETUNED_MODEL_PATH / "model.safetensors").exists():
        return str(FINETUNED_MODEL_PATH)

    return HUB_MODEL_NAME


def get_model():
    """
    Charge le modèle uniquement lorsqu'il est nécessaire.
    """

    global _model

    if _model is None:
        _model = SentenceTransformer(get_model_source())

    return _model


def generate_embedding(text: str):
    """
    Transforme un texte en vecteur.
    """

    model = get_model()

    return model.encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True
    )