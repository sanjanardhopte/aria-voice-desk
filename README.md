# Aria Voice Desk

A browser-based AI voice support desk for **Aura Skincare**.

Aria helps customers with order enquiries, cancellation requests and return-policy questions through real-time voice conversations. The application combines a Next.js voice desk with a Python LiveKit agent and deterministic business rules for sensitive order operations.

**Live application:** https://aria-voice-desk.vercel.app/

## Features

### Voice experience
- Real-time browser microphone and speaker communication through LiveKit.
- Speech recognition using Deepgram.
- Conversational responses using Google Gemini.
- Speech synthesis using Sarvam.
- English, Hindi and Hinglish language settings.
- Adjustable speaking speed, voice, tone and reply length.
- Custom manager instructions.
- Live transcript and call status.
- No customer login or Twilio dependency.

### Order support
- Order lookup requires an order ID and the last four digits of the registered phone number.
- Order details are not disclosed before verification.
- Cancellation is restricted to eligible Processing orders.
- Cancellation requires explicit customer confirmation.
- Unclear, negative, interrupted or stale confirmation responses fail closed.
- Return requests are checked against the delivery window and item-condition requirements.
- Demo orders can be stored in Supabase or an in-memory repository.

### Human support handoff
- Aria can prepare a human-support handoff when required.
- The handoff panel displays the reason, conversation summary and available verified order/customer details.
- The current implementation prepares the handoff in the application; it does not connect to a staffed human-support queue.

### Call desk
- Call start and end controls.
- Live conversation transcript.
- Order information panel.
- Handoff information panel.
- Sample orders for testing.
- Browser-persisted manager settings and call history.

## Technology

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript |
| Real-time communication | LiveKit |
| Speech-to-text | Deepgram |
| Language model | Google Gemini |
| Text-to-speech | Sarvam |
| Backend agent | Python 3.12 |
| Agent framework | LiveKit Agents |
| Data storage | Supabase, with in-memory demo fallback |
| Rate limiting | Upstash Redis |
| Deployment | Vercel frontend and a separately running LiveKit agent |

## Architecture

```mermaid
flowchart TD
    A[Customer browser] --> B[Next.js voice desk]
    B --> C[Token API]
    C --> D[LiveKit room]
    D <--> E[Python LiveKit agent]

    E --> F[Deepgram STT]
    E --> G[Google Gemini]
    E --> H[Sarvam TTS]

    E --> I[Order and policy services]
    I --> J[Order tools]
    J --> K[Supabase repository]
    J --> L[In-memory demo repository]

    E --> M[Cancellation confirmation]
    E --> N[Human handoff preparation]
```

The browser receives a short-lived LiveKit access token. Provider credentials and database service credentials remain server-side and must never be exposed in browser code.

## Project structure

```text
aria-voice-desk/
├── agent/
│   ├── src/aria/
│   │   ├── data/          # Repositories and demo data
│   │   ├── domain/        # Order models and policy rules
│   │   ├── persona/       # Agent prompt, settings and language logic
│   │   ├── services/      # Order and cancellation workflows
│   │   ├── tools/         # Order and handoff tools
│   │   ├── agent.py       # Aria agent
│   │   ├── call.py        # Call/session handling
│   │   └── main.py        # Agent entry point
│   └── pyproject.toml
├── web/
│   ├── src/
│   │   ├── app/           # Next.js routes and API
│   │   ├── components/    # Voice desk and call UI
│   │   ├── hooks/         # Call, settings and history hooks
│   │   └── lib/           # Types, call state and rate limiting
│   └── package.json
├── supabase/
│   └── migrations/
├── .env.example
├── README.md
└── DECISIONS.md
```

## Prerequisites

- Node.js 20.9 or later.
- Python 3.12.
- `uv` Python package manager.
- LiveKit Cloud project.
- Deepgram API key.
- Google AI API key.
- Sarvam API key.
- Supabase project (optional for in-memory demo mode).
- Upstash Redis credentials (required by the web app to issue call tokens).

## Environment configuration

Copy `.env.example` to a local `.env` file in the repository root. Fill in the values locally.

For the Next.js application, create `web/.env.local` with the required web-side variables.

