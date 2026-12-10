import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { findPlatformSelectionSkillPath, findRegistryPath } from './paths.js';

export const SKILL_NAME = 'wp-platform-selection';

export const SKILL_AGENT_TARGETS = [
  'agents',
  'claude',
  'cursor',
  'codex',
  'antigravity',
  'opencode',
  'all',
] as const;

export type SkillAgentTarget = (typeof SKILL_AGENT_TARGETS)[number];

export interface InstallSkillOptions {
  /** Agent layout preset. Defaults to 'agents' (.agents/skills/wp-platform-selection). */
  agent?: SkillAgentTarget;
  /** Project root directory for workspace installs (defaults to '.'). Mutually exclusive with `global` and `dest`. */
  dir?: string;
  /** Exact destination directory for the skill (overrides `agent`, `dir`, and `global`). */
  dest?: string;
  /** Install into the user-level global agent skills directory instead of a project workspace. */
  global?: boolean;
  /** Overwrite existing skill installation(s) in place. Defaults to false (fail-safe). */
  force?: boolean;
  /** Validate and preview planned files without creating or modifying any directories. */
  dryRun?: boolean;
  /** Optional home directory override (used for isolated testing of --global). */
  homeDir?: string;
}

export interface InstallSkillResult {
  ok: boolean;
  skill: string;
  agent: SkillAgentTarget | 'custom';
  scope: 'workspace' | 'global' | 'custom';
  dry_run: boolean;
  overwritten: boolean;
  source: 'bundled-assets' | 'repo-skills';
  targets: string[];
  planned_files: string[];
  files_written: string[];
}

const REQUIRED_SKILL_FILES = [
  'SKILL.md',
  path.join('references', 'decision-matrix.md'),
  path.join('references', 'evidence-facts.md'),
  path.join('scripts', 'evaluate-fit.mjs'),
] as const;

export function isValidSkillAgent(value: string): value is SkillAgentTarget {
  return (SKILL_AGENT_TARGETS as readonly string[]).includes(value);
}

function resolveSkillSourceDir(): { dir: string; source: 'bundled-assets' | 'repo-skills' } {
  const skillMdPath = findPlatformSelectionSkillPath();
  const dir = path.dirname(skillMdPath);
  for (const rel of REQUIRED_SKILL_FILES) {
    const candidate = path.join(dir, rel);
    if (!fs.existsSync(candidate)) {
      throw new Error(
        `Incomplete skill bundle at ${dir} (missing ${rel}). Run "npm run build" or reinstall wpai-cli.`
      );
    }
  }
  const normalized = dir.split(path.sep);
  const assetsIdx = normalized.lastIndexOf('assets');
  const source =
    assetsIdx !== -1 && normalized[assetsIdx + 1] === 'skills' ? 'bundled-assets' : 'repo-skills';
  return { dir, source };
}

function agentSubdirs(
  agent: Exclude<SkillAgentTarget, 'all'>,
  isGlobal: boolean
): string {
  switch (agent) {
    case 'claude':
      return path.join('.claude', 'skills', SKILL_NAME);
    case 'cursor':
      return path.join('.cursor', 'skills', SKILL_NAME);
    case 'antigravity':
      return isGlobal
        ? path.join('.gemini', 'config', 'skills', SKILL_NAME)
        : path.join('.agents', 'skills', SKILL_NAME);
    case 'agents':
    case 'codex':
    case 'opencode':
      return path.join('.agents', 'skills', SKILL_NAME);
  }
}

function resolveTargetDirs(options: InstallSkillOptions): {
  targets: string[];
  agent: SkillAgentTarget | 'custom';
  scope: 'workspace' | 'global' | 'custom';
} {
  if (options.dest !== undefined) {
    if (options.global) {
      throw new Error('Cannot combine --dest with --global.');
    }
    if (options.dir !== undefined) {
      throw new Error('Cannot combine --dest with --dir.');
    }
    if (options.agent !== undefined) {
      throw new Error('Cannot combine --dest with --agent.');
    }
    const trimmed = options.dest.trim();
    if (!trimmed) {
      throw new Error('Invalid --dest path: cannot be empty.');
    }
    return {
      targets: [path.resolve(trimmed)],
      agent: 'custom',
      scope: 'custom',
    };
  }

  if (options.global && options.dir !== undefined) {
    throw new Error('Cannot combine --global with --dir.');
  }

  const agent: SkillAgentTarget = options.agent ?? 'agents';
  const isGlobal = Boolean(options.global);
  const baseRoot = isGlobal
    ? path.resolve(options.homeDir ?? os.homedir())
    : path.resolve(options.dir ?? '.');

  if (agent === 'all') {
    const expanded: Array<Exclude<SkillAgentTarget, 'all'>> = ['agents', 'claude', 'cursor'];
    const seen = new Set<string>();
    const targets: string[] = [];
    for (const item of expanded) {
      const resolved = path.join(baseRoot, agentSubdirs(item, isGlobal));
      if (!seen.has(resolved)) {
        seen.add(resolved);
        targets.push(resolved);
      }
    }
    return {
      targets,
      agent,
      scope: isGlobal ? 'global' : 'workspace',
    };
  }

  return {
    targets: [path.join(baseRoot, agentSubdirs(agent, isGlobal))],
    agent,
    scope: isGlobal ? 'global' : 'workspace',
  };
}

