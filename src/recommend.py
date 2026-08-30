import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

ARTIST_FILE = ROOT / "outputs" / "artist_intelligence.jsonl"
BRIEF_FILE = ROOT / "outputs" / "hirer_requirements.json"
MEDIA_FILE = ROOT / "outputs" / "media_analysis.json"

OUTPUT_FILE = ROOT / "outputs" / "recommendations.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path):
    records = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line:
                records.append(json.loads(line))

    return records


def get_media_summaries():
    data = load_json(MEDIA_FILE)

    return {
        item["artist_id"]: item
        for item in data.get("artists", [])
    }


def category_match(artist, brief):
    return artist.get("category") == brief.get("category")


def claim_terms(artist):
    terms = set()

    claims = artist.get("profile_claims", {})

    for value in claims.values():

        for term in value.get("matched_terms", []):
            terms.add(term.lower())

    return terms


def brief_terms(brief):
    terms = set()

    for value in brief.get("constraints", []):
        terms.add(value.lower())

    for value in brief.get("preferences", []):
        terms.add(value.lower())

    return terms


def calculate_score(artist, brief, media_summary):
    score = 0
    reasons = []

    artist_terms = claim_terms(artist)
    required_terms = brief_terms(brief)

    # --------------------------------------------------
    # 1. Category match
    # --------------------------------------------------

    if category_match(artist, brief):
        score += 3
        reasons.append("category match")

    else:
        return 0, ["category mismatch"]

    # --------------------------------------------------
    # 2. Profile claim matching
    # --------------------------------------------------

    matched_claims = artist_terms.intersection(required_terms)

    if matched_claims:
        claim_score = min(len(matched_claims) * 2, 6)
        score += claim_score

        reasons.append(
            "profile claims match: "
            + ", ".join(sorted(matched_claims))
        )

    # --------------------------------------------------
    # 3. Media evidence
    # --------------------------------------------------

    valid_images = media_summary.get("valid_images", 0)
    valid_videos = media_summary.get("valid_videos", 0)

    if valid_images > 0 or valid_videos > 0:

        score += 2

        reasons.append(
            f"media inspected ({valid_images} images, "
            f"{valid_videos} videos)"
        )

    # --------------------------------------------------
    # 4. Observable visual signals
    # --------------------------------------------------

    visual = media_summary.get(
        "observable_visual_signals",
        {}
    )

    orientations = visual.get(
        "orientations",
        {}
    )

    if "portrait" in orientations:
        if "portrait" in required_terms:
            score += 2
            reasons.append(
                "portrait-oriented media observed"
            )

    if "square_or_near_square" in orientations:
        if "product" in required_terms:
            score += 1
            reasons.append(
                "square/near-square media observed"
            )

    # --------------------------------------------------
    # 5. Lighting / color signals
    # --------------------------------------------------

    lighting = visual.get(
        "lighting",
        {}
    )

    color_levels = visual.get(
        "color_levels",
        {}
    )

    if "clean" in required_terms:

        if lighting.get("balanced", 0) > 0:
            score += 1
            reasons.append(
                "balanced lighting observed"
            )

    if "natural" in required_terms:

        if lighting.get("balanced", 0) > 0:
            score += 1
            reasons.append(
                "balanced visual treatment observed"
            )

    # --------------------------------------------------
    # 6. Evidence quality
    # --------------------------------------------------

    evidence_status = artist.get(
        "overall_evidence_status",
        "unknown"
    )

    if evidence_status == "media_inspected":
        score += 2
        reasons.append(
            "media-backed evidence available"
        )

    elif evidence_status == "profile_claims_available":
        reasons.append(
            "profile claims available; "
            "media evidence limited"
        )

    return score, reasons


def recommendation_for_brief(
    brief,
    artists,
    media_summaries
):

    candidates = []

    for artist in artists:

        media_summary = media_summaries.get(
            artist["artist_id"],
            {}
        )

        score, reasons = calculate_score(
            artist,
            brief,
            media_summary
        )

        if score <= 0:
            continue

        candidates.append({
            "artist_id": artist["artist_id"],
            "category": artist["category"],
            "score": score,
            "reasons": reasons,
            "evidence_status": media_summary.get(
                "evidence_status",
                artist.get(
                    "overall_evidence_status",
                    "unknown"
                )
            ),
        })

    candidates.sort(
        key=lambda x: (
            x["score"],
            x["evidence_status"] == "media_inspected"
        ),
        reverse=True
    )

    return candidates[:2]


def main():

    artists = load_jsonl(
        ARTIST_FILE
    )

    briefs = load_json(
        BRIEF_FILE
    )

    media_summaries = get_media_summaries()

    recommendations = []

    for brief in briefs:

        ranked = recommendation_for_brief(
            brief,
            artists,
            media_summaries
        )

        recommendations.append({
            "brief_id": brief["brief_id"],
            "category": brief["category"],
            "recommendations": ranked,
            "recommendation_count": len(ranked),
            "note": (
                "Ranking combines category fit, "
                "profile claims, and supplied media evidence. "
                "Unknown capabilities are not treated as demonstrated."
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
            recommendations,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Recommendations generated for "
        f"{len(recommendations)} briefs"
    )

    print(
        f"Saved: {OUTPUT_FILE}"
    )

    for item in recommendations:

        print()
        print(item["brief_id"])

        for index, rec in enumerate(
            item["recommendations"],
            start=1
        ):

            print(
                f"  {index}. "
                f"{rec['artist_id']} "
                f"(score={rec['score']}, "
                f"evidence={rec['evidence_status']})"
            )


if __name__ == "__main__":
    main()