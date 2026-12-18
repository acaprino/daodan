import { register } from '../../register.js';

// Every directory of a Meson project holds a meson.build (mesonbuild.com/Running-Meson.html, mesonbuild.com/Syntax.html).
// Its option file, meson.options or meson_options.txt, always sits beside one, and build.ninja is Ninja's, which Meson
// and other generators write.
register({
  tech: 'meson',
  name: 'Meson',
  type: 'builder',
  files: ['meson.build'],
});
