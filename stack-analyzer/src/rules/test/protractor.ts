import { register } from '../../register.js';

register({
  tech: 'protractor',
  name: 'Protractor',
  type: 'test',
  dependencies: [{ type: 'npm', name: 'protractor' }],
});
