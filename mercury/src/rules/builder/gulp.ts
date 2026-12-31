import { register } from '../../register.js';

register({
  tech: 'gulp',
  name: 'gulp',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'gulp' }],
});