Never commit either file. Never place provider secrets in client-side variables prefixed with `NEXT_PUBLIC_`.

### Required variables

| Variable | Used by |
|---|---|
| `LIVEKIT_URL` | Web and agent |
| `LIVEKIT_API_KEY` | Web token API and agent |
| `LIVEKIT_API_SECRET` | Web token API and agent |
| `DEEPGRAM_API_KEY` | Agent |
| `GOOGLE_API_KEY` | Agent |
| `SARVAM_API_KEY` | Agent |

### Optional variables

| Variable | Purpose |
|---|---|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_SECRET_KEY` | Server-side Supabase access |
| `UPSTASH_REDIS_REST_URL` | Required by the web app |
| `UPSTASH_REDIS_REST_TOKEN` | Required by the web app |

The agent can use in-memory demo data when Supabase is not configured. In-memory data is not durable across agent restarts.

## Run locally

Run the agent and web application in separate terminals.

### 1. Install and start the agent

From the repository root:

```bash
uv sync --project agent
uv run --project agent python -m aria.main dev
```

Keep this terminal running. The agent must use the same LiveKit project as the web application.

### 2. Install and start the web application

In another terminal:

```bash
cd web
npm install
npm run dev
```

Open http://localhost:3000 and allow microphone access when prompted.

## Database setup

The Supabase migration is located at:

`supabase/migrations/001_orders.sql`

Apply the migration to the intended Supabase project before using Supabase-backed order storage.

Do not use a service-role or secret key in browser code.

When Supabase is not configured, the application can use its in-memory demo repository. This is useful for local testing but is not persistent storage.

## Testing and quality checks

Run backend checks from the repository root:

```bash
uv run --project agent ruff check agent/src agent/tests
uv run --project agent pytest -q agent/tests
```

Run frontend checks:

```bash
cd web
npm run lint
npx tsc --noEmit
npm run build
```

Some backend integration tests may be skipped when external services or credentials are unavailable. A skipped test is not evidence that the corresponding live integration has passed.

## Deployment

The frontend and voice agent are separate runtime components.

### Frontend

Deploy the `web/` application to Vercel and configure its required environment variables in the Vercel project settings.

### Agent

Run the Python LiveKit agent as a separate, persistent worker with its required provider credentials and LiveKit configuration.

A Vercel frontend deployment alone does not run the Python voice agent. The agent must be running and connected for live calls to work.

For production operation, use a managed worker process or container platform with health monitoring, restart policies, secure secret management and capacity planning.

## Current limitations

- Human handoff is prepared and displayed in the application; a real human-support queue is not integrated.
- In-memory demo orders are lost when the agent process restarts.
- Browser-local call history and settings are tied to that browser's local storage.
- Automatic language detection and switching should be tested with real speech; detection is not guaranteed to identify every utterance correctly.
- Provider availability, concurrency limits and network latency affect live call quality.
- The application has not been represented as load-tested for 50 simultaneous calls.

## Security notes

- Keep `.env` and `web/.env.local` out of Git.
- Keep LiveKit, AI provider and Supabase secret credentials server-side.
- Validate order identifiers and verification details before disclosing order information.
- Treat model output as untrusted for business-critical actions.
- Enforce cancellation eligibility and confirmation in application code rather than relying only on prompt instructions.
- Use least-privilege credentials and rotate any secret that may have been exposed.

## My option: manager dashboard

It helps the Aura support manager see how many calls were handled, how many ended without a
handoff, why calls were handed off and which need follow-up. I chose it because it turns call
history into a to-do list. It is basic and covers the calls saved in one browser.

## Not built yet

- Voice preview buttons.
- Full structured call record (intent, tools used, sentiment, summary).
- Server-side call history.
- Response time is shown for the latest reply only.
- Demo data can be reset only during a call.

## Assignment scope

Aria Voice Desk is a working prototype of an AI-powered customer support experience. It demonstrates real-time voice interaction, order workflows, confirmation safeguards, policy-aware tools and a browser-based support desk.

Some production integrations, including a staffed human-support queue and production-scale concurrency infrastructure, remain outside the current prototype.
