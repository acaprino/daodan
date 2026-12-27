import { register } from '../../register.js';

register({
  tech: 'npm-run-all',
  name: 'npm-run-all',
  type: 'builder',
  dependencies: [
    { type: 'npm', name: 'npm-run-all' },
    { type: 'npm', name: 'npm-run-all2' },
  ],
});
