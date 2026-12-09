import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { describe, it } from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  type ExportResult,
  handleMcpRequest,
  type MaterializedState,
  PRESET_NAMES,
  type VerifyReport,
} from '../src/index.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const cliEntry = path.resolve(__dirname, '../../dist/cli.js');

/** Playground boots + WXR import regularly need >90s under suite load; keep headroom. */
const VERIFY_TIMEOUT_MS = '120000';
const EXPORT_TIMEOUT_MS = '180000';
/** Pretty-printed export JSON can exceed Node's default 1 MiB maxBuffer once themes are bundled. */
const CLI_MAX_BUFFER = 32 * 1024 * 1024;

function runCliJson<T>(args: string[], timeoutMs = 180_000): T {
  const raw = execFileSync(process.execPath, [cliEntry, ...args], {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
    maxBuffer: CLI_MAX_BUFFER,
    timeout: timeoutMs,
  });
  return JSON.parse(raw) as T;
}

describe('wpai live WordPress Playground integration smoke test', () => {
  it('runs wpai init small-business -> wpai validate -> wpai verify against real WordPress Playground', () => {
    const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'wpai-smoke-'));
    try {
      // 1. Init small-business preset
      const initJson = runCliJson<{ ok: boolean; preset: string; name: string; source: string }>([
        'init',
        'small-business',
        '--dir',
        tmpDir,
        '--name',
        'Sunny Bakery',
        '--json',
      ]);
      assert.equal(initJson.ok, true);
      assert.equal(initJson.preset, 'small-business');
      assert.equal(initJson.name, 'Sunny Bakery');
      assert.equal(initJson.source, 'built-in');

      // 2. Validate generated blueprint
      const bpPath = path.join(tmpDir, 'blueprint.json');
      const valJson = runCliJson<{ valid: boolean; errors: unknown[] }>(['validate', bpPath, '--json']);
      assert.equal(valJson.valid, true, JSON.stringify(valJson.errors));

      // 3. Verify against REAL WordPress Playground
      const report = runCliJson<VerifyReport>(
        ['verify', tmpDir, '--timeout', VERIFY_TIMEOUT_MS, '--json'],
        180_000
      );

      assert.equal(report.ok, true, JSON.stringify(report, null, 2));
      assert.equal(report.wordpress_loaded, true);
      assert.equal(report.blogname, 'Sunny Bakery');
      assert.equal(report.abilities_api, true, 'Expected WP 6.9+ Abilities API (WP_Ability) to be available');
      assert.equal(report.rest_api.types_status, 200);
      assert.ok(report.counts.pages >= 4, `Expected >=4 published pages, got ${report.counts.pages}`);
      assert.ok(
        report.checks.some((c) => c.name === 'required_ability:wpai/get-business-info' && c.passed),
        'Expected required_ability:wpai/get-business-info check to pass'
      );
      assert.ok(
        report.checks.some((c) => c.name === 'required_mu_plugin:wpai-business.php' && c.passed),
        'Expected required_mu_plugin:wpai-business.php check to pass'
      );
    } finally {
      fs.rmSync(tmpDir, { recursive: true, force: true });
    }
  });

  for (const preset of PRESET_NAMES) {
    it(`verifies repo blueprint "${preset}" end-to-end in WordPress Playground`, () => {
      const bpDir = path.resolve(__dirname, '../../../../blueprints', preset);
      const report = runCliJson<VerifyReport>(
        ['verify', bpDir, '--timeout', VERIFY_TIMEOUT_MS, '--json'],
        180_000
      );
      assert.equal(report.ok, true, JSON.stringify(report, null, 2));
      assert.equal(report.wordpress_loaded, true);
      assert.equal(report.abilities_api, true);
      assert.equal(report.rest_api.types_status, 200);
      assert.equal(report.php_last_error, null);
      if (preset === 'commerce') {
        assert.ok(report.checks.some((c) => c.name === 'required_posts_min:wpai_product' && c.passed));
        assert.ok(report.checks.some((c) => c.name === 'required_ability:wpai/list-products' && c.passed));
        assert.ok(report.checks.some((c) => c.name === 'required_mu_plugin:wpai-store.php' && c.passed));
      }
      if (preset === 'publishing') {
        assert.ok(report.checks.some((c) => c.name === 'required_posts_min' && c.passed));
        assert.ok(report.checks.some((c) => c.name === 'required_ability:wpai/editorial-summary' && c.passed));
        assert.ok(report.checks.some((c) => c.name === 'required_mu_plugin:wpai-publishing.php' && c.passed));
      }
    });
  }

  it('fails verification when required_posts_min (map, scalar, or malformed), required_abilities, or required_mu_plugins are unmet', () => {
    const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'wpai-verify-fail-'));
    try {
      const commerceDir = path.resolve(__dirname, '../../../../blueprints/commerce');
      const strictChecksPath = path.join(tmpDir, 'strict-verify.json');
      fs.writeFileSync(
        strictChecksPath,
        JSON.stringify({
          required_posts_min: { wpai_product: 99, post: 50, bad_entry: 'not-a-number' },
          required_abilities: ['wpai/get-business-info'],
          required_mu_plugins: ['wpai-business.php'],
        }),
        'utf8'
      );

      const res = spawnSync(
        process.execPath,
        [cliEntry, 'verify', commerceDir, '--checks', strictChecksPath, '--timeout', VERIFY_TIMEOUT_MS, '--json'],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: CLI_MAX_BUFFER, timeout: 180_000 }
      );
      assert.equal(res.status, 1, `Expected exit status 1 when minimums/requirements are unmet, got ${res.status}`);
      assert.ok(res.stdout, `Expected JSON stdout when verification fails; stderr=${res.stderr}`);
      const report = JSON.parse(res.stdout) as VerifyReport;
      assert.equal(report.ok, false);
      const byName = new Map(report.checks.map((c) => [c.name, c]));
      assert.equal(byName.get('required_posts_min:wpai_product')?.passed, false);
      assert.equal(byName.get('required_posts_min:post')?.passed, false);
      assert.equal(byName.get('required_posts_min:bad_entry')?.passed, false);
      assert.equal(byName.get('required_ability:wpai/get-business-info')?.passed, false);
      assert.equal(byName.get('required_mu_plugin:wpai-business.php')?.passed, false);

      // Scalar numeric required_posts_min (used by publishing), explicit null, and fractional values must also fail
      const publishingDir = path.resolve(__dirname, '../../../../blueprints/publishing');
      const scalarChecksPath = path.join(tmpDir, 'scalar-verify.json');
      fs.writeFileSync(
        scalarChecksPath,
        JSON.stringify({ required_posts_min: null, required_users_min: 1.5 }),
        'utf8'
      );
      const scalarRes = spawnSync(
        process.execPath,
        [cliEntry, 'verify', publishingDir, '--checks', scalarChecksPath, '--timeout', VERIFY_TIMEOUT_MS, '--json'],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: CLI_MAX_BUFFER, timeout: 180_000 }
      );
      assert.equal(scalarRes.status, 1);
      assert.ok(scalarRes.stdout, `Expected JSON stdout for scalar checks; stderr=${scalarRes.stderr}`);
      const scalarReport = JSON.parse(scalarRes.stdout) as VerifyReport;
      assert.equal(scalarReport.ok, false);
      const scalarByName = new Map(scalarReport.checks.map((c) => [c.name, c]));
      assert.equal(scalarByName.get('required_posts_min')?.passed, false);
      assert.equal(scalarByName.get('required_users_min')?.passed, false);
    } finally {
      fs.rmSync(tmpDir, { recursive: true, force: true });
    }
  });

  it('materializes runPHP presets into content.wxr + wpai-state.json + MANIFEST.sha256 via CLI and MCP without --allow-partial', async () => {
    const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'wpai-stage2-int-'));
    try {
      // 1. CLI Stage 2 export (--dry-run first, then real write) on small-business
      const sbSite = path.join(tmpDir, 'sb-site');
      const sbDryMissingOut = path.join(tmpDir, 'never-created-parent', 'sb-dry-dist');
      const sbDryExistingOut = path.join(tmpDir, 'sb-existing-out');
      const sbOut = path.join(tmpDir, 'sb-dist');
      runCliJson(['init', 'small-business', '--dir', sbSite, '--name', 'Test Co', '--json']);

      const dirVal = runCliJson<{ valid: boolean; file: string }>(['validate', sbSite, '--json']);
      assert.equal(dirVal.valid, true);
      assert.equal(dirVal.file, path.join(sbSite, 'blueprint.json'));

      const sbDry = runCliJson<ExportResult>(
        ['export', sbSite, '--out', sbDryMissingOut, '--dry-run', '--timeout', EXPORT_TIMEOUT_MS, '--json'],
        240_000
      );
      assert.equal(sbDry.ok, true, JSON.stringify(sbDry.skipped_steps));
      assert.equal(sbDry.complete, true);
      assert.equal(sbDry.dry_run, true);
      assert.equal(sbDry.mode, 'materialized');
      assert.deepEqual(sbDry.files_written, []);
      assert.ok(sbDry.planned_files.includes('content.wxr'));
      assert.ok(sbDry.planned_files.includes('wpai-state.json'));
      assert.ok(sbDry.planned_files.includes('MANIFEST.sha256'));
      assert.equal(sbDry.materialized?.page_on_front_slug, 'home');
      assert.equal(sbDry.materialized?.page_for_posts_slug, 'updates');
      assert.equal(sbDry.materialized?.active_theme, 'hearthstone');
      assert.ok(sbDry.php_inventory.length >= 1);
      assert.equal(fs.existsSync(sbDryMissingOut), false, 'materialized --dry-run must not create --out');
      assert.equal(
        fs.existsSync(path.dirname(sbDryMissingOut)),
        false,
        'materialized --dry-run must not create missing parent of --out'
      );

      fs.mkdirSync(sbDryExistingOut, { recursive: true });
      fs.writeFileSync(path.join(sbDryExistingOut, 'keep.txt'), 'UNTOUCHED', 'utf8');
      const sbDryExistingHuman = spawnSync(
        process.execPath,
        [cliEntry, 'export', sbSite, '--out', sbDryExistingOut, '--dry-run', '--timeout', EXPORT_TIMEOUT_MS],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: CLI_MAX_BUFFER, timeout: 240_000 }
      );
      assert.equal(sbDryExistingHuman.status, 0, sbDryExistingHuman.stderr);
      assert.match(sbDryExistingHuman.stdout, /\[DRY RUN\].*dry_run=true/);
      assert.match(sbDryExistingHuman.stdout, /Materialized state \(content\.wxr \+ wpai-state\.json\)/);
      assert.deepEqual(fs.readdirSync(sbDryExistingOut), ['keep.txt']);
      assert.equal(fs.readFileSync(path.join(sbDryExistingOut, 'keep.txt'), 'utf8'), 'UNTOUCHED');

      const sbExp = runCliJson<ExportResult>(
        ['export', sbSite, '--out', sbOut, '--timeout', EXPORT_TIMEOUT_MS, '--json'],
        240_000
      );
      assert.equal(sbExp.ok, true, JSON.stringify(sbExp.skipped_steps));
      assert.equal(sbExp.complete, true);
      assert.equal(sbExp.dry_run, false);
      assert.equal(sbExp.mode, 'materialized');
      assert.ok(
        sbExp.wp_content_files.includes(path.join('wp-content', 'mu-plugins', 'wpai-business.php')),
        `expected mu-plugin in export, got ${JSON.stringify(sbExp.wp_content_files)}`
      );
      assert.ok(
        sbExp.wp_content_files.some((f) => f.includes(`${path.sep}themes${path.sep}hearthstone${path.sep}`)),
        `expected hearthstone theme files in export, got ${JSON.stringify(sbExp.wp_content_files)}`
      );
      assert.equal(
        sbExp.wp_content_files.some((f) => f.includes(`${path.sep}wordpress-importer${path.sep}`)),
        false,
        'Playground runtime wordpress-importer must not be exported (setup.sh pins it)'
      );
      assert.equal(sbExp.materialized?.page_on_front_slug, 'home');
      assert.equal(sbExp.materialized?.page_for_posts_slug, 'updates');

      const sbWxr = fs.readFileSync(path.join(sbOut, 'content.wxr'), 'utf8');
      for (const slug of ['home', 'services', 'about', 'contact', 'updates', 'autumn-pastry-menu']) {
        assert.match(sbWxr, new RegExp(`<wp:post_name><!\\[CDATA\\[${slug}\\]\\]></wp:post_name>|<wp:post_name>${slug}</wp:post_name>`));
      }
      assert.doesNotMatch(sbWxr, /sample-page|hello-world/, 'untouched default install boilerplate should be stripped');

      const shaRes = spawnSync('sha256sum', ['-c', 'MANIFEST.sha256'], { cwd: sbOut, encoding: 'utf8' });
      assert.equal(shaRes.status, 0, shaRes.stderr || shaRes.stdout);

      // Dry-run of materialized setup.sh must never invoke wp
      const emptyPathEnv = { ...process.env, PATH: '/usr/bin:/bin' };
      const dryRes = spawnSync('bash', [path.join(sbOut, 'setup.sh'), '--dry-run'], {
        cwd: sbOut,
        env: emptyPathEnv,
        encoding: 'utf8',
      });
      assert.equal(dryRes.status, 0, dryRes.stderr);
      assert.match(dryRes.stdout, /content\.wxr/);
      assert.match(dryRes.stdout, /Dry run complete; nothing was changed/);

      // 2. MCP wpai_export on publishing (categories + 4 articles + 3 non-admin editorial users)
      const pubDir = path.resolve(__dirname, '../../../../blueprints/publishing');
      const pubOut = path.join(tmpDir, 'pub-dist');
      const mcpResp = (await handleMcpRequest({
        jsonrpc: '2.0',
        id: 42,
        method: 'tools/call',
        params: {
          name: 'wpai_export',
          arguments: { target: pubDir, out_dir: pubOut, timeout_ms: Number(EXPORT_TIMEOUT_MS) },
        },
      })) as { result: { isError: boolean; content: Array<{ text: string }> } };
      assert.equal(mcpResp.result.isError, false, mcpResp.result.content[0]?.text);
      const pubExp = JSON.parse(mcpResp.result.content[0]!.text) as ExportResult;
      assert.equal(pubExp.ok, true);
      assert.equal(pubExp.complete, true);
      assert.equal(pubExp.mode, 'materialized');
      assert.equal(pubExp.materialized?.users_count, 3);

      const pubState = JSON.parse(fs.readFileSync(path.join(pubOut, 'wpai-state.json'), 'utf8')) as MaterializedState;
      const logins = pubState.users.map((u) => `${u.user_login}:${u.role}`).sort();
      assert.deepEqual(logins, ['david_author:author', 'maya_editor:editor', 'priya_contributor:contributor']);
      assert.doesNotMatch(JSON.stringify(pubState), /user_pass|administrator/);

      // 3. Edge cases: writeFile + later runPHP modification, percent-encoded front-page slug,
      //    modified hello-world metadata retention, and no duplicate wp post create replay in setup.sh
      const edgeDir = path.join(tmpDir, 'edge-site');
      const edgeOut = path.join(tmpDir, 'edge-dist');
      fs.mkdirSync(edgeDir, { recursive: true });
      fs.writeFileSync(
        path.join(edgeDir, 'blueprint.json'),
        JSON.stringify({
          $schema: 'https://playground.wordpress.net/blueprint-schema.json',
          steps: [
            { step: 'mkdir', path: '/wordpress/wp-content/uploads' },
            { step: 'writeFile', path: '/wordpress/wp-content/uploads/brand.css', data: 'body { color: black; }' },
            { step: 'wp-cli', command: "wp post create --post_type=post --post_status=publish --post_title='CLI Post'" },
            {
              step: 'runPHP',
              code: "<?php require_once '/wordpress/wp-load.php'; file_put_contents('/wordpress/wp-content/uploads/brand.css', 'body { color: green; }'); $hw = get_page_by_path('hello-world', OBJECT, 'post'); if ($hw) { update_post_meta($hw->ID, 'wpai_keep_default', 'yes'); } $jp = wp_insert_post(array('post_type' => 'page', 'post_status' => 'publish', 'post_title' => 'ホーム', 'post_name' => '%e3%83%9b%e3%83%bc%e3%83%a0')); update_option('show_on_front', 'page'); update_option('page_on_front', $jp);",
            },
          ],
        }),
        'utf8'
      );
      const edgeExp = runCliJson<ExportResult>(
        ['export', edgeDir, '--out', edgeOut, '--timeout', EXPORT_TIMEOUT_MS, '--json'],
        240_000
      );
      assert.equal(edgeExp.ok, true, JSON.stringify(edgeExp.skipped_steps));
      assert.equal(
        fs.readFileSync(path.join(edgeOut, 'wp-content', 'uploads', 'brand.css'), 'utf8'),
        'body { color: green; }',
        'final Playground file contents must win over earlier literal writeFile'
      );
      assert.equal(edgeExp.materialized?.page_on_front_slug, '%e3%83%9b%e3%83%bc%e3%83%a0');
      const edgeSetup = fs.readFileSync(path.join(edgeOut, 'setup.sh'), 'utf8');
      assert.doesNotMatch(edgeSetup, /wp post create/, 'WXR-captured wp post create must not be replayed in setup.sh');
      assert.match(edgeSetup, /%e3%83%9b%e3%83%bc%e3%83%a0/);
      const edgeWxr = fs.readFileSync(path.join(edgeOut, 'content.wxr'), 'utf8');
      assert.match(edgeWxr, /hello-world/, 'hello-world with modified metadata must be retained in WXR');
      assert.match(edgeWxr, /CLI Post/, 'wp post create content must be present in WXR');

      // 4. Both prefixed and unprefixed custom DB tables created by runPHP fail safe unless --allow-partial is passed
      const customTblDir = path.join(tmpDir, 'custom-tbl-site');
      const customTblOut = path.join(tmpDir, 'custom-tbl-dist');
      fs.mkdirSync(customTblDir, { recursive: true });
      fs.writeFileSync(
        path.join(customTblDir, 'blueprint.json'),
        JSON.stringify({
          $schema: 'https://playground.wordpress.net/blueprint-schema.json',
          steps: [
            {
              step: 'runPHP',
              code: "<?php require_once '/wordpress/wp-load.php'; global $wpdb; $wpdb->query('CREATE TABLE reporting_totals (id INT PRIMARY KEY)');",
            },
          ],
        }),
        'utf8'
      );
      const tblFail = spawnSync(
        process.execPath,
        [cliEntry, 'export', customTblDir, '--out', customTblOut, '--timeout', EXPORT_TIMEOUT_MS, '--json'],
        { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: CLI_MAX_BUFFER, timeout: 240_000 }
      );
      assert.equal(tblFail.status, 1);
      const tblFailJson = JSON.parse(tblFail.stdout) as ExportResult;
      assert.equal(tblFailJson.ok, false);
      assert.ok(tblFailJson.skipped_steps.some((s) => s.location === 'database' && /reporting_totals/.test(s.reason)));
      assert.equal(fs.existsSync(customTblOut), false);
    } finally {
      fs.rmSync(tmpDir, { recursive: true, force: true });
    }
  });
});


