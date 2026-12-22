# Small Business WordPress Playground Blueprint

Starter WordPress Blueprint for local small businesses, service providers, and community organizations (configured out of the box as **Hearthstone Bakery**).

## What This Blueprint Provisions

- **Site Configuration:** Sets `blogname`, `blogdescription`, pretty permalinks (`/%postname%/`), and disables page comments by default.
- **Gutenberg Block Pages:** Publishes `Home` (assigned as static front page via `show_on_front=page` and `page_on_front`), `Services`, `About`, `Contact`, and `Updates` (assigned as `page_for_posts`), plus an initial published announcement post.
- **MU-Plugin (`/wordpress/wp-content/mu-plugins/wpai-business.php`):**
  - Registers `GET /wp-json/wpai/v1/business-info` exposing opening hours, contact details, and services.
  - Registers WordPress 6.9+ Abilities API category `wpai` and ability `wpai/get-business-info` (cleanly guarded with `function_exists()`).
  - Ability `meta` is mcp-adapter-oriented: `public`, `show_in_rest`, `mcp.public` + `mcp.type: tool`, and read-only MCP annotation hints. With [`mcp-adapter`](https://github.com/WordPress/mcp-adapter) installed on a live site, the ability can surface via the default MCP server; Playground `verify.json` still asserts `wpai/get-business-info` without requiring mcp-adapter.


## FSE layout (P1.2)

- Block theme under `wp-content/themes/` (`theme.json`, templates, template parts; Navigation via `wp_navigation` + page-list).
- Reviewable mu-plugin under `wp-content/mu-plugins/` (referenced from `blueprint.json` via bundled resource, not inline JSON-escaped PHP).
- Starter content in `content.wxr` (`importWxr`); `runPHP` is limited to front-page options, navigation, role glue, and rewrite flush.
- Playground CLI needs `--blueprint-may-read-adjacent-files` (included in `wpai init` package scripts).

## Usage

Verify headlessly with `wpai` (automatically stages granular `wp-content` mounts and runs `verify.json` checks):

```bash
npx wpai-cli@latest verify blueprints/small-business
```

Or run directly with `@wp-playground/cli` (mount the block theme and `mu-plugins` individually so Playground's SQLite database drop-in in `/wordpress/wp-content/db.php` is preserved):

```bash
npx -y @wp-playground/cli@3.1.68 run-blueprint \
  --blueprint-may-read-adjacent-files \
  --blueprint=blueprints/small-business/blueprint.json \
  --mount=blueprints/small-business/wp-content/themes/hearthstone:/wordpress/wp-content/themes/hearthstone \
  --mount=blueprints/small-business/wp-content/mu-plugins:/wordpress/wp-content/mu-plugins
```

Start a local interactive preview server:

```bash
npx -y @wp-playground/cli@3.1.68 server \
  --blueprint-may-read-adjacent-files \
  --blueprint=blueprints/small-business/blueprint.json \
  --mount=blueprints/small-business/wp-content/themes/hearthstone:/wordpress/wp-content/themes/hearthstone \
  --mount=blueprints/small-business/wp-content/mu-plugins:/wordpress/wp-content/mu-plugins
```

## Verification Spec

See `verify.json` for automated checks (`expected_blogname`, `required_pages`, `required_rest_routes`, `require_abilities_api`, and `required_mu_plugins`).
