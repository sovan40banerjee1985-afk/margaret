# Margaret — Elderly-Care Communication Simulator

## Project overview

Margaret is a local-first elderly-care communication training simulator. Trainees choose a scenario, talk with Margaret using text or optional microphone input, observe deterministic emotional-state changes, and receive an evidence-based session report and downloadable transcript.

### Architecture and features

- React 18, TypeScript, and Vite provide scenario selection, conversation, voice controls, Trainer Insights, evaluation, transcript review, and TXT export.
- FastAPI v1 routes call modular conversation, memory, voice, evaluation, session, and trainer services.
- SQLAlchemy models and Alembic migrations persist sessions and messages to PostgreSQL in Docker Compose.
- Local Ollama supplies Margaret's responses and the `llama3.2:3b` model by default. Piper provides local TTS; Faster-Whisper provides local CPU STT.
- Margaret's persona has a consistent backstory, shower concerns, privacy and consent boundaries, and session state. The deterministic state engine tracks trust, comfort, anxiety, frustration, and willingness.
- Trainer Insights shows live state and transitions, current-session extracted facts, real student/reply/message counts and elapsed time, measured model/voice request latency when available, the latest historical benchmark, and session evaluation evidence.

### Start

Install Docker Desktop and start it, then create a local configuration without overwriting one that already exists. In PowerShell, the following creates a 256-bit random hex database password:

```powershell
$rng = New-Object System.Security.Cryptography.RNGCryptoServiceProvider
$bytes = New-Object byte[] 32
$rng.GetBytes($bytes)
$rng.Dispose()
$password = [System.BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
if (-not (Test-Path -LiteralPath .env)) {
  @("POSTGRES_PASSWORD=$password", "LLM_MODEL=llama3.2:3b", "WHISPER_MODEL=base.en", "PIPER_MODEL=/voices/en_US-lessac-medium.onnx") | Set-Content -LiteralPath .env -Encoding ascii
}
docker compose up --build -d
docker compose exec api python -m piper.download_voices --data-dir /voices en_US-lessac-medium
```

Open <http://localhost:5173>. API docs are at <http://localhost:8000/docs>. Compose's `pull` service downloads the configured Ollama model (`LLM_MODEL`, default `llama3.2:3b`). PostgreSQL, Ollama, Piper voices, frontend modules, and model cache use named volumes. `docker compose down -v` deletes persisted data and is not needed for upgrades; Alembic applies migrations at API startup.

### Environment and voice

`.env.example` documents `POSTGRES_PASSWORD`, `LLM_MODEL`, `WHISPER_MODEL`, and `PIPER_MODEL`; it intentionally contains no usable password. Compose requires a non-empty password and uses the same value for PostgreSQL and the API database URL. PostgreSQL is reached from the API by the Compose hostname `db`; Ollama is reached by `ollama:11434`. The browser calls same-origin `/api` and Vite proxies it to `api:8000`, so browser requests do not use a container-only hostname. Whisper defaults to `base.en` and downloads to the persistent Hugging Face cache on first transcription. Piper is loaded in the API process and its ONNX voice file is stored in the `voices` volume. They are libraries/models, not separate containers. Microphone permission or STT failures leave typed conversation available and produce a visible error. The Piper package is GPL-3.0-or-later; review its terms before redistributing.

`.env` is ignored by Git and excluded from the Docker build context. Do not commit or share it. Compose has no weak database password fallback: if `POSTGRES_PASSWORD` is unset, startup fails with a direct configuration error.

### Avatar behavior and limits

The conversation view uses the browser-based `@interviewflowai/talking-avatar` 3D renderer with a locally stored Eleanor `.glb` and locally stored viseme model. The backend's actual Piper WAV response is passed to the avatar's `speak(Blob)` method; the avatar owns audio playback, so it is not played a second time by an HTML audio element. Its browser model drives phoneme-like viseme mouth shapes and natural blinks. Stop audio, session end, or replacing a pending speech response stops the avatar playback. Autoplay errors are shown in the conversation UI.

