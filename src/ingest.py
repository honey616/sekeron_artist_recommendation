from pathlib import Path
from docx import Document
import json


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"


def read_docx(path):
    doc = Document(path)
    return "\n".join(
        paragraph.text.strip()
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    )


def read_txt(path):
    return path.read_text(encoding="utf-8", errors="replace").strip()


def collect_profiles():
    categories = {
        "photographers": DATA / "photographers",
        "musicians": DATA / "musicians",
        "video_editors": DATA / "video_editors",
    }

    artists = []

    for category, folder in categories.items():
        if not folder.exists():
            continue

        for artist_dir in sorted(folder.iterdir()):
            if not artist_dir.is_dir():
                continue

            profile_files = list(artist_dir.glob("*.docx"))

            if not profile_files:
                continue

            profile_path = profile_files[0]

            artists.append({
                "artist_id": artist_dir.name,
                "category": category,
                "profile_file": str(profile_path.relative_to(ROOT)),
                "profile_text": read_docx(profile_path),
                "media_dir": str(
                    (artist_dir / "media").relative_to(ROOT)
                ) if (artist_dir / "media").exists() else (
                    str((artist_dir / "Work").relative_to(ROOT))
                    if (artist_dir / "Work").exists()
                    else None
                ),
            })

    return artists


def collect_hirer_briefs():
    folder = DATA / "hirer_conversations"

    briefs = []

    for path in sorted(folder.glob("*.txt")):
        briefs.append({
            "brief_id": path.stem,
            "file": str(path.relative_to(ROOT)),
            "text": read_txt(path),
        })

    return briefs


def collect_follow_up():
    folder = DATA / "follow_up"

    updates = []

    for path in sorted(folder.glob("*.txt")):
        updates.append({
            "update_id": path.stem,
            "file": str(path.relative_to(ROOT)),
            "text": read_txt(path),
        })

    return updates


def main():
    OUTPUTS.mkdir(exist_ok=True)

    artists = collect_profiles()
    briefs = collect_hirer_briefs()
    follow_up = collect_follow_up()

    result = {
        "artists": artists,
        "hirer_briefs": briefs,
        "follow_up": follow_up,
    }

    output_path = OUTPUTS / "ingested_data.json"

    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Artists found: {len(artists)}")
    print(f"Hirer briefs found: {len(briefs)}")
    print(f"Follow-up files found: {len(follow_up)}")
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()