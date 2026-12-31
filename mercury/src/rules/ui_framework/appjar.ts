import { register } from '../../register.js';

register({
  tech: 'appjar',
  name: 'appJar',
  type: 'ui_framework',
  pythonImports: ['appJar'],
  dependencies: [{ type: 'python', name: 'appJar' }],
});