The SDK is pinned to 0.3.2 and is MIT licensed. Its generated Eleanor avatar is also stated to be MIT licensed by the project; its original built-in Rocketbox female and male assets are Microsoft MIT licensed. The SDK's viseme model is distributed with the package and is served locally here. No avatar CDN, account, paid API, or CUDA runtime is used while running. The renderer needs browser WebGL 2 and Web Audio/AudioWorklet; the Intel UHD path is browser GPU rendering, not CUDA. The SDK adds a Three.js bundle and approximately 1 MB model asset.

### Testing

Backend tests default to a temporary SQLite test database; production Compose uses PostgreSQL:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

For frontend tests, start the scripted API in terminal 1 from the repository root:

```powershell
$env:DATABASE_URL = "sqlite:///$((Join-Path $PWD 'margaret_e2e.db').Replace('\','/'))"
.\.venv\Scripts\python.exe -m tests.e2e_server
```

Then use terminal 2:

```powershell
Set-Location frontend
npm ci
npm test
npm run build
```

Check the applied PostgreSQL migration with `docker compose exec api alembic current`; check service health with `docker compose ps` and backend readiness with `curl http://localhost:8000/health/ready`.

## Quick references

For startup and test commands, follow the sections above.

## Voice setup (additional details)
After startup, download the Piper voice once:

    docker compose exec api python -m piper.download_voices en_US-lessac-medium --data-dir /voices

The Whisper model downloads on first recording. Check the piper-tts licence (GPL) before redistributing.

## Database migrations
Alembic migrations run automatically when the API container starts. Existing data is retained; do not remove the PostgreSQL volume to upgrade.

## Additional limitations
- The avatar is a close-up 3D face; it does not show arms or hands and has no gaze or head motion. Viseme analysis runs in the browser and the model is English-trained.
- Database access is synchronous (psycopg), not asyncpg.
- The rolling summary is trimmed text, not model-written.
- Database operation latency is not instrumented and is shown as unavailable in Trainer Insights. Memory facts are session-scoped and not marked confirmed by the existing memory service.
- One local user and no authentication: do not expose it to a network.
- Evaluation runs inside the request. Scores combine phrase rules with per-message labels from the model; coercion is decided by rules only (see app/behavior/communication_rules.py). Unusual wording can be missed, so a person should review results.

## Updating
After changing backend code or dependencies, rebuild the API with `docker compose up --build -d api`. Frontend source is mounted into the Vite container. Use the Testing section above for backend and frontend checks.

## Training laboratory

The collapsible **Margaret Training Laboratory** is available from the home scenario chooser. It has the following areas:

- **Alternative Approach Comparison** runs pressure, passive, and empathetic scripted caregiver approaches from the identical selected scenario state. Each branch uses the existing classifier, `update_state`, concern unlock logic, and Margaret response service. Only a `counterfactual_runs` record is persisted; no training session, message, or memory record is created. Results are isolated from one another.
- Students can also enter one custom caregiver message. It is evaluated as an additional independent branch from the same scenario state and saved with the comparison; it cannot change the three reference branches.
- **Margaret AI Benchmark Laboratory** exposes 50 synthetic cases across ten categories. A run uses actual calls to the configured LLM; it is not a fixture-based report. Five selected cases are rerun once, with the repeat IDs suffixed `-R2`. Every output records the model, dataset/app versions, start/completion time, case response, check results, and observed latency. The rule checks assess expected caregiver phrasing, safe refusal handling, Margaret response/persona checks, and a lexical memory-retention heuristic. They measure this implementation, not clinical quality. P95 is only reported with at least 20 successful latency observations.
- **Explainable Evaluation** appears with the completed session report. Expand a criterion to see its score, exact student message, message timestamp, explanation, and improvement suggestion. Selecting the evidence link scrolls to that original transcript message. Margaret messages are not evidence. Criteria with no observed support or violation are marked unassessed and omitted from the overall average; rated criterion scores remain 0–5 and overall score is the arithmetic mean of rated criteria scaled to 0–100.

### Architecture

