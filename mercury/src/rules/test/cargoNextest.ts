import { register } from '../../register.js';

// cargo-nextest's repository configuration, `.config/nextest.toml` at the root of a Cargo workspace (nexte.st/docs/configuration;
// `NextestConfig::CONFIG_PATH` in nextest-runner/src/config/core/imp.rs). A repository can hold several workspaces.
// The program is a cargo subcommand, never a dependency of a Cargo.toml. shortcut: a workflow that only installs it
// (`taiki-e/install-action@nextest`, whose ref or `tool` input names the tool) is not seen here; Daodan's pre-map reads the command.
register({
  tech: 'cargo-nextest',
  name: 'cargo-nextest',
  type: 'test',
  matchFullPath: true,
  files: /(?:^|\/)\.config\/nextest\.toml$/,
  example: '.config/nextest.toml',
});
