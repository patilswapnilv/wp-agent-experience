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

interface ResolvedSkillTarget {
  targetDir: string;
  /** Optional base directory (workspace or home) whose relative child segments must all be real directories. */
  anchorRoot?: string;
}

function resolveTargetDirs(options: InstallSkillOptions): {
  resolvedTargets: ResolvedSkillTarget[];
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
      resolvedTargets: [{ targetDir: path.resolve(trimmed) }],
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
    const resolvedTargets: ResolvedSkillTarget[] = [];
    for (const item of expanded) {
      const resolved = path.join(baseRoot, agentSubdirs(item, isGlobal));
      if (!seen.has(resolved)) {
        seen.add(resolved);
        resolvedTargets.push({ targetDir: resolved, anchorRoot: baseRoot });
      }
    }
    return {
      resolvedTargets,
      agent,
      scope: isGlobal ? 'global' : 'workspace',
    };
  }

  return {
    resolvedTargets: [{ targetDir: path.join(baseRoot, agentSubdirs(agent, isGlobal)), anchorRoot: baseRoot }],
    agent,
    scope: isGlobal ? 'global' : 'workspace',
  };
}

/**
 * Guard against writing through symlinks without false-positive failures on macOS
 * system root symlinks (such as `/var` -> `/private/var` for `os.tmpdir()`).
 *
 * - Walks upward from `targetDir` to the deepest existing filesystem entry (using
 *   `lstatSync` so dangling symlinks are also caught) and rejects if it is a symlink.
 * - When `anchorRoot` is provided (`--dir` or `--global`), also verifies `anchorRoot`
 *   itself and every relative segment under `anchorRoot` is not a symlink.
 */
function assertSafeInstallTarget(item: ResolvedSkillTarget): void {
  const targetAbs = path.resolve(item.targetDir);

  if (item.anchorRoot !== undefined) {
    const rootAbs = path.resolve(item.anchorRoot);
    const rootStat = fs.lstatSync(rootAbs, { throwIfNoEntry: false });
    if (rootStat) {
      if (rootStat.isSymbolicLink()) {
        throw new Error(`Refusing to install skill through symlink directory: ${rootAbs}`);
      }
      if (!rootStat.isDirectory()) {
        throw new Error(`Target base path exists and is not a directory: ${rootAbs}`);
      }
    }
    const rel = path.relative(rootAbs, targetAbs);
    const segments = rel.split(path.sep).filter(Boolean);
    let cursor = rootAbs;
    for (const seg of segments) {
      cursor = path.join(cursor, seg);
      const st = fs.lstatSync(cursor, { throwIfNoEntry: false });
      if (!st) break;
      if (st.isSymbolicLink()) {
        throw new Error(`Refusing to install skill through symlink path: ${cursor}`);
      }
    }
  }

  let probe = targetAbs;
  while (true) {
    const st = fs.lstatSync(probe, { throwIfNoEntry: false });
    if (st) {
      if (st.isSymbolicLink()) {
        throw new Error(`Refusing to install skill through symlink path: ${probe}`);
      }
      if (probe !== targetAbs && !st.isDirectory()) {
        throw new Error(`Parent path exists and is not a directory: ${probe}`);
      }
      break;
    }
    const parent = path.dirname(probe);
    if (parent === probe) break;
    probe = parent;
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
  const { resolvedTargets, agent, scope } = resolveTargetDirs(options);
  const targets = resolvedTargets.map((t) => t.targetDir);
  const force = Boolean(options.force);
  const dryRun = Boolean(options.dryRun);

  // Preflight every target before touching the filesystem
  let anyExistingNonEmpty = false;
  for (const item of resolvedTargets) {
    assertSafeInstallTarget(item);
    const { targetDir } = item;
    const st = fs.lstatSync(targetDir, { throwIfNoEntry: false });
    if (st) {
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

      // Commit-time overwrite guard: another process may have populated targetDir
      // while files were staged, after the preflight check above. Re-inspect the
      // destination right before moving it, and refuse (without touching it) when
      // it became non-empty and --force was not given.
      const commitStat = fs.lstatSync(targetDir, { throwIfNoEntry: false });
      if (commitStat) {
        if (commitStat.isSymbolicLink()) {
          throw new Error(`Refusing to install skill through symlink path: ${targetDir}`);
        }
        if (!commitStat.isDirectory()) {
          throw new Error(`Skill destination exists and is not a directory: ${targetDir}`);
        }
        if (!force && fs.readdirSync(targetDir).length > 0) {
          throw new Error(
            `Skill destination ${targetDir} was populated during install. Re-run with --force to overwrite.`
          );
        }
      }
      const targetExisted = commitStat !== undefined;
      if (targetExisted) {
        fs.renameSync(targetDir, backupDir);
        // Re-check the moved copy: content may have landed between the check above
        // and the rename. Without --force, restore it and reject instead of deleting it.
        if (!force && fs.readdirSync(backupDir).length > 0) {
          if (!fs.existsSync(targetDir)) {
            fs.renameSync(backupDir, targetDir);
          }
          throw new Error(
            `Skill destination ${targetDir} was populated during install. Re-run with --force to overwrite.`
          );
        }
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
        // Never delete a backup that holds content unless overwriting was requested.
        if (!force && fs.existsSync(backupDir) && fs.readdirSync(backupDir).length > 0) {
          // Put the intervening content back where it was, keeping the freshly
          // installed copy aside only if the destination is occupied again.
          if (fs.existsSync(targetDir)) {
            fs.renameSync(targetDir, stageDir);
          }
          fs.renameSync(backupDir, targetDir);
          throw new Error(
            `Skill destination ${targetDir} was populated during install. Re-run with --force to overwrite.`
          );
        }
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
