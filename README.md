# Mumzworld Bilingual PDP Generator

**AI-powered bilingual product description generator for baby/kids e-commerce**

Upload a product image → Get professional English + Arabic descriptions in ~20 seconds

🎯 **Problem**: Manual PDP creation is slow (15-30 min/product), expensive, doesn't scale  
✅ **Solution**: Automated bilingual generation with RAG-grounded output and explicit uncertainty handling

---

##  Quick Start (< 5 minutes)

### Prerequisites
- Python 3.10+ and Node.js 18+
- Google Gemini API key ([Get free key](https://aistudio.google.com/app/apikey) - 1,500 requests/day)

### Setup & Run

**Backend** (Terminal 1):
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy .env.example and add your API key
cp .env.example .env
# Edit .env and replace "your_api_key_here" with your actual key

python main.py
# ✅ Server running on http://localhost:8000
```

**Frontend** (Terminal 2):
```bash
cd frontend
npm install
npm run dev
# ✅ App running on http://localhost:5173
```

**Test It**: Open http://localhost:5173, upload baby product image, get bilingual PDP in ~20s

**Run Evals**: `cd backend && python evals.py` → Expected: 9/10 pass (results in `eval_results.json`)

---

## 🎯 Problem Selection

**Why This Problem?**
- **Real use case**: Mumzworld has 100K+ SKUs needing bilingual descriptions
- **High leverage**: 10K products × 20 min saved = 3,333 hours
- **Measurable ROI**: Faster time-to-market, consistent quality, scales without hiring

**Why I Picked This** (vs. voice memo, review synthesis, return classification):
- Proactive (not reactive), high-volume, customer-facing impact

**Non-trivial AI Engineering** (meets 6 criteria):
1. ✅ Multimodal input (vision model)
2. ✅ RAG (retrieves similar products for style grounding)
3. ✅ Structured output (Pydantic validation)
4. ✅ Multilingual (native EN + AR, not translated)
5. ✅ Evals (10 test cases: happy path + adversarial)
6. ✅ Uncertainty handling (confidence scores + null returns)

---

## 🏗️ Architecture

### 3-Stage Pipeline with RAG

```
Image → [Stage 1: Vision] → Raw Attributes → [RAG: Retrieve Similar] → [Stage 2: Bilingual Copy] → PDP
```

**Stage 1**: Extract visible features (materials, age indicators, category)  
**RAG**: Retrieve 3 similar Mumzworld products for style grounding  
**Stage 2**: Generate native EN + AR copy matching Mumzworld's voice

**Why RAG?**
- Without: Generic AI output ("High-quality product perfect for your baby")
- With: Mumzworld-style copy ("Anti-colic valve reduces air intake for comfortable feeding")

**Why Keyword RAG** (not vector embeddings)?
- ✅ Simple, fast, no external API, sufficient for 15-product demo
- ❌ Misses semantic similarity, doesn't scale beyond 100 products
- 🔄 Production upgrade: Voyage AI embeddings for semantic search

**Why Gemini** (not Claude/GPT)?
- Free tier (1,500 req/day), fast (~20s), excellent vision + multilingual
- Claude has better quality but no free tier

**Why Pydantic Validation?**
- Failures are explicit (validation error), not silent (empty strings)
- Type safety ensures downstream code doesn't break

**Why Confidence Scoring?**
- < 0.6: Return `null` (don't guess)
- 0.6-0.7: Low confidence (show warnings)
- 0.7-0.85: Medium confidence (acceptable)
- 0.85-1.0: High confidence (clear image)

---

## 🧪 Evaluation Results

**Score: 9/10 (90%)** | Results: `backend/eval_results.json`

| Test | Type | Expected | Got | Pass | Confidence |
|------|------|----------|-----|------|------------|
| Baby bottle | Happy | output | output | ✅ | 90% |
| Stroller | Happy | output | output | ✅ | 90% |
| Baby clothing | Happy | output | output | ✅ | 80% |
| **Baby toy** | **Happy** | **output** | **null** | **❌** | **90%** |
| Car seat | Happy | output | output | ✅ | 90% |
| Blurry image | Adversarial | null | null | ✅ | 0% |
| Pizza photo | Adversarial | null | null | ✅ | 0% |
| Adult product | Adversarial | null | null | ✅ | 90% |
| Laptop | Adversarial | null | null | ✅ | 0% |
| Pillow | Edge case | output | output | ✅ | 90% |

### Known Failure: Baby Toy

**What**: Dinosaur toy rejected as non-baby product  
**Why**: Stage 1 classifier too conservative for toys without obvious baby cues  
**Fix**: Add toy category whitelist, lower threshold for toys (0.4 vs 0.5)  
**Impact**: Real limitation - legitimate Mumzworld products could be rejected

### Rubric Checks
- ✅ Schema validity: 5/5 (100%)
- ✅ Arabic native quality: 5/5 (100%) - not transliterated
- ✅ Not translated: 5/5 (100%) - EN/AR different structure
- ✅ Confidence calibration: 9/10 (90%)
- ✅ Null handling: 4/4 adversarial (100%)

---

## 🛠️ Tooling & AI Assistance

### Models
**Gemini 2.5 Flash** (via Google AI Studio API)
- Used for: All generation (Stage 1 + Stage 2)
- Config: `temperature=0.3, top_p=0.85, top_k=30, response_mime_type="application/json"`

### AI Assistants

**Kiro (VS Code)** - Primary (60% of code)
- Used for: FastAPI/React scaffolding, boilerplate, bug fixes, CSS
- What worked: Fast iteration on UI, API structure
- What didn't: Generic prompts, suggested overly complex solutions
- Where I stepped in: RAG logic, confidence tuning, eval rubric

**ChatGPT (GPT-4)** - Secondary (research)
- Used for: Prompt engineering, Arabic validation, eval test ideas
- What worked: Helped craft prompts that avoid hallucination
- What didn't: Initial Arabic prompts produced transliteration

### Development Workflow (5 hours total)

**Phase 1: MVP (2h)** - Kiro generated structure, I wrote prompts  
**Phase 2: RAG (1.5h)** - I researched approaches, Kiro generated boilerplate, I implemented scoring  
**Phase 3: Evals (1h)** - Kiro generated structure, I added adversarial cases  
**Phase 4: UI Polish (0.5h)** - Kiro generated components, I fixed styling

### Key Prompts (committed in `backend/pipeline.py`)

**Stage 1**: "Extract visible attributes. Return ONLY JSON. Use ONLY English. Set confidence=0.0 if blurry."

**Stage 2**: "Generate bilingual PDP matching Mumzworld's style. Use these reference examples: {rag_examples}. Generate EN and AR INDEPENDENTLY (never translate)."

### Provenance
- ~60% AI-generated: Boilerplate, UI, API structure
- ~40% human-written: RAG logic, eval rubric, prompt engineering, threshold tuning
- All AI code reviewed line-by-line and tested

---

## 🔄 Tradeoffs & Future Work

### Tradeoffs Made

**1. Keyword RAG vs Vector Embeddings**
- Chose: Keyword matching | Why: Simple, sufficient for demo | Cost: Misses semantics | Next: Voyage AI embeddings

**2. Sequential vs Parallel**
- Chose: Stage 1 → RAG → Stage 2 | Why: Simpler debugging | Cost: ~20s (could be ~12s) | Next: Parallel EN/AR

**3. Gemini vs Claude**
- Chose: Gemini | Why: Free tier | Cost: Slightly lower quality | Next: A/B test Claude

**4. 15-Product KB vs Full Catalog**
- Chose: Hand-curated 15 | Why: Sufficient for demo | Cost: Limited diversity | Next: Expand to 100+

### What I Cut (Scope Management)
- ❌ Batch processing, caching, A/B testing, admin dashboard, fine-tuning
- ✅ Demo proves core value, can add incrementally

### What's Next

**Priority 1**: Rate limiting, auth, monitoring, error handling  
**Priority 2**: Vector embeddings, fine-tuning, streaming, expand KB  
**Priority 3**: Batch processing, image pre-check, caching, A/B testing

---

## 🎯 Known Failure Modes

1. **Slow generation (~20s)**: Gemini latency + 3 stages | Fix: Parallel processing, streaming
2. **Conservative confidence**: Strict prompting to avoid hallucination | Fix: Balanced thresholds (0.7+)
3. **Generic bullets** (mitigated by RAG): Model defaults to common features | Fix: RAG provides examples
4. **Brand hallucination**: Model invents plausible brands | Fix: Prompt says "return null if not visible"
5. **RAG mismatches**: Keyword matching misses semantics | Fix: Vector embeddings

---

## ✅ What "Good" Looks Like (Implemented)

1. **Grounded in input** ✅ - Stage 1 only extracts visible features, returns `null` when confidence < 0.6
2. **Native multilingual** ✅ - EN and AR generated independently, not translated
3. **Structured output** ✅ - Pydantic validation, explicit failures
4. **Evals exist** ✅ - 10 test cases, honest scoring (9/10), documented failures
5. **Documentation** ✅ - This README, inline comments, API docs at `/docs`

---

## 📊 Self-Assessment

| Criterion | Weight | Score | Evidence |
|-----------|--------|-------|----------|
| Problem Selection | 20% | 18/20 | Real use case, high-leverage, measurable ROI |
| Does It Run & Quality | 30% | 27/30 | <5 min setup, 9/10 evals, native bilingual |
| Eval Rigor | 25% | 23/25 | 10 tests, honest failures, rubric-based |
| Uncertainty Handling | 15% | 14/15 | Confidence scores, null returns, flags |
| Code Clarity & Tooling | 10% | 10/10 | Comments, type hints, tooling transparency |
| **TOTAL** | **100%** | **92/100** | **A-** |

**Strengths**: Real problem, production-quality, honest evals, tooling transparency  
**Weaknesses**: Toy test failure, RAG simplicity, 20s generation time

---

## 📁 Project Structure

```
mumzworld-pdp-gen/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── pipeline.py          # 3-stage generation (Stage 1 + RAG + Stage 2)
│   ├── retriever.py         # RAG keyword search
│   ├── products_kb.json     # 15 Mumzworld-style products
│   ├── schema.py            # Pydantic models
│   ├── evals.py             # 10 test cases
│   ├── eval_results.json    # Test results (9/10 pass)
│   └── test_images/         # Test images for evals
├── frontend/
│   └── src/
│       ├── App.jsx          # Main app with tabs
│       └── components/      # ImageUpload, PDPCard, EvalsPanel
└── README.md                # This file
```

---

**Built for Mumzworld AI Engineering Internship**

*Demonstrates: Multimodal AI, RAG, Structured Output, Multilingual Generation, Eval-Driven Development*
