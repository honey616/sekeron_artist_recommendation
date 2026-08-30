import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REQUIREMENTS_FILE = ROOT / "outputs" / "hirer_requirements.json"
INTELLIGENCE_FILE = ROOT / "outputs" / "artist_intelligence.jsonl"
MEDIA_FILE = ROOT / "outputs" / "media_analysis.json"

OUTPUT_FILE = ROOT / "outputs" / "updated_recommendation.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path):
    records = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            records.append(json.loads(line))

    return records


def build_indexes():
    requirements = load_json(REQUIREMENTS_FILE)
    intelligence = load_jsonl(INTELLIGENCE_FILE)
    media_data = load_json(MEDIA_FILE)

    intelligence_by_id = {
        item["artist_id"]: item
        for item in intelligence
    }

    media_by_id = {
        item["artist_id"]: item
        for item in media_data.get("artists", [])
    }

    return requirements, intelligence_by_id, media_by_id


def calculate_score(brief, artist, media):
    score = 0
    reasons = []

    brief_category = brief.get("category", "")
    artist_category = artist.get("category", "")

    # Category match
    if brief_category == artist_category:
        score += 4
        reasons.append("category match")
    else:
        return 0, ["category mismatch"]

    # Profile claim matching
    profile_claims = artist.get("profile_claims", {})

    all_claim_terms = []

    for claim in profile_claims.values():
        if isinstance(claim, dict):
            all_claim_terms.extend(
                claim.get("matched_terms", [])
            )

    brief_text = brief.get("brief_text", "").lower()

    matched_claims = []

    for term in set(all_claim_terms):
        if term.lower() in brief_text:
            matched_claims.append(term)

    if matched_claims:
        score += min(len(matched_claims) * 2, 4)

        reasons.append(
            "profile claims match: "
            + ", ".join(sorted(matched_claims))
        )

    # Media evidence
    valid_images = media.get("valid_images", 0)
    valid_videos = media.get("valid_videos", 0)

    if valid_images > 0 or valid_videos > 0:
        score += 1

        reasons.append(
            f"media inspected ({valid_images} images, "
            f"{valid_videos} videos)"
        )

    # Observable media signals
    signals = media.get(
        "observable_visual_signals",
        {}
    )

    orientations = signals.get("orientations", {})
    lighting = signals.get("lighting", {})
    color_levels = signals.get("color_levels", {})

    # Vertical requirement
    if "vertical" in brief.get("constraints", []):
        if orientations.get("portrait", 0) > 0:
            score += 2
            reasons.append(
                "portrait/vertical media observed"
            )

    # Product requirement
    if "product" in brief.get("constraints", []):
        if (
            orientations.get("square_or_near_square", 0) > 0
        ):
            score += 1
            reasons.append(
                "square/near-square media observed"
            )

        if lighting.get("balanced", 0) > 0:
            score += 1
            reasons.append(
                "balanced lighting observed"
            )

    # Event requirement
    if "event" in brief.get("constraints", []):
        if valid_images > 0 or valid_videos > 0:
            score += 1
            reasons.append(
                "media available for event-related work"
            )

    # Style preferences
    preferences = brief.get("preferences", [])

    if "clean" in preferences:
        if lighting.get("balanced", 0) > 0:
            score += 1
            reasons.append(
                "balanced visual presentation observed"
            )

    if "natural" in preferences:
        if color_levels.get("moderate", 0) > 0:
            score += 1
            reasons.append(
                "moderate color treatment observed"
            )

    # Evidence status
    evidence_status = media.get(
        "evidence_status",
        "unknown"
    )

    if evidence_status == "media_inspected":
        final_evidence = "media_inspected"
    else:
        final_evidence = "profile_claims_available"

    return score, reasons, final_evidence


def recommend_for_brief(
    brief,
    intelligence_by_id,
    media_by_id
):
    candidates = []

    for artist_id, artist in intelligence_by_id.items():

        if artist.get("category") != brief.get("category"):
            continue

        media = media_by_id.get(
            artist_id,
            {
                "valid_images": 0,
                "valid_videos": 0,
                "observable_visual_signals": {},
                "evidence_status": "no_media_evidence"
            }
        )

        result = calculate_score(
            brief,
            artist,
            media
        )

        score = result[0]
        reasons = result[1]
        evidence_status = (
            result[2]
            if len(result) > 2
            else "unknown"
        )

        if score <= 0:
            continue

        candidates.append({
            "artist_id": artist_id,
            "category": artist.get("category"),
            "score": score,
            "reasons": reasons,
            "evidence_status": evidence_status
        })

    candidates.sort(
        key=lambda x: (
            -x["score"],
            x["artist_id"]
        )
    )

    return candidates[:2]


def main():

    requirements, intelligence_by_id, media_by_id = (
        build_indexes()
    )

    output = []

    for brief in requirements:

        recommendations = recommend_for_brief(
            brief,
            intelligence_by_id,
            media_by_id
        )

        output.append({
            "brief_id": brief["brief_id"],
            "category": brief["category"],
            "recommendations": recommendations,
            "recommendation_count": len(
                recommendations
            ),
            "decision_note": (
                "Recommendations combine category fit, "
                "profile claims, and observable media "
                "signals. Profile claims are not treated "
                "as proof. Media observations are limited "
                "to measurable visual properties."
            )
        })

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            output,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Updated recommendations generated "
        f"for {len(output)} briefs"
    )

    print(
        f"Saved: {OUTPUT_FILE}"
    )

    for item in output:

        print()
        print(item["brief_id"])

        for index, recommendation in enumerate(
            item["recommendations"],
            start=1
        ):
            print(
                f"  {index}. "
                f"{recommendation['artist_id']} "
                f"(score={recommendation['score']}, "
                f"evidence="
                f"{recommendation['evidence_status']})"
            )


if __name__ == "__main__":
    main()