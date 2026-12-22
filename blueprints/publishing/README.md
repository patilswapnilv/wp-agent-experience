# Publishing WordPress Playground Blueprint

Multi-author blog and local news publication starter (**Rivertown Dispatch**) with editorial roles, structured categories, block-formatted articles, REST endpoints, and WordPress Abilities API support.

## What This Blueprint Provisions

- **Site Configuration:** Sets `blogname`, `blogdescription`, and date-based editorial permalinks (`/%year%/%monthnum%/%postname%/`).
- **Editorial Taxonomy:** Creates 4 categories: `Local News` (`local-news`), `Community` (`community`), `Culture` (`culture`), and `Opinion` (`opinion`).
- **Editorial Team Roles:** Creates 3 distinct core-role users alongside `admin`:
  - `maya_editor` (`editor`)
  - `david_author` (`author`)
  - `priya_contributor` (`contributor`)
- **Published Content:** Seeds 4 Gutenberg block-formatted articles distributed across authors and categories, plus `About` and `Editorial Policy` pages.
- **MU-Plugin (`/wordpress/wp-content/mu-plugins/wpai-publishing.php`):**
  - Registers `GET /wp-json/wpai/v1/editorial-summary`.
  - Registers WordPress 6.9+ Abilities API ability `wpai/editorial-summary` (cleanly guarded with `function_exists()`).


## FSE layout (P1.2)

- Block theme under `wp-content/themes/` (`theme.json`, templates, template parts; Navigation via `wp_navigation` + page-list).
- Reviewable mu-plugin under `wp-content/mu-plugins/` (referenced from `blueprint.json` via bundled resource, not inline JSON-escaped PHP).
- Starter content in `content.wxr` (`importWxr`); `runPHP` is limited to front-page options, navigation, role glue, and rewrite flush.
- Playground CLI needs `--blueprint-may-read-adjacent-files` (included in `wpai init` package scripts).

## Usage

```bash
# Automated functional verification with wpai (stages granular wp-content mounts + runs verify.json)
npx wpai-cli@latest verify blueprints/publishing

# Or run directly with @wp-playground/cli (mount theme & mu-plugins individually)
npx -y @wp-playground/cli@3.1.68 run-blueprint \
  --blueprint-may-read-adjacent-files \
  --blueprint=blueprints/publishing/blueprint.json \
  --mount=blueprints/publishing/wp-content/themes/rivertown:/wordpress/wp-content/themes/rivertown \
  --mount=blueprints/publishing/wp-content/mu-plugins:/wordpress/wp-content/mu-plugins
```

## Verification Spec

See `verify.json` for automated verification checks covering categories, minimum users (`4`), minimum published posts (`4`), REST routes, and Abilities API registration.
