# Aria Voice Desk

A browser-based voice support agent for Aura Skincare.

The web desk connects a customer to a LiveKit room.
The Python agent uses Deepgram speech recognition,
Gemini responses and Sarvam speech synthesis.

Order verification and cancellation rules are enforced
in Python rather than delegated to the language model.

## Current capabilities

- Browser microphone and speaker through LiveKit.
- No customer login or Twilio integration.
- English, Hindi and Hinglish language settings.
- Manager controls for voice, speed, tone, language,
  reply length and custom instructions.
- Settings persist in browser local storage and are
  sent when a call starts.
- Order lookup requires an order ID and the last four
  phone digits.
- Cancellation is limited to Processing orders.
- Cancellation requires a separate spoken confirmation.
- Interrupted, unclear, stale or negative replies fail closed.
- Human handoff panel displays the recorded reason,
  summary and available verified customer/order details.
- Demo orders can be stored in Supabase.
- Without Supabase credentials, the agent uses
  in-memory demo data.

## Architecture

Browser (Next.js)
  |
  | POST /api/token
  v
LiveKit access token and agent dispatch
  |
  v
LiveKit room
  |
  v
Python LiveKit agent
  |
  +-- Deepgram STT
  +-- Gemini LLM
  +-- Sarvam TTS
  +-- OrderService and policy checks
  +-- Supabase repository or in-memory repository

The browser never receives the LiveKit API secret,
Deepgram key, Gemini key, Sarvam key or Supabase
service key.

## Run locally

### Prerequisites

- Node.js compatible with the Next.js version
- Python 3.12 or 3.13
- uv
- LiveKit Cloud project
- Deepgram API key
- Google Gemini API key
- Sarvam API key
- Supabase project (optional)

### Environment

Copy `.env.example` to the appropriate local
environment files and fill in values locally.

Never commit `.env` files or expose secrets
in browser code.

The web app requires:

- LIVEKIT_URL
- LIVEKIT_API_KEY
- LIVEKIT_API_SECRET

The agent requires:

- DEEPGRAM_API_KEY
- GOOGLE_API_KEY
- SARVAM_API_KEY

Optional Supabase variables:

- SUPABASE_URL
- SUPABASE_SECRET_KEY

### Start the agent

```bash
cd agent
uv sync
uv run python -m aria.main dev
