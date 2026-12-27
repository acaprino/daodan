import { LineCounter, isScalar, parseDocument } from 'yaml';

import { l } from '../../../common/log.js';
import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { Payload } from '../../../payload/index.js';
import { isRecord, projectPath } from '../packageManifest.js';
import { shellInstalls } from '../shellInstalls.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { AllowedKeys } from '../../../types/techs.js';

const workflowFile = /^\.(forgejo|gitea|github)\/workflows\/[^/]+\.ya?ml$/;
// Forgejo and Gitea run GitHub's workflow language, each from its own folder.
const ciServices: Partial<Record<string, { tech: AllowedKeys; name: string }>> = {
  forgejo: { tech: 'forgejo.actions', name: 'Forgejo Actions' },
  gitea: { tech: 'gitea.actions', name: 'Gitea Actions' },
  github: { tech: 'github.actions', name: 'GitHub Actions' },
};

function addImage(pl: Payload, { value, file }: { value: unknown; file: string }): void {
  const image = isRecord(value) ? value.image : value;
  if (typeof image !== 'string' || !image.trim()) return;
  const { name, version } = imageReference(image);
  if (!name || /[\s$]/.test(name)) return;
  pl.dependencies.push(['docker', name, version]);
  pl.declare({
    type: 'docker',
    name,
    path: file,
    version: version === 'latest' ? undefined : version,
  });
  pl.addDependencyTechs([imageRepository(image)], { type: 'docker', file });
}

function addAction(pl: Payload, { uses, file }: { uses: unknown; file: string }): void {
  if (typeof uses !== 'string') return;
  if (uses.startsWith('docker://')) {
    addImage(pl, { value: uses.slice('docker://'.length), file });
    return;
  }
  if (uses.startsWith('./') && !/[\s$]/.test(uses)) {
    pl.dependencies.push(['githubAction', uses, '']);
    return;
  }
  // One path segment per repetition: a class that also held `/` could split a path in 2^n ways.
  // Forgejo and Gitea also take the action's address. One on another host than GitHub is another action.
  const action = /^(?:https:\/\/github\.com\/)?([\w.-]+\/[\w.-]+(?:\/[\w.-]+)*)@([^\s$@]+)$/.exec(
    uses
  );
  if (!action) return;
  const [, name, version] = action;
  pl.dependencies.push(['githubAction', name, version]);
  pl.declare({ type: 'githubAction', name, path: file, version });
  pl.addDependencyTechs([name], { type: 'githubAction', file: file });
}

export const detectGithubActionsComponent: ComponentMatcher = async (files, provider) => {
  const workflows: Payload[] = [];
  for (const file of files) {
    const relative = projectPath(provider.basePath, file.fp);
    const ci = ciServices[workflowFile.exec(relative)?.[1] ?? ''];
    if (file.type !== 'file' || ci === undefined) continue;
    const content = await provider.open(file.fp);
    if (!content) continue;
    const lineCounter = new LineCounter();
    const document = parseDocument(content, { lineCounter, logLevel: 'silent' });
    let parsed: unknown;
    try {
      if (document.errors.length > 0) throw document.errors[0];
      parsed = document.toJS();
    } catch {
      l.warn('Failed to parse workflow', file.fp);
      continue;
    }
    if (!isRecord(parsed) || !Object.hasOwn(parsed, 'on') || !isRecord(parsed.jobs)) continue;
    if (!Object.values(parsed.jobs).some((job) => isRecord(job))) continue;
    const pl = new Payload({ name: null, folderPath: file.fp });
    pl.addTech(ci.tech, {
      reason: [`${ci.name} workflow: ${relative}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    for (const [id, job] of Object.entries(parsed.jobs)) {
      if (!isRecord(job)) continue;
      addAction(pl, { uses: job.uses, file: file.fp });
      if (Array.isArray(job.steps)) {
        for (const [index, step] of job.steps.entries()) {
          if (!isRecord(step)) continue;
          addAction(pl, { uses: step.uses, file: file.fp });
          if (typeof step.run !== 'string') continue;
          const shell = step.shell ?? defaultShell(job) ?? defaultShell(parsed);
          if (shell !== undefined && shell !== 'bash' && shell !== 'sh') continue;
          const run = document.getIn(['jobs', id, 'steps', index, 'run'], true);
          if (!isScalar(run) || !run.range) continue;
          // A folded block or a quoted escape can move a command away from its source line.
          const literal = run.type === 'BLOCK_LITERAL';
          if (!literal && (run.type === 'BLOCK_FOLDED' || step.run.includes('\n'))) continue;
          const line = lineCounter.linePos(run.range[0]).line + (literal ? 1 : 0);
          await shellInstalls(pl, { script: step.run, file: file.fp, line });
        }
      }
      addImage(pl, { value: job.container, file: file.fp });
      if (isRecord(job.services)) {
        for (const service of Object.values(job.services)) {
          if (isRecord(service)) addImage(pl, { value: service.image, file: file.fp });
        }
      }
    }
    workflows.push(pl);
  }
  return workflows.length > 0 ? workflows : false;
};

function defaultShell(scope: Record<string, unknown>): unknown {
  const defaults = scope.defaults;
  return isRecord(defaults) && isRecord(defaults.run) ? defaults.run.shell : undefined;
}
