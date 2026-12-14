import { register } from '../../register.js';

register({
  tech: 'commitizen',
  name: 'Commitizen',
  type: 'tool',
  dependencies: [{ type: 'npm', name: 'commitizen' }],
});
