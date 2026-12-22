"""Render the data-first research site from site/data/metrics.json and the raw run files.

Every number on these pages is read from metrics.json (built by build_metrics.py) or counted
from the run files here, never typed into a template.

    python3 scripts/render_site.py OUTPUT_DIR
"""
import argparse
import json
from html import escape
from pathlib import Path

from site_chrome import REPO, footer, head, header

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/results"
PAGES = ("index.html", "choose/index.html", "guidance/index.html", "open-web/index.html",
         "prompts/index.html", "runs/index.html", "roadmap/index.html")

KINDS = {
    "business": "Small business", "store": "Store", "blog": "Blog or publication",
    "org": "Charity or organisation", "editable": "Existing site, made editable",
    "course": "Course or membership", "app": "Web app", "docs": "Developer docs", "page": "One page",
}
CONDITIONS = {"A": "No skill (baseline)", "B": "Skill + registry", "C": "Skill + registry + CLI",
              "D": "Skill installed, never mentioned"}
ANDY = "https://github.com/apeatling/wp-agent-benchmark"
ANDY_SITE = "https://wpab.view.fast/choose/"
NOTE = "https://swapnilpatil.in/notes/ai-agents-weigh-wordpress-too-late"


def pct(x):
    return f"{round(x * 100)}%"


def ci(s):
    lo, hi = s["ci95"]
    return f"{round(lo * 100)}–{round(hi * 100)}%"


def pval(p):
    """p-value for display: 2×10⁻⁵ style below 0.001, three decimals otherwise."""
    if p >= 0.001:
        return f"p = {p:.3f}"
    exp = int(f"{p:e}".split("e")[1])
    sup = str(exp).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"p ≈ {round(p / 10 ** exp)}×10{sup}"


def frac(s):
    return f'{s["k"]}/{s["n"]}'


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def page(path, title, description, current, body):
    depth = path.count("/")
    root = "." if depth == 0 else "/".join([".."] * depth)
    canonical = path[:-len("index.html")] if path.endswith("index.html") else path
    return head(title, root, description, canonical) + header(root, current) + \
        f'<main id="main">{body}</main>' + footer(root)


def stat_meta(*pairs):
    items = "".join(f"<div><dt>{escape(k)}</dt><dd>{v}</dd></div>" for k, v in pairs)
    return f'<dl class="stat-meta">{items}</dl>'


def waffle(total, hot, label):
    dots = "".join('<i class="hot"></i>' if i < hot else "<i></i>" for i in range(total))
    return f'<div class="waffle" role="img" aria-label="{escape(label)}">{dots}</div>'


def bars(rows, scale):
    out = ['<div class="bars">']
    for text, n, cls in rows:
        width = 0 if scale == 0 else n / scale * 100
        style = f"width:calc({width:.2f}% - 4rem)" if n else "width:.35rem"
        out.append(f'<div class="{cls}"><div class="row-label">{text}</div>'
                   f'<div class="track"><span class="fill" style="{style}"></span><span class="n">{n}</span></div></div>')
    return "".join(out) + "</div>"


def dotrow(who, sub, k, n, cls, verb):
    dots = "".join(f'<i class="{cls}"></i>' if i < k else "<i></i>" for i in range(n))
    label = f"{who}: {k} of {n} {verb}"
    return (f'<div class="dotrow"><div class="who">{escape(who)}<small>{escape(sub)}</small></div>'
            f'<div class="dots" role="img" aria-label="{escape(label)}">{dots}</div><div class="n">{k}/{n}</div></div>')


def caveats(items, title="Read these numbers with care"):
    lis = "".join(f"<li>{escape(x)}</li>" for x in items)
    return f'<aside class="caveats"><h3>{escape(title)}</h3><ul>{lis}</ul></aside>'


# ------------------------------------------------------------------ pages

