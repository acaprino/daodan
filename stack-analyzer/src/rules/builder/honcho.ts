import { register } from '../../register.js';

register({
  tech: 'honcho',
  name: 'Honcho',
  type: 'builder',
  dependencies: [{ type: 'python', name: 'honcho' }],
});
