import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "outputs" / "hirer_requirements.json"
OUTPUT_FILE = ROOT / "outputs" / "intent.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_intent(brief):
    category = brief.get("category", "unknown")

    if category == "photographers":
        intent = "hire_photographer"
    elif category == "musicians":
        intent = "hire_musician"
    elif category == "video_editors":
        intent = "hire_video_editor"
    else:
        intent = "unknown"

    return intent


def build_summary(brief):
    category = brief.get("category", "unknown")
    constraints = brief.get("constraints", [])
    preferences = brief.get("preferences", [])
    unknowns = brief.get("unknowns", [])

    parts = []

    if category != "unknown":
        parts.append(f"Needs a {category.replace('_', ' ')}")

    if constraints:
        parts.append(
            "Constraints: " + ", ".join(constraints)
        )

    if preferences:
        parts.append(
            "Preferences: " + ", ".join(preferences)
        )

    if unknowns:
        parts.append(
            "Needs clarification on: " + ", ".join(unknowns)
        )

    return ". ".join(parts)


def parse_intent(brief):
    return {
        "brief_id": brief.get("brief_id"),
        "source_file": brief.get("source_file"),
        "intent": detect_intent(brief),
        "category": brief.get("category"),
        "category_scores": brief.get(
            "category_scores", {}
        ),
        "constraints": brief.get(
            "constraints", []
        ),
        "preferences": brief.get(
            "preferences", []
        ),
        "assumptions": brief.get(
            "assumptions", []
        ),
        "contradictions": brief.get(
            "contradictions", []
        ),
        "unknowns": brief.get(
            "unknowns", []
        ),
        "summary": build_summary(brief),
    }


def main():
    briefs = load_json(INPUT_FILE)

    intents = []

    for brief in briefs:
        result = parse_intent(brief)
        intents.append(result)

        print(
            f"{result['brief_id']}: "
            f"{result['intent']} | "
            f"category={result['category']}"
        )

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
            intents,
            f,
            indent=2,
            ensure_ascii=False
        )

    print()
    print(
        f"Intents generated: {len(intents)}"
    )
    print(
        f"Saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()