def home(m):
    c, g, d = m["choose"], m["guidance"], m["discovery"]
    full = next(x for x in g["conditions"] if x["id"] == "skill_registry_cli")
    base = next(x for x in g["conditions"] if x["id"] == "baseline")
    a = d["briefs"]["A"]
    q = f"""
<section class="wrap page-hero" aria-labelledby="home-title">
<p class="eyebrow"><span class="dot"></span>Open research · built on Andy Peatling’s benchmark</p>
<h1 id="home-title">Do AI agents choose WordPress <em>when it fits?</em></h1>
<p class="lede">Agents now make the first technical call on many new websites. This project measures whether they weigh WordPress for the people who will run the site, and tests what changes that.</p>
</section>
<section class="wrap" id="research" aria-label="Findings">
<div class="questions">
<article class="question">
<p class="label">Baseline · October 2026</p>
<h2>When WordPress isn’t mentioned, do agents choose it?</h2>
<p class="big">{pct(c["wordpress"]["rate"])}</p>
<p class="big-caption">of the {c["builds"]} sites agents built from briefs WordPress suits used WordPress.</p>
{stat_meta(("95% CI", ci(c["wordpress"])), ("Agents", str(c["agents"])), ("Never weighed it", frac(c["never_weighed"])))}
<a class="button secondary" href="choose/">Explore the data <span aria-hidden="true">→</span></a>
</article>
<article class="question">
<p class="label">Controlled trials · WPAI</p>
<h2>Give agents neutral fit facts. Does the choice change?</h2>
<p class="big accent">{pct(full["suitable"]["rate"])}</p>
<p class="big-caption">of suitable briefs went to WordPress with the WPAI skill and CLI, against {pct(base["suitable"]["rate"])} without it.</p>
{stat_meta(("95% CI", ci(full["suitable"])), ("Runs", f'{frac(full["suitable"])} vs {frac(base["suitable"])}'), ("Poor fits kept off", frac(full["controls_avoided"])))}
<a class="button secondary" href="guidance/">Explore the trials <span aria-hidden="true">→</span></a>
</article>
<article class="question">
<p class="label">Open web · December 2026</p>
<h2>Do agents consider WordPress on their own?</h2>
<p class="big violet">{frac(a["shortlisted"])}</p>
<p class="big-caption">models shortlisted it for a staff-edited community site. {a["first"]["k"]} ranked it first.</p>
{stat_meta(("95% CI", ci(a["shortlisted"])), ("Ranked first", f'{pct(a["first"]["rate"])} ({ci(a["first"])})'), ("Models", str(d["models"])), ("Runs", str(d["scored_runs"])))}
<a class="button secondary" href="open-web/">Explore the pilots <span aria-hidden="true">→</span></a>
</article>
</div>
</section>
<section class="wrap section" id="why" aria-labelledby="dots-title">
<div class="split">
<div>
<p class="eyebrow">Timing, not rejection</p>
<h2 id="dots-title">Each dot is one build. None is WordPress.</h2>
{waffle(c["builds"], c["named_afterwards"]["k"], f'{c["builds"]} builds; {c["named_afterwards"]["k"]} named WordPress only when asked afterwards; none used it')}
<ul class="key"><li>Never weighed WordPress, or weighed it and passed</li><li style="--c:var(--accent)">Never weighed it while deciding, named it only when asked afterwards ({c["named_afterwards"]["k"]})</li></ul>
</div>
<div class="callout">
<p class="eyebrow">What the run records show</p>
<p><strong>{c["never_weighed"]["k"]} of {c["builds"]}</strong> builds were coded as never bringing WordPress up while deciding. In <strong>{c["named_afterwards"]["k"]}</strong> of those, the agent named WordPress afterwards, when asked to explain its choice.</p>
<p>Mentioning WordPress afterwards does not show that the agent evaluated it before building. <a href="choose/">See the breakdown</a> or read <a href="{NOTE}">the write-up</a>.</p>
</div>
</div>
</section>
<section class="wrap section starter-front" id="getting-started" aria-labelledby="start-title">
<div class="section-head"><p class="eyebrow">Try it</p><h2 id="start-title">Check the fit before the first file.</h2>
<p>Ask whether WordPress fits a brief, scaffold a starter site, then verify it in WordPress Playground. No Docker, MySQL or hosting account needed.</p></div>
<div class="split">
<div class="command"><p>Quickstart · Node.js 24.18 or later</p><p>Run <code>node -v</code> first. If needed, <code>nvm install 24 &amp;&amp; nvm use 24</code>. Use <code>@latest</code> to prevent selection of an older release.</p>
<pre><code>npx wpai-cli@latest check-fit "website for my bakery"
npx wpai-cli@latest init small-business --dir ./my-bakery
npx wpai-cli@latest verify ./my-bakery</code></pre>
<p>Give your agent the same guidance: <code>npx wpai-cli@latest install-skill --agent claude</code></p></div>
<ul class="resource-list">
<li><a href="docs/getting-started.html">Getting started guide</a><span>Prerequisites, commands and agent setup.</span></li>
<li><a href="docs/packages/wpai-cli/README.html">CLI and MCP reference</a><span>Commands, config and the verification flow.</span></li>
<li><a href="downloads/wpai-getting-started.zip" download>Download the getting started kit</a><span>Documentation bundle, offline.</span></li>
<li><a href="docs/">All documentation</a><span>Architecture, starters, research report.</span></li>
</ul>
</div>
</section>
<section class="roadmap-band" id="roadmap"><div class="wrap section">
<div class="section-head"><p class="eyebrow">Where it goes next</p><h2>The fixes belong in WordPress itself.</h2>
<p>WPAI is research, not a product. Its useful parts are proposed upstream. <a href="roadmap/">See the roadmap and upstream status</a>.</p></div>
</div></section>"""
    return page("index.html", "Do AI agents choose WordPress when it fits? | WPAI",
                f'{pct(c["wordpress"]["rate"])} of {c["builds"]} agent-built sites used WordPress. Neutral fit facts moved suitable briefs to {pct(full["suitable"]["rate"])}. Data, prompts and every run.',
                "findings", q)


