# Baseline verification (2026-12-24)

This report records the repository state before this upgrade turn's implementation changes.

- Backend: `.venv/Scripts/python.exe -m pytest -q` — **58 passed**, 1 Starlette/httpx deprecation warning (15.47 s).
- Frontend tests, first attempt: `npm test` — **7 passed, 4 failed**. All four `App.test.tsx` tests failed because the scripted API was not running (`fetch failed`). README says those tests need `tests.e2e_server`.
- Frontend production build: `npm run build` — **passed** (`tsc --noEmit` and Vite build); Vite reported the existing avatar conversation chunk over 500 kB.
- No measured live Ollama benchmark was run for this baseline.

The frontend test result is an environment/setup failure, not evidence that the feature code failed. It will be rerun with the scripted API.

## Final re-verification (2026-12-24)

- Backend after configuration/security updates: **60 passed**, 1 existing Starlette/httpx deprecation warning (15.71 s).
- Frontend with the documented scripted API running: **12 passed** across 5 test files.
- Production build: **passed**. The existing lazy avatar/conversation chunk remains above Vite's 500 kB advisory threshold.
- Live database: migration `0003` at head; existing records remain present (21 sessions, 181 messages, 14 evaluations).
- Voice smoke check: Piper produced a WAV (86,572 bytes) and Faster-Whisper transcribed it (33 characters).
- Live Ollama benchmark: 55 observations, 51 passed, 4 failed, 92.7% pass, average 6,577.2 ms, P95 10,821.3 ms, 0% request errors. All failures were lexical memory-retention checks. See `README.md` and the persisted run report for categories and responses.
- Chrome check at desktop and 390×844: page and scenario API loaded; after adding a local SVG favicon, the page had no console errors and observed requests returned 200.
- A timestamped PostgreSQL dump and pre-change docs/configuration copies are in `backups/20261224_193021/`.
