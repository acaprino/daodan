import { parseProjectXml, xmlChildren } from '../../../common/xml.js';
import { Payload } from '../../../payload/index.js';
import { sourceText } from '../manifestTokens.js';
import { isRecord } from '../packageManifest.js';

import type { ComponentMatcher } from '../../../types/rule.js';

export const detectAnt: ComponentMatcher = async (files, provider) => {
  const file = files.find((item) => item.type === 'file' && item.name === 'build.xml');
  if (!file) return false;
  // Ant runs top-level tasks even for -projecthelp. Read XML for static recognition.
  const source = await sourceText(provider, file.fp);
  if (source === null) return false;
  const project = parseProjectXml(source, {
    namespaces: ['antlib:org.apache.tools.ant'],
    preserveOrder: true,
  })?.project;
  if (!isRecord(project)) return false;

  const hasTargets = xmlChildren(project).some(([tag, child]) => {
    if (!isRecord(child) || !['target', 'import', 'include'].includes(tag)) return false;
    const attribute = tag === 'target' ? child['@_name'] : child['@_file'];
    return typeof attribute === 'string' && attribute.trim().length > 0;
  });
  if (!hasTargets) return false;

  const name = project['@_name'];
  const payload = new Payload({
    name: typeof name === 'string' && name.trim() ? name : 'Ant project',
    folderPath: file.fp,
  });
  payload.addTech('ant', {
    reason: [`build manifest: ${file.name}`],
    evidence: [{ kind: 'file', value: file.name, path: file.fp }],
  });
  return payload;
};
