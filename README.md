# Aria Voice Desk

A browser voice agent that handles support calls for Aura Skincare, a mock brand.

**Live app:** https://aria-voice-desk.vercel.app/ (the first call can take 20 seconds while the agent wakes)

## What it does
- Talks in English, Hindi and Hinglish. Auto follows the caller; a fixed choice sets the reply language.
- Verifies order ID and the last four phone digits before sharing anything.
- Cancels only Processing orders, only after a clear yes. The code enforces this.
- Prepares a human handoff (simulated) with customer, order, reason and summary.
- Voice panel: speed, tone, voice, language, reply length, instructions. Speed and tone change mid-call.
- Checks in after silence, then ends the call. Shows the latest reply time and browser call history.

## Architecture
```mermaid
flowchart LR
  B[Browser: Next.js on Vercel] -->|token| T[/api/token + Upstash limit/]
  B <-->|audio, transcript, state| L[LiveKit Cloud]
  L <--> A[Python agent]
  A --> S[Deepgram STT]
  A --> G[Gemini]
  A --> V[Sarvam TTS]
  A --> D[(Supabase orders)]
```

## Setup
Needs Python 3.12, uv and Node.js 20.9+. Copy `.env.example` to `.env`; put the `LIVEKIT_*`
and `UPSTASH_*` values in `web/.env.local` too. Run `supabase/migrations/001_orders.sql`
(without Supabase, orders are kept in memory).

```bash
cd agent && uv sync && uv run python -m aria.data.reset && uv run python src/aria/main.py start
cd web && npm install && npm run dev
```

Tests: `uv run pytest -q` in `agent/`; `npm run lint && npm run build` in `web/`.

## My option: manager dashboard
It helps the Aura support manager see calls handled, how many ended without a handoff, the
handoff reasons and which calls need follow-up. I chose it because it turns history into a
to-do list. It is in Call history and covers calls saved in one browser.

## Not built yet
- Voice preview buttons.
- Full structured call record (intent, tools used, sentiment, summary).
- Server-side call history.
- Response time for every reply (only the latest is shown).
- Demo data reset outside a call.
