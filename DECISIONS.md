# Engineering Decisions — Aria Voice Desk

## 1. Who is this built for?

Aria Voice Desk is designed for customers of Aura Skincare who need help with order status, cancellation or return-policy questions.

The primary user may not be comfortable navigating a support portal or typing a long explanation. A voice-first interface makes it possible to ask questions naturally while still giving the support operator a visible record of the interaction.

The manager-facing desk is intended to make the conversation understandable and operationally useful, rather than presenting only a voice assistant with no supporting context.

## 2. Three important engineering decisions

### Decision 1: LiveKit for real-time communication

I chose LiveKit for browser-based real-time audio and agent communication rather than building a custom WebSocket audio pipeline or using Twilio.

Why:
- It provides room-based audio communication and agent integration.
- It separates the browser experience from the Python agent.
- It avoids introducing a phone-number and telephony workflow that the assignment does not require.

Trade-off:
- The application depends on LiveKit configuration and service availability.
- The Python agent must run separately from the deployed frontend.

### Decision 2: Keep business rules outside the language model

Order verification, cancellation eligibility and confirmation are enforced in Python services and tools rather than trusting the language model to make these decisions.

Why:
- A conversational model can misunderstand a request or produce an incorrect answer.
- Cancellation changes customer data and should not happen because of an ambiguous sentence.
- Verification and eligibility rules should be deterministic and testable.

Trade-off:
- The conversation flow needs additional state and confirmation handling.
- Some requests require more than one conversational turn.

The cancellation workflow checks the order state, asks for explicit confirmation and fails closed when the response is unclear, interrupted, negative or stale.

### Decision 3: Prepare human handoff rather than pretending a transfer occurred

The application prepares a handoff record containing the reason, summary and available verified details. It displays this information in the desk.

Why:
- A real human transfer requires a staffed queue or an external support-system integration.
- Claiming that a human has joined when no such integration exists would mislead the customer.
- Preparing structured context demonstrates how a future support integration could work.

Trade-off:
- The current prototype does not connect the customer to a real human representative.
- A production implementation needs a queue, agent availability, routing and transfer-status handling.

## 3. An AI mistake I caught

During testing, I observed that the assistant could continue speaking Hindi after a customer explicitly requested English. In another test, it claimed that company policy required it to keep speaking Hindi.

That response was not supported by the intended product policy: English, Hindi and Hinglish are supported.

I investigated the language-detection and explicit-language-request logic and added tests around language-request detection and active language instructions.

The issue showed why prompt instructions alone are not a sufficient guarantee of correct behaviour. Language switching needs testing against actual transcribed utterances, and the assistant must not invent a company policy to justify an incorrect response.

This remains an area for further validation rather than something I would claim is fully solved.

## 4. What breaks first at 50 simultaneous calls?

The first likely bottleneck is agent and provider capacity, rather than the visual frontend.

Each active call requires real-time audio processing, speech recognition, model inference and speech synthesis. At higher concurrency, provider rate limits, worker CPU/memory, connection capacity and model response latency can become limiting factors.

The first symptoms would likely be increased response times, provider throttling, failed sessions or dropped audio.

Before supporting that load, I would:
- Run a controlled concurrency and soak test.
- Measure per-stage latency for STT, LLM and TTS.
- Run multiple agent workers and define capacity limits.
- Add health checks, worker restart policies and monitoring.
- Handle provider rate limits and transient failures with bounded retries.
- Verify that shared rate limiting and persistent data storage work across instances.
- Define graceful degradation when a provider is unavailable.

I have not performed a 50-call load test, so this is a capacity-risk assessment, not a measured performance result.

## 5. Known prototype limitations

- Human handoff is prepared in the UI but is not connected to a real staffed queue.
- In-memory demo data is not durable across agent restarts.
- Browser-local settings and call history are not a shared multi-user record system.
- Automatic language detection and switching require further real-world speech testing.
- Production-scale concurrency has not been load-tested.

These limitations are stated explicitly so prototype behaviour is not confused with production integrations.
