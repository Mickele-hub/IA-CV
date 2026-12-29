from fastapi import APIRouter
 
from app.services.embedding_service import get_model_source, HUB_MODEL_NAME
from app.services.skill_extractor import load_skills
 
 
router = APIRouter()
 
 
@router.get("/health")
def health():
    """
    Vérifie l'état réel des dépendances critiques de l'app,
    pas juste "le serveur répond".
    """
 
    # D'où le modèle fine-tuné sera-t-il chargé ?
    model_source = (
        "hugging-face"
        if get_model_source() == HUB_MODEL_NAME
        else "local"
    )
 
    # skills.json se charge-t-il correctement ?
    try:
        skills = load_skills()
        skills_status = "ok"
        skills_count = len(skills)
    except Exception as error:
        skills_status = f"error: {error}"
        skills_count = 0
 
    is_healthy = (
        skills_status == "ok"
        and skills_count > 0
    )
 
    return {
        "status": "ok" if is_healthy else "degraded",
        "embedding_model": model_source,
        "skills_status": skills_status,
        "skills_loaded": skills_count,
    }
 