import { register } from '../../register.js';

register({
  tech: 'pipenv',
  name: 'pipenv',
  type: 'package_manager',
  files: ['Pipfile', 'Pipfile.lock'],
  dependencies: [{ type: 'python', name: 'pipenv' }],
});
