import { register } from '../../register.js';

register({
  tech: 'traitsui',
  name: 'TraitsUI',
  type: 'ui_framework',
  pythonImports: ['traitsui'],
  dependencies: [{ type: 'python', name: 'traitsui' }],
});
