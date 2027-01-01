import { parseDocument } from 'yaml';

import { Payload } from '../../payload/index.js';
import { register } from '../../register.js';
import { sourceText } from '../spec/manifestTokens.js';

import type { ComponentMatcher } from '../../types/rule.js';

// CocoaPods Core's Lockfile#cocoapods_version reads this top-level YAML scalar.
// The pod CLI would evaluate the Podfile. Read only the lock and never resolve aliases.
const detectLock: ComponentMatcher = async (files, provider) => {
  const lock = files.find((file) => file.type === 'file' && file.name === 'Podfile.lock');
  if (!lock || !files.some((file) => file.type === 'file' && file.name === 'Podfile')) return false;
  const text = await sourceText(provider, lock.fp);
  if (!text) return false;
  try {
    const doc = parseDocument(text, { logLevel: 'silent' });
    if (doc.errors.length > 0 || doc.warnings.length > 0) return false;
    const version: unknown = doc.get('COCOAPODS');
    // Validate the literal tool identifier only. It gives no installed pod version.
    if (typeof version !== 'string' || !/^\d+\.\d+\.\d+(?:[.-][\w.-]+)?$/.test(version)) {
      return false;
    }
  } catch {
    return false;
  }
  const pl = new Payload({ name: null, folderPath: lock.fp });
  pl.addTech('cocoapods', {
    reason: ['CocoaPods lock beside Podfile'],
    evidence: [{ kind: 'file', value: lock.name, path: lock.fp }],
  });
  return pl;
};

register({
  tech: 'cocoapods',
  name: 'CocoaPods',
  type: 'package_manager',
  detect: detectLock,
  reads: ['Podfile', 'Podfile.lock'],
});
