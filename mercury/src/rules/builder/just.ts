import { register } from '../../register.js';

// just looks for justfile or .justfile in any case (just.systems/man/en/quick-start.html; src/search.rs at 1.59.0
// compares with eq_ignore_ascii_case). A module or imported file (*.just) is read only from a root justfile.
register({
  tech: 'just',
  name: 'just',
  type: 'builder',
  files: /^\.?justfile$/i,
  example: 'justfile',
});
