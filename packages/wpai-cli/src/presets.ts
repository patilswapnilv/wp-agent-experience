import fs from 'node:fs';
import path from 'node:path';
import { getPackageVersion, resolveBlueprintPresetDir } from './paths.js';
import type { Blueprint, PresetName, VerifySpec } from './types.js';
import { PRESET_NAMES } from './types.js';

export interface PresetTemplate {
  preset: PresetName;
  defaultName: string;
  blueprint: Blueprint;
  verify: VerifySpec;
  readme: string;
  /** Directory the preset was loaded from (bundled `assets/blueprints/<preset>` or repo `blueprints/<preset>`). */
  dir: string;
  source: 'bundled-assets' | 'repo-blueprints';
}

export interface InitOptions {
  preset: PresetName;
  dir: string;
  name?: string;
  wp?: string;
  php?: string;
}

export interface InitResult {
  preset: PresetName;
  dir: string;
  /** Backwards-compatible origin (`'built-in'` when loaded from bundled package assets, `'repo-blueprints'` otherwise). */
  source: 'built-in' | 'repo-blueprints';
  /** Exact asset directory provenance (`'bundled-assets'` or `'repo-blueprints'`). */
  asset_source: 'bundled-assets' | 'repo-blueprints';
  name: string;
  files_written: string[];
}

export function isValidPreset(value: string): value is PresetName {
  return (PRESET_NAMES as readonly string[]).includes(value);
}

function readJson<T>(file: string): T {
  return JSON.parse(fs.readFileSync(file, 'utf8')) as T;
}

function extractConfiguredBlogname(blueprint: Blueprint): string | undefined {
  let blogname: string | undefined;
  if (
    blueprint.siteOptions &&
    typeof blueprint.siteOptions === 'object' &&
    typeof blueprint.siteOptions.blogname === 'string' &&
    blueprint.siteOptions.blogname.trim()
  ) {
    blogname = blueprint.siteOptions.blogname;
  }
  if (Array.isArray(blueprint.steps)) {
    for (const step of blueprint.steps) {
      if (
        step &&
        step.step === 'setSiteOptions' &&
        step.options &&
        typeof step.options === 'object' &&
        !Array.isArray(step.options)
      ) {
        const candidate = (step.options as Record<string, unknown>).blogname;
        if (typeof candidate === 'string' && candidate.trim()) {
          blogname = candidate;
        }
      }
    }
  }
  return blogname;
}

export function deriveFallbackVerifySpec(blueprint: Blueprint): VerifySpec {
  const configuredBlogname = extractConfiguredBlogname(blueprint);
  return configuredBlogname ? { expected_blogname: configuredBlogname } : {};
}

/**
 * Load a preset from its canonical `blueprints/<preset>/` directory. The npm package ships
 * these files under `assets/blueprints/` (see scripts/copy-assets.mjs), so there is a single
 * source of truth for both the repo and installed CLI.
 */
export function loadPreset(preset: PresetName): PresetTemplate {
  const location = resolveBlueprintPresetDir(preset);
  if (!location) {
    throw new Error(
      `Could not locate the "${preset}" preset (blueprints/${preset}/blueprint.json). Reinstall wpai-cli or run "npm run build".`
    );
  }
  const { dir, source } = location;
  const blueprint = readJson<Blueprint>(path.join(dir, 'blueprint.json'));
  const verifyPath = path.join(dir, 'verify.json');
  const verifyFromFile = fs.existsSync(verifyPath) ? readJson<VerifySpec>(verifyPath) : null;
  const configuredBlogname = extractConfiguredBlogname(blueprint);
  const metaTitle =
    blueprint.meta && typeof blueprint.meta.title === 'string' && blueprint.meta.title.trim()
      ? blueprint.meta.title
      : undefined;
  const defaultName = verifyFromFile?.expected_blogname ?? configuredBlogname ?? metaTitle ?? preset;
  const verify: VerifySpec = verifyFromFile ?? deriveFallbackVerifySpec(blueprint);
  const readmePath = path.join(dir, 'README.md');
  const readme = fs.existsSync(readmePath)
    ? fs.readFileSync(readmePath, 'utf8')
    : `# ${defaultName}\n\nScaffolded by \`wpai init ${preset}\`.\n\n## Quick Start\n\n\`\`\`bash\nnpm start\nwpai verify .\nwpai export . --out ./dist-wp\n\`\`\`\n`;
  return { preset, defaultName, blueprint, verify, readme, dir, source };
}

/**
 * @deprecated Presets are no longer inlined; use {@link loadPreset}. Kept for API compatibility.
 */
export function getBuiltInPreset(preset: PresetName): PresetTemplate {
  return loadPreset(preset);
}

function copyDirRecursive(
  srcDir: string,
  destDir: string,
  written: string[],
  skipNames?: ReadonlySet<string>
): void {
  fs.mkdirSync(destDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    if (skipNames?.has(entry.name)) continue;
    const srcPath = path.join(srcDir, entry.name);
    const destPath = path.join(destDir, entry.name);
    if (entry.isDirectory()) {
      copyDirRecursive(srcPath, destPath, written);
    } else if (entry.isFile()) {
      fs.copyFileSync(srcPath, destPath);
      written.push(destPath);
    }
  }
}

