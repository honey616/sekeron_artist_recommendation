from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"

MEDIA_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".mp4", ".mov",
    ".mp3", ".wav"
}


def get_media_files(artist_dir):
    media_dirs = []

    media_dir = artist_dir / "media"
    work_dir = artist_dir / "Work"

    if media_dir.exists():
        media_dirs.append(media_dir)

    if work_dir.exists():
        media_dirs.append(work_dir)

    files = []

    for folder in media_dirs:
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix.lower() in MEDIA_EXTENSIONS:
                files.append({
                    "file": str(path.relative_to(ROOT)),
                    "name": path.name,
                    "extension": path.suffix.lower(),
                    "type": get_media_type(path.suffix.lower()),
                })

    return files


def get_media_type(extension):
    if extension in {".jpg", ".jpeg", ".png", ".webp"}:
        return "image"

    if extension in {".mp4", ".mov"}:
        return "video"

    if extension in {".mp3", ".wav"}:
        return "audio"

    return "unknown"


def main():
    categories = {
        "photographers": DATA / "photographers",
        "musicians": DATA / "musicians",
        "video_editors": DATA / "video_editors",
    }

    inventory = []

    for category, folder in categories.items():
        for artist_dir in sorted(folder.iterdir()):
            if not artist_dir.is_dir():
                continue

            media = get_media_files(artist_dir)

            inventory.append({
                "artist_id": artist_dir.name,
                "category": category,
                "media_count": len(media),
                "media": media,
            })

    OUTPUTS.mkdir(exist_ok=True)

    output_path = OUTPUTS / "media_inventory.json"

    output_path.write_text(
        json.dumps(inventory, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Artists inventoried: {len(inventory)}")
    print(f"Total media files: {sum(x['media_count'] for x in inventory)}")
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()