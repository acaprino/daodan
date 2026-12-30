import path from 'node:path';

import { parsePbxproj } from 'rork-xcode';

import { Payload } from '../../payload/index.js';
import { register } from '../../register.js';
import { sourceText } from '../spec/manifestTokens.js';
import { isRecord } from '../spec/packageManifest.js';

import type { ComponentMatcher } from '../../types/rule.js';

// xcodebuild can evaluate build settings only on an Apple host. A static claim needs
// both settings in the same Xcode configuration, never a project name or a Swift file.
function targetsIos(text: string): boolean {
  try {
    const project: unknown = parsePbxproj(text);
    if (!isRecord(project) || !isRecord(project.objects)) return false;
    return Object.values(project.objects).some((entry) => {
      if (!isRecord(entry) || entry.isa !== 'XCBuildConfiguration') return false;
      const settings = entry.buildSettings;
      if (!isRecord(settings) || settings.SDKROOT !== 'iphoneos') return false;
      const target = settings.IPHONEOS_DEPLOYMENT_TARGET;
      return typeof target === 'number'
        ? Number.isFinite(target) && target > 0
        : typeof target === 'string' && target.trim() !== '';
    });
  } catch {
    return false;
  }
}

const detectIos: ComponentMatcher = async (files, provider) => {
  const project = files.find((item) => item.type === 'file' && item.name === 'project.pbxproj');
  if (!project || !path.dirname(project.fp).endsWith('.xcodeproj')) return false;
  const text = await sourceText(provider, project.fp);
  if (!text || !targetsIos(text)) return false;
  const pl = new Payload({ name: null, folderPath: project.fp });
  pl.addTech('ios', {
    reason: ['iPhone SDK and deployment target'],
    evidence: [{ kind: 'file', value: 'iphoneos', path: project.fp }],
  });
  return pl;
};

register({
  tech: 'ios',
  name: 'iOS',
  type: 'tool',
  detect: detectIos,
  reads: ['project.pbxproj'],
});