function formatScaffoldReadme(template: PresetTemplate, customName?: string): string {
  let text = template.readme.replaceAll(`blueprints/${template.preset}/`, './');
  if (customName) {
    text = text.replaceAll(template.defaultName, customName);
  }
  if (!/\bnpm (?:run )?start\b/.test(text) || !/\b(?:wpai|wpai-cli@latest) verify \./.test(text)) {
    const quickStart = `## Quick Start\n\n\`\`\`bash\nnpm start\nwpai verify .\nwpai export . --out ./dist-wp\n\`\`\`\n\n`;
    if (text.includes('## Usage')) {
      text = text.replace('## Usage', `${quickStart}## Usage`);
    } else {
      text = `${text.trimEnd()}\n\n${quickStart}`;
    }
  }
  return text.replace(/^(?:wpai|npx wpai-cli@latest) (?=(?:verify|export|validate|boot)\b)/gm, `npx wpai-cli@${getPackageVersion()} `);
}

function applyBlueprintCustomizations(
  blueprint: Blueprint,
  options: { name?: string; wp?: string; php?: string }
): void {
  if (options.wp || options.php) {
    blueprint.preferredVersions = {
      ...(blueprint.preferredVersions ?? {}),
      ...(options.php ? { php: options.php } : {}),
      ...(options.wp ? { wp: options.wp } : {}),
    };
  }

  if (options.name) {
    if (blueprint.meta && typeof blueprint.meta === 'object') {
      blueprint.meta.title = options.name;
    }

    let updatedStep = false;
    if (Array.isArray(blueprint.steps)) {
      for (const step of blueprint.steps) {
        if (
          step &&
          step.step === 'setSiteOptions' &&
          step.options &&
          typeof step.options === 'object' &&
          !Array.isArray(step.options)
        ) {
          (step.options as Record<string, unknown>).blogname = options.name;
          updatedStep = true;
          break;
        }
      }
    }

    if (blueprint.siteOptions && typeof blueprint.siteOptions === 'object') {
      blueprint.siteOptions.blogname = options.name;
      updatedStep = true;
    }

    if (!updatedStep) {
      blueprint.steps = [
        { step: 'setSiteOptions', options: { blogname: options.name } },
        ...(blueprint.steps ?? []),
      ];
    }
  }
}

