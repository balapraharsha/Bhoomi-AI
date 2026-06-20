# 🌾 BhoomiAI — Khet Mitra
 
**A bilingual, voice-first natural farming consultant for small and marginal farmers.**
 
> *"Bhai, yeh fungal lag raha hai, neem ka tel try kar."*
> Not a chatbot. A neighbour who happens to run on AWS.
 
*BhoomiAI* takes its name from **"bhoomi"** — earth, land, soil — the
literal ground the entire product is built around. The voice persona inside
the product is still called **Khet Mitra** ("field friend"); BhoomiAI is the
name of the platform, Khet Mitra is who the farmer is actually talking to.
 
---
 
## 🔗 Live Links
 
| | |
|---|---|
| 🌐 **Live App** | [bhoomi-ai-kappa.vercel.app](https://bhoomi-ai-kappa.vercel.app/) |
| ⚙️ **Backend API** | [bhoomiai-backend-uim6.onrender.com](https://bhoomiai-backend-uim6.onrender.com) |
| 💻 **Source Code** | [github.com/balapraharsha/Bhoomi-AI](https://github.com/balapraharsha/Bhoomi-AI) |
 
> **Note:** the backend is hosted on Render's free tier, which spins down
> after periods of inactivity. The first request after idle time can take
> 30–60 seconds to wake up — this is a hosting-tier quirk, not a bug in the
> app. Subsequent requests are fast.
 
---
 
## 1. The Problem, In Plain Terms
 
Ramesh has 2 acres in Haryana. He's transitioning to natural farming because
chemical inputs are eating his margins. His tomato leaves are turning yellow.
He doesn't know if that's a nitrogen problem or a fungal one, and the nearest
Krishi Vigyan Kendra is 40 minutes away by bus he can't always afford to skip
a working day for.
 
He has a basic smartphone. He's comfortable speaking, not typing — especially
not typing in a mix of Hindi and English. He needs an answer in the next five
minutes, not a beautifully designed app he has to learn first.
 
That's the actual brief. Everything below is in service of that five minutes.
 
---
 
## 2. What We Built (Requirements Chosen)
 
Per the brief's "choose 2" instruction, we built:
 
1. **Disease Identification & Treatment** — describe symptoms by voice,
   get an organic-only diagnosis and remedy.
2. **Weather & Market Intelligence** — one voice query returns both
   tomorrow's weather and today's mandi price, fused into one actionable
   recommendation ("sell today before the rain," not two separate numbers).
We deliberately did **not** try to cover all four requirements shallowly.
A farmer with a half-built feature is worse off than a farmer with two
features that actually work.
 
---
 
## 3. Design Decision: "Neighbour Farmer," Not a Chatbot
 
This is the single decision everything else in this project serves.
 
Most agri-tech voice tools fail adoption not because the AI is wrong, but
because the *tone* is wrong. A farmer doesn't trust a corporate-sounding
assistant reciting facts. He trusts the most knowledgeable person in his
own village — someone who talks like him, in his language, with his
impatience for jargon.
 
So the system prompt (`backend/app/prompts/farming_prompts.py`) builds a
fixed persona called **"Khet Mitra"** (field friend):
 
- Speaks Hinglish, code-switched naturally, not translated stiffly
- Uses "tu/tum," not formal "aap," unless addressed formally first
- Never says "as an AI," never breaks character
- Sentences short enough to be heard once on a phone speaker in a field, not read
This is enforced at the prompt level on **every single request**, regardless
of which feature (diagnosis, weather, market, education) is being used — the
voice has to stay the same person across the whole product, or it breaks trust.
 
---
 
## 4. AI / Prompt Design (the 30% that actually decides this)
 
### 4.1 The core tension we had to solve
 
> Warmth and rigor usually trade off against each other. A "friendly neighbour"
> persona invites improvisation. Farming advice cannot improvise — a wrong
> pesticide dosage or a wrong disease guess has real financial and physical
> consequences.
 
Our answer: **persona is allowed to flex on tone, never on facts.**
 
### 4.2 Guardrail mechanisms (all in `farming_prompts.py`)
 
| Mechanism | What it does |
|---|---|
| **Fixed system persona** | Locks voice, scope, and refusal behaviour identically across all requests |
| **Strict scope list** | Model is told explicitly it only answers 4 categories — anything else triggers refusal, not improvisation |
| **70% confidence floor** | Below this, the model must say "mujhe pakka nahi pata" in-persona and redirect to a human expert, rather than guess |
| **Structured JSON output** | Forces `confidence`, `category`, `needs_human_expert` as explicit fields the frontend can act on — confidence isn't a vibe, it's a number the UI renders as a bar |
| **RAG grounding** | A lightweight retrieval step (`services/retrieval.py`) injects matched knowledge-base entries *before* the user query, with an explicit instruction to prefer retrieved facts over the model's own memory, and to flag `NO_MATCH_FOUND` honestly when nothing matches |
| **"Avoid" field requirement** | Every diagnosis prompt requires the model to state what NOT to do — wrong home remedies are a bigger real-world risk than no remedy at all |
 
### 4.3 Example: the actual diagnosis prompt template
 
```python
DISEASE_DIAGNOSIS_PROMPT_TEMPLATE = """RETRIEVED REFERENCE CONTEXT (prefer this over your own memory;
if nothing here matches the symptoms, set confidence low and say so):
---
{retrieved_context}
---
 
FARMER'S CROP: {crop_name}
FARMER'S REGION: {region}
FARMER SAID (transcribed from voice, may contain spelling/grammar noise — interpret generously):
"{farmer_query}"
 
Diagnose using ONLY organic/natural-farming-compatible remedies (no synthetic pesticides).
If the described symptoms could match more than one issue, name the most likely one but
mention the next possibility briefly. Always include what to AVOID doing...
"""
```
 
Note the explicit instruction to **interpret transcription noise generously**
— STT on Hinglish farm vocabulary will mishear words. The prompt is written
assuming imperfect input, not clean text.
 
### 4.4 Why retrieval is intentionally small for this prototype
 
The brief allows "RAG **or** strict prompt guardrails." We used both, but
proportionate to a 3-day build: a small, hand-written knowledge base
(`FARMING_KNOWLEDGE_BASE` — 4 seed entries covering common symptom patterns)
with keyword-overlap retrieval, not a vector database.
 
**This is a deliberate scope decision, not a shortcut we're hiding.** The
retrieval *interface* (`retrieve_relevant_knowledge(query, crop_name)`) is
written so that swapping in Amazon Bedrock Knowledge Bases + OpenSearch
Serverless for a real deployment requires changing **zero lines** in
`bedrock_service.py` or the route handlers — only the internals of
`retrieval.py`.
 
---
 
## 5. Architecture
 
![Architecture diagram](docs/architecture.svg)
 
```
┌─────────────────┐         ┌──────────────────────────────────────────┐
│   React Frontend │  HTTP   │              FastAPI Backend              │
│  (mic, waveform, │ ──────► │                                            │
│   response card) │         │  voice_routes.py (orchestration)          │
└─────────────────┘         │         │                                  │
                             │         ▼                                  │
                             │  ┌─────────────┐   ┌────────────────────┐ │
                             │  │  Transcribe │   │   retrieval.py     │ │
                             │  │  (STT)      │   │   (RAG lookup)     │ │
                             │  └──────┬──────┘   └─────────┬──────────┘ │
                             │         │                    │            │
                             │         ▼                    ▼            │
                             │  ┌──────────────────────────────────────┐ │
                             │  │     Bedrock (Claude — reasoning)     │ │
                             │  │     "Khet Mitra" persona + guardrails│ │
                             │  └──────────────────┬───────────────────┘ │
                             │                      ▼                    │
                             │  ┌─────────────┐   ┌─────────────┐        │
                             │  │   Polly     │   │  DynamoDB   │        │
                             │  │   (TTS)     │   │  (history)  │        │
                             │  └─────────────┘   └─────────────┘        │
                             └──────────────────────────────────────────┘
                                          │
                                          ▼
                               OpenWeatherMap (weather)
                          + simulated mandi prices (per brief's
                            explicit allowance for "dummy" market data)
```
 
### Why these specific AWS services
 
| Service | Role | Why this one |
|---|---|---|
| **Amazon Transcribe** | Speech-to-text | Native `IdentifyLanguage` across `hi-IN`/`en-IN` handles Hinglish code-switching without us building a language detector |
| **Amazon Bedrock** | Reasoning (Claude) | Keeps inference in `ap-south-1`, avoids managing a separate Anthropic API key/billing relationship, fits an AWS-centred brief |
| **Amazon Polly** | Text-to-speech | Neural Hindi voice (`Kajal`) for natural-sounding spoken replies |
| **Amazon S3** | Audio scratch space | Transcribe requires audio to be in S3 before it can process a job — this is structural, not optional |
| **Amazon DynamoDB** | Farmer profile + conversation history | Schema-flexible, fits a profile shape that may grow without migrations — appropriate for prototype-to-MVP speed |
 
**Honest gap:** AWS has no first-party weather or India mandi-price API. We
use OpenWeatherMap (free tier) for weather and a clearly-labelled simulated
mandi price table for market data — which the brief explicitly permits
("dummy regional weather and crop market prices"). The production roadmap
item is integrating **Agmarknet** (`data.gov.in`), India's official mandi
price feed.
 
---
 
## 6. Tech Stack
 
**Backend:** Python, FastAPI, boto3 (AWS SDK) — deployed on **Render**
**Frontend:** React (Vite), plain CSS with a custom design token system — no UI framework, every component hand-built for this brand — deployed on **Vercel**
**AI:** Claude (Anthropic) via Amazon Bedrock
**Voice:** Amazon Transcribe (STT) + Amazon Polly (TTS)
**Storage:** Amazon DynamoDB (profiles, conversation log), Amazon S3 (audio scratch)
 
---
 
## 7. Screenshots
 
| Home | Disease diagnosis | Weather & market |
|---|---|---|
| ![home](docs/screenshot_home.png) | ![diagnosis](docs/screenshot_diagnosis.png) | ![market](docs/screenshot_market.png) |
 
## 8. Running It
 
### Try it live (no setup)
 
Just open **[bhoomi-ai-kappa.vercel.app](https://bhoomi-ai-kappa.vercel.app/)**
— frontend on Vercel, backend on Render, both wired together and running in
mock mode (no AWS account needed to demo every feature).
 
### Run it locally instead
 
#### Backend
 
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # fill in AWS keys, or leave blank for mock mode
uvicorn app.main:app --reload --port 8000
```
 
The app runs in **full mock mode by default** (`BHOOMIAI_MOCK_MODE=true`)
so it's demoable with zero AWS setup — every service (Transcribe, Polly,
Bedrock, DynamoDB) has a clearly-labelled mock fallback that still exercises
the real pipeline logic and UI states.
 
To run against real AWS:
 
```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=ap-south-1
export BHOOMIAI_MOCK_MODE=false
uvicorn app.main:app --reload --port 8000
```
 
You'll need, in your AWS account:
- An S3 bucket matching `S3_AUDIO_BUCKET`
- Two DynamoDB tables matching `DYNAMODB_TABLE_FARMERS` / `DYNAMODB_TABLE_CONVERSATIONS` (partition key `farmer_id`)
- Bedrock model access enabled for the Claude model ID in your region
- An IAM user/role with `transcribe:*`, `polly:SynthesizeSpeech`, `bedrock:InvokeModel`, `s3:PutObject`/`GetObject`/`DeleteObject`, `dynamodb:GetItem`/`PutItem` permissions
#### Frontend
 
```bash
cd frontend
npm install
npm run dev
```
 
Vite is configured to proxy `/api` to `localhost:8000` for local dev. In
production (Vercel), the API base is read from the `VITE_API_BASE_URL`
environment variable, pointed at the Render backend above.
 
---
 
## 9. Localization Approach
 
There are two separate localization layers in BhoomiAI, deliberately kept
distinct because they solve different problems.
 
### 9.1 UI layer — Hindi / English toggle (interface chrome)
 
Every button, label, placeholder, and heading in the app is pulled from a
single translation dictionary (`frontend/src/i18n/translations.js`), switched
live via a `LanguageProvider` context (`frontend/src/i18n/LanguageContext.jsx`)
and a pill toggle in the header. Switching language re-renders the interface
instantly with no page reload, and the hero text re-animates in on switch so
the change feels intentional rather than jarring.
 
This layer governs *interface chrome only* — "Tap to speak," "Send,"
feature card titles, error messages. It defaults to Hindi, since that's the
primary language of the target user, with English available for
evaluators/judges or English-first users.
 
### 9.2 Voice/persona layer — Hinglish (Khet Mitra's actual replies)
 
This is intentionally **not** governed by the UI toggle, and that's a
deliberate design decision, not an oversight:
 
- **Input side:** Transcribe's `IdentifyLanguage` runs across both `hi-IN`
  and `en-IN` per request, since farmers code-switch mid-sentence rather
  than speaking in one language for an entire query.
- **Reasoning side:** the persona prompt itself is written to *produce*
  Hinglish output directly — we do not translate a clean-English AI response
  into Hindi after the fact. Post-hoc translation is why most agri-chatbots
  sound stiff; generating in the target voice from the start avoids that.
- **Output side:** Polly's neural Hindi voice (`Kajal`) handles the embedded
  English words reasonably within a Hindi voice context for a prototype.
  True production-grade Hinglish TTS (e.g. SSML phoneme tagging or a
  fine-tuned voice) is a documented roadmap item, not a hidden gap.
**Why Khet Mitra doesn't switch to "pure English mode" when the UI toggle is
set to English:** a farmer who code-switches into Hinglish naturally would
find a suddenly-formal-English assistant jarring and less trustworthy — the
whole "neighbour, not chatbot" premise (§3) depends on the persona's voice
staying constant. The UI toggle is for *judges and onboarding*, not for
changing who Khet Mitra is mid-conversation.
 
---
 
## 10. What's Deliberately Not Built (Roadmap, Not Padding)
 
We're naming these explicitly rather than letting a reader assume they're
in the demo:
 
- **Vector-DB RAG** (Bedrock Knowledge Bases + OpenSearch) — interface is
  ready, current implementation is a small hand-curated KB appropriate for
  a 3-day prototype.
- **Agmarknet live mandi integration** — currently simulated per the
  brief's explicit allowance.
- **Seed Memory / crop rotation continuity** — `dynamodb_service.py`
  already has the `last_crop` field wired for this, but the conversational
  flow that *uses* that memory ("you grew tomato last season, rotate to a
  legume") isn't built into the prompt flow yet.
- **Offline/low-bandwidth mode** — important for real rural deployment,
  out of scope for a web-based prototype demo.
---
 
## 11. Evaluation Self-Check
 
| Criterion | Weight | Where to look |
|---|---|---|
| Technical | 40% | `backend/app/` — real AWS SDK integration (Transcribe, Polly, Bedrock, DynamoDB, S3), working mock-mode fallback, full voice pipeline |
| Empathy / UX | 30% | "Khet Mitra" persona design (§3), custom-built frontend grounded in the subject matter rather than generic SaaS UI, follow-up questions that keep a conversation going rather than dead-ending |
| AI / Prompt | 30% | §4 — guardrails, confidence floor, RAG grounding, structured output schema |
 
---

---

# Author
## 👨‍💻 Developed By

**Bala Praharsha Mannepalli**  
📧 [balapraharsha.m@gmail.com]  
🔗 [LinkedIn](https://linkedin.com/in/mannepalli-bala-praharsha) | [GitHub](https://github.com/balapraharsha)  

---


