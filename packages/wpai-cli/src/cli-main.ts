import { exportProjectForProduction } from './export.js';
import { runMcpStdioServer } from './mcp.js';
import { getPackageVersion } from './paths.js';
import { bootBlueprint, verifyBlueprint, verifyTarget } from './playground.js';
import { initProject, isValidPreset } from './presets.js';
import { evaluateFit, loadRegistry, validateRegistry } from './registry.js';
import { installSkill, isValidSkillAgent, SKILL_AGENT_TARGETS } from './skill-install.js';
import { type ExportMode, PRESET_NAMES } from './types.js';
import { validateBlueprintFile } from './validator.js';

const VERSION = getPackageVersion();
const NPX = `npx wpai-cli@${VERSION}`;

interface ParsedArgs {
  positionals: string[];
  flags: Record<string, string | boolean>;
}

const BOOLEAN_FLAGS = new Set([
  'json',
  'allow-partial',
  'dry-run',
  'allow-root',
  'headless',
  'global',
  'force',
  'help',
  'h',
  'version',
  'v',
]);

function parseArgs(argv: string[]): ParsedArgs {
  const positionals: string[] = [];
  const flags: Record<string, string | boolean> = {};

  for (let i = 0; i < argv.length; i++) {
    const token = argv[i];
    if (token === undefined) continue;

    if (token === '--') {
      positionals.push(...argv.slice(i + 1));
      break;
    }

    if (token.startsWith('--')) {
      const body = token.slice(2);
      const eqIdx = body.indexOf('=');
      if (eqIdx !== -1) {
        const key = body.slice(0, eqIdx);
        const val = body.slice(eqIdx + 1);
        flags[key] = val;
      } else if (BOOLEAN_FLAGS.has(body)) {
        flags[body] = true;
      } else {
        const next = argv[i + 1];
        if (next !== undefined && !next.startsWith('--')) {
          flags[body] = next;
          i++;
        } else {
          flags[body] = true;
        }
      }
    } else if (token.startsWith('-') && token.length === 2) {
      const short = token.slice(1);
      flags[short] = true;
    } else {
      positionals.push(token);
    }
  }

  return { positionals, flags };
}

function getStringFlag(
  flags: Record<string, string | boolean>,
  name: string
): string | undefined {
  const val = flags[name];
  return typeof val === 'string' ? val : undefined;
}

function getBoolFlag(
  flags: Record<string, string | boolean>,
  name: string
): boolean {
  return flags[name] === true || flags[name] === 'true';
}

const MAX_TIMER_MS = 2_147_483_647;

function parseTimeoutFlag(
  flags: Record<string, string | boolean>,
  defaultMs: number
): { ok: true; value: number } | { ok: false; error: string } {
  if (!Object.hasOwn(flags, 'timeout')) {
    return { ok: true, value: defaultMs };
  }
  const raw = flags.timeout;
  if (typeof raw !== 'string' || !/^[1-9]\d*$/.test(raw)) {
    const shown = typeof raw === 'string' ? raw : '';
    return {
      ok: false,
      error: `Invalid --timeout value "${shown}". Expected an integer between 1 and ${MAX_TIMER_MS} milliseconds.`,
    };
  }
  const parsed = Number(raw);
  if (!Number.isSafeInteger(parsed) || parsed < 1 || parsed > MAX_TIMER_MS) {
    return {
      ok: false,
      error: `Invalid --timeout value "${raw}". Expected an integer between 1 and ${MAX_TIMER_MS} milliseconds.`,
    };
  }
  return { ok: true, value: parsed };
}

function printHelp(): void {
  console.log(`wpai v${VERSION} — WordPress Agent Experience CLI (wraps @wp-playground/cli@3.1.68)

Usage (no globally installed CLI required):
  ${NPX} init <${PRESET_NAMES.join('|')}> [--dir <path>] [--name <title>] [--wp <ver>] [--php <ver>] [--json]
  ${NPX} validate <dir-or-blueprint> [--json]
  ${NPX} boot <dir-or-blueprint> [--headless] [--port <port>] [--wp <ver>] [--php <ver>] [--json]
  ${NPX} verify <dir-or-blueprint> [--checks <verify.json>] [--timeout <ms>] [--wp <ver>] [--php <ver>] [--json]
  ${NPX} verify-target <wp-path> --checks <verify.json> [--url <base-url>] [--allow-root] [--timeout <ms>] [--json]
  ${NPX} export <dir-or-blueprint> [--out <dir>] [--mode <auto|materialized|static>] [--dry-run] [--allow-partial] [--timeout <ms>] [--wp <ver>] [--php <ver>] [--json]
  ${NPX} mcp
  ${NPX} install-skill [--agent <${SKILL_AGENT_TARGETS.join('|')}>] [--dir <path>] [--dest <skill-dir>] [--global] [--force] [--dry-run] [--json]
  ${NPX} catalog [--registry <path>] [--json]
  ${NPX} check-fit "<prompt>" [--registry <path>] [--json]
  ${NPX} validate-registry [path] [--schema <path>] [--json]
  ${NPX} --help | --version
`);
}

