# Decisions

**Who uses this.** An Aura customer who wants a quick answer in their own language, and a
support manager who sets how Aria sounds and checks what happened.

## Three choices
1. **LiveKit Agents with separate STT, LLM and TTS**, not a single realtime voice model. I can
   explain and swap each stage. The cost is more parts and more delay to manage.
2. **Business rules in code, not only in the prompt.** Verification, eligibility and
   cancellation confirmation are checked by Python. Prompt-only rules were rejected because a
   model can misread a reply, and cancelling changes data.
3. **Call history in the browser**, not a database. It was quick and keeps one visitor's
   transcript away from another. The cost is that a manager cannot see calls across devices.

## What the AI got wrong
AI-written cancellation code never read what the customer said, so any reply could confirm.
I caught it when Aria cancelled ORD-103 without a yes. Now the question must be fully heard
and the reply judged as a clear confirmation, or nothing is cancelled.

A second one: Aria said she was connecting me to a person without running the handoff tool.
I added a code check for that; it matches phrases, so it is not complete.

## What breaks first at 50 calls
Provider rate limits and agent capacity, before the web page: every call holds a
speech-to-text stream and calls Gemini and Sarvam on each turn. I have not load tested.
I would measure delay per stage, add workers and handle provider limits.
