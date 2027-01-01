import { register } from '../../register.js';

register({
  tech: 'authelia',
  name: 'Authelia',
  type: 'auth',
  dependencies: [{ type: 'docker', name: 'authelia/authelia' }],
});
