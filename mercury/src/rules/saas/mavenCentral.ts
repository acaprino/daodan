import { getProperties } from 'properties-file';

import { Payload } from '../../payload/index.js';
import { register } from '../../register.js';
import { sourceText } from '../spec/manifestTokens.js';
import { projectPath } from '../spec/packageManifest.js';

import type { ComponentMatcher } from '../../types/rule.js';

// The Maven Wrapper reads distributionUrl and wrapperUrl. Do not execute it or
// report a configured download as the repository of every Maven dependency.
function central(address: string | undefined): boolean {
  if (!address) return false;
  try {
    const url = new URL(address);
    return (
      url.origin === 'https://repo.maven.apache.org' &&
      !url.username &&
      !url.password &&
      url.pathname.startsWith('/maven2/')
    );
  } catch {
    return false;
  }
}

const detectWrapper: ComponentMatcher = async (files, provider) => {
  const file = files.find(
    (item) => item.type === 'file' && item.name === 'maven-wrapper.properties'
  );
  if (!file) return false;
  const relative = projectPath(provider.basePath, file.fp);
  if (!('/' + relative).endsWith('/.mvn/wrapper/maven-wrapper.properties')) return false;
  const text = await sourceText(provider, file.fp);
  if (!text) return false;
  try {
    const properties = getProperties(text);
    if (!central(properties.distributionUrl) && !central(properties.wrapperUrl)) return false;
  } catch {
    return false;
  }
  const pl = new Payload({ name: null, folderPath: file.fp });
  pl.addTech('maven-central', {
    reason: ['Maven Wrapper download source'],
    evidence: [{ kind: 'file', value: 'repo.maven.apache.org', path: file.fp }],
  });
  return pl;
};

register({
  tech: 'maven-central',
  name: 'Maven Central',
  type: 'saas',
  detect: detectWrapper,
  reads: ['.mvn/wrapper/maven-wrapper.properties'],
});
