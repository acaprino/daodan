import { register } from '../../register.js';

register({
  tech: 'husky',
  name: 'Husky',
  type: 'tool',
  dependencies: [{ type: 'npm', name: 'husky' }],
});
