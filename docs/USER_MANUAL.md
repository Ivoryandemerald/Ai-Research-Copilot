# BhashaSentry User Manual, SDK & Deployment Guide

> **Scope**: Complete operational guide covering Python SDK usage, CLI subcommands, FastAPI REST endpoints, Streamlit interactive cockpit, Docker deployment, and regression testing.

---

## 1. Installation & Environment Verification

```bash
# 1. Clone the repository
git clone https://github.com/Ivoryandemerald/Ai-Research-Copilot.git
cd bhashasentry-research

# 2. Create virtual environment & install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .

# 3. Verify package import & run full regression test suite (34/34 tests)
PYTHONPATH=src python3 scripts/verify_all.py
```

---

## 2. Python SDK Usage

### 2.1 End-to-End Pipeline (`BhashaSentryPipeline`)

```python
from bhashasentry.pipeline import BhashaSentryPipeline
from bhashasentry.core.types import Passage
from bhashasentry.config import SupportedLanguage

# Initialize with default BhashaSentryConfig
pipeline = BhashaSentryPipeline()

# Index multilingual or English knowledge base passages
passages = [
    Passage(
        id="doc_isro_01",
        text="ISRO successfully landed Chandrayaan-3 near the lunar south pole on 23 August 2023.",
        language=SupportedLanguage.EN,
        title="Chandrayaan-3 Mission",
        is_gold=True,
    )
]
pipeline.index_knowledge_base(passages)

# Query in Telugu (or auto-detect language by omitting query_lang)
trace = pipeline.process_query(
    query_text="చంద్రయాన్-3 చంద్రునిపై ఎప్పుడు దిగింది?",
    query_lang=SupportedLanguage.TE,
)

print("Verdict:", trace.decision.verdict.value)          # ANSWER | WARN | ABSTAIN
print("CLETR Score:", trace.reliability_signal.composite_reliability_score)
print("Risk Score:", trace.decision.risk_score)
print("Output:", trace.generated_answer)
```

### 2.2 Conformal Risk Control & Shapley Attribution

```python
from bhashasentry.reliability.conformal import ConformalRiskController
from bhashasentry.evaluation.shapley import ShapleyPipelineAttribution

# Calibrate finite-sample guarantee (alpha = 0.05 => >=95% reliability target)
crc = ConformalRiskController(alpha=0.05)
tau = crc.calibrate(cal_scores=[0.85, 0.78, 0.62, 0.40], cal_ground_truth=[1, 1, 0, 0])
gate = crc.predict_with_guarantee(score=0.81)
print("Conformal Gate:", gate)  # {"should_answer": True, "threshold": ..., "action": "ANSWER"}

# Inspect Shapley stage attribution
shapley = ShapleyPipelineAttribution()
attrib = shapley.compute_shapley_values(
    retrieval_relevance=0.88,
    claim_support_ratio=0.90,
    contradiction_penalty=0.0,
    consistency_score=0.85,
)
print("Stage Percentage Contributions:", attrib["relative_percentage"])
```

---

## 3. Command-Line Interface (`bhashasentry`)

Defined in [`src/bhashasentry/cli.py`](../src/bhashasentry/cli.py):

```bash
# Detect language & confidence score
PYTHONPATH=src python3 -m bhashasentry.cli identify "చంద్రయాన్-3 ఎప్పుడు దిగింది?"

# Individual benchmark suites
PYTHONPATH=src python3 -m bhashasentry.cli eval-retrieval
PYTHONPATH=src python3 -m bhashasentry.cli eval-generation
PYTHONPATH=src python3 -m bhashasentry.cli eval-claims
PYTHONPATH=src python3 -m bhashasentry.cli eval-consistency
PYTHONPATH=src python3 -m bhashasentry.cli eval-hallucination
PYTHONPATH=src python3 -m bhashasentry.cli eval-abstention

# Execute complete end-to-end benchmark evaluation
PYTHONPATH=src python3 -m bhashasentry.cli run-all
```

---

## 4. Production Microservice API (FastAPI)

Start the asynchronous FastAPI server (`src/bhashasentry/server/api.py`):

```bash
PYTHONPATH=src uvicorn bhashasentry.server.api:app --host 0.0.0.0 --port 8000 --reload
```

Interactive OpenAPI / Swagger UI is exposed at `http://localhost:8000/docs`.

### Endpoints

1. **`GET /health`**
   ```bash
   curl http://localhost:8000/health
   ```
   Returns service status, API version (`1.0.0`), `supported_languages` (`11`), and `indexed_documents`.

2. **`GET /api/v1/languages`**
   ```bash
   curl http://localhost:8000/api/v1/languages
   ```
   Lists ISO code, name, language family (`dravidian`, `indo_aryan`, `germanic`), script, and resource level for all 11 languages.

3. **`POST /api/v1/query`**
   ```bash
   curl -X POST http://localhost:8000/api/v1/query \
     -H "Content-Type: application/json" \
     -d '{"query": "చంద్రయాన్-3 ఎప్పుడు దిగింది?", "language": "te"}'
   ```
   Executes full `BhashaSentryPipeline.process_query` and returns the complete serialized `AuditTrace` JSON (`retrieved_passages`, `claims`, `claim_verifications`, `reliability_signal`, and `decision`).

---

## 5. Interactive UI & Container Deployment

### Streamlit Research Cockpit
```bash
PYTHONPATH=src streamlit run app.py
```
Access at **`http://localhost:8501`** for interactive query auditing, cross-lingual telemetry visualization, and claim inspection.

### Docker Compose (API + UI)
```bash
docker compose up --build
```
Provisions FastAPI (`:8000`) and Streamlit (`:8501`) simultaneously inside isolated containers.
