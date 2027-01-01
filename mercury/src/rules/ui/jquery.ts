import { register } from '../../register.js';

register({
  tech: 'jquery',
  name: 'jQuery',
  type: 'ui',
  dependencies: [
    { type: 'npm', name: 'jquery' },
    { type: 'maven', name: 'org.webjars:jquery' },
    { type: 'php', name: 'components/jquery' },
  ],
});
