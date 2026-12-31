import { register } from '../../register.js';

register({
  tech: 'seaborn',
  name: 'Seaborn',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'seaborn' }],
});
