"""Render the explicitly approved project documentation for GitHub Pages."""
from html import escape
from pathlib import Path
import json
import posixpath
import re
from shutil import copyfile
from urllib.parse import quote, unquote, urlsplit, urlunsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from markdown_it import MarkdownIt

REPO = "https://github.com/patilswapnilv/wp-agent-experience"
HUB = "docs/index.html"
KIT = "downloads/wpai-getting-started.zip"
RESERVED_ROUTES = {HUB, KIT, "index.html", "assets/research.css", ".nojekyll"}
ASSETS = {
    "docs/assets/quickstart.gif": "assets/quickstart.gif",
    "docs/assets/results-chart.svg": "assets/results-chart.svg",
}
WEB_DATA = {
    f"benchmarks/results/openai-discovery-pilot-2026-12-20/{name}":
    f"benchmarks/openai-discovery-pilot/{name}"
    for name in ("runs.csv", "runs.jsonl")
}
WEB_DATA.update({
    f"benchmarks/results/claude-openai-discovery-comparison-2026-12-20/{name}":
    f"benchmarks/claude-openai-discovery-comparison/{name}"
    for name in ("attendees-date-1.csv", "attendees-date-2.csv", "guest-attendees-date-1.csv", "guest-attendees-date-2.csv", "guest-booking-verification.json")
})
ALLOWED_PREFIXES = ("docs/", "blueprints/", "skills/wp-platform-selection/", "benchmarks/results/",
                    "benchmarks/wpab-integration/", "upstream-drafts/")
ALLOWED_SINGLE = {"README.md", "CHANGELOG.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "SECURITY.md",
                  "site/README.md", "site/getting-started.md", "packages/wpai-cli/README.md"}
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def public_source(root, name):
    source = root / name
    if not source.is_file() or source.is_symlink() or source.resolve() != source:
        raise ValueError(f"Missing or invalid docs input: {name}")
    return source


def destination(source):
    if source == "README.md":
        return "docs/project-guide.html"
    if source == "site/getting-started.md":
        return "docs/getting-started.html"
    if source.startswith("docs/"):
        return source[:-3] + ".html"
    return "docs/" + source[:-3] + ".html"


def safe_source_text(source, content):
    if source == "README.md":
        # Retain the README content while replacing its trusted presentation wrappers.
        content = re.sub(r'^\s*</?(?:div|p)(?: align="center")?>\s*$', "", content, flags=re.M)
        content = re.sub(r'^\s*<img src="(\./docs/assets/[^"]+)" alt="([^"]*)" width="840" />\s*$',
                         r'\n![\2](\1)\n', content, flags=re.M)
    return content


def tokens_in(tokens):
    for token in tokens:
        yield token
        if token.children:
            yield from tokens_in(token.children)


def render_markdown(root, source, output, routes, text):
    tokens = MD.parse(safe_source_text(source, text))
    used_ids = {'main'}
    toc = []
    for i, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[i + 1]
        label = "".join(t.content for t in inline.children or [] if t.type in ("text", "code_inline"))
        slug = re.sub(r"[^\w\- ]", "", label.lower()).replace(" ", "-") or "section"
        anchor, suffix = slug, 1
        while anchor in used_ids:
            anchor = f"{slug}-{suffix}"
            suffix += 1
        used_ids.add(anchor)
        token.attrSet("id", anchor)
        if token.tag in ("h1", "h2"):
            # Each documentation page has an accessible title from the catalog.
            token.tag = tokens[i + 2].tag = "h2"
            toc.append((anchor, label))

    for token in tokens_in(tokens):
        key = "href" if token.type == "link_open" else "src" if token.type == "image" else None
        if not key:
            continue
        href = token.attrGet(key)
        if not href:
            continue
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            if key == "src" and url.netloc:
                # Preserve external badge links and alt labels without making remote image requests.
                token.type = "text"
                token.tag = ""
                token.content = token.content or "External image"
                token.children = None
            continue
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(url.path)))
        if not path.startswith(("../", "/")):
            resolved = path
            if path not in routes and f"{path}/README.md" in routes:
                resolved = f"{path}/README.md"
            if resolved in routes:
                rel = posixpath.relpath(routes[resolved], posixpath.dirname(output))
                token.attrSet(key, urlunsplit(("", "", quote(rel, safe="/"), url.query, url.fragment)))
                continue
            mode = "tree" if (root / path).is_dir() else "blob"
            token.attrSet(key, urlunsplit(("https", "github.com",
                f"/patilswapnilv/wp-agent-experience/{mode}/main/{quote(path, safe='/')}", url.query, url.fragment)))
    rendered = MD.renderer.render(tokens, MD.options, {})
    in_page = "".join(f'<a href="#{escape(fragment)}">{escape(label)}</a>' for fragment, label in toc if label)
    return rendered, in_page


