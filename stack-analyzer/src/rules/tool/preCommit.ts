import { register } from '../../register.js';

register({
  tech: 'pre-commit',
  name: 'pre-commit',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'pre-commit' }],
});
