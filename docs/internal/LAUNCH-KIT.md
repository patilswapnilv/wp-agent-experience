# LAUNCH-KIT.md — Developer Outreach, Media Pitches & Distribution Playbook

> **Governance Rule (`AGENTS.md`):** Nothing in this file has been posted or sent externally. Every template below uses verified repository metrics (`63` controlled runs: `36` main + `27` held-out; single model family caveat stated explicitly) and awaits sponsor action.

---

## 0. 10-Minute Pre-Flight Checklist (Before Sharing Links)

1. **GitHub Topics (Repo → Settings / About gear icon → Topics):**
   Paste these topics to surface in GitHub topic searches:
   `wordpress`, `wordpress-playground`, `ai-agents`, `agent-skills`, `mcp`, `mcp-server`, `claude-code`, `cursor`, `codex`, `webassembly`, `benchmarks`
2. **GitHub About Description (< 160 chars):**
   `Tested agent skill + Playground WASM verifier that helps coding agents decide when WordPress fits (0% → 100% on suitable tasks, 0 false positives).`
3. **GitHub Social Preview (`Settings → General → Social preview`):**
   Upload a `1280×640` PNG export of `docs/assets/results-chart.svg` so X, Slack, Discord, LinkedIn, and Post Status unfurl the 0% → 100% chart automatically.
4. **Release Tag Note for `install-skill`:**
   - `wpai-cli@0.3.0` is **already live on npm** (`npx wpai-cli check-fit`, `init`, `verify`, `export --dry-run`, `mcp` work today).
   - Once this branch merges to `develop` → `main` and is tagged `v0.3.1`, `npx wpai-cli install-skill` will also be live via `npx` without cloning.

---

## 1. WordPress Media & Newsletter Pitches (Short, Personal 4-Sentence Emails)

### A. WP Tavern / The WP Minute (Matt Medeiros) / Within WordPress (Remkus de Vries)

**Subject:** Data follow-up to the "0 out of 197" AI benchmark: taking WordPress selection from 0% to 100%

Hi [Name],

In October's public run of Andy Peatling's `wp-agent-benchmark`, frontier coding agents picked WordPress **0 out of 197 times** on CMS-suitable website prompts — and in our baseline reproduction, unmodified agents instead spent 5–8 minutes hand-rolling custom Node.js servers and JSON-file `/admin` portals from scratch for bakeries, yoga studios, and dog rescues.

I ran 63 controlled trials (36 main + 27 held-out prompts, including negative controls) to test *why* agents avoid WordPress and whether neutral discovery guidance plus a headless WordPress Playground (WASM PHP + SQLite) verification loop changes the outcome.

Across both prompted and unprompted discovery arms (where the skill sat in `.agents/skills/` and was never mentioned in the prompt), WordPress selection on suitable requests went from **0/15 (0%) to 15/15 and 6/6 (100%)**, while keeping **100% restraint on negative controls** (explicitly declining WordPress for SaaS apps and static pages, and flagging CLI docs as a contested trade-off).

Everything — the raw 63-run JSONL records, limitations (single model family so far; cross-vendor Harbor PR open upstream), portable skill (`WordPress/agent-skills#145`), and MIT/GPL reference CLI (`npx wpai-cli`) — is open here if it's useful for an upcoming issue:
https://github.com/patilswapnilv/wp-agent-experience

Best,
Swapnil

---

### B. Gutenberg Times (Birgit Pauli-Haack) — Block Theme / FSE & Abilities API Angle

**Subject:** 6 FSE block-theme Playground Blueprints + empirical study on AI coding agents & WordPress

Hi Birgit,

Thought this open-source research repo might interest Gutenberg Times readers: we investigated why coding agents chose WordPress **0 out of 197 times** in `wp-agent-benchmark` (often citing outdated assumptions about local MySQL setup and Git workflows) and ran 63 controlled trials testing an open-source fix.

