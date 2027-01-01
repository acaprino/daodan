import { register } from '../../register.js';

register({
  tech: 'networkx',
  name: 'NetworkX',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'networkx' }],
});
