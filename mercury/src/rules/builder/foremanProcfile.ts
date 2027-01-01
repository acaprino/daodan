import { register } from '../../register.js';

// Procfile process manager (`ddollar/foreman`), kept distinct from The Foreman (`theforeman.org`).
register({
  tech: 'foreman-procfile',
  name: 'Foreman (Procfile)',
  type: 'builder',
  files: ['.foreman'],
  dependencies: [{ type: 'ruby', name: 'foreman' }],
});
