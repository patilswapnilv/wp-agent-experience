# Getting started kit

**You need Node.js 24.18 or later and wpai-cli 0.3.1 or later.** You can try the project without Docker, MySQL, or a WordPress hosting account. The npm package fetches the local Playground dependencies as needed.

Check the version first with `node -v`. If it is earlier than 24.18, update Node (for example, `nvm install 24 && nvm use 24`). Use `@latest` explicitly: an unversioned npx invocation can select an older release on an unsupported Node version. `npx` does not install a global `wpai` command.

## 1. Decide whether WordPress fits

```sh
npx wpai-cli@latest check-fit "website for my bakery"
npx wpai-cli@latest check-fit "docs site for our CLI"
```

The first brief is a good match for a site its owner will edit. Documentation is a trade-off, not a guaranteed WordPress recommendation.

## 2. Scaffold and verify a starter

```sh
npx wpai-cli@latest init small-business --dir ./my-bakery --name "Sunrise Bakery"
npx wpai-cli@latest verify ./my-bakery
cd ./my-bakery
npm start
```

When the preview starts, open the URL printed by the command (normally `http://127.0.0.1:9400`). The verifier checks the live local site, including the theme, routes, and PHP errors. Passing here is not proof of production hosting, payments, or backups.

## 3. Give your agent the skill

From your agent’s workspace, choose the appropriate install command:

```sh
npx wpai-cli@latest install-skill
npx wpai-cli@latest install-skill --agent claude
npx wpai-cli@latest install-skill --agent cursor
npx wpai-cli@latest install-skill --agent all
```

Use the default for compatible Codex, Antigravity, and OpenCode workspaces; use the explicit switch for the corresponding agent. See the [project guide](../README.md#use-it-with-your-agent) for MCP configuration and where each runtime fits. Read the [platform-fit skill](../skills/wp-platform-selection/SKILL.md) to see what your agent receives.

## Choose your starting point

| Preset | When to try it |
| --- | --- |
| [Small business](../blueprints/small-business/README.md) | A bakery or service business with pages and news |
| [Commerce](../blueprints/commerce/README.md) | A small catalog or store prototype |
| [Publishing](../blueprints/publishing/README.md) | An editorial site with regular posts |
| [Nonprofit](../blueprints/nonprofit/README.md) | An organization site with programs and updates |
| [Course](../blueprints/course/README.md) | A course-site prototype |
| [Migration](../blueprints/migration/README.md) | Rebuilding an existing content site |

Run `npx wpai-cli@latest catalog` to browse presets or `npx wpai-cli@latest --help` for the available commands. The [CLI package guide](../packages/wpai-cli/README.md), [architecture](../docs/architecture.md), and [export and parity notes](../docs/export-security-and-parity.md) cover the next steps.

The downloadable kit is an offline copy of the Markdown guides and preset instructions. It does not bundle WordPress or replace the npm package.
