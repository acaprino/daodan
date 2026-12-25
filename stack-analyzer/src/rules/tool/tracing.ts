import { register } from '../../register.js';

register({
  tech: 'tracing',
  name: 'tracing',
  type: 'tool',
  dependencies: [{ type: 'rust', name: 'tracing' }],
});