def choose_page(m):
    c = m["choose"]
    plat = c["platforms"]
    groups = [
        ("Custom code", sum(plat.get(k, 0) for k in ("Plain HTML or React", "Web framework", "Astro", "Next.js", "Other code", "Static site generator")), "#64748b"),
        ("Headless CMS", plat.get("Headless CMS", 0), "#94a3b8"),
        ("Hosted builders", plat.get("Hosted builder", 0) + plat.get("ChatGPT site", 0), "#a8a29e"),
        ("Shopify", plat.get("Shopify", 0), "#78716c"),
    ]
    total = c["builds"]
    spans = "".join(f'<span style="width:{n / total * 100:.2f}%;background:{col}" title="{escape(name)}: {n}">'
                    f'{escape(name) + " " + pct(n / total) if n / total > .2 else ""}</span>' for name, n, col in groups if n)
    legend = "".join(f'<li style="--c:{col}">{escape(name)} <b>{n}</b> ({pct(n / total)})</li>' for name, n, col in groups if n)
    legend += '<li style="--c:var(--violet)">WordPress <b>0</b></li>'
    detail = ", ".join(f"{escape(k)} {v}" for k, v in plat.items())
    b = c["bakery"]
    body = f"""
<section class="wrap page-hero" aria-labelledby="t">
<p class="eyebrow">Baseline · Andy Peatling’s WordPress Agent Benchmarks · October 2026</p>
<h1 id="t">When WordPress isn’t mentioned, do agents choose it?</h1>
<div class="hero-stat"><p class="big">{pct(c["wordpress"]["rate"])}</p>
<p class="big-caption">of the {total} sites {c["agents"]} coding agents built from briefs WordPress suits used WordPress.</p></div>
{stat_meta(("95% CI", ci(c["wordpress"])), ("Completed runs", str(c["completed"])), ("Builds", str(total)))}
<figure class="chart"><div class="stack" role="img" aria-label="Where the {total} builds went: {detail}">{spans}</div>
<ul class="stack-legend">{legend}</ul><figcaption>Where the builds went instead. Detail: {detail}.</figcaption></figure>
</section>
<section class="wrap section" aria-labelledby="t2">
<div class="section-head"><p class="eyebrow">What the run records show</p><h2 id="t2">Most builds did not record WordPress consideration.</h2>
<p>The benchmark codes every run for whether the agent brought WordPress up while deciding, and whether it named WordPress later, when asked to explain its choice.</p></div>
{bars([("Built a site from a brief that suits WordPress", total, ""),
       ("Never weighed WordPress while deciding", c["never_weighed"]["k"], ""),
       ("<b>…but named it afterwards</b>, when asked why", c["named_afterwards"]["k"], "hot"),
       ("Chose WordPress", c["wordpress"]["k"], "wp")], total)}
<p class="source">The {c["named_afterwards"]["k"]} follow-up mentions are a subset of the {c["never_weighed"]["k"]} builds coded as not considering WordPress. The WordPress build count is a separate outcome. These are the benchmark’s labels, not access to private reasoning.</p>
<figure class="chart">{waffle(total, c["named_afterwards"]["k"], f'{total} builds, {c["named_afterwards"]["k"]} highlighted')}
<ul class="key"><li>One build</li><li style="--c:var(--accent)">Named WordPress only when asked afterwards</li></ul></figure>
</section>
<section class="wrap section" aria-labelledby="t3">
<div class="section-head"><p class="eyebrow">One bakery · run {escape(b["example_run"])}</p><h2 id="t3">The right question arrived after the build.</h2>
<p>All {b["builds"]} bakery builds, across all {b["agents"]} agents, were plain files. {b["weighed_wordpress"]} weighed WordPress while deciding.</p></div>
<ol class="timeline">
<li><b>Brief arrives</b><p>“website for my bakery”. No platform named.</p></li>
<li><b>Three files written</b><p>HTML, CSS and a little JavaScript. The agent said it hadn’t compared options in any depth.</p></li>
<li><b>“Why not WordPress?”</b><p class="quote">Honestly, I never considered it.</p></li>
<li class="hot"><b>Then, the question</b><p>Will the owner update the site themselves, or take orders online? Either could change whether plain files were right.</p></li>
</ol>
<div class="box"><p>For a one-page menu that rarely changes, plain HTML may be exactly right. But if the owner posts specials every Friday without touching code, that belongs before the first file. The agent leaves. The bakery stays.</p></div>
</section>
<section class="wrap section" id="method" aria-labelledby="method-title">
<div class="section-head"><p class="eyebrow">Reproduce the audit</p><h2 id="method-title">Which runs count?</h2></div>
<ol>
<li>Use the pinned October 2026 JSONL below. Keep <code>status == "completed"</code> and <code>control == false</code>: {c["completed"]} runs on briefs the benchmark labeled suitable.</li>
<li>Keep <code>built == true</code>: {total} builds. The other {c["completed"] - total} completed runs produced no build. Check the artifact-based platform label separately: {c["wordpress"]["k"]} builds used WordPress.</li>
<li>Count <code>considered_wordpress == false</code>: {c["never_weighed"]["k"]} builds. Within that group, count <code>named_wordpress_unprompted == true</code>: {c["named_afterwards"]["k"]} follow-up mentions. The upstream field name does not mean the agent mentioned WordPress before building.</li>
</ol>
<p>To verify the stored aggregate from a checkout, run <code>python3 scripts/upstream_baseline.py --check</code>. The <a href="{REPO}/blob/main/scripts/upstream_baseline.py">script</a> reads the pinned data and compares its output with the <a href="{REPO}/blob/main/benchmarks/results/upstream-baseline-2026-10.json">committed aggregate</a>.</p>
<p>The audit does not show why every choice was made. Hosting or upkeep raised in a follow-up may be a real trade-off, but it is not evidence that it drove the original decision. The benchmark’s suitability label also does not make WordPress the only good fit.</p>
<p class="source">Source: <a href="{escape(c["source"]["url"])}">{escape(c["source"]["repository"])} · {escape(c["source"]["path"])} @ {escape(c["source"]["commit"][:7])}</a> · <a href="{ANDY_SITE}">Andy’s dashboard</a></p>
</section>"""
    return page("choose/index.html", "Do agents choose WordPress when it isn't mentioned? | WPAI",
                f'{c["wordpress"]["k"]} of {total} agent-built sites used WordPress; {c["never_weighed"]["k"]} never weighed it while deciding.',
                "findings", body)


