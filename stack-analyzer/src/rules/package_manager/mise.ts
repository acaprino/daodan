import { register } from '../../register.js';

// The project configuration files of mise (mise.jdx.dev/configuration.html). .tool-versions is asdf's format, which mise
// also reads: alone it names asdf. shortcut: the configurations under a folder (mise/config.toml, .mise/config.toml,
// .config/mise/config.toml) are not seen, because config.toml is many tools' name; match their path when one is needed.
register({
  tech: 'mise',
  name: 'mise',
  type: 'package_manager',
  files: ['mise.toml', '.mise.toml'],
});
