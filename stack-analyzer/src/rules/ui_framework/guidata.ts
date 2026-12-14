import { register } from '../../register.js';

register({
  tech: 'guidata',
  name: 'guidata',
  type: 'ui_framework',
  pythonImports: ['guidata'],
  dependencies: [{ type: 'python', name: 'guidata' }],
});
