import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

INGESTED_FILE = ROOT / "outputs" / "ingested_data.json"
MEDIA_FILE = ROOT / "outputs" / "media_inventory.json"
OUTPUT_FILE = ROOT / "outputs" / "artist_intelligence.jsonl"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize(text):
    return " ".join(text.lower().split())


def keyword_matches(text, keywords):
    text = normalize(text)
    return [keyword for keyword in keywords if keyword in text]


PHOTOGRAPHER_SIGNALS = {
    "subject_domain": [
        "event", "cafe", "food", "product", "fashion", "portrait",
        "architecture", "interior", "hospitality", "travel", "nature",
        "workshop", "team", "business", "editorial"
    ],
    "style": [
        "portrait", "editorial", "commercial", "documentary",
        "nature", "travel", "fashion"
    ],
}

MUSICIAN_SIGNALS = {
    "genre_style": [
        "acoustic", "electronic", "folk", "rock", "pop",
        "chill", "ballad", "indie", "live"
    ],
    "format": [
        "solo", "duo", "band", "ensemble", "live",
        "performance", "rehearsal"
    ],
}

VIDEO_EDITOR_SIGNALS = {
    "content_format": [
        "video", "music video", "vlog", "event", "cafe",
        "gym", "social", "instagram", "reel", "short"
    ],
    "editing_style": [
        "editing", "edit", "transition", "cut", "montage",
        "color", "subtitle", "text", "graphics"
    ],
}


def build_claims(artist):
    profile = artist.get("profile_text", "")
    category = artist.get("category", "")

    if category == "photographers":
        signal_groups = PHOTOGRAPHER_SIGNALS
    elif category == "musicians":
        signal_groups = MUSICIAN_SIGNALS
    else:
        signal_groups = VIDEO_EDITOR_SIGNALS

    claims = {}

    for dimension, keywords in signal_groups.items():
        matches = keyword_matches(profile, keywords)

        claims[dimension] = {
            "matched_terms": matches,
            "claim_present": len(matches) > 0,
            "evidence_level": "claimed" if matches else "unknown",
        }

    return claims


def media_summary(media_items):
    extensions = Counter()
    media_types = Counter()

    for item in media_items:
        extensions[item.get("extension", "").lower()] += 1
        media_types[item.get("type", "unknown")] += 1

    return {
        "media_count": len(media_items),
        "file_types": dict(extensions),
        "media_types": dict(media_types),
    }


def build_demonstrated_signals(artist, media_items):
    """
    Conservative evidence extraction.

    File names alone are NOT treated as proof of a capability.
    They are recorded as weak/metadata signals only.
    """

    category = artist.get("category", "")
    filenames = [
        item.get("name", "").lower()
        for item in media_items
        if item.get("name")
    ]

    filename_text = " ".join(filenames)

    if category == "photographers":
        signal_groups = PHOTOGRAPHER_SIGNALS
    elif category == "musicians":
        signal_groups = MUSICIAN_SIGNALS
    else:
        signal_groups = VIDEO_EDITOR_SIGNALS

    demonstrated = {}

    for dimension, keywords in signal_groups.items():
        matches = keyword_matches(filename_text, keywords)

        if matches:
            level = "low"
            confidence = 0.25
        else:
            level = "unknown"
            confidence = 0.0

        demonstrated[dimension] = {
            "matched_media_terms": matches,
            "evidence_level": level,
            "confidence": confidence,
            "note": (
                "Filename metadata only; visual/audio inspection is required "
                "before treating this as demonstrated capability."
            )
        }

    return demonstrated


def build_artist_record(artist, media_lookup):
    artist_id = artist["artist_id"]
    media_items = media_lookup.get(artist_id, [])

    claims = build_claims(artist)
    demonstrated = build_demonstrated_signals(artist, media_items)

    return {
        "artist_id": artist_id,
        "category": artist.get("category"),
        "profile_file": artist.get("profile_file"),
        "profile_claims": claims,
        "media": media_summary(media_items),
        "demonstrated_capabilities": demonstrated,
        "overall_evidence_status": (
            "profile_claims_available"
            if artist.get("profile_text")
            else "insufficient_profile_evidence"
        ),
        "confidence_note": (
            "Profile information is treated as a claim. "
            "Media filename signals are weak evidence and must not be "
            "treated as proof without inspecting the actual media."
        ),
    }


def main():
    ingested = load_json(INGESTED_FILE)
    media_inventory = load_json(MEDIA_FILE)

    media_lookup = {
        item["artist_id"]: item.get("media", [])
        for item in media_inventory
    }

    records = []

    for artist in ingested.get("artists", []):
        record = build_artist_record(artist, media_lookup)
        records.append(record)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Artist intelligence records: {len(records)}")
    print(f"Saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()