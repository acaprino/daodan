import { register } from '../../register.js';

register({
  tech: 'nicegui',
  name: 'NiceGUI',
  type: 'ui_framework',
  pythonImports: ['nicegui'],
  dependencies: [{ type: 'python', name: 'nicegui' }],
});
