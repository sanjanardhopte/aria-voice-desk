# Decisions

## Who uses this
An Aura Skincare customer who wants a quick answer about an order in English, Hindi or
Hinglish, without logging in. And a support manager who decides how Aria sounds and checks
what happened on calls.

## Three choices
1. **LiveKit Agents with Deepgram, Gemini and Sarvam.** I rejected building my own audio
   pipeline, and Twilio, because the app only needs a browser and I wanted to spend time on
   the support workflows. The cost is depending on several providers.
2. **Business rules in Python, not only in the prompt.** Verification, cancellation
   eligibility and confirmation are checked in code, because a model can misread a customer
   and cancelling changes data. The cost is more conversation state to manage.
3. **An honest, simulated handoff.** Aria prepares the customer, order, reason and summary,
   but the screen says no agent has joined, because there is no support queue.

## What the AI got wrong
AI-written cancellation code never read what the customer said, so any reply could count as
a yes. I caught it when Aria cancelled ORD-103 without one. Now the question must be fully
heard and the answer clearly confirmed, or nothing is cancelled.

## What breaks first with 50 calls
I have not load tested this. I expect provider rate limits and agent capacity to fail first,
since every call needs live speech-to-text, Gemini and Sarvam. I would test with 50
concurrent calls, measure delay at each stage, then add workers or raise limits.

## Known gaps
Language switching is not always reliable. There are no voice previews or full call record,
and call history stays in one browser.
