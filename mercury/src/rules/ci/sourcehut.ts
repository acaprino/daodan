import { register } from '../../register.js';

// SourceHut Builds (`man.sr.ht/builds.sr.ht`): root `.build.yml` or up to four manifests in `.builds/`.
register({
  tech: 'sourcehut',
  name: 'SourceHut Builds',
  type: 'ci',
  matchFullPath: true,
  files: ['.builds/', '.build.yml'],
});
