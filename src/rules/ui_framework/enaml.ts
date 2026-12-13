import { register } from '../../register.js';

register({
  tech: 'enaml',
  name: 'Enaml',
  type: 'ui_framework',
  pythonImports: ['enaml'],
  dependencies: [{ type: 'python', name: 'enaml' }],
});
