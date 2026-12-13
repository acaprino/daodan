import { register } from '../../register.js';

register({
  tech: 'qfluentwidgets',
  name: 'PyQt-Fluent-Widgets',
  type: 'ui_framework',
  pythonImports: ['qfluentwidgets'],
  dependencies: [
    { type: 'python', name: 'PyQt-Fluent-Widgets' },
    { type: 'python', name: 'PyQt6-Fluent-Widgets' },
    { type: 'python', name: 'PySide6-Fluent-Widgets' },
    { type: 'python', name: 'PySide2-Fluent-Widgets' },
  ],
});
