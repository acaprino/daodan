import { register } from '../../register.js';

register({
  tech: 'grunt',
  name: 'Grunt',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'grunt' }],
});
