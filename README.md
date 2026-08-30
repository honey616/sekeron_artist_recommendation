# SEKERON — Artist Intelligence & Recommendation System

## Overview

SEKERON is an evidence-backed artist recommendation system that helps with the initial shortlisting of artists for hiring requirements.

The system processes hirer briefs, artist profiles, portfolio media, and follow-up information to generate ranked artist recommendations.

The system separates **profile claims** from **observable media evidence** and provides reasons for each recommendation.

It is designed to support human decision-making, not replace the final hiring decision.

---

## Features

* Hirer brief ingestion
* Artist profile extraction
* Media inventory generation
* Artist intelligence generation
* Hirer requirement parsing
* Intent detection
* Image and video analysis
* Evidence-based artist ranking
* Follow-up based recommendation updates
* Explainable recommendation reasons
* FastAPI endpoint for accessing recommendations

---

## Pipeline

The complete pipeline follows this flow:

```text
Input Data
    ↓
ingest.py
    ↓
media_inventory.py
    ↓
artist_intelligence.py
    ↓
brief_parser.py
    ↓
media_analysis.py
    ↓
intent.py
    ↓
recommend.py
    ↓
updated_recommendation.py
    ↓
Final Recommendations
```

The complete pipeline can be executed using:

```powershell
python .\src\run_pipeline.py
```

---

## Supported Categories

### Photographers

The system considers relevant signals such as:

* Product photography
* Event photography
* Portrait photography
* Orientation
* Aspect ratio
* Lighting
* Brightness
* Contrast
* Color characteristics
* Portfolio evidence

### Musicians

The system considers:

* Genre/style
* Acoustic/live/electronic signals
* Performance format
* Artist profile information
* Available media evidence

### Video Editors

The system considers:

* Video content format
* Vertical video requirements
* Social-media suitability
* Representative video frames
* Observable visual properties
* Relevant profile claims

---

## Evidence Model

SEKERON uses two main evidence sources.

### Profile Claims

Profile information provided by artists is treated as a claim.

For example:

```text
Product photography
Event photography
Acoustic music
Social-media editing
```

A profile claim is not automatically treated as verified evidence.

### Media Evidence

The system analyses supplied portfolio media for observable properties.

For images, it can extract:

* Dimensions
* Aspect ratio
* Orientation
* Brightness
* Contrast
* Saturation
* Lighting level
* Color level

For videos, representative frames are sampled using OpenCV.

---

## Recommendation Logic

Recommendations combine:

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

## Handling Incomplete Briefs

Hirer requirements may be incomplete.

The system identifies:

* Constraints
* Preferences
* Assumptions
* Contradictions
* Unknowns

Examples of unknown information include:

* Shoot date/deadline
* Performance duration
* Editing deadline
* Other missing project requirements

This information can be clarified before making the final hiring decision.

---

## Follow-up Updates

The system supports additional information received after the initial brief.

The follow-up information is processed and updated recommendations are generated.

This allows the system to reflect changes in the hirer's requirements.

---

## Media Analysis

The media-analysis component uses lightweight computer-vision techniques with:

* Pillow
* NumPy
* OpenCV

Images are analysed for measurable visual properties.

Videos are analysed using representative frame sampling instead of processing every frame.

The current implementation does not require an external AI vision model for media analysis.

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
├── README.md
├── decision_note.md
├── AI_USAGE.md
├── requirements.txt
└── .gitignore
```

---

## Installation

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

---

## Run the Pipeline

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

* **15 artists**
* **120 media files**
* **4 hirer briefs**
* **1 follow-up input**

The pipeline produces both initial and updated recommendations.

---

## API

SEKERON also includes a FastAPI service for accessing the generated recommendations.

Start the API:

```powershell
python -m uvicorn src.api:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

### Health Check

```text
GET /health
```

### Get All Recommendations

```text
GET /recommendations
```

### Get Recommendation for a Brief

```text
POST /recommend
```

Example request:

```json
{
  "brief_id": "02_skincare_photography_chat"
}
```

### Interactive API Documentation

When the API is running:

```text
http://127.0.0.1:8000/docs
```

FastAPI's Swagger interface can be used to test the endpoints.

---

## Example Output

For the skincare photography brief, the current pipeline produces recommendations such as:

```text
1. P02_Kabir_Mehta
2. PO5_Frames
```

Each recommendation includes a score, reasons, and evidence status.

Example:

```json
{
  "artist_id": "P02_Kabir_Mehta",
  "category": "photographers",
  "score": 12,
  "evidence_status": "media_inspected"
}
```

Scores are ranking signals within the system and should not be interpreted as an absolute measure of artist quality.

---

## Limitations

The system does not infer or evaluate:

* Personality
* Reliability
* Punctuality
* Popularity
* Professionalism
* Client satisfaction
* Reputation
* Trustworthiness

The absence of media evidence does not mean that an artist lacks a capability.

Media evidence is limited by the quality, quantity, and availability of supplied media.

---

## Human Review

SEKERON provides an initial shortlist.

Before making a final hiring decision, the user should independently verify:

* Portfolio
* Availability
* Budget
* Location
* Project requirements
* Communication
* Any other project-specific requirements

---

## Documentation

Additional project documentation:

* `decision_note.md` — decision framework, methodology, evidence model, assumptions, risks, and limitations.
* `AI_USAGE.md` — how AI assistance was used during development and where the final implementation does not depend on external AI models.

---

## Reproducibility

The complete pipeline can be reproduced from the project root with:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python .\src\run_pipeline.py
```

---

## Design Principles

The system follows these principles:

1. **Evidence over unsupported assumptions**
2. **Profile claims are separated from demonstrated evidence**
3. **Unknown capabilities remain unknown**
4. **Media analysis focuses on observable properties**
5. **Recommendations include explanations**
6. **Human review remains part of the hiring process**
