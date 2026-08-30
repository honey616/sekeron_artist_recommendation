import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


ROOT = Path(__file__).resolve().parents[1]
RECOMMENDATIONS_FILE = ROOT / "outputs" / "updated_recommendation.json"


app = FastAPI(
    title="SEKERON Artist Recommendation API",
    description="Artist recommendation API based on hirer requirements.",
    version="1.0.0",
)


class RecommendationRequest(BaseModel):
    brief_id: str


def load_recommendations():
    if not RECOMMENDATIONS_FILE.exists():
        raise FileNotFoundError(
            f"Recommendation file not found: {RECOMMENDATIONS_FILE}"
        )

    with open(RECOMMENDATIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/")
def root():
    return {
        "message": "SEKERON Artist Recommendation API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "recommendation_file_exists": RECOMMENDATIONS_FILE.exists(),
    }


@app.get("/recommendations")
def get_all_recommendations():
    try:
        recommendations = load_recommendations()

        return {
            "count": len(recommendations),
            "recommendations": recommendations,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/recommend")
def recommend(request: RecommendationRequest):
    try:
        recommendations = load_recommendations()

        for item in recommendations:
            if item.get("brief_id") == request.brief_id:
                return item

        raise HTTPException(
            status_code=404,
            detail=f"No recommendation found for brief_id: {request.brief_id}"
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )