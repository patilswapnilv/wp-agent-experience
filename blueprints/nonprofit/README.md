# Community Nonprofit Starter

Scaffolded by `wpai init nonprofit`.

## Quick Start

```bash
npm start
npx wpai-cli@latest verify .
npx wpai-cli@latest export . --out ./dist-wp
```

## FSE layout (P1.2)

- Block theme under `wp-content/themes/` (`theme.json`, templates, template parts; Navigation via `wp_navigation` + page-list).
- Reviewable mu-plugin under `wp-content/mu-plugins/` (referenced from `blueprint.json` via bundled resource, not inline JSON-escaped PHP).
- Starter content in `content.wxr` (`importWxr`); `runPHP` is limited to front-page options, navigation, role glue, and rewrite flush.
- Playground CLI needs `--blueprint-may-read-adjacent-files` (included in `wpai init` package scripts).

