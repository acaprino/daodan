import { register } from '../../register.js';

register({
  tech: 'magicgui',
  name: 'magicgui',
  type: 'ui_framework',
  pythonImports: ['magicgui'],
  dependencies: [{ type: 'python', name: 'magicgui' }],
});
