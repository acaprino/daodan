import { register } from '../../register.js';

register({
  tech: 'mypy',
  name: 'mypy',
  type: 'linter',
  dependencies: [{ type: 'python', name: 'mypy' }],
});