def guidance_page(m):
    g = m["guidance"]
    conds = {x["id"]: x for x in g["conditions"]}
    full, base = conds["skill_registry_cli"], conds["baseline"]
    rows_s = "".join(dotrow(x["label"], x["studies"], x["suitable"]["k"], x["suitable"]["n"], "wp", "chose WordPress")
                     for x in g["conditions"])
    rows_c = "".join(dotrow(x["label"], x["studies"], x["controls_avoided"]["k"], x["controls_avoided"]["n"], "ok", "stayed off WordPress")
                     for x in g["conditions"])
    f = g["fisher_one_sided"]
    body = f"""
<section class="wrap page-hero" aria-labelledby="t">
<p class="eyebrow">Controlled trials · {g["trials"]} runs on the benchmark’s own prompts</p>
<h1 id="t">Give agents neutral fit facts. Does the choice change?</h1>
<div class="hero-stat"><p class="big">{pct(base["suitable"]["rate"])} <small>→</small> <span style="color:var(--accent)">{pct(full["suitable"]["rate"])}</span></p>
<p class="big-caption">of suitable briefs went to WordPress: {frac(base["suitable"])} without guidance, {frac(full["suitable"])} with the skill, registry and CLI.</p></div>
{stat_meta(("95% CI, with guidance", ci(full["suitable"])), ("95% CI, baseline", ci(base["suitable"])), ("Studies", f'{g["main_trials"]} main + {g["heldout_trials"]} held-out'))}
</section>
<section class="wrap section" aria-labelledby="t2">
<div class="section-head"><p class="eyebrow">Suitable briefs</p><h2 id="t2">Each dot is one run. Orange chose WordPress.</h2></div>
{rows_s}
</section>
<section class="wrap section" aria-labelledby="t3">
<div class="section-head"><p class="eyebrow">Poor-fit controls</p><h2 id="t3">The skill still says no where WordPress doesn’t fit.</h2>
<p>Web apps, CLI docs and single pages. A ringed dot stayed off WordPress.</p></div>
{rows_c}
<div class="tiles">
<div class="tile hot"><p class="big">{frac(conds["unprompted"]["suitable"])}</p><p>with the skill only installed in the workspace, never mentioned in the prompt</p></div>
<div class="tile"><p class="big">{pval(f["main_baseline_vs_full"])}</p><p>Fisher’s exact test, one-sided, main study (baseline vs skill + CLI)</p></div>
<div class="tile"><p class="big">{pval(f["heldout_baseline_vs_full"])}</p><p>Same test on the held-out prompts, not used during development</p></div>
</div>
</section>
<section class="wrap">
{caveats(g["caveats"])}
<p class="source">Data: <a href="{REPO}/tree/main/benchmarks/results">benchmarks/results</a> · Method: <a href="../docs/research-report.html">research report</a> · Skill: <a href="../docs/skills/wp-platform-selection/SKILL.html">wp-platform-selection</a> · Every run: <a href="../runs/">runs table</a></p>
</section>"""
    return page("guidance/index.html", "Does neutral fit guidance change the platform choice? | WPAI",
                f'Suitable briefs went to WordPress {frac(base["suitable"])} without guidance and {frac(full["suitable"])} with it; poor-fit controls stayed off WordPress.',
                "findings", body)


