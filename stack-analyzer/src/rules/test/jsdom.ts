import { register } from '../../register.js';

register({
  tech: 'jsdom',
  name: 'jsdom',
  type: 'test',
  dependencies: [{ type: 'npm', name: 'jsdom' }],
});