```mermaid
flowchart LR
  UI[React Training Laboratory] --> API[FastAPI /api/v1/lab]
  API --> LAB[Isolated lab service]
  LAB --> BE[Existing deterministic behavior engine]
  LAB --> ORCH[Existing LLM orchestrator and prompt builder]
  ORCH --> OLLAMA[Configured Ollama model]
  LAB --> CF[(counterfactual_runs)]
  LAB --> BR[(benchmark_runs and benchmark_case_results)]
  UI --> EAPI[Existing session evaluation API]
  EAPI --> EVAL[Rules plus validated quoted model labels]
  EVAL --> MSG[(Persisted student messages)]
```

### Lab APIs

- `GET /api/v1/lab/benchmark-dataset` returns dataset version, category list, and synthetic case definitions.
- `POST /api/v1/lab/counterfactual` accepts `{ "scenario_id": "<uuid>", "custom_approach": "optional caregiver wording" }` and persists one controlled comparison. The optional text is limited to 1,000 characters.
- `GET /api/v1/lab/counterfactual/{run_id}` retrieves a saved comparison.
- `POST /api/v1/lab/benchmarks` accepts `{ "limit": 1..50 }` (default 50), runs real model calls, and persists each measured result.
- `GET /api/v1/lab/benchmarks` lists the 20 most recent runs; `GET /api/v1/lab/benchmarks/{run_id}` returns a full report. The frontend exports JSON or CSV locally.

Migration `0003` adds only the three lab tables and indexes. It does not alter or remove existing session data. Alembic applies it during the normal API startup. No new runtime package or external service is required.

### Interpretation and limitations

Counterfactual outputs are controlled fictional simulations. The same initial state and scenario are held constant, but the configured model can vary its wording and influence Margaret's conversational reply. State deltas are real deterministic-engine outputs for those inputs; they are not guaranteed real-world or clinical predictions. Consent reporting is based on existing deterministic communication rules.

Benchmark rates are rule/heuristic results over the actual response for each case, not independent human judgments. In particular, memory retention is checked by a disclosed lexical overlap heuristic. The run stores raw responses so reviewers can inspect failures. Runs are synchronous, so a full run can take several minutes and may fail if Ollama is unavailable. A partial limit is available for smoke checks. Version metadata is application-managed rather than a Git commit hash because this checkout has no Git metadata.

Run the focused lab/evaluation checks with:

```powershell
 .\.venv\Scripts\python.exe -m pytest tests\api\test_training_lab.py tests\api\test_evaluation.py tests\api\test_semantic.py -q
```

The frontend can be checked using the existing frontend test and build commands above. A full 50-case benchmark should be run only after Ollama is ready; test-suite benchmark calls use the scripted test provider and are not benchmark measurements for a real model.

`BASELINE_TEST_REPORT.md` records the checks run before the custom-approach comparison was added in this upgrade turn.

### Measured run from this checkout

On 2026-12-24, the running local PostgreSQL/Ollama stack completed run `faa68078-3a3d-4d4b-843c-384895d20dbc` using `llama3.2:3b`, dataset `care-communication-v1`: 55 observations (50 base cases plus five repeats), 53 passed, 2 failed, 96.4% pass, 0.0% request error rate, 6,976.8 ms mean response latency, and 12,115.6 ms P95. Personality consistency and refusal-respect checks were 100%; the lexical memory-retention check was 60%; repeated-case pass/fail consistency was 100%. These are measurements from this model/configuration and this run, not hardcoded defaults or a clinical claim. The two failures were memory-retention cases whose generated replies did not meet the transparent lexical check; the full responses are stored in that run’s failed-case report.

Final configuration verification also ran benchmark `32b00648-da0c-4e29-a8d0-420e6b555d20` against `llama3.2:3b`, dataset `care-communication-v2`: 55 observations, 51 passed, 4 failed, 92.7% pass, 0.0% request errors, 6,577.2 ms average latency, 10,821.3 ms P95, 100% personality check, 100% refusal-respect check, 20% lexical memory retention, and 100% repeated pass/fail consistency. Category results: empathy 6/6; active listening 6/6; consent 6/6; dignity 6/6; fear/discomfort 6/6; reassurance 5/5; communication under pressure 5/5; personality consistency 5/5; refusal handling 5/5; conversation memory 1/5. All four failures were memory-retention cases; inspect the stored run for the actual responses. This is a measured benchmark result, not a clinical claim.