function assertNoSymlinkChain(targetPath: string): void {
  const abs = path.resolve(targetPath);
  const parts = abs.split(path.sep);
  let current = abs.startsWith(path.sep) ? path.sep : parts[0] ?? '';
  const startIdx = abs.startsWith(path.sep) ? 1 : 1;

  for (let i = startIdx; i < parts.length; i++) {
    const segment = parts[i];
    if (!segment) continue;
    current = path.join(current, segment);
    if (fs.existsSync(current)) {
      const st = fs.lstatSync(current);
      if (st.isSymbolicLink()) {
        throw new Error(`Refusing to install skill through symlink path: ${current}`);
      }
    } else {
      try {
        const dangling = fs.lstatSync(current);
        if (dangling.isSymbolicLink()) {
          throw new Error(`Refusing to install skill onto dangling symlink: ${current}`);
        }
      } catch (err) {
        if ((err as NodeJS.ErrnoException).code !== 'ENOENT') {
          throw err;
        }
      }
      break;
    }
  }
}

function collectSkillRelativeFiles(srcDir: string): string[] {
  const relFiles: string[] = [];
  function walk(current: string): void {
    const entries = fs.readdirSync(current, { withFileTypes: true }).sort((a, b) =>
      a.name.localeCompare(b.name)
    );
    for (const entry of entries) {
      const abs = path.join(current, entry.name);
      const lstat = fs.lstatSync(abs);
      if (lstat.isSymbolicLink()) {
        continue;
      }
      if (lstat.isDirectory()) {
        walk(abs);
      } else if (lstat.isFile()) {
        const rel = path.relative(srcDir, abs).split(path.sep).join('/');
        relFiles.push(rel);
      }
    }
  }
  walk(srcDir);
  const registryRel = 'references/wp-capabilities.json';
  if (!relFiles.includes(registryRel)) {
    relFiles.push(registryRel);
  }
  return relFiles.sort();
}

export function installSkill(options: InstallSkillOptions = {}): InstallSkillResult {
  const { dir: srcDir, source } = resolveSkillSourceDir();
  const registryPath = findRegistryPath();
  const { targets, agent, scope } = resolveTargetDirs(options);
  const force = Boolean(options.force);
  const dryRun = Boolean(options.dryRun);

  // Preflight every target before touching the filesystem
  let anyExistingNonEmpty = false;
  for (const targetDir of targets) {
    assertNoSymlinkChain(targetDir);
    if (fs.existsSync(targetDir)) {
      const st = fs.lstatSync(targetDir);
      if (!st.isDirectory()) {
        throw new Error(`Skill destination exists and is not a directory: ${targetDir}`);
      }
      const existingEntries = fs.readdirSync(targetDir);
      if (existingEntries.length > 0) {
        anyExistingNonEmpty = true;
        if (!force) {
          throw new Error(
            `Skill already exists at ${targetDir}. Re-run with --force to overwrite.`
          );
        }
      }
    }
  }

  const relFiles = collectSkillRelativeFiles(srcDir);
  const plannedFiles: string[] = [];
  for (const targetDir of targets) {
    for (const rel of relFiles) {
      plannedFiles.push(path.join(targetDir, ...rel.split('/')));
    }
  }

  if (dryRun) {
    return {
      ok: true,
      skill: SKILL_NAME,
      agent,
      scope,
      dry_run: true,
      overwritten: anyExistingNonEmpty,
      source,
      targets,
      planned_files: plannedFiles,
      files_written: [],
    };
  }

  const filesWritten: string[] = [];
  for (const targetDir of targets) {
    const parentDir = path.dirname(targetDir);
    fs.mkdirSync(parentDir, { recursive: true });
    const stageDir = path.join(
      parentDir,
      `.${path.basename(targetDir)}.tmp-${process.pid}-${Date.now()}`
    );
    const backupDir = path.join(
      parentDir,
      `.${path.basename(targetDir)}.bak-${process.pid}-${Date.now()}`
    );
    fs.rmSync(stageDir, { recursive: true, force: true });

    try {
      fs.mkdirSync(stageDir, { recursive: true });
      for (const rel of relFiles) {
        const destFile = path.join(stageDir, ...rel.split('/'));
        fs.mkdirSync(path.dirname(destFile), { recursive: true });
        if (rel === 'references/wp-capabilities.json') {
          fs.copyFileSync(registryPath, destFile);
        } else {
          const srcFile = path.join(srcDir, ...rel.split('/'));
          fs.copyFileSync(srcFile, destFile);
        }
        if (rel.startsWith('scripts/') && rel.endsWith('.mjs')) {
          fs.chmodSync(destFile, 0o755);
        }
      }

      const targetExisted = fs.existsSync(targetDir);
      if (targetExisted) {
        fs.renameSync(targetDir, backupDir);
      }
      try {
        fs.renameSync(stageDir, targetDir);
      } catch (renameErr) {
        if (targetExisted && fs.existsSync(backupDir) && !fs.existsSync(targetDir)) {
          fs.renameSync(backupDir, targetDir);
        }
        throw renameErr;
      }
      if (targetExisted) {
        fs.rmSync(backupDir, { recursive: true, force: true });
      }

      for (const rel of relFiles) {
        filesWritten.push(path.join(targetDir, ...rel.split('/')));
      }
    } finally {
      fs.rmSync(stageDir, { recursive: true, force: true });
    }
  }

  return {
    ok: true,
    skill: SKILL_NAME,
    agent,
    scope,
    dry_run: false,
    overwritten: anyExistingNonEmpty,
    source,
    targets,
    planned_files: plannedFiles,
    files_written: filesWritten,
  };
}
