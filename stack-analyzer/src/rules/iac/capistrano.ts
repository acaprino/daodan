import { register } from '../../register.js';

register({
  tech: 'capistrano',
  name: 'Capistrano',
  type: 'iac',
  dependencies: [{ type: 'ruby', name: 'capistrano' }],
});
