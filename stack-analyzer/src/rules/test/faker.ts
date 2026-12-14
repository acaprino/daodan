import { register } from '../../register.js';

register({
  tech: 'faker',
  name: 'Faker',
  type: 'test',
  dependencies: [{ type: 'npm', name: 'faker' }],
});
