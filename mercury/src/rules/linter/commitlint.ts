import { register } from '../../register.js';

register({
  tech: 'commitlint',
  name: 'commitlint',
  type: 'linter',
  dependencies: [
    { type: 'npm', name: '@commitlint/cli' },
    { type: 'npm', name: '@commitlint/config-conventional' },
  ],
});