def kit_markdown(root, source, content, included):
    """Keep Markdown syntax and only replace link destinations the ZIP cannot serve."""
    env = {}
    parsed = MD.parse(content, env)
    live_links = {
        token.attrGet("href" if token.type == "link_open" else "src")
        for token in tokens_in(parsed) if token.type in ("link_open", "image")
    }
    live_links.update(reference["href"] for reference in env.get("references", {}).values())
    # Do not rewrite literal examples, including fenced blocks and inline code spans.
    lines = [0]
    for line in content.splitlines(keepends=True):
        lines.append(lines[-1] + len(line))
    protected = [(lines[t.map[0]], lines[t.map[1]]) for t in parsed
                 if t.type in ("fence", "code_block") and t.map]
    protected.extend((m.start(), m.end()) for m in re.finditer(
        r"(?<!`)(`+)(?!`)[\s\S]*?(?<!`)\1(?!`)", content))
    changes = []
    markers = r"(?<!\\)\]\([ \t]*|(?m:^[ ]{0,3}\[[^\]\n]+\]:[ \t]*)"
    for marker in re.finditer(markers, content):
        start = marker.end()
        if start == len(content) or any(lo <= start < hi for lo, hi in protected):
            continue
        end = MD.helpers.parseLinkDestination(content, start, len(content))
        if not end.ok or MD.normalizeLink(end.str) not in live_links:
            continue
        url = urlsplit(end.str)
        if not url.path or url.scheme or url.netloc:
            continue
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(url.path)))
        if path in included or path.startswith(("../", "/")):
            continue
        guide = f"{path}/README.md"
        if guide in included:
            new_path = posixpath.relpath(guide, posixpath.dirname(source) or ".")
            href = urlunsplit(("", "", quote(new_path, safe="/"), url.query, url.fragment))
        else:
            mode = "tree" if (root / path).is_dir() else "blob"
            href = urlunsplit(("https", "github.com",
                               f"/patilswapnilv/wp-agent-experience/{mode}/main/{quote(path, safe='/')}",
                               url.query, url.fragment))
        if content[start] == "<":
            href = f"<{href}>"
        changes.append((start, end.pos, href))
    for start, end, href in reversed(changes):
        content = content[:start] + href + content[end:]
    return content


def page(title, body, output, sidebar=""):
    root = posixpath.relpath(".", posixpath.dirname(output))
    e = escape(title)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e} | WordPress Agent Experience</title><link rel="stylesheet" href="{root}/assets/research.css"></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{root}/"><span class="brand-mark" aria-hidden="true">W<span>.</span></span><span>WordPress<br>Agent Experience</span></a>