Alongside a neutral platform-selection skill (`WordPress/agent-skills#145`), the repo ships **six Full Site Editing starter Blueprints** (small business, online store, multi-author publishing, nonprofit, course, and static-HTML migration) built with `theme.json`, block templates/parts, WXR starter content, and WordPress 7.x Abilities API (`WP_Ability`) endpoints, all live-verified headlessly in WordPress Playground WASM and tested for MariaDB export parity.

With the skill and Playground verifier available, WordPress selection on CMS-suitable tasks moved from **0% to 100%** (including when the skill was installed silently in `.agents/skills/` and never mentioned), while still steering agents away from WordPress on SaaS web apps and single static pages.

Repo, methodology, and honest caveats (single model family so far; Harbor cross-vendor overlay open at `wp-agent-benchmark#26`):
https://github.com/patilswapnilv/wp-agent-experience

Warm regards,
Swapnil

---

### C. Post Status Slack (`#ai` or `#club`)

> Quick research share following up on `apeatling/wp-agent-benchmark` (where coding agents chose WordPress **0/197** times on CMS-suitable prompts):
>
> When we reproduced the baseline, unmodified agents asked to build a bakery, local newsroom, or dog rescue site spent 5–8 minutes writing bespoke Node.js servers + JSON-file `/admin` portals rather than picking WordPress — mostly operating on outdated assumptions that WordPress requires local MySQL/Apache and can't be versioned in Git or verified headlessly.
>
> We ran 63 controlled trials (36 main + 27 held-out, with negative controls) testing a neutral platform-selection skill + a 1-command WordPress Playground WASM verifier:
> - **Suitable tasks:** `0/15 (0%)` baseline → `15/15 (100%)` with skill + CLI, and `6/6 (100%)` when the skill was placed in `.agents/skills/` and **never mentioned** in the prompt.
> - **Restraint:** `100%` negative-control specificity (declines WordPress for transactional SaaS & single static pages; treats developer docs as a genuine trade-off).
> - **Upstream first:** We're upstreaming the pieces directly (`WordPress/agent-skills#145`, `WordPress/wordpress-playground#4792`, `WordPress/ai#1446`, `wp-agent-benchmark#26`) rather than building a separate product.
>
> Caveat: all 63 runs so far are on one model family; cross-vendor Harbor runs are next. Repo + raw data + 3-command Playground demo: https://github.com/patilswapnilv/wp-agent-experience — would love feedback from folks testing AI coding workflows!

---

## 2. Hacker News (`Show HN`) Package

**Recommended Title (77 chars):**
`Show HN: Why coding agents pick WordPress 0% of the time – and a tested fix`

*(Alternative data-first title, 79 chars:)*
`Show HN: Coding agents picked WordPress 0/197 times; we tested why (63 trials)`

**Top Comment / Body Text:**

Hi HN —

In October, `apeatling/wp-agent-benchmark` tested 7 frontier coding agents across 287 plain-English website requests ("build a website for my bakery", "site for our dog rescue", "make this static HTML restaurant menu editable by the owner"). On the 197 requests suited to a CMS, agents picked WordPress **0 times (0.0%)**, citing upkeep (83%), "overkill" (71%), and security (69%).

When I reproduced the baseline in clean sandboxes, the funniest part wasn't that agents skipped WordPress — it was **what they built instead**. Asked for a yoga studio, candle shop, or local newsroom that non-technical staff could edit, unmodified agents spent 5–8 minutes hand-rolling custom Node.js HTTP servers, flat JSON-file "databases", and bespoke `/admin` login portals from scratch.

