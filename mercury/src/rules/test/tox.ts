import { register } from '../../register.js';

// tox's own configuration files (tox.wiki/en/stable/reference/config.html). shortcut: a [tool.tox] table of
// pyproject.toml or a [tox:tox] section of setup.cfg also configures tox and is not seen, because those files are other
// tools' too; read their contents when a project needs it.
register({
  tech: 'tox',
  name: 'tox',
  type: 'test',
  files: ['tox.ini', 'tox.toml'],
});