<nav aria-label="Main navigation"><a href="{root}/docs/getting-started.html">Get started</a><a href="{root}/docs/" aria-current="location">Docs</a><a href="{root}/#research">Evidence</a><a href="{root}/#roadmap">Roadmap</a><a href="{REPO}">GitHub</a></nav></div></header>
<main class="wrap docs-page" id="main"><div class="docs-layout{' with-sidebar' if sidebar else ''}"><article class="doc-content">{body}</article>{sidebar}</div></main>
<footer class="site-footer"><div class="wrap footer-inner"><a href="{root}/">Project home</a><a href="{root}/docs/">All documentation</a><a href="{REPO}">GitHub source</a></div></footer></body></html>
"""


def nav(groups, output, current=None):
    parts = ['<nav aria-label="Documentation sections" class="docs-nav">']
    for group, docs in groups.items():
        category = escape(group)
        is_current = current in docs
        parts.append(f'<details{" open" if is_current or current is None else ""}><summary>{category}</summary><ul>')
        for source, title in docs.items():
            href = posixpath.relpath(destination(source), posixpath.dirname(output))
            current_attr = ' aria-current="page"' if current == source else ""
            parts.append(f'<li><a href="{escape(href)}"{current_attr}>{escape(title)}</a></li>')
        parts.append("</ul></details>")
    return "".join(parts) + "</nav>"


def build_docs(root, output):
    groups = json.loads(public_source(root, "site/docs-manifest.json").read_text(encoding="utf-8"))
    catalog = {}
    for group in groups.values():
        for name, title in group.items():
            if name in catalog or not name.endswith(".md") or not (
                    name in ALLOWED_SINGLE or name.startswith(ALLOWED_PREFIXES)):
                raise ValueError(f"Unexpected or duplicate docs input: {name}")
            if posixpath.normpath(name) != name or "/." in name:
                raise ValueError(f"Invalid docs path: {name}")
            catalog[name] = title
    routes = {name: destination(name) for name in catalog} | ASSETS | WEB_DATA
    if len(set(routes.values())) != len(routes) or RESERVED_ROUTES.intersection(routes.values()):
        raise ValueError("Docs output routes must be unique and not reserved")
    for name, out in ASSETS.items():
        copyfile(public_source(root, name), output / out)

    contents = {}
    for source, title in catalog.items():
        dest = routes[source]
        target = output / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        contents[source] = public_source(root, source).read_text(encoding="utf-8")
        article, toc = render_markdown(root, source, dest, routes, contents[source])
        breadcrumb = posixpath.relpath("docs/index.html", posixpath.dirname(dest))
        root_ref = posixpath.relpath(".", posixpath.dirname(dest))
        outline = f'<details class="doc-outline"><summary>On this page</summary>{toc}</details>' if toc else ""
        intro = f'<p class="eyebrow"><a href="{breadcrumb}">Documentation</a></p><h1>{escape(title)}</h1>'
        if source == "docs/upstream-gap-analysis.md":
            intro += '<p class="callout">This is the November 26, 2026 upstream audit that motivated the project. It records observations and hypotheses at that date, not current upstream status or proof of a cause.</p>'
        if source.startswith("upstream-drafts/"):
            intro += '<p class="callout">These are project proposals and drafts, not official upstream policy or released features.</p>'
        if source == "site/getting-started.md":
            intro += f'<p><a class="button primary" href="{root_ref}/downloads/wpai-getting-started.zip" download>Download the getting started kit</a></p>'
        source_link = f'<p><a href="{REPO}/blob/main/{quote(source, safe="/")}">View the Markdown source on GitHub</a></p>'
        target.write_text(page(title, intro + outline + article + source_link, dest, nav(groups, dest, source)),
                          encoding="utf-8")
    hub = HUB
    directory = ['<p class="eyebrow">Project handbook</p><h1>Documentation</h1>',
                 '<p class="lede">Start a verified WordPress prototype, connect your agent, or dig into the research and implementation.</p>',
                 '<div class="actions"><a class="button primary" href="getting-started.html">Open the quickstart</a>',
                 '<a class="button secondary" href="../downloads/wpai-getting-started.zip" download>Download the kit</a></div>']
    for group, docs in groups.items():
        directory.append(f'<section><h2>{escape(group)}</h2><ul class="link-list">')
        for source, title in docs.items():
            href = posixpath.relpath(routes[source], "docs")
            directory.append(f'<li><a href="{escape(href)}">{escape(title)}</a></li>')
        directory.append("</ul></section>")
    (output / hub).write_text(page("Documentation", "".join(directory), hub),
                              encoding="utf-8")

    downloads = output / "downloads"
    downloads.mkdir()
    with ZipFile(output / KIT, "w", compression=ZIP_DEFLATED) as kit:
        def entry(name, data):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            kit.writestr(info, data)
        entry("START-HERE.md", "# WordPress Agent Experience\n\nOpen site/getting-started.md, then the preset guide you need. "
              "This kit contains documentation, not the npm runtime or repository source. "
              "Use the [online documentation](https://patilswapnilv.github.io/wp-agent-experience/docs/) for rendered guides and source links.\n")
        included = set(contents) | set(ASSETS) | {"START-HERE.md"}
        for name, value in contents.items():
            entry(name, kit_markdown(root, name, value, included))
        for name in ASSETS:
            entry(name, public_source(root, name).read_bytes())