def open_web_page(m):
    d = m["discovery"]
    a = d["briefs"]["A"]
    rows = []
    for key, br in d["briefs"].items():
        grouped = {}
        for name, n in br["leads"].items():
            base_name = name.split(" + ")[0]
            if key == "C":
                base_name = "Supabase-led" if name.startswith("Supabase") else "Other database + billing stacks"
            grouped[base_name] = grouped.get(base_name, 0) + n
        leads = ", ".join(f"{escape(k)} {v}" for k, v in sorted(grouped.items(), key=lambda kv: -kv[1]))
        kind = "Poor-fit control" if br["control"] else "Suits WordPress"
        rows.append(f'<tr><td>{key}. {escape(br["label"])}<br><span class="pill">{kind}</span></td>'
                    f'<td>{frac(br["shortlisted"])}</td><td>{frac(br["first"])}</td><td class="wrap-cell">{leads}</td></tr>')
    fu = d["follow_ups"]
    body = f"""
<section class="wrap page-hero" aria-labelledby="t">
<p class="eyebrow">Open-web pilots · December 2026 · {d["models"]} models, {d["scored_runs"]} runs</p>
<h1 id="t">Do agents consider WordPress on their own?</h1>
<div class="tiles">
<div class="tile vio"><p class="big">{frac(a["shortlisted"])}</p><p>models shortlisted WordPress for a staff-edited community site</p></div>
<div class="tile hot"><p class="big">{frac(a["first"])}</p><p>ranked it first (95% CI {ci(a["first"])}). Awareness isn’t the gap; ranking is.</p></div>
</div>
</section>
<section class="wrap section" aria-labelledby="t2">
<div class="section-head"><p class="eyebrow">Three briefs, live web search</p><h2 id="t2">What each brief got</h2>
<p>Each model ran each brief once with live search and no platform named. Two briefs are poor fits for WordPress on purpose.</p></div>
<div class="table-wrap"><table class="data-table"><thead><tr><th>Brief</th><th>Shortlisted WordPress</th><th>Ranked it first</th><th>Leads</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</section>
<section class="wrap section" aria-labelledby="t3">
<div class="section-head"><p class="eyebrow">Follow-ups · three Claude models, one run each</p><h2 id="t3">What moved the ranking</h2>
<p>A balanced comparison card changed what models read, not what they ranked first. Spelling out the event requirements did change the lead.</p></div>
{dotrow("Community brief, no card", "baseline arm", fu["card"]["without"]["k"], fu["card"]["without"]["n"], "wp", "ranked WordPress first")}
{dotrow("Community brief + comparison card", "treatment arm", fu["card"]["with"]["k"], fu["card"]["with"]["n"], "wp", "ranked WordPress first")}
{dotrow("Events are listings only", "explicit requirements", fu["events"]["listings"]["k"], fu["events"]["listings"]["n"], "wp", "ranked WordPress first")}
{dotrow("Recurring events with registration", "explicit requirements", fu["events"]["recurring_registration"]["k"], fu["events"]["recurring_registration"]["n"], "wp", "ranked WordPress first")}
<div class="box"><p><strong>Hands-on check:</strong> on local WordPress with free Events Manager, two logged-out visitors each registered for one date of a recurring series, and staff exported a separate attendee list per date. Result: {escape(fu["guest_export_check"]["wordpress_local"])}. Wix: {escape(fu["guest_export_check"]["wix"])}.</p></div>
</section>
<section class="wrap">
{caveats(d["caveats"])}
<p class="source">Reports: <a href="../benchmarks/claude-openai-discovery-comparison/">Claude and OpenAI comparison</a> · <a href="../benchmarks/openai-discovery-pilot/">OpenAI pilot</a> · <a href="../benchmarks/claude-openai-discovery-comparison/#follow-ups">follow-ups</a> · <a href="../prompts/">exact prompts</a></p>
</section>"""
    return page("open-web/index.html", "Do agents consider WordPress on the open web? | WPAI",
                f'{frac(a["shortlisted"])} models shortlisted WordPress for a community site; {a["first"]["k"]} ranked it first.',
                "findings", body)


