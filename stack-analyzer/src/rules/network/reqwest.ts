import { register } from '../../register.js';

register({
  tech: 'reqwest',
  name: 'reqwest',
  type: 'network',
  dependencies: [{ type: 'rust', name: 'reqwest' }],
});
