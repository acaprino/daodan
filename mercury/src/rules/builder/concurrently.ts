import { register } from '../../register.js';

register({
  tech: 'concurrently',
  name: 'Concurrently',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'concurrently' }],
});