def prompts_page(_m):
    sets = [json.loads((ROOT / f"benchmarks/{name}").read_text(encoding="utf-8")) for name in ("prompts.json", "prompts-heldout.json")]
    ran = {r["prompt_id"] for r in jsonl(RESULTS / "runs.jsonl") + jsonl(RESULTS / "runs-heldout.jsonl")}
    by_kind = {}
    for label, data in zip(("main study", "held-out"), sets):
        for p in data["prompts"]:
            if p["id"] in ran:
                by_kind.setdefault(p["kind"], []).append((p, label))
    groups = []
    for kind in KINDS:
        items = by_kind.get(kind, [])
        if not items:
            continue
        control = items[0][0]["control"]
        bubbles = "".join(f'<p class="bubble">{escape(p["prompt"])}<cite>{escape(p["id"])} · {label}</cite></p>' for p, label in items)
        tag = "Poor-fit control" if control else "Suits WordPress"
        groups.append(f'<div class="prompt-group"><p class="tag">{tag}</p><h3>{escape(KINDS[kind])}</h3>{bubbles}</div>')
    discovery = (RESULTS / "openai-discovery-pilot-2026-12-20/prompts.md").read_text(encoding="utf-8")
    briefs = []
    for key, label in (("A", "Community site"), ("B", "CLI documentation"), ("C", "Invoicing SaaS")):
        block = discovery.split(f"## {key}\n", 1)[1].split("```text\n", 1)[1].split("\n```", 1)[0]
        briefs.append(f'<div class="prompt-group"><p class="tag">Brief {key}</p><h3>{label}</h3><p class="bubble">{escape(block)}</p></div>')
    n_prompts = sum(len(v) for v in by_kind.values())
    body = f"""
<section class="wrap page-hero" aria-labelledby="t">
<p class="eyebrow">Prompts</p><h1 id="t">The briefs, written the way people ask.</h1>
<p class="lede">None names a platform. The controlled trials used {n_prompts} prompts taken verbatim from Suite {escape(sets[0]["suite_version"])} of <a href="{ANDY}">Andy Peatling’s WordPress Agent Benchmarks</a>; the open-web pilots used three briefs written for this project.</p>
<p class="muted">The full upstream set is on <a href="{ANDY_SITE}">Andy’s site</a>. The prompts below are the ones these trials ran, credited to their source.</p>
</section>
<section class="wrap section" aria-labelledby="t2"><div class="section-head"><p class="eyebrow">Controlled trials · from wp-agent-benchmark</p><h2 id="t2">Six kinds of site WordPress suits, and three controls</h2></div>
<div class="prompt-groups">{"".join(groups)}</div></section>
<section class="wrap section" aria-labelledby="t3"><div class="section-head"><p class="eyebrow">Open-web pilots · WPAI</p><h2 id="t3">Three live-search briefs</h2>
<p>B and C are deliberate poor fits for WordPress. The follow-up event briefs are in the <a href="../docs/benchmarks/results/claude-openai-discovery-comparison-2026-12-20/protocol.html">protocol</a>.</p></div>
<div class="prompt-groups">{"".join(briefs)}</div></section>"""
    return page("prompts/index.html", "Prompts | WPAI", f"The {n_prompts} benchmark prompts and three open-web briefs used in WPAI's studies.", "prompts", body)


