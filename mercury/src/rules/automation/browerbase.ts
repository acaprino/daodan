import { register } from '../../register.js';

register({
  tech: 'browerbase',
  name: 'Browserbase',
  type: 'automation',
  dependencies: [
    { type: 'npm', name: '@browserbasehq/sdk' },
    { type: 'python', name: 'browserbase' },
  ],
});