function escapeMarkupText(input: string): string {
  return input
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

/**
 * Preset WXR content hardcodes the preset's default site name (page copy, headings, channel
 * title). Escaped for both XML text and CDATA-wrapped HTML; escaping `>` also keeps `]]>` out.
 */
function personalizeContentFiles(files: readonly string[], defaultName: string, customName: string): void {
  if (!defaultName || defaultName === customName) return;
  const replacement = escapeMarkupText(customName);
  for (const file of files) {
    if (path.extname(file).toLowerCase() !== '.wxr') continue;
    const text = fs.readFileSync(file, 'utf8');
    if (text.includes(defaultName)) {
      fs.writeFileSync(file, text.replaceAll(defaultName, () => replacement), 'utf8');
    }
  }
}

function slugifyPackageName(input: string): string {
  const slug = input
    .toLowerCase()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return slug || 'wpai-site';
}

/**
 * Build `--mount=./wp-content/...` flags so plain `@wp-playground/cli` can see local
 * block themes and mu-plugins the same way `wpai verify` does.
 */
export function buildPlaygroundMountFlags(projectDir: string): string[] {
  const flags: string[] = [];
  const wpContent = path.join(projectDir, 'wp-content');
  const rootStat = fs.lstatSync(wpContent, { throwIfNoEntry: false });
  if (!rootStat || rootStat.isSymbolicLink() || !rootStat.isDirectory()) {
    return flags;
  }

  for (const kind of ['themes', 'plugins'] as const) {
    const kindDir = path.join(wpContent, kind);
    const kindStat = fs.lstatSync(kindDir, { throwIfNoEntry: false });
    if (!kindStat || kindStat.isSymbolicLink() || !kindStat.isDirectory()) continue;
    for (const entry of fs.readdirSync(kindDir, { withFileTypes: true })) {
      if (entry.name.startsWith('.')) continue;
      const entryPath = path.join(kindDir, entry.name);
      const entryStat = fs.lstatSync(entryPath, { throwIfNoEntry: false });
      if (!entryStat || entryStat.isSymbolicLink() || !entryStat.isDirectory()) continue;
      flags.push(`--mount=./wp-content/${kind}/${entry.name}:/wordpress/wp-content/${kind}/${entry.name}`);
    }
  }

  const muDir = path.join(wpContent, 'mu-plugins');
  const muStat = fs.lstatSync(muDir, { throwIfNoEntry: false });
  if (muStat && !muStat.isSymbolicLink() && muStat.isDirectory()) {
    flags.push('--mount=./wp-content/mu-plugins:/wordpress/wp-content/mu-plugins');
  }
  return flags;
}

/**
 * XML 1.0 valid Char production: #x9 | #xA | #xD | [#x20-#xD7FF] | [#xE000-#xFFFD] | [#x10000-#x10FFFF].
 * Reject invalid control characters / lone surrogates up front so WXR output stays well-formed XML.
 */
function assertValidXmlName(name: string): void {
  for (let i = 0; i < name.length; i++) {
    const cp = name.codePointAt(i)!;
    const isSurrogate = cp >= 0xd800 && cp <= 0xdfff;
    const valid =
      cp === 0x09 ||
      cp === 0x0a ||
      cp === 0x0d ||
      (cp >= 0x20 && cp <= 0xd7ff) ||
      (cp >= 0xe000 && cp <= 0xfffd) ||
      (cp >= 0x10000 && cp <= 0x10ffff);
    if (isSurrogate || !valid) {
      throw new Error(
        `Invalid --name: contains XML-incompatible character U+${cp.toString(16).toUpperCase().padStart(4, '0')}.`
      );
    }
    if (cp > 0xffff) i++;
  }
}

export function initProject(options: InitOptions): InitResult {
  if (options.name !== undefined) {
    assertValidXmlName(options.name);
  }
  const template = loadPreset(options.preset);
  const targetDir = path.resolve(options.dir);
  fs.mkdirSync(targetDir, { recursive: true });

  const readmePath = path.join(targetDir, 'README.md');
  const hadExistingReadme = fs.existsSync(readmePath);

  const written: string[] = [];
  copyDirRecursive(template.dir, targetDir, written, new Set(['README.md']));

  const bpPath = path.join(targetDir, 'blueprint.json');
  const blueprint = structuredClone(template.blueprint);
  applyBlueprintCustomizations(blueprint, {
    name: options.name,
    wp: options.wp,
    php: options.php,
  });
  fs.writeFileSync(bpPath, `${JSON.stringify(blueprint, null, 2)}\n`, 'utf8');

  const hasCustomizations = Boolean(options.name || options.wp || options.php);
  for (const file of hasCustomizations ? written : []) {
    const base = path.basename(file);
    if (path.dirname(file) !== targetDir || !/^blueprint\..+\.json$/.test(base)) continue;
    const variant = readJson<Blueprint>(file);
    applyBlueprintCustomizations(variant, { name: options.name, wp: options.wp, php: options.php });
    fs.writeFileSync(file, `${JSON.stringify(variant, null, 2)}\n`, 'utf8');
  }

  if (options.name) {
    personalizeContentFiles(written, template.defaultName, options.name);
  }

  const verifyPath = path.join(targetDir, 'verify.json');
  const verifySpec: VerifySpec = {
    ...structuredClone(template.verify),
    ...(options.name ? { expected_blogname: options.name } : {}),
  };
  fs.writeFileSync(verifyPath, `${JSON.stringify(verifySpec, null, 2)}\n`, 'utf8');
  if (!written.includes(verifyPath)) written.push(verifyPath);

  const siteName = options.name ?? template.defaultName;

  // Write package.json with @wp-playground/cli scripts.
  // Mount sibling themes/plugins/mu-plugins so FSE presets activate without installTheme.
  const pgMountFlags = buildPlaygroundMountFlags(targetDir).join(' ');
  const mountArgs = pgMountFlags ? ` ${pgMountFlags}` : '';
  const pkgPath = path.join(targetDir, 'package.json');
  const pkgJson = {
    name: slugifyPackageName(siteName),
    version: '0.1.0',
    private: true,
    description: `${siteName} — WordPress Playground project scaffolded by wpai (${options.preset}).`,
    scripts: {
      start: `npx -y @wp-playground/cli@3.1.68 server --blueprint=./blueprint.json --blueprint-may-read-adjacent-files${mountArgs} --port=9400`,
      'run-blueprint': `npx -y @wp-playground/cli@3.1.68 run-blueprint --blueprint=./blueprint.json --blueprint-may-read-adjacent-files${mountArgs}`,
      validate: `npx --yes wpai-cli@${getPackageVersion()} validate .`,
      verify: `npx --yes wpai-cli@${getPackageVersion()} verify .`,
    },
  };
  fs.writeFileSync(pkgPath, `${JSON.stringify(pkgJson, null, 2)}\n`, 'utf8');
  if (!written.includes(pkgPath)) written.push(pkgPath);

  // Preserve any pre-existing README.md; otherwise write scaffold-relative instructions
  if (!hadExistingReadme) {
    fs.writeFileSync(readmePath, formatScaffoldReadme(template, options.name), 'utf8');
    written.push(readmePath);
  }

  return {
    preset: options.preset,
    dir: targetDir,
    source: template.source === 'bundled-assets' ? 'built-in' : 'repo-blueprints',
    asset_source: template.source,
    name: siteName,
    files_written: written.map((f) => path.relative(targetDir, f) || path.basename(f)),
  };
}
