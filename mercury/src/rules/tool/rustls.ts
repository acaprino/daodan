import { register } from '../../register.js';

register({
  tech: 'rustls',
  name: 'rustls',
  type: 'tool',
  dependencies: [{ type: 'rust', name: 'rustls' }],
});
