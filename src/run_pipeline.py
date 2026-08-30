import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


SCRIPTS = [
    "ingest.py",
    "media_inventory.py",
    "artist_intelligence.py",
    "brief_parser.py",
    "media_analysis.py",
    "intent.py",
    "recommend.py",
    "updated_recommendation.py",
]


def run_script(script_name):
    script_path = SRC / script_name

    print()
    print("=" * 60)
    print(f"Running: {script_name}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(ROOT)
    )

    if result.returncode != 0:
        print()
        print(f"ERROR: {script_name} failed.")
        print(f"Exit code: {result.returncode}")
        return False

    print(f"Completed: {script_name}")
    return True


def main():
    print("=" * 60)
    print("SEKERON ARTIST RECOMMENDATION PIPELINE")
    print("=" * 60)

    for script in SCRIPTS:
        success = run_script(script)

        if not success:
            print()
            print("Pipeline stopped because a step failed.")
            sys.exit(1)

    print()
    print("=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print()
    print("Generated output files:")

    output_dir = ROOT / "outputs"

    expected_files = [
        "ingested_data.json",
        "media_inventory.json",
        "artist_intelligence.jsonl",
        "hirer_requirements.json",
        "media_analysis.json",
        "intent.json",
        "recommendations.json",
        "updated_recommendation.json",
    ]

    for filename in expected_files:
        path = output_dir / filename

        if path.exists():
            print(f"[OK] {filename}")
        else:
            print(f"[MISSING] {filename}")


if __name__ == "__main__":
    main()