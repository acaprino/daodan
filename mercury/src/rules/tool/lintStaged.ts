import { register } from '../../register.js';

register({
  tech: 'lint-staged',
  name: 'lint-staged',
  type: 'tool',
  dependencies: [{ type: 'npm', name: 'lint-staged' }],
});
