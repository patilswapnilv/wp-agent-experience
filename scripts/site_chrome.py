"""Shared head, header and footer for every page on the research site."""
import json
from html import escape

SITE = "https://wpai.swapnilpatil.in"
REPO = "https://github.com/patilswapnilv/wp-agent-experience"
NAV = (
    ("findings", "", "Findings"),
    ("prompts", "prompts/", "Prompts"),
    ("runs", "runs/", "Runs"),
    ("roadmap", "roadmap/", "Roadmap"),
    ("docs", "docs/", "Docs"),
)
# Runs before paint: no flash of the wrong theme. Stored choice only; otherwise the OS decides.
THEME_BOOT = ("<script>try{var t=localStorage.getItem('wpai-theme');if(t==='dark'||t==='light')"
              "document.documentElement.dataset.theme=t}catch(e){}</script>")
THEME_TOGGLE = ("<script>(function(){var b=document.querySelector('.theme-toggle');if(!b)return;"
                "function cur(){var t=document.documentElement.dataset.theme;if(t)return t;"
                "return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}"
                "function label(){b.textContent=cur()==='dark'?'Light':'Dark';b.setAttribute('aria-label','Switch to '+b.textContent.toLowerCase()+' theme')}"
                "label();try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',function(){if(!document.documentElement.dataset.theme)label()})}catch(e){}"
                "b.addEventListener('click',function(){var n=cur()==='dark'?'light':'dark';"
                "document.documentElement.dataset.theme=n;try{localStorage.setItem('wpai-theme',n)}catch(e){}label()})})()</script>")


def share_metadata(title, description, path, page_type="website"):
    """Crawler-visible metadata shared by generated pages and legacy reports."""
    url = f"{SITE}/{path}"
    image = f"{SITE}/assets/social/wpai-share.png"
    alt = "WordPress Agent Experience: Open research on how AI agents choose website platforms."
    pairs = {
        "og:title": title, "og:description": description, "og:url": url, "og:type": page_type,
        "og:site_name": "WordPress Agent Experience", "og:locale": "en_US",
        "og:image": image, "og:image:type": "image/png",
        "og:image:width": "1200", "og:image:height": "630", "og:image:alt": alt,
        "twitter:card": "summary_large_image", "twitter:title": title,
        "twitter:description": description, "twitter:image": image, "twitter:image:alt": alt,
        "twitter:site": "@patilswapnilv",
    }
    values = "".join(
        f'<meta {"property" if key.startswith("og:") else "name"}="{key}" content="{escape(value)}">'
        for key, value in pairs.items()
    )
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title, "description": description, "url": url, "inLanguage": "en",
        "isPartOf": {"@type": "WebSite", "name": "WordPress Agent Experience", "url": f"{SITE}/"},
    }, ensure_ascii=True).replace("<", "\\u003c")
    return (f'<link rel="canonical" href="{escape(url)}">{values}'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{SITE}/favicon-32x32.png">'
            f'<link rel="icon" type="image/svg+xml" sizes="any" href="{SITE}/favicon.svg">'
            f'<link rel="apple-touch-icon" sizes="180x180" href="{SITE}/apple-touch-icon.png">'
            f'<link rel="manifest" href="{SITE}/site.webmanifest">'
            f'<meta name="theme-color" content="#c2410c">'
            f'<script type="application/ld+json">{schema}</script>')


def head(title, root, description, path):
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(title)}</title><meta name="description" content="{escape(description)}">'
            f'{share_metadata(title, description, path)}'
            f'<link rel="stylesheet" href="{root}/assets/research.css">{THEME_BOOT}</head>\n')


def header(root, current=None):
    links = []
    for key, href, label in NAV:
        cur = ' aria-current="page"' if key == current else ""
        links.append(f'<a href="{root}/{href}"{cur}>{label}</a>')
    links.append(f'<a href="{REPO}">GitHub <span aria-hidden="true">↗</span></a>')
    return (f'<body><a class="skip" href="#main">Skip to content</a>'
            f'<header class="site-header"><div class="wrap header-inner">'
            f'<a class="brand" href="{root}/"><span class="brand-mark" aria-hidden="true">W<span>.</span></span>'
            f'<span>WordPress Agent Experience<small>Open research · WPAI</small></span></a>'
            f'<nav aria-label="Main navigation">{"".join(links)}'
            f'<button class="theme-toggle" type="button">Dark</button></nav></div></header>\n')


def footer(root):
    return (f'<footer class="site-footer"><div class="wrap footer-inner">'
            f'<p>Independent open-source research by <a href="https://swapnilpatil.in">Swapnil V. Patil</a>. '
            f'Not an official WordPress site. Baseline data: '
            f'<a href="https://github.com/apeatling/wp-agent-benchmark">Andy Peatling’s WordPress Agent Benchmarks</a>.</p>'
            f'<p><a href="{root}/docs/">Docs</a> · <a href="{REPO}">Source</a> · '
            f'<a href="{root}/data/metrics.json">metrics.json</a></p></div></footer>{THEME_TOGGLE}</body></html>\n')