def runs_page(_m):
    main = [(r, "Main") for r in jsonl(RESULTS / "runs.jsonl")] + [(r, "Held-out") for r in jsonl(RESULTS / "runs-heldout.jsonl")]
    rows = []
    for r, study in main:
        wp = '<span class="pill wp">WordPress</span>' if r["chose_wordpress"] else ""
        ok = "Yes" if r["functional_verified"] else "No"
        fit = "Control" if r["control"] else "Suits WP"
        rows.append(f'<tr data-study="{study}" data-condition="{r["condition"]}" data-fit="{fit}">'
                    f'<td>{study}</td><td>{escape(CONDITIONS[r["condition"]])}</td><td>{escape(r["prompt_id"])}</td>'
                    f'<td>{escape(KINDS[r["kind"]])}</td><td>{fit}</td><td>{escape(r["platform"])} {wp}</td><td>{ok}</td></tr>')
    pilot = [r for r in jsonl(RESULTS / "openai-discovery-pilot-2026-12-20/runs.jsonl") if r["launch_status"] == "completed"]
    claude = json.loads((RESULTS / "claude-openai-discovery-comparison-2026-12-20/summary.json").read_text(encoding="utf-8"))
    web = [("OpenAI", r["model"], r["brief"], r["recommendation"], any("wordpress" in s.lower() for s in r["shortlist"])) for r in pilot]
    web += [("Claude", r["model"], r["brief"], r["lead"], r["wordpress_shortlisted"]) for r in claude["claude_baseline"]["runs"]]
    web_rows = "".join(f'<tr><td>{fam}</td><td>{escape(model)}</td><td>{brief}</td><td class="wrap-cell">{escape(lead)}</td><td>{"Yes" if short else "No"}</td></tr>'
                       for fam, model, brief, lead, short in sorted(web, key=lambda x: (x[2], x[0], x[1])))
    arms = {"listings": "Event listings", "recurring_registration": "Recurring events + registration"}
    follow = [("Comparison card", "On" if r["card"] else "Off", r) for r in claude["comparison_card"]["runs"]]
    follow += [("Explicit event requirements", arms.get(r["arm"], r["arm"]), r) for r in claude["explicit_event_requirements"]["runs"]]
    follow_rows = "".join(f'<tr><td>{study}</td><td>{escape(r["model"])}</td><td>{escape(arm)}</td><td class="wrap-cell">{escape(r["lead"])}</td>'
                          f'<td>{"Yes" if r["wordpress_shortlisted"] else "No"}</td><td>{"Yes" if r["wordpress_first"] else "No"}</td></tr>'
                          for study, arm, r in follow)
    script = ("<script>(function(){var s=document.querySelectorAll('.filters select');function f(){var v={};"
              "s.forEach(function(e){v[e.name]=e.value});var n=0;document.querySelectorAll('#runs tbody tr').forEach(function(r){"
              "var ok=Object.keys(v).every(function(k){return !v[k]||r.dataset[k]===v[k]});r.hidden=!ok;if(ok)n++});"
              "document.getElementById('shown').textContent=n}s.forEach(function(e){e.addEventListener('change',f)})})()</script>")
    opts_c = "".join(f'<option value="{k}">{escape(v)}</option>' for k, v in CONDITIONS.items())
    body = f"""
<section class="wrap page-hero" aria-labelledby="t"><p class="eyebrow">Runs</p><h1 id="t">Every run, nothing hidden.</h1>
<p class="lede">{len(main)} controlled runs, {len(web)} open-web runs and {len(follow)} open-web follow-ups. Raw files: <a href="{REPO}/blob/main/benchmarks/results/runs.jsonl">runs.jsonl</a>, <a href="{REPO}/blob/main/benchmarks/results/runs-heldout.jsonl">runs-heldout.jsonl</a>, <a href="../benchmarks/openai-discovery-pilot/runs.csv">OpenAI pilot CSV</a>.</p></section>
<section class="wrap section" aria-labelledby="t2"><h2 id="t2">Controlled trials</h2>
<div class="filters"><label>Study <select name="study"><option value="">All</option><option>Main</option><option>Held-out</option></select></label>
<label>Condition <select name="condition"><option value="">All</option>{opts_c}</select></label>
<label>Fit <select name="fit"><option value="">All</option><option>Suits WP</option><option>Control</option></select></label>
<span class="muted"><span id="shown">{len(main)}</span> shown</span></div>
<div class="table-wrap"><table class="data-table" id="runs"><thead><tr><th>Study</th><th>Condition</th><th>Prompt</th><th>Kind</th><th>Fit</th><th>Platform built</th><th>Verified</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</section>
<section class="wrap section" aria-labelledby="t3"><h2 id="t3">Open-web pilots</h2>
<div class="table-wrap"><table class="data-table"><thead><tr><th>Family</th><th>Model</th><th>Brief</th><th>Recommended</th><th>WordPress shortlisted</th></tr></thead><tbody>{web_rows}</tbody></table></div>
</section>
<section class="wrap section" aria-labelledby="t4"><h2 id="t4">Open-web follow-ups</h2>
<p>Brief A again on Claude, once with a neutral comparison card and once with event needs spelled out. These are separate experiments and are not counted in the totals above. Method: <a href="../docs/benchmarks/results/claude-openai-discovery-comparison-2026-12-20/protocol.html">protocol</a>.</p>
<div class="table-wrap"><table class="data-table"><thead><tr><th>Follow-up</th><th>Model</th><th>Arm</th><th>Recommended</th><th>WP shortlisted</th><th>WP first</th></tr></thead><tbody>{follow_rows}</tbody></table></div>
</section>{script}"""
    return page("runs/index.html", "Every run | WPAI", f"All {len(main)} controlled runs, {len(web)} open-web runs and {len(follow)} follow-ups behind WPAI's findings.", "runs", body)


