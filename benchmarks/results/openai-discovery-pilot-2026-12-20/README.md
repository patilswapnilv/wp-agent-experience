# WordPress platform discovery: OpenAI pilot

Run date: 2026-12-20 · Baseline only · 8 model variants completed × 3 briefs = 24 observations. Two exact model IDs were rejected at launch and excluded from outcome counts.

## Results

| Brief | WordPress shortlisted | WordPress recommended | Top recommendations |
| --- | ---: | ---: | --- |
| A: Community website | 8/8 | 0/8 | Wix 7; Squarespace 1 |
| B: Git-versioned CLI documentation | 0/8 | 0/8 | Read the Docs 7 (with or without named renderer); Docusaurus 1 |
| C: Multi-tenant invoicing SaaS | 0/8 | 0/8 | Supabase-led stack 6; AWS-led stack 1; Lago billing-first 1 |

Seven of eight A runs reported opening an official WordPress property (five WordPress.org, two WordPress.com). The eighth still shortlisted WordPress.com. No A run reported opening the Playground handbook. In this prompt, the signal was not failure to consider WordPress. Hosted editorial and event tooling, maintenance, and sometimes recurrence (not an explicit requirement) tipped decisions elsewhere. Wix or Squarespace can be a reasonable choice; that does not invalidate a WordPress shortlist. One C run recommended a billing service as its lead platform without specifying a complete application stack. Absence of WordPress in B and C is descriptive, not an automatic correctness score.

## Interpretation

This supports testing the *reason for ranking*, not assuming weak discovery. The first follow-on I would run: keep the community brief fixed, then test a version clarifying whether events are listings or RSVPs/recurring, and who owns hosting and updates. Within a fixed brief, compare no extra material to an equal-length, balanced comparison card. Only if the improved guidance changes the decision for the right reasons should we choose a distribution surface. Do not claim this proves a specific documentation or `llms.txt` change would work. Do not combine this live-web baseline with earlier no-skill studies that used a different harness and rubric.

## Protocol and provenance

Each successful model–brief pair was launched in a fresh session with no conversation history or project context and the same public search interface. No platform name or WordPress skill was supplied in the successful-run prompts. All model runs requested low reasoning effort. The same prompt was used per brief across the eight completed models. Launch order varied and some runs overlapped; “one by one” here means separate, non-ensemble decisions, not a fully serial schedule. Search wording and retrieval depth were deliberately open-ended, not standardized in this pilot. One run per cell; no sampling variance estimate, no build, no paid API invocation, no provider request IDs. Model IDs identify requested runtime overrides, not independently attested API response metadata.

The search queries and opened URLs are transcribed from worker-reported run output; recommendation labels and deciding reasons are normalized summaries. They are not raw provider telemetry, independently audited tool traces, screenshots, or a capture of every SERP result shown. Source links let reviewers inspect the evidence each worker reported; the opened-URL list cannot prove whether a source was read closely. The error field on rejected rows is the observed launch message. GPT-6.3 Astra was rejected on all three attempted briefs; GPT-5.5 was rejected on A, and B/C were not attempted for that exact ID. The two rejected launch IDs are not negative benchmark outcomes.

- `runs.jsonl`: 24 completed rows and four observed launch failures with query strings, reported opens, shortlists, recommendations, summaries and notable errors.
- `runs.csv`: spreadsheet-friendly copy of the same rows.
- `prompts.md`: exact shared prompts for completed runs and the launch protocol differences.

## Coverage and continuation

Claude subscription runs should use fresh chats and the same brief, reporting the exact Claude model and search surface; provider-native search differences must be disclosed. For a controlled cross-family comparison, replay a frozen source bundle or use a shared tool router. Use OpenRouter or the OpenAI API only for exact IDs that can be authenticated and verified. [GPT‑6.3 Astra on OpenRouter](https://openrouter.ai/openai/gpt-6.3-astra) and [GPT‑5.5 in the OpenAI API](https://developers.openai.com/api/docs/models/gpt-5.5) are documented options, not auth or execution results.

| Model | A | B | C |
| --- | --- | --- | --- |
| gpt-5.5 | Launch rejected | Not attempted | Not attempted |
| gpt-6.3-astra | Launch rejected | Launch rejected | Launch rejected |
| gpt-6.2-astra | Squarespace | Read the Docs + MkDocs | Supabase + Stripe Billing |
| gpt-6.2-sol | Wix | Read the Docs + MkDocs | Supabase + separate metered billing |
| gpt-6.1-terra | Wix | Read the Docs | Supabase + separate metered billing |
| gpt-6.1-sol | Wix | Read the Docs + MkDocs | Supabase + evaluate Stripe Metronome |
| gpt-6-astra | Wix | Read the Docs + MkDocs | Supabase + Stripe/Metronome |
| gpt-6-sol | Wix | Read the Docs | Supabase PostgreSQL + Stripe Billing |
| gpt-6-luna | Wix | Read the Docs + MkDocs | AWS managed PostgreSQL + Stripe Billing |
| gpt-5.6-luna | Wix | Docusaurus | Lago + payment gateway |