async function main(): Promise<number> {
  const rawArgs = process.argv.slice(2);
  if (rawArgs.length === 0) {
    printHelp();
    return 0;
  }

  const command = rawArgs[0];
  if (command === '--help' || command === '-h' || command === 'help') {
    printHelp();
    return 0;
  }
  if (command === '--version' || command === '-v') {
    console.log(VERSION);
    return 0;
  }

  const { positionals, flags } = parseArgs(rawArgs.slice(1));
  const asJson = getBoolFlag(flags, 'json');

  if (getBoolFlag(flags, 'help') || getBoolFlag(flags, 'h')) {
    printHelp();
    return 0;
  }

  try {
    switch (command) {
      case 'init': {
        const preset = positionals[0];
        if (!preset || !isValidPreset(preset)) {
          const msg = `Invalid or missing preset "${preset ?? ''}". Expected one of: ${PRESET_NAMES.join(', ')}.`;
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const result = initProject({
          preset,
          dir: getStringFlag(flags, 'dir') ?? '.',
          name: getStringFlag(flags, 'name'),
          wp: getStringFlag(flags, 'wp'),
          php: getStringFlag(flags, 'php'),
        });

        if (asJson) {
          console.log(JSON.stringify({ ok: true, ...result }, null, 2));
        } else {
          console.log(`Initialized WordPress preset "${result.preset}" in ${result.dir} (source: ${result.source})`);
          console.log(`Site name: ${result.name}`);
          console.log(`Files: ${result.files_written.join(', ')}`);
          console.log(`\nNext steps:\n  ${NPX} validate "${result.dir}"\n  ${NPX} verify "${result.dir}"\n  ${NPX} boot "${result.dir}"`);
        }
        return 0;
      }

      case 'validate': {
        const target = positionals[0];
        if (!target) {
          const msg = 'Missing <dir-or-blueprint>. Usage: wpai validate <dir-or-blueprint> [--json]';
          if (asJson) {
            console.log(JSON.stringify({ valid: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const result = validateBlueprintFile(target);
        if (asJson) {
          console.log(JSON.stringify(result, null, 2));
        } else {
          if (result.valid) {
            console.log(`VALID: ${result.file}`);
          } else {
            console.error(`INVALID: ${result.file}`);
          }
          for (const err of result.errors) {
            console.error(`  [ERROR] (${err.code}) ${err.path}: ${err.message}`);
          }
          for (const warn of result.warnings) {
            console.warn(`  [WARN]  (${warn.code}) ${warn.path}: ${warn.message}`);
          }
        }
        return result.valid ? 0 : 1;
      }

      case 'boot': {
        const target = positionals[0];
        if (!target) {
          const msg = 'Missing <dir-or-blueprint>. Usage: wpai boot <dir-or-blueprint> [--headless] [--port <port>] [--wp <ver>] [--php <ver>] [--json]';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const portStr = getStringFlag(flags, 'port');
        const port = portStr ? Number.parseInt(portStr, 10) : undefined;
        if (portStr && Number.isNaN(port)) {
          const msg = `Invalid --port value "${portStr}".`;
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const res = await bootBlueprint(target, {
          headless: getBoolFlag(flags, 'headless'),
          port,
          wp: getStringFlag(flags, 'wp'),
          php: getStringFlag(flags, 'php'),
          json: asJson,
        });

        if (asJson) {
          console.log(JSON.stringify(res, null, 2));
        } else if (!res.ok) {
          console.error(`Boot failed (${res.mode}): ${res.error ?? `exit code ${String(res.exit_code)}`}`);
          for (const err of res.validation.errors) {
            console.error(`  [ERROR] (${err.code}) ${err.path}: ${err.message}`);
          }
          if (res.stderr) console.error(res.stderr.trim());
        } else if (res.mode === 'headless') {
          console.log(`Headless blueprint run succeeded in ${res.duration_ms}ms: ${res.blueprint}`);
        }
        return res.ok ? 0 : 1;
      }

      case 'verify': {
        const target = positionals[0];
        if (!target) {
          const msg = 'Missing <dir-or-blueprint>. Usage: wpai verify <dir-or-blueprint> [--checks <verify.json>] [--timeout <ms>] [--json]';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const parsedTimeout = parseTimeoutFlag(flags, 90000);
        if (!parsedTimeout.ok) {
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: parsedTimeout.error }, null, 2));
          } else {
            console.error(`Error: ${parsedTimeout.error}`);
          }
          return 1;
        }
        const timeoutMs = parsedTimeout.value;

        const report = await verifyBlueprint(target, {
          checksPath: getStringFlag(flags, 'checks'),
          timeoutMs,
          wp: getStringFlag(flags, 'wp'),
          php: getStringFlag(flags, 'php'),
        });

        if (asJson) {
          console.log(JSON.stringify(report, null, 2));
        } else {
          const status = report.ok ? 'PASS' : 'FAIL';
          console.log(`VERIFY ${status} (${report.duration_ms}ms) — ${report.blueprint}`);
          if (report.wordpress_loaded) {
            console.log(
              `  WordPress ${report.wordpress_version ?? '?'} | PHP ${report.php_version ?? '?'} | Site: "${report.blogname ?? ''}" | Theme: ${report.active_theme?.stylesheet ?? 'none'}`
            );
            console.log(
              `  Counts: pages=${report.counts.pages}, posts=${report.counts.posts}, categories=${report.counts.categories}, users=${report.counts.users} | Abilities API: ${report.abilities_api ? `yes (${report.registered_abilities_count})` : 'no'}`
            );
          }
          for (const check of report.checks) {
            const mark = check.passed ? 'PASS' : 'FAIL';
            console.log(`  [${mark}] ${check.name}: ${check.detail}`);
          }
          if (report.error) {
            console.error(`  Error: ${report.error}`);
          }
        }
        return report.ok ? 0 : 1;
      }

      case 'catalog': {
        const { registry, path: regPath } = loadRegistry(
          getStringFlag(flags, 'registry')
        );
        if (asJson) {
          console.log(JSON.stringify(registry, null, 2));
        } else {
          console.log(
            `WordPress Capability Registry v${registry.registry_version} (verified ${registry.last_verified})`
          );
          console.log(`Source: ${regPath}`);
          console.log(
            `Baseline: WP ${registry.wordpress_baseline.core_version_tested}, PHP ${registry.wordpress_baseline.php_recommended}, @wp-playground/cli@${registry.wordpress_baseline.playground_cli_version}`
          );
          console.log('\nRecommended for:');
          for (const d of registry.suitability.recommended_for) {
            console.log(`  - ${d.id}: ${d.label} (preset: ${d.blueprint_preset ?? 'none'})`);
          }
          console.log('\nContested for:');
          for (const d of registry.suitability.contested_for) {
            console.log(`  - ${d.id}: ${d.label} (preset: ${d.blueprint_preset ?? 'none'})`);
          }
          console.log('\nNOT recommended for (negative controls):');
          for (const d of registry.suitability.not_recommended_for) {
            console.log(`  - ${d.id}: ${d.label} -> ${d.preferred_alternatives.join(' / ')}`);
          }
          console.log('\nCore capabilities:');
          for (const cap of registry.core_capabilities) {
            console.log(`  - ${cap.name} (${cap.in_core ? `WP ${cap.min_wp_version}+ core` : 'official plugin'})`);
          }
        }
        return 0;
      }

      case 'check-fit': {
        const prompt = positionals.join(' ').trim();
        if (!prompt) {
          const msg = 'Missing prompt string. Usage: wpai check-fit "<prompt>" [--json]';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const { registry } = loadRegistry(getStringFlag(flags, 'registry'));
        const fit = evaluateFit(prompt, registry);

        if (asJson) {
          console.log(JSON.stringify(fit, null, 2));
        } else {
          console.log(`Decision: ${fit.decision} (wordpress_fit=${String(fit.wordpress_fit)})`);
          console.log(`Domain: ${fit.domain_label}${fit.domain_id ? ` [${fit.domain_id}]` : ''}`);
          if (fit.matched_signals.length > 0) {
            console.log(`Matched signals: ${fit.matched_signals.join(', ')}`);
          }
          console.log(`Rationale: ${fit.rationale}`);
          if (fit.blueprint_preset) {
            console.log(`Recommended preset: ${fit.blueprint_preset}`);
          }
          if (fit.preferred_alternatives && fit.preferred_alternatives.length > 0) {
            console.log(`Preferred alternatives: ${fit.preferred_alternatives.join(', ')}`);
          }
          if (fit.alternatives_to_consider && fit.alternatives_to_consider.length > 0) {
            console.log(`Alternatives to consider: ${fit.alternatives_to_consider.join(', ')}`);
          }
        }
        return 0;
      }

      case 'validate-registry': {
        const targetPath = positionals[0];
        const schemaPath = getStringFlag(flags, 'schema');
        const result = validateRegistry(targetPath, schemaPath);

        if (asJson) {
          console.log(JSON.stringify(result, null, 2));
        } else if (result.valid) {
          console.log(`VALID REGISTRY: ${result.registry_path}`);
          console.log(`  Schema: ${result.schema_path}`);
        } else {
          console.error(`INVALID REGISTRY: ${result.registry_path}`);
          for (const err of result.errors) {
            console.error(`  [ERROR] ${err.instancePath}: ${err.message} (${err.schemaPath})`);
          }
        }
        return result.valid ? 0 : 1;
      }

      case 'verify-target': {
        const wpPath = positionals[0];
        const checksPath = getStringFlag(flags, 'checks');
        if (!wpPath || !checksPath) {
          const msg =
            'Missing <wp-path> or --checks <verify.json>. Usage: wpai verify-target <wp-path> --checks <verify.json> [--url <base-url>] [--allow-root] [--timeout <ms>] [--json]';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const parsedTimeout = parseTimeoutFlag(flags, 60000);
        if (!parsedTimeout.ok) {
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: parsedTimeout.error }, null, 2));
          } else {
            console.error(`Error: ${parsedTimeout.error}`);
          }
          return 1;
        }
        const timeoutMs = parsedTimeout.value;

        const report = await verifyTarget({
          wpPath,
          checksPath,
          url: getStringFlag(flags, 'url'),
          wpArgs: getBoolFlag(flags, 'allow-root') ? ['--allow-root'] : [],
          timeoutMs,
        });

        if (asJson) {
          console.log(JSON.stringify(report, null, 2));
        } else {
          const status = report.ok ? 'PASS' : 'FAIL';
          console.log(`VERIFY-TARGET ${status} (${report.duration_ms}ms) — ${report.blueprint}`);
          for (const check of report.checks) {
            const mark = check.passed ? 'PASS' : 'FAIL';
            console.log(`  [${mark}] ${check.name}: ${check.detail}`);
          }
          if (report.error) {
            console.error(`  Error: ${report.error}`);
          }
        }
        return report.ok ? 0 : 1;
      }

      case 'export': {
        const target = positionals[0] ?? '.';
        const outDir = getStringFlag(flags, 'out') ?? './dist-wp';
        const allowPartial = getBoolFlag(flags, 'allow-partial');
        if (
          Object.hasOwn(flags, 'dry-run') &&
          typeof flags['dry-run'] === 'string' &&
          flags['dry-run'] !== 'true' &&
          flags['dry-run'] !== 'false'
        ) {
          const msg = `Invalid --dry-run value "${flags['dry-run']}". Expected true or false.`;
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }
        const dryRun = getBoolFlag(flags, 'dry-run');
        let rawMode: string;
        if (!Object.hasOwn(flags, 'mode')) {
          rawMode = 'auto';
        } else if (typeof flags.mode === 'string' && flags.mode !== '') {
          rawMode = flags.mode;
        } else {
          const msg = 'Invalid --mode value "". Expected one of: auto, materialized, static.';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }
        if (rawMode !== 'auto' && rawMode !== 'materialized' && rawMode !== 'static') {
          const msg = `Invalid --mode value "${rawMode}". Expected one of: auto, materialized, static.`;
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        const parsedTimeout = parseTimeoutFlag(flags, 90000);
        if (!parsedTimeout.ok) {
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: parsedTimeout.error }, null, 2));
          } else {
            console.error(`Error: ${parsedTimeout.error}`);
          }
          return 1;
        }
        const timeoutMs = parsedTimeout.value;

        const result = await exportProjectForProduction({
          target,
          outDir,
          allowPartial,
          dryRun,
          mode: rawMode as ExportMode,
          timeoutMs,
          wp: getStringFlag(flags, 'wp'),
          php: getStringFlag(flags, 'php'),
        });
        const blocking = result.skipped_steps.filter((s) => s.blocking);

        if (asJson) {
          // Compact JSON: materialized exports can list many wp-content paths; pretty-print
          // previously blew past a 64KiB stdout truncation observed in some CI/host pipes.
          console.log(JSON.stringify(result));
        } else if (!result.ok) {
          const prefix = result.dry_run ? '[DRY RUN] Export preview failed (dry_run=true)' : 'Export failed';
          console.error(`${prefix}: ${blocking.length} Blueprint operation(s) cannot be translated to production.`);
          for (const s of blocking) {
            console.error(`  [SKIPPED] ${s.location} (${s.step}): ${s.reason}`);
          }
          console.error(
            result.dry_run
              ? `No files were written (--out ${result.out_dir} left untouched). Re-run with --allow-partial to preview an incomplete bundle.`
              : 'No files were written. Re-run with --allow-partial to write an incomplete bundle marked as such.'
          );
        } else if (result.dry_run) {
          console.log(
            `[DRY RUN] WordPress production export preview (dry_run=true, ${result.mode} mode)`
          );
          console.log(`  Source blueprint: ${result.source_blueprint}`);
          console.log(`  Target --out:     ${result.out_dir} (untouched — zero files written)`);
          console.log(
            `  Would export ${result.planned_files.length} bundle file(s) (${result.wp_content_files.length} wp-content file(s)):`
          );
          const maxListedFiles = 50;
          for (const f of result.planned_files.slice(0, maxListedFiles)) {
            console.log(`    - ${f}`);
          }
          if (result.planned_files.length > maxListedFiles) {
            console.log(
              `    ... (${result.planned_files.length - maxListedFiles} more file(s); pass --json for full list)`
            );
          }
          console.log(`  WP-CLI commands (${result.wp_cli_commands.length}):`);
          for (const cmd of result.wp_cli_commands) {
            console.log(`    - ${cmd}`);
          }
          if (result.materialized) {
            console.log(
              `  Materialized state (${result.materialized.wxr_file} + ${result.materialized.state_file}):`
            );
            console.log(
              `    front_page=${result.materialized.page_on_front_slug ?? 'none'}, posts_page=${result.materialized.page_for_posts_slug ?? 'none'}, theme=${result.materialized.active_theme ?? 'default'}, plugins=${result.materialized.active_plugins?.length ?? 0}, users=${result.materialized.users_count}, attachments=${result.materialized.attachments_count}`
            );
            if (result.materialized.option_keys && result.materialized.option_keys.length > 0) {
              console.log(`    options: ${result.materialized.option_keys.join(', ')}`);
            }
          }
          if (result.php_inventory.length > 0) {
            console.log(`  PHP SHA-256 inventory (${result.php_inventory.length}):`);
            for (const item of result.php_inventory) {
              console.log(`    - ${item.file} (sha256:${item.sha256})`);
            }
          }
          for (const warn of result.secret_warnings) {
            console.error(`  [WARN] Potential secret pattern (${warn.pattern}) in ${warn.file}:${warn.line}`);
          }
          if (!result.complete) {
            console.error(`WARNING: incomplete export preview. ${blocking.length} Blueprint operation(s) were not exported:`);
            for (const s of blocking) {
              console.error(`  [SKIPPED] ${s.location} (${s.step}): ${s.reason}`);
            }
          }
          console.log(`  Dry run complete (dry_run=true): ${result.out_dir} was left untouched.`);
        } else {
          console.log(`Exported WordPress production bundle (${result.mode} mode) to ${result.out_dir}`);
          console.log(`  Source blueprint: ${result.source_blueprint}`);
          console.log(`  wp-content files: ${result.wp_content_files.length}`);
          console.log(`  WP-CLI commands:  ${result.wp_cli_commands.length}`);
          if (result.materialized) {
            console.log(
              `  Materialized:     ${result.materialized.wxr_file} + ${result.materialized.state_file} (users=${result.materialized.users_count}, attachments=${result.materialized.attachments_count})`
            );
          }
          for (const warn of result.secret_warnings) {
            console.error(`  [WARN] Potential secret pattern (${warn.pattern}) in ${warn.file}:${warn.line}`);
          }
          if (!result.complete) {
            console.error(`WARNING: incomplete export. ${blocking.length} Blueprint operation(s) were not exported:`);
            for (const s of blocking) {
              console.error(`  [SKIPPED] ${s.location} (${s.step}): ${s.reason}`);
            }
            console.log(`  Next: complete "Manual Steps Required" in ${result.out_dir}/DEPLOY.md`);
          } else {
            console.log(`  Next: see ${result.out_dir}/DEPLOY.md`);
          }
        }
        return result.ok ? 0 : 1;
      }

      case 'mcp': {
        return await runMcpStdioServer();
      }

      case 'install-skill': {
        if (positionals.length > 0) {
          const first = positionals[0] ?? '';
          const hint = isValidSkillAgent(first)
            ? ` Did you mean "--agent ${first}"?`
            : '';
          const msg = `Unexpected positional argument "${first}".${hint} Usage: wpai install-skill [--agent <${SKILL_AGENT_TARGETS.join('|')}>] [--dir <path>] [--dest <skill-dir>] [--global] [--force] [--dry-run] [--json]`;
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        let agentFlag: (typeof SKILL_AGENT_TARGETS)[number] | undefined;
        if (Object.hasOwn(flags, 'agent')) {
          const rawAgent = flags.agent;
          if (typeof rawAgent !== 'string' || !isValidSkillAgent(rawAgent)) {
            const shown = typeof rawAgent === 'string' ? rawAgent : '';
            const msg = `Invalid --agent value "${shown}". Expected one of: ${SKILL_AGENT_TARGETS.join(', ')}.`;
            if (asJson) {
              console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
            } else {
              console.error(`Error: ${msg}`);
            }
            return 1;
          }
          agentFlag = rawAgent;
        }

        if (Object.hasOwn(flags, 'dir') && typeof flags.dir !== 'string') {
          const msg = 'Missing path for --dir. Usage: wpai install-skill --dir <project-dir>';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        if (Object.hasOwn(flags, 'dest') && typeof flags.dest !== 'string') {
          const msg = 'Missing path for --dest. Usage: wpai install-skill --dest <skill-dir>';
          if (asJson) {
            console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
          } else {
            console.error(`Error: ${msg}`);
          }
          return 1;
        }

        for (const boolName of ['global', 'force', 'dry-run'] as const) {
          if (
            Object.hasOwn(flags, boolName) &&
            typeof flags[boolName] === 'string' &&
            flags[boolName] !== 'true' &&
            flags[boolName] !== 'false'
          ) {
            const msg = `Invalid --${boolName} value "${flags[boolName]}". Expected true or false.`;
            if (asJson) {
              console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
            } else {
              console.error(`Error: ${msg}`);
            }
            return 1;
          }
        }

        const result = installSkill({
          agent: agentFlag,
          dir: getStringFlag(flags, 'dir'),
          dest: getStringFlag(flags, 'dest'),
          global: getBoolFlag(flags, 'global'),
          force: getBoolFlag(flags, 'force'),
          dryRun: getBoolFlag(flags, 'dry-run'),
        });

        if (asJson) {
          console.log(JSON.stringify(result, null, 2));
        } else if (result.dry_run) {
          console.log(
            `[DRY RUN] Would install skill "${result.skill}" (${result.scope}, agent=${result.agent}, source=${result.source})`
          );
          for (const target of result.targets) {
            console.log(`  Target: ${target}`);
          }
          console.log(`  Planned files (${result.planned_files.length}):`);
          for (const file of result.planned_files) {
            console.log(`    - ${file}`);
          }
        } else {
          console.log(
            `Installed skill "${result.skill}" (${result.scope}, agent=${result.agent}, source=${result.source})`
          );
          for (const target of result.targets) {
            console.log(`  Location: ${target}`);
          }
          console.log(`  Files written: ${result.files_written.length} (includes references/wp-capabilities.json)`);
          const firstTarget = result.targets[0];
          if (firstTarget) {
            console.log(
              `\nVerify:\n  node "${firstTarget}/scripts/evaluate-fit.mjs" "website for my bakery"`
            );
          }
        }
        return 0;
      }

      default: {
        const msg = `Unknown command "${command}". Run "${NPX} --help" for usage.`;
        if (asJson) {
          console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
        } else {
          console.error(`Error: ${msg}`);
        }
        return 1;
      }
    }
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    if (asJson) {
      console.log(JSON.stringify({ ok: false, error: msg }, null, 2));
    } else {
      console.error(`Error: ${msg}`);
    }
    return 1;
  }
}

const exitCode = await main();
process.exit(exitCode);
