import { register } from '../../register.js';

// The Python reader checks the package source. A URL mention is not a registry selection.
register({
  tech: 'pypi',
  name: 'PyPI',
  type: 'saas',
});
