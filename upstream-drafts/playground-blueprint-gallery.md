# Draft — Official Playground Blueprint Gallery Examples

**Target:** WordPress Playground official examples / blueprint gallery  
**Source presets (this repo):** `blueprints/small-business/`, `blueprints/publishing/`  
**Status:** DRAFT — NOT SUBMITTED  
**Branding:** WordPress / site-neutral naming only (no `wpai-*` product branding in contributed files)

---

## Approval gate

> **Do not open a Playground gallery / examples PR until the sponsor explicitly approves this specific external action.**  
> This file is staged under `upstream-drafts/` for review only.

---

## Intent

Contribute two FSE-first, reviewable starter Blueprints as official examples:

1. **Neighborhood small business** (bakery / service studio archetype)
2. **Multi-author publishing** (local news / magazine archetype)

Each example should demonstrate:

- Block theme under `wp-content/themes/<slug>/` (`theme.json`, templates, parts)
- Starter content via `content.wxr` (`importWxr`) rather than giant `runPHP` seeders
- Reviewable mu-plugin under `wp-content/mu-plugins/` (REST + Abilities glue only)
- `runPHP` limited to front-page options, navigation CPT, role glue, rewrite flush
- Optional Abilities registration with **mcp-adapter-compatible** `meta` (`public` / `mcp` / annotation hints)

`wpai verify` / `wpai export` are **reference tooling** only — gallery examples must run with stock `@wp-playground/cli` (`--blueprint-may-read-adjacent-files`).

---

## Example A — Small business (`hearthstone`)

### Suggested gallery metadata

| Field | Value |
|---|---|
| Title | Neighborhood bakery (small business) |
| Slug | `small-business-bakery` |
| PHP / WP | `8.3` / `latest` |
| Theme folder | `hearthstone` |
| Content | Home, Services, About, Contact, Updates + announcement post |

### Cleanup before upstream (vs this repo)

| In-repo (research) | Gallery contribution |
|---|---|
| MU-plugin `wpai-business.php` | e.g. `site-business-info.php` |
| REST `wpai/v1/business-info` | e.g. `site/v1/business-info` |
| Ability `wpai/get-business-info`, category `wpai` | e.g. `site/get-business-info`, category `site` (core) or `business` |
| Plugin Name / labels mentioning WPAI | Neutral “Site Business Info” |
| `verify.json` / `wpai` package scripts | Omit or replace with Playground-native verify once [#4792](https://github.com/WordPress/wordpress-playground/issues/4792) lands |

### Ability `meta` (mcp-adapter-ready)

```php
'meta' => array(
	'public'       => true,
	'show_in_rest' => true,
	'mcp'          => array(
		'public' => true,
		'type'   => 'tool',
	),
	'annotations'  => array(
		'readOnlyHint'    => true,
		'destructiveHint' => false,
		'openWorldHint'   => false,
	),
),
```

### Run (stock CLI)

```bash
npx -y @wp-playground/cli@3.1.66 run-blueprint \
  --blueprint-may-read-adjacent-files \
  --blueprint=./blueprint.json \
  --mount=./wp-content/themes/hearthstone:/wordpress/wp-content/themes/hearthstone \
  --mount=./wp-content/mu-plugins:/wordpress/wp-content/mu-plugins
```

(Mounts mirror how agents load adjacent FSE assets; adjust if the gallery host auto-mounts bundled paths.)

### Provenance

Cleaned from [`blueprints/small-business/`](../blueprints/small-business/) after the FSE-first rewrite (theme + WXR + file mu-plugin). Live-verified in this repo’s Playground integration suite.

---

## Example B — Publishing (`rivertown`)

### Suggested gallery metadata

| Field | Value |
|---|---|
| Title | Local newsroom (multi-author publishing) |
| Slug | `publishing-newsroom` |
| PHP / WP | `8.3` / `latest` |
| Theme folder | `rivertown` |
| Content | Categories (local-news, community, culture, opinion); editor/author/contributor users; seeded articles; About + Editorial Policy |

### Cleanup before upstream

| In-repo (research) | Gallery contribution |
|---|---|
| MU-plugin `wpai-publishing.php` | e.g. `site-editorial-summary.php` |
| REST `wpai/v1/editorial-summary` | e.g. `site/v1/editorial-summary` |
| Ability `wpai/editorial-summary` | e.g. `site/editorial-summary` |
| WPAI labels in plugin headers | Neutral “Editorial Summary” |

### Run (stock CLI)

```bash
npx -y @wp-playground/cli@3.1.66 run-blueprint \
  --blueprint-may-read-adjacent-files \
  --blueprint=./blueprint.json \
  --mount=./wp-content/themes/rivertown:/wordpress/wp-content/themes/rivertown \
  --mount=./wp-content/mu-plugins:/wordpress/wp-content/mu-plugins
```

### Provenance

Cleaned from [`blueprints/publishing/`](../blueprints/publishing/). Live-verified in this repo’s Playground integration suite.

---

## Contribution checklist (when approved)

- [ ] Strip all `wpai` product naming from plugin headers, REST namespaces, ability IDs, and README copy
- [ ] Keep FSE theme + WXR + file mu-plugin layout; no inline giant `runPHP` content seeders
- [ ] Document `--blueprint-may-read-adjacent-files` and required mounts
- [ ] Note mcp-adapter as **optional** for Ability→MCP exposure; examples work without it
- [ ] Link Playground verify/materialize proposal / [#4792](https://github.com/WordPress/wordpress-playground/issues/4792) as follow-on, not a gallery dependency
- [ ] Open PR only after sponsor approval of this external action

---

## Out of scope for the gallery PR

- Shipping `wpai-cli`, Harbor overlays, or benchmark harnesses into Playground examples
- Claiming production hosting parity inside the gallery README (that stays in this research repo’s Gate 3 docs)
