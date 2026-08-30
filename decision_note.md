# SEKERON — Artist Intelligence & Recommendation System

## Overview

SEKERON is an evidence-backed artist recommendation pipeline designed to support initial hiring decisions.

The system takes hirer briefs and artist information, extracts structured requirements and artist capabilities, analyses supplied portfolio media, and ranks suitable artists based on category fit, profile claims, and observable media evidence.

The system is designed to support human decision-making rather than make a final hiring decision automatically.

---

## What the System Does

The pipeline:

1. Ingests hirer conversations, follow-up information, and artist folders.
2. Extracts artist profile information from DOCX files.
3. Builds a media inventory for artist portfolios.
4. Creates structured artist intelligence records.
5. Parses hirer briefs into requirements.
6. Detects hiring intent and artist category.
7. Analyses supplied images and videos using lightweight computer vision.
8. Separates profile claims from observable media evidence.
9. Ranks suitable artists for each hirer brief.
10. Processes follow-up information and generates updated recommendations.
11. Exposes recommendations through a FastAPI endpoint.

---

## Supported Artist Categories

### Photographers

The system considers signals such as:

* Portrait photography
* Event photography
* Product photography
* Editorial photography
* Orientation and aspect ratio
* Lighting
* Brightness and contrast
* Color characteristics
* Supplied portfolio evidence

### Musicians

The system considers signals such as:

* Genre/style claims
* Acoustic/live/electronic signals
* Performance format
* Relevant artist profile information
* Available media evidence

### Video Editors

The system considers signals such as:

* Video content format
* Vertical/social-media suitability
* Representative video frames
* Observable visual properties
* Relevant profile claims

---

## Evidence Model

SEKERON distinguishes between **profile claims** and **media evidence**.

### Profile Claims

Profile claims are statements provided in artist profile documents.

Examples:

* Product photography
* Event photography
* Acoustic music
* Social-media editing experience

Profile claims are treated as claims and are not automatically considered verified proof.

### Media Evidence

Media evidence comes from the supplied portfolio files.

For images, the system extracts measurable properties such as:

* Width
* Height
* Aspect ratio
* Orientation
* Brightness
* Contrast
* Saturation
* Lighting level
* Color level

For videos, representative frames are sampled instead of processing every frame.

This keeps the analysis lightweight while providing observable evidence from the supplied media.

---

## Recommendation Method

Recommendations combine multiple signals:

* Category match
* Hirer constraints
* Hirer preferences
* Relevant profile claims
* Observable media signals
* Evidence availability

Each recommendation contains:

* Artist ID
* Category
* Score
* Reasons
* Evidence status

The system does not treat unknown capabilities as demonstrated capabilities.

---

## Handling Incomplete Requirements

Hirer briefs may contain incomplete information.

The system identifies:

* Constraints
* Preferences
* Assumptions
* Contradictions
* Unknowns

Examples of unknown information may include:

* Shoot date
* Performance duration
* Editing deadline
* Budget

This allows missing information to be clarified before a final hiring decision.

---

## Follow-up Updates

The system supports updated recommendations after additional hirer information becomes available.

The initial recommendation and updated recommendation can therefore be compared to understand how the additional information changed the ranking.

---

## Media Analysis

The media-analysis component uses lightweight computer-vision techniques.

### Libraries

* Pillow
* NumPy
* OpenCV

No external AI vision model is required for the current media-analysis implementation.

### Image Analysis

Images are analysed for:

* Dimensions
* Aspect ratio
* Orientation
* Brightness
* Contrast
* Saturation
* Lighting classification
* Contrast level
* Color level

### Video Analysis

Videos are opened using OpenCV and representative frames are sampled.

The system records:

* Frame count
* FPS
* Duration
* Frame dimensions
* Aspect ratio
* Brightness
* Contrast

---

## Project Structure

