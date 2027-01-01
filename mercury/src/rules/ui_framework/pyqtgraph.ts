import { register } from '../../register.js';

register({
  tech: 'pyqtgraph',
  name: 'PyQtGraph',
  type: 'ui_framework',
  pythonImports: ['pyqtgraph'],
  dependencies: [{ type: 'python', name: 'pyqtgraph' }],
});
