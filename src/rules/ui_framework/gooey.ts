import { register } from '../../register.js';

register({
  tech: 'gooey',
  name: 'Gooey',
  type: 'ui_framework',
  pythonImports: ['gooey'],
  dependencies: [{ type: 'python', name: 'Gooey' }],
});
