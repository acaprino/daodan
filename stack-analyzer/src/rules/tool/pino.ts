import { register } from '../../register.js';

register({
  tech: 'pino',
  name: 'pino',
  type: 'tool',
  dependencies: [{ type: 'npm', name: 'pino' }],
});
