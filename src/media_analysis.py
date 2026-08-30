import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

INVENTORY_FILE = ROOT / "outputs" / "media_inventory.json"
OUTPUT_FILE = ROOT / "outputs" / "media_analysis.json"


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def image_analysis(path):
    """
    Lightweight visual inspection.

    This does not use an external AI model.
    It extracts observable signals such as:
    - dimensions
    - aspect ratio
    - brightness
    - contrast
    - saturation
    - dominant visual structure
    """

    try:
        img = Image.open(path).convert("RGB")

        width, height = img.size

        if width == 0 or height == 0:
            return {
                "status": "invalid",
                "reason": "Invalid image dimensions"
            }

        arr = np.asarray(img).astype(np.float32) / 255.0

        gray = (
            0.299 * arr[:, :, 0]
            + 0.587 * arr[:, :, 1]
            + 0.114 * arr[:, :, 2]
        )

        brightness = float(np.mean(gray))
        contrast = float(np.std(gray))

        saturation = float(
            np.mean(np.max(arr, axis=2) - np.min(arr, axis=2))
        )

        aspect_ratio = width / height

        if aspect_ratio > 1.15:
            orientation = "landscape"
        elif aspect_ratio < 0.87:
            orientation = "portrait"
        else:
            orientation = "square_or_near_square"

        if brightness < 0.30:
            lighting = "dark"
        elif brightness > 0.70:
            lighting = "bright"
        else:
            lighting = "balanced"

        if contrast < 0.12:
            contrast_level = "low"
        elif contrast > 0.25:
            contrast_level = "high"
        else:
            contrast_level = "moderate"

        if saturation < 0.12:
            color_level = "muted"
        elif saturation > 0.30:
            color_level = "vibrant"
        else:
            color_level = "moderate"

        return {
            "status": "ok",
            "width": width,
            "height": height,
            "aspect_ratio": round(aspect_ratio, 3),
            "orientation": orientation,
            "brightness": round(brightness, 3),
            "contrast": round(contrast, 3),
            "saturation": round(saturation, 3),
            "lighting": lighting,
            "contrast_level": contrast_level,
            "color_level": color_level,
        }

    except Exception as e:
        return {
            "status": "error",
            "reason": str(e)
        }


def sample_video_frames(path, samples=5):
    """
    Select representative frames instead of processing every frame.
    """

    cap = cv2.VideoCapture(str(path))

    if not cap.isOpened():
        return {
            "status": "error",
            "reason": "Could not open video"
        }

    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))

    if fps <= 0:
        fps = 25.0

    duration = frame_count / fps if frame_count > 0 else 0

    if frame_count <= 0:
        cap.release()
        return {
            "status": "error",
            "reason": "No frames found"
        }

    sample_count = min(samples, frame_count)

    indices = np.linspace(
        0,
        frame_count - 1,
        sample_count,
        dtype=int
    )

    frame_results = []

    for index in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(index))

        success, frame = cap.read()

        if not success:
            continue

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w = frame.shape[:2]

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        brightness = float(np.mean(gray) / 255.0)
        contrast = float(np.std(gray) / 255.0)

        frame_results.append({
            "frame_index": int(index),
            "time_seconds": round(index / fps, 2),
            "width": w,
            "height": h,
            "aspect_ratio": round(w / h, 3) if h else None,
            "brightness": round(brightness, 3),
            "contrast": round(contrast, 3),
        })

    cap.release()

    return {
        "status": "ok",
        "frame_count": frame_count,
        "fps": round(fps, 2),
        "duration_seconds": round(duration, 2),
        "sampled_frames": frame_results,
        "sampling_method": f"{sample_count} representative frames",
    }


def analyse_media_file(media):
    file_path = ROOT / media["file"]

    extension = file_path.suffix.lower()

    result = {
        "file": media["file"],
        "name": media["name"],
        "extension": extension,
        "type": media.get("type"),
    }

    if not file_path.exists():
        result["status"] = "missing"
        result["reason"] = "File does not exist"
        return result

    if extension in IMAGE_EXTENSIONS:
        result["analysis_type"] = "image"
        result["visual_analysis"] = image_analysis(file_path)

    elif extension in VIDEO_EXTENSIONS:
        result["analysis_type"] = "video"
        result["visual_analysis"] = sample_video_frames(file_path)

    else:
        result["analysis_type"] = "unsupported"
        result["status"] = "skipped"
        result["reason"] = "Unsupported media type"

    return result


def summarise_artist(artist_id, category, analyses):
    valid_images = [
        x for x in analyses
        if x.get("analysis_type") == "image"
        and x.get("visual_analysis", {}).get("status") == "ok"
    ]

    valid_videos = [
        x for x in analyses
        if x.get("analysis_type") == "video"
        and x.get("visual_analysis", {}).get("status") == "ok"
    ]

    orientations = {}

    for item in valid_images:
        orientation = item["visual_analysis"].get("orientation")

        if orientation:
            orientations[orientation] = orientations.get(
                orientation, 0
            ) + 1

    lighting = {}

    for item in valid_images:
        value = item["visual_analysis"].get("lighting")

        if value:
            lighting[value] = lighting.get(value, 0) + 1

    color_levels = {}

    for item in valid_images:
        value = item["visual_analysis"].get("color_level")

        if value:
            color_levels[value] = color_levels.get(value, 0) + 1

    return {
        "artist_id": artist_id,
        "category": category,
        "media_analysed": len(analyses),
        "valid_images": len(valid_images),
        "valid_videos": len(valid_videos),

        "observable_visual_signals": {
            "orientations": orientations,
            "lighting": lighting,
            "color_levels": color_levels,
        },

        "evidence_status": (
            "media_inspected"
            if analyses
            else "no_media_evidence"
        ),

        "confidence_note": (
            "Signals are derived from supplied media samples. "
            "They are observable visual properties and should not "
            "be interpreted as claims about personality, reliability, "
            "popularity, or professionalism."
        ),
    }


def main():
    inventory = load_json(INVENTORY_FILE)

    all_results = []
    artist_summaries = []

    for artist in inventory:

        artist_id = artist.get("artist_id")
        category = artist.get("category")
        media_files = artist.get("media", [])

        print(
            f"Analysing {artist_id}: "
            f"{len(media_files)} media files"
        )

        analyses = []

        for media in media_files:

            # Ignore macOS metadata files
            if media.get("name", "").lower() == ".ds_store":
                continue

            result = analyse_media_file(media)

            analyses.append(result)
            all_results.append({
                "artist_id": artist_id,
                **result
            })

        summary = summarise_artist(
            artist_id,
            category,
            analyses
        )

        artist_summaries.append(summary)

    output = {
        "artists": artist_summaries,
        "media_analysis": all_results,
        "methodology": {
            "image_sampling": "All supplied image assets inspected for lightweight observable visual signals.",
            "video_sampling": "Representative frames sampled instead of processing every frame.",
            "external_models": False,
            "claims_vs_evidence": (
                "Media observations are separate from profile claims."
            ),
        }
    }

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

    print()
    print(
        f"Artists analysed: {len(artist_summaries)}"
    )

    print(
        f"Media analysed: {len(all_results)}"
    )

    print(
        f"Saved: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()