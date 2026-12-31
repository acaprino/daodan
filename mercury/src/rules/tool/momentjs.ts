import { register } from '../../register.js';

register({
  tech: 'momentjs',
  name: 'Moment.js',
  type: 'tool',
  dependencies: [
    { type: 'npm', name: 'moment' },
    { type: 'npm', name: 'moment-timezone' },
  ],
});
