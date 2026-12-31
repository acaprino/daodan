import { register } from '../../register.js';

register({
  tech: 'textual',
  name: 'Textual',
  type: 'ui_framework',
  pythonImports: ['textual'],
  dependencies: [{ type: 'python', name: 'textual' }],
});
