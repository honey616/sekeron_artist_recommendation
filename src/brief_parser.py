import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INGESTED_FILE = ROOT / "outputs" / "ingested_data.json"
OUTPUT_FILE = ROOT / "outputs" / "hirer_requirements.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def detect_category(text):
    text = text.lower()

    photographer_words = [
        "photographer", "photography", "photos", "photographs",
        "portrait", "shoot", "product photography", "event photography"
    ]

    musician_words = [
        "musician", "music", "band", "singer", "performance",
        "live music", "acoustic", "artist", "guitar", "vocal"
    ]

    video_words = [
        "video editor", "video editing", "reel", "reels",
        "short-form", "short form", "vertical video",
        "instagram", "youtube", "editing"
    ]

    scores = {
        "photographers": sum(word in text for word in photographer_words),
        "musicians": sum(word in text for word in musician_words),
        "video_editors": sum(word in text for word in video_words),
    }

    category = max(scores, key=scores.get)

    if scores[category] == 0:
        category = "unknown"

    return category, scores


def extract_constraints(text):
    text_lower = text.lower()

    constraints = []

    patterns = {
        "location": [
            r"\b(?:in|at|near|based in|from)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,2})",
        ],
        "vertical": [
            r"\bvertical\b",
            r"\b9\s*:\s*16\b",
            r"\b9x16\b",
        ],
        "travel": [
            r"\btravel\b",
            r"\btravel available\b",
        ],
        "commercial": [
            r"\bcommercial\b",
            r"\bbrand\b",
        ],
        "event": [
            r"\bevent\b",
            r"\bevents\b",
        ],
        "portrait": [
            r"\bportrait\b",
            r"\bportraits\b",
        ],
        "product": [
            r"\bproduct\b",
            r"\bproducts\b",
        ],
        "social_media": [
            r"\bsocial media\b",
            r"\binstagram\b",
            r"\breels?\b",
        ],
    }

    for name, regexes in patterns.items():
        for pattern in regexes:
            if re.search(pattern, text, flags=re.IGNORECASE):
                constraints.append(name)
                break

    return sorted(set(constraints))


def extract_preferences(text):
    text_lower = text.lower()

    preferences = []

    keywords = [
        "warm",
        "natural",
        "candid",
        "editorial",
        "cinematic",
        "minimal",
        "clean",
        "energetic",
        "upbeat",
        "acoustic",
        "electronic",
        "professional",
        "creative",
        "fast-paced",
        "fast paced",
        "storytelling",
        "high quality",
    ]

    for keyword in keywords:
        if keyword in text_lower:
            preferences.append(keyword)

    return sorted(set(preferences))


def extract_unknowns(text, category):
    text_lower = text.lower()
    unknowns = []

    if category == "photographers":
        if "budget" not in text_lower and "₹" not in text:
            unknowns.append("budget")
        if "deadline" not in text_lower and "date" not in text_lower:
            unknowns.append("shoot date/deadline")

    elif category == "musicians":
        if "budget" not in text_lower and "₹" not in text:
            unknowns.append("budget")
        if "duration" not in text_lower:
            unknowns.append("performance duration")

    elif category == "video_editors":
        if "budget" not in text_lower and "₹" not in text:
            unknowns.append("budget")
        if "deadline" not in text_lower:
            unknowns.append("editing deadline")

    else:
        unknowns.append("artist category")

    return unknowns


def parse_brief(file_name, text):
    category, category_scores = detect_category(text)

    return {
        "brief_id": Path(file_name).stem,
        "source_file": file_name,
        "category": category,
        "category_scores": category_scores,
        "brief_text": clean_text(text),
        "constraints": extract_constraints(text),
        "preferences": extract_preferences(text),
        "assumptions": [],
        "contradictions": [],
        "unknowns": extract_unknowns(text, category),
    }


def main():
    data = load_json(INGESTED_FILE)

    briefs = []

    for brief in data.get("hirer_briefs", []):
        file_name = brief.get("file")

        if not file_name:
            continue

        file_path = ROOT / file_name

        if not file_path.exists():
            print(f"Warning: file not found: {file_path}")
            continue

        text = read_text(file_path)

        parsed = parse_brief(
            file_path.name,
            text
        )

        briefs.append(parsed)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            briefs,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"Hirer briefs parsed: {len(briefs)}")
    print(f"Saved: {OUTPUT_FILE}")

    for brief in briefs:
        print(
            f"- {brief['brief_id']}: "
            f"{brief['category']} | "
            f"constraints={len(brief['constraints'])} | "
            f"preferences={len(brief['preferences'])} | "
            f"unknowns={len(brief['unknowns'])}"
        )


if __name__ == "__main__":
    main()