```text
sekeron/
│
├── data/
│   ├── artists/
│   ├── hirer_briefs/
│   └── follow_up/
│
├── outputs/
│   ├── ingested_data.json
│   ├── media_inventory.json
│   ├── artist_intelligence.jsonl
│   ├── hirer_requirements.json
│   ├── media_analysis.json
│   ├── intent.json
│   ├── recommendations.json
│   └── updated_recommendation.json
│
├── src/
│   ├── ingest.py
│   ├── media_inventory.py
│   ├── artist_intelligence.py
│   ├── brief_parser.py
│   ├── media_analysis.py
│   ├── intent.py
│   ├── recommend.py
│   ├── updated_recommendation.py
│   ├── run_pipeline.py
│   └── api.py
│
├── decision_note.md
├── AI_USAGE.md
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## Run the Complete Pipeline

From the project root:

```powershell
python .\src\run_pipeline.py
```

A successful run generates:

```text
ingested_data.json
media_inventory.json
artist_intelligence.jsonl
hirer_requirements.json
media_analysis.json
intent.json
recommendations.json
updated_recommendation.json
```

---

## Current Dataset

The current implementation processes:

* 15 artists
* 120 media files
* 4 hirer briefs
* 1 follow-up input

The pipeline generates both initial and updated recommendations.

---

## API

The project also includes a FastAPI service for accessing the generated recommendations.

Start the API with:

```powershell
python -m uvicorn src.api:app --reload
```

The API runs locally at:

```text
http://127.0.0.1:8000
```

### Available Endpoints

#### Health Check

```text
GET /health
```

Returns the API status and whether the recommendation output file exists.

#### All Recommendations

```text
GET /recommendations
```

Returns all generated recommendations.

#### Recommendation for a Brief

```text
POST /recommend
```

Request body:

```json
{
  "brief_id": "02_skincare_photography_chat"
}
```

The endpoint returns the recommendation generated for the requested brief.

#### API Documentation

When the server is running, FastAPI provides interactive documentation at:

```text
http://127.0.0.1:8000/docs
```

---

## Example Recommendation

An example recommendation contains information such as:

```json
{
  "brief_id": "02_skincare_photography_chat",
  "category": "photographers",
  "recommendations": [
    {
      "artist_id": "P02_Kabir_Mehta",
      "score": 12,
      "reasons": [
        "category match",
        "profile claims match: product",
        "media inspected (10 images, 0 videos)",
        "portrait/vertical media observed",
        "square/near-square media observed",
        "balanced lighting observed"
      ],
      "evidence_status": "media_inspected"
    }
  ]
}
```

Scores are internal ranking signals and should not be interpreted as absolute measures of artist quality.

---

## Limitations

The system does not attempt to infer:

* Personality
* Reliability
* Punctuality
* Popularity
* Professionalism
* Client satisfaction
* Reputation
* Trustworthiness

These characteristics cannot be reliably established from the supplied portfolio media.

The absence of media evidence does not mean that an artist lacks a capability.

Media evidence is limited by the quality, quantity, and availability of the supplied assets.

---

## Human Review

SEKERON provides an initial shortlist rather than an automatic final hiring decision.

Before hiring, the user should independently verify relevant information such as:

* Portfolio
* Availability
* Budget
* Location
* Project requirements
* Communication
* Additional experience or references where relevant

---

## Reproducibility

The pipeline is designed to be reproducible from the project root.

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python .\src\run_pipeline.py
```

The generated JSON/JSONL files in `outputs/` contain the intermediate and final pipeline results.

---

## Design Principles

The implementation follows these principles:

1. **Evidence over unsupported assumptions**
2. **Claims are separated from demonstrated evidence**
3. **Unknown capabilities remain unknown**
4. **Media analysis focuses on observable properties**
5. **Recommendations are explainable through reasons**
6. **Human review remains part of the hiring decision**

---

## Assessment Outcome

The completed pipeline demonstrates an end-to-end workflow from raw hirer and artist inputs to evidence-backed artist recommendations, including media inspection, intent detection, requirement parsing, ranking, follow-up updates, and an API layer for accessing the generated results.
