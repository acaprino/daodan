import { register } from '../../register.js';

register({
  tech: 'crossterm',
  name: 'Crossterm',
  type: 'tool',
  dependencies: [{ type: 'rust', name: 'crossterm' }],
});
