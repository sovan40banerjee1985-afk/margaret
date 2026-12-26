# Margaret Training Laboratory Engineering Report

## Implemented platform

The repository already contained the principal platform work before this turn: the isolated three-approach simulator, 50-case synthetic benchmark dataset and runner, seven-criterion explainable evaluation, Trainer Insights integration, and migration `0003_training_lab`. This turn closed a usability gap by letting a student submit their own caregiver wording as a fourth counterfactual branch.

### Counterfactual simulation

`POST /api/v1/lab/counterfactual` accepts a scenario UUID and optional custom approach text (up to 1,000 characters). Pressure, passive, and empathetic reference approaches remain reproducible scripted inputs. A custom input runs as one additional branch. Each branch copies the same configured scenario initial state and uses the existing behavior classifier, state transition rules, concern unlock logic, prompt builder, and configured response model. Transcript, signals, state changes, consent rule result, and measured response latency are stored in the counterfactual record. It creates no training session or student message. Outcomes are fictional model simulations, not clinical predictions.

### Benchmark laboratory

The versioned synthetic dataset has 50 cases across ten care communication categories. The runner calls the configured AI engine, records response text, category checks, latency and errors, and persists one run and its case results. Selected cases repeat to calculate pass/fail consistency. Reports include pass counts/rates, mean latency, P95 when at least 20 latency observations exist, error rate, memory heuristic rate, personality check rate, and refusal-respect rate. JSON and CSV exports are available from the frontend. Evaluation checks are disclosed heuristics and rules, not a human or clinical assessment.

The final live run used `llama3.2:3b`, dataset `care-communication-v2`, and run ID `32b00648-da0c-4e29-a8d0-420e6b555d20`. It recorded 55 observations (50 cases plus five repeats), 51 passes and 4 failures (92.7%), mean latency 6,577.2 ms, P95 10,821.3 ms, and 0% request errors. Personality and refusal-respect checks were 100%; lexical memory retention was 20%; repeat pass/fail consistency was 100%. Category results: empathy 6/6; active listening 6/6; consent 6/6; dignity 6/6; fear/discomfort 6/6; reassurance 5/5; communication under pressure 5/5; personality consistency 5/5; refusal handling 5/5; conversation memory 1/5. All four failures were in conversation memory because the actual responses did not include the configured retention terms. Full response text and category results are stored in the database run. These checks are heuristics, not human or clinical validation.

### Explainable evaluation

The existing evaluator examines student messages only, applies deterministic communication and coercion rules, and may add validated semantic labels. Criterion scores range from 0 to 5: support points are 0, 3, 4, or 5 by the count of demonstrated student messages (capped at three), with two points deducted per applicable observed violation. Criteria without support or concern evidence are unassessed. The overall result is the arithmetic mean of rated criteria scaled to 0–100. Evidence retains the original student message ID, sequence number, timestamp, and exact quote. The report links each item to the matching transcript message. Refusal is not treated as failure, and the score does not reward completing a shower.

## Architecture and data

- React/TypeScript screens use the existing FastAPI v1 API and existing conversation UI/avatar.
- `lab_service` calls the existing state engine and LLM orchestrator; it is not a separate service.
- SQLAlchemy stores experiments in `counterfactual_runs`, benchmark metadata in `benchmark_runs`, and per-case results in `benchmark_case_results`.
- Migration `0003_training_lab` creates those three tables and indexes. No migration was needed for this turn; existing student-session tables are untouched.
- Existing session evaluation and Trainer Insights remain in place. Benchmark values are identified as historical; current session state and response timing are live session information.

## Files changed or created during the final audit

- `app/schemas/lab.py`: optional bounded custom-approach request field.
- `app/services/lab_service.py`: independent custom branch execution and persisted approach text.
- `app/api/v1/endpoints/lab.py`: forwards optional approach input.
- `frontend/src/pages/Lab.tsx`: accessible custom wording field and request payload.
- `frontend/src/style.css`: focus and layout styling for the new field.
- `tests/api/test_training_lab.py`: API checks for branch isolation and input bounds.
- `frontend/src/pages/Lab.test.tsx`: custom approach submission interaction check.
- `app/services/trainer_service.py`, `frontend/src/types/index.ts`, `frontend/src/components/TrainerInsights.tsx`: actual session turn/message counts, elapsed time, and status.
- `tests/api/test_trainer.py`: conversation statistics checks.
- `README.md`: API and feature documentation update.
- `BASELINE_TEST_REPORT.md`: pre-change baseline measurements.
- `.env`: created because it was absent; contains a generated database password and configured model/voice names. Secret values are intentionally not printed here.
- `.env.example`: safe, blank password field plus documented model settings.
- `.gitignore`, `.dockerignore`: protect local credentials and exclude local state/dependencies/backups from Git/build context.
- `docker-compose.yml`: explicit required password, consistent API/database URL, and voice model settings.
- `app/core/config.py`: removed the hardcoded weak database URL fallback.
- `frontend/index.html`, `frontend/public/favicon.svg`: fixed the browser's missing favicon 404.
- `backups/20261224_193021/`: timestamped pre-change docs/configuration and PostgreSQL dump.

## Verification

- Baseline backend: 58 passed, 1 Starlette/httpx deprecation warning.
- Current backend: `python -m pytest -q` — 60 passed, 1 same deprecation warning.
- Current frontend: `npm test` — 12 passed across 5 test files, using the documented scripted API server for integration tests.
- Current production build: `npm run build` — passed TypeScript check and Vite build. Vite reports the existing lazy conversation/avatar chunk is approximately 930 kB before gzip, above its 500 kB advisory threshold.
- No new database migration was created.
- Compose config now requires a non-empty `POSTGRES_PASSWORD`; a 256-bit random password was generated for the new `.env` and the existing database role was rotated in place. Existing data was backed up first and preserved. `.env` is Git-ignored and excluded from the Docker build context.
- The application now requires an explicit `DATABASE_URL` rather than falling back to a hardcoded weak database credential. Compose supplies the generated database URL to the API.
- Piper and Faster-Whisper ran an actual WAV round trip in the API container: Piper produced 86,572 bytes and Whisper returned 33 transcription characters. Microphone permission and physical-device capture were not exercised.
- Live counterfactual verification against Ollama passed: all reference branches and a custom branch began from identical initial state and were retrievable by persisted run ID. The custom refusal-respecting message was detected as consent-respecting.
- Chrome loaded the site at desktop and a 390×844 viewport. A missing favicon (404) was fixed with a local SVG; the reloaded page has no console errors and its scenario request returns 200.
- PostgreSQL dump and timestamped pre-change docs/configuration backup: `backups/20261224_193021/`.

## Startup

From the repository root, follow README's Docker Compose setup:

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

Open `http://localhost:5173`; API documentation is at `http://localhost:8000/docs`. Ollama must have the configured model available for real counterfactual and benchmark calls. Benchmark requests are synchronous and a 50-case run can take several minutes.

## Limits

- No authentication is configured; keep this local as documented in README.
- Benchmark results are rule and heuristic measurements over model outputs, not clinical validation.
- Memory retention uses lexical checks and can miss valid paraphrases.
- Runs can vary with model/provider and are synchronous.
- A historical benchmark from an older dataset version should not be compared as if it were produced by the current dataset version.
