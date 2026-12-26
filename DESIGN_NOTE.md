# Margaret: design note
**Choices.** Modular monolith: React, FastAPI, PostgreSQL, Ollama (llama3.2:3b). The model writes dialogue; code controls state, safety and scoring.

**Safety and state.** State is kept internally as 0–100 and shown as 1–10. Safety rules run on student text before the model and on its reply before delivery. A hit ends the session, records a SafetyEvent and shows a trainer message. Refusal and frustration do not trigger it. There is no automatic trainer notification: the handoff is on screen.

**Voice and latency.** Turn-based, not streaming: record, faster-whisper, reply, Piper, playback. Local and free of API fees. Latency has not been measured.

**Cost per session.** No paid API is configured, so API cost is zero. Hardware and electricity are not measured.

**Limitations.** Phrase rules miss unfamiliar wording and can misfire, so this is not a safety system for real care. Pacing is not measured. Facts are quoted statements, not verified. No authentication. 2D avatar.

**Next.** Measure latency, test rules on unseen transcripts, add a trainer view and notification, stream speech.
