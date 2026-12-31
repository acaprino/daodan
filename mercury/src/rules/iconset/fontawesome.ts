import { register } from '../../register.js';

register({
  tech: 'fontawesome',
  name: 'Font Awesome',
  type: 'iconset',
  dependencies: [
    { type: 'npm', name: '@fortawesome/react-fontawesome' },
    { type: 'npm', name: '@fortawesome/vue-fontawesome' },
    { type: 'npm', name: '@iconify-json/fa6-brands' },
    { type: 'npm', name: '@iconify-json/fa6-regular' },
    { type: 'npm', name: '@iconify-json/fa6-solid' },
    { type: 'npm', name: '@iconify-json/fa' },
    { type: 'maven', name: 'org.webjars.npm:font-awesome' },
    { type: 'npm', name: '@fortawesome/fontawesome-svg-core' },
    { type: 'npm', name: '@fortawesome/free-solid-svg-icons' },
    { type: 'npm', name: 'font-awesome' },
    { type: 'npm', name: '@fortawesome/fontawesome-free' },
    { type: 'npm', name: '@fortawesome/free-brands-svg-icons' },
  ],
});
