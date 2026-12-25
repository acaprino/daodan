import { register } from '../../register.js';

register({
  tech: 'pytest-cov',
  name: 'pytest-cov',
  type: 'test',
  dependencies: [{ type: 'python', name: 'pytest-cov' }],
});
