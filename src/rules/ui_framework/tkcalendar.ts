import { register } from '../../register.js';

register({
  tech: 'tkcalendar',
  name: 'tkcalendar',
  type: 'ui_framework',
  pythonImports: ['tkcalendar'],
  dependencies: [{ type: 'python', name: 'tkcalendar' }],
});