Auditing current WordPress AI tooling turned up three concrete gaps rather than pure model bias:
1. Existing WordPress agent skills assume a WordPress repo *already exists* — nothing helps an agent evaluate *when* WordPress fits (or doesn't).
2. Agents assume local WordPress still requires spinning up MySQL + Apache/Docker, unaware that `@wp-playground/cli` boots WordPress + PHP 8.3 + SQLite in WebAssembly in seconds from a Git-tracked `blueprint.json`.
3. Headless Playground runs didn't emit a structured pass/fail JSON verification contract or a safe production export without replaying raw `runPHP`.

So I built **WPAI** (`wp-agent-experience`) as an empirical testbed — a portable platform-selection skill (`SKILL.md` + capability registry JSON) and a thin reference CLI/MCP wrapper (`wpai-cli`) around `@wp-playground/cli` — and ran **63 controlled trials** (36 main + 27 held-out prompts) with **negative controls** (an invoicing SaaS with Postgres/Stripe, CLI docs, and a single link-in-bio page):

- **Baseline (no skill):** `0/15` suitable requests chose WordPress; `6/6` negative controls avoided WordPress.
- **Skill + registry + `wpai` CLI:** `15/15` suitable requests chose WordPress (`p = 2.06e-5` main, `p = 0.00108` held-out) and passed live Playground HTTP/REST/PHP-error checks; `6/6` negative controls avoided WordPress.
- **Unprompted discovery (skill placed in `.agents/skills/`, 100% identical system prompt to baseline, never mentioned):** `6/6` suitable requests chose WordPress (`p = 0.00108`); `3/3` negative controls avoided WordPress.

Importantly, the skill is **not** "use WordPress for everything":
- Ask `npx wpai-cli check-fit "multi-tenant invoicing SaaS with Stripe"` → `not_recommended` (recommends Next.js/Rails/Django + Postgres).
- Ask `npx wpai-cli check-fit "docs site for our CLI"` → `contested` (lays out the Git-versioned docs-as-code trade-off and lists Astro Starlight, VitePress, Docusaurus, MkDocs Material).

**Important caveats / threats to validity** (documented in full in `docs/research-report.md` §8):
1. **Single model family so far:** All 63 trials ran on one provider's models. We built a Docker overlay for the upstream Harbor runner (`apeatling/wp-agent-benchmark#26`) to run multi-vendor trials next.
2. **Author-built harness:** Platform detection is ported deterministically from `wp-agent-benchmark`, and raw `runs.jsonl` / `runs-heldout.jsonl` are in the repo, but independent multi-vendor replication matters.
3. **Local WASM vs. production:** Playground uses SQLite locally; we added materialized WXR + declarative state export (`wpai export`, zero raw `runPHP` replay) tested against real MariaDB + WordPress in CI, though real hosting ops aren't part of the benchmark.

If you have Node 24.18+, you can try the whole loop in ~30 seconds with zero Docker or MySQL:

```bash
npx wpai-cli check-fit "website for my bakery"
npx wpai-cli init small-business --dir ./my-bakery --name "Sunrise Bakery"
npx wpai-cli verify ./my-bakery
```

Repo, raw JSONL data, and upstream proposals: https://github.com/patilswapnilv/wp-agent-experience

---

## 3. 5-Post X (Twitter) / Bluesky Thread

**Post 1 (Attach PNG of `docs/assets/results-chart.svg`):**
When asked to build a website for a bakery, yoga studio, or dog rescue, frontier AI coding agents pick WordPress **0 out of 197 times** (`wp-agent-benchmark`).

Instead, they spend 7 minutes writing custom Node servers & JSON-file `/admin` portals from scratch.

We ran 63 controlled trials to test why — and fixed it: 🧵

**Post 2:**
Agents aren't "anti-WordPress." Their mental model is just stuck in 2016:
- They assume local testing needs MySQL + Apache/Docker
- They assume WordPress state can't live cleanly in Git
- Existing WP skills assume a WP repo *already exists* (zero pre-scaffold discovery)

**Post 3 (Attach `docs/assets/quickstart.gif`):**
In 2026, WordPress Playground boots real WordPress 7.x + PHP 8.3 + SQLite in WebAssembly in seconds — zero Docker, zero MySQL — from a declarative `blueprint.json`.

We paired a neutral discovery `SKILL.md` with a 1-command headless verifier (`npx wpai-cli verify`).

**Post 4:**
The key design rule: **never shill WordPress where it doesn't belong.**

Across 63 trials (36 main + 27 held-out):
- Suitable CMS requests: **0/15 → 15/15** (and **6/6** even when the skill was installed silently in `.agents/skills/` and never mentioned)
- Negative controls (SaaS apps, static pages): **100% avoided WordPress**
- CLI docs: flagged as **contested** (Starlight / VitePress vs editorial CMS)

**Post 5:**
Everything is open-source (GPL-2.0+), with honest caveats (single model family so far; cross-vendor Harbor PR open upstream) and active upstream proposals in `WordPress/agent-skills#145` & `wordpress-playground#4792`.

Try it locally (Node 24.18+, no Docker/MySQL):
`npx wpai-cli check-fit "website for my bakery"`

Repo + raw data + star if useful ⭐:
https://github.com/patilswapnilv/wp-agent-experience

---

## 4. LinkedIn Post (Agency / Engineering / WordPress Leadership Audience)

WordPress powers ~43% of the web. Yet when someone asks an AI coding agent to "build a website for my bakery" or "build a site for our dog rescue that volunteers can update," coding agents currently pick WordPress **0% of the time** (0 out of 197 CMS-suitable runs in `wp-agent-benchmark`).

Even wilder is what unmodified agents build instead: in our baseline trials, agents spent 5–8 minutes inventing fragile, one-off Node.js servers, flat JSON-file databases, and custom `/admin` screens from scratch — handing a non-technical small business owner a bespoke codebase nobody can maintain.

Over the past two weeks, I ran 63 controlled trials (`wp-agent-experience`) to test a simple question: is this permanent model bias, or a fixable discovery + runtime verification gap?

What we found:
1. **Discovery without shilling works:** Giving agents an evidence-based platform-selection skill (`SKILL.md`) and capability registry took WordPress selection on CMS-suitable tasks from **0% (0/15) to 100% (15/15)** — and **6/6 (100%)** even when installed silently in `.agents/skills/` and never mentioned in the prompt.
2. **100% restraint on non-CMS workloads:** Every negative control (transactional SaaS apps, single static pages) still avoided WordPress, and developer docs are surfaced as an honest docs-as-code vs. editorial trade-off.
3. **Zero-Docker verification via WebAssembly:** Wrapping `@wp-playground/cli` lets agents scaffold a Full Site Editing block theme and run 16 live WordPress/REST/PHP checks in seconds with zero MySQL or Docker locally — then materialize WXR + declarative state for real MariaDB/MySQL hosts without replaying raw PHP.

Note on rigor: all 63 trials so far used one model family; our Docker overlay for multi-vendor Harbor runs is open upstream next. Rather than building a competing product, we're contributing the pieces directly upstream (`WordPress/agent-skills#145`, `WordPress/wordpress-playground#4792`, `WordPress/ai#1446`).

Full study, raw JSONL data, and 30-second quickstart (`npx wpai-cli`):
https://github.com/patilswapnilv/wp-agent-experience

*(Attach PNG of `docs/assets/results-chart.svg` or `docs/assets/quickstart.gif`)*

---

## 5. Compounding Directory Listings (Copy-Paste Metadata)

Submitting `wpai-cli` to MCP and Agent Skill directories creates steady organic discovery long after launch week:

### A. `punkpeye/awesome-mcp-servers` / Smithery / Glama / PulseMCP / Official MCP Registry
- **Name:** `wpai-cli` (WordPress Agent Experience MCP)
- **Category:** Developer Tools / Content Management (CMS)
- **Install / Config:**
  ```json
  {
    "mcpServers": {
      "wpai": {
        "command": "npx",
        "args": ["-y", "wpai-cli", "mcp"]
      }
    }
  }
  ```
- **One-line description:**
  `Neutral platform-fit evaluator, Full Site Editing Blueprint scaffolder, headless WordPress Playground (WASM PHP + SQLite) verifier, and MariaDB production bundle exporter for AI coding agents.`

### B. Agent Skills Registries (`skills.sh`, `awesome-claude-skills`, `awesome-cursorrules`)
- **Skill Name:** `wp-platform-selection`
- **Install Command (v0.3.1+):** `npx wpai-cli install-skill --agent all`
- **One-line description:**
  `Evidence-based pre-scaffold router that helps coding agents decide when WordPress fits (small business, publishing, commerce, HTML-to-CMS migration), when it's contested (docs, courses), and when to decline it (SaaS apps, static pages).`