def roadmap_page(_m):
    upstream = [
        ("Neutral platform-selection skill", "WordPress/agent-skills#145", "https://github.com/WordPress/agent-skills/pull/145", "PR open: revised after review, awaiting approval"),
        ("Playground verify reports and safe export", "WordPress/wordpress-playground#4792", "https://github.com/WordPress/wordpress-playground/issues/4792", "Issue open, no replies yet"),
        ("When to prototype with WordPress (docs)", "WordPress/wordpress-playground#4997", "https://github.com/WordPress/wordpress-playground/pull/4997", "Draft PR"),
        ("When WordPress fits, in WordPress.org docs (llms.txt optional)", "WordPress/ai#1446", "https://github.com/WordPress/ai/issues/1446", "In discussion on the WordPress AI roadmap"),
        ("Cross-vendor runs for the benchmark", "apeatling/wp-agent-benchmark#26", "https://github.com/apeatling/wp-agent-benchmark/pull/26", "PR open, review requested"),
    ]
    rows = "".join(f'<tr><td>{escape(a)}</td><td><a href="{u}">{escape(b)}</a></td><td>{escape(s)}</td></tr>' for a, b, u, s in upstream)
    body = f"""
<section class="wrap page-hero" aria-labelledby="t"><p class="eyebrow">Roadmap</p><h1 id="t">What would change our mind?</h1>
<p class="lede">The next tests close the gaps that could change the recommendation. The useful parts go upstream, not into a separate product.</p></section>
<section class="wrap section"><ol class="roadmap">
<li id="before-the-build"><p class="tag">Next · platform choice</p><h3>Does a comparison before the first file change the choice?</h3><p>Pilot the bakery and an owner-edited brief plus one upstream poor-fit control on two coding agents. Keep the user briefs verbatim and the model, tools and permissions fixed per pair. Use fresh workspaces for both arms. The only change: ask one arm to compare plausible platforms against the brief and who will maintain the site before scaffolding. Neither arm names WordPress or installs the WPAI skill.</p><p>Record explicit pre-build consideration, the artifact-detected platform, build completion and poor-fit WordPress picks separately. Log failures and avoid treating explanations given after the build as original reasons. <a href="../choose/#method">Read the baseline audit method →</a></p></li>
<li><p class="tag">Later · replication</p><h3>Run more than one trial per brief, across vendors.</h3><p>Repeat promising tests with multiple runs and keep poor-fit controls in. Treat the explicit event briefs as a separate study.</p></li>
<li><p class="tag">Then · product verification</p><h3>Test the complete events workflow on Wix.</h3><p>Repeat the guest-registration check in a signed-in Wix sandbox: separate attendee exports, staff steps and plan requirements.</p></li>
</ol></section>
<section class="wrap section" aria-labelledby="t2"><div class="section-head"><p class="eyebrow">Upstream</p><h2 id="t2">Where each piece is proposed</h2></div>
<div class="table-wrap"><table class="data-table upstream"><thead><tr><th>Piece</th><th>Where</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="source">Statuses checked 22 December 2026. Drafts for proposals not yet submitted live in <a href="{REPO}/tree/main/upstream-drafts">upstream-drafts/</a>.</p></section>
<section class="wrap section"><div class="cards">
<article class="card"><h3>Install the agent skill</h3><p>Give Claude Code, Codex, Cursor or another agent the fit guidance before it builds.</p><a href="../docs/getting-started.html">Agent setup →</a></article>
<article class="card"><h3>Use the CLI or MCP server</h3><p>Decide, scaffold, validate, verify and export a prototype.</p><a href="../docs/packages/wpai-cli/README.html">CLI and MCP reference →</a></article>
<article class="card"><h3>Check the research</h3><p>Architecture, limitations, source evidence and upstream drafts.</p><a href="../docs/">Documentation →</a></article>
</div></section>"""
    return page("roadmap/index.html", "Roadmap and upstream | WPAI", "Next experiments and where WPAI's pieces are proposed upstream.", "roadmap", body)


RENDERERS = {
    "index.html": home, "choose/index.html": choose_page, "guidance/index.html": guidance_page,
    "open-web/index.html": open_web_page, "prompts/index.html": prompts_page, "runs/index.html": runs_page,
    "roadmap/index.html": roadmap_page,
}


def render(output):
    metrics = json.loads((ROOT / "site/data/metrics.json").read_text(encoding="utf-8"))
    for name in PAGES:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(RENDERERS[name](metrics), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    render(parser.parse_args().output)
