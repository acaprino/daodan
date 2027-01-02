import managers from './managers.json' with { type: 'json' };

import type { FileSelector } from './types/rule.js';

// Mercury's file dictionary. A filename is a candidate for a parser, never a package or a
// technology declaration. Only filenames and paths (not file contents) are matched as expressions.
const yaml = (name: string): string[] => [name + '.yaml', name + '.yml'];
// pip fixes no name for a requirements file: these are the names of the `pip_requirements` manager, and the Python
// reader opens the same ones.
export const requirementsName = /(?:^|\/)[\w-]*requirements(?:[-._]\w+)?\.(?:txt|pip)$/;
// The names Renovate looks for its configuration under (`configFileNames` in its lib/config/app-strings.ts), at the root
// and in the folder of a platform. `package.json`, which holds it under a key, tells nothing by its name. The rule that
// recognizes Renovate has the same list.
export const renovateConfig = [
  '.renovaterc',
  '.renovaterc.json',
  '.renovaterc.jsonc',
  '.renovaterc.json5',
  'renovate.json',
  'renovate.jsonc',
  'renovate.json5',
];
const gitlab = yaml('.gitlab-ci');
// Docker takes any name that a build gives it: these are the names of the `dockerfile` manager, and the reader of
// Dockerfiles opens the same ones.
export const dockerfileNames = [
  /(?:^|\/)(?:docker|container)file(?![^/]*\.dockerignore$)[^/]*$/i,
  /\.(?:docker|container)file$/i,
];
const selectors: Partial<Record<keyof typeof managers, FileSelector[]>> = {
  ansible: [/(?:^|\/)tasks\/[^/]+\.ya?ml$/],
  'ansible-galaxy': ['galaxy', 'requirements', 'galaxy.ansible', 'requirements.ansible'].flatMap(
    (name) => yaml(name)
  ),
  ant: ['build.xml'],
  apm: yaml('apm'),
  asdf: ['.tool-versions'],
  'azure-pipelines': [/(?:^|\/)(?:\.azuredevops\/.+|\.?azure-pipelines[^/]*)\.ya?ml$/],
  batect: [...yaml('batect'), ...yaml('batect-bundle')],
  'batect-wrapper': ['batect'],
  bazel: ['WORKSPACE', 'WORKSPACE.bazel', 'WORKSPACE.bzlmod', /\.(?:bzl|WORKSPACE\.bazel)$/],
  'bazel-module': ['MODULE.bazel', /\.MODULE\.bazel$/],
  bazelisk: ['.bazelversion'],
  bicep: [/\.bicep$/],
  'bitbucket-pipelines': yaml('bitbucket-pipelines'),
  bitrise: yaml('bitrise'),
  buildkite: [...yaml('buildkite'), /(?:^|\/)\.buildkite\/.+\.ya?ml$/],
  buildpacks: ['project.toml'],
  bun: ['bun.lock', 'bun.lockb', 'package.json'],
  'bun-version': ['.bun-version'],
  bundler: ['Gemfile', 'Gemfile.lock'],
  cake: [/\.cake$/],
  cargo: ['Cargo.toml', 'Cargo.lock'],
  circleci: [/(?:^|\/)\.circleci\/.+\.ya?ml$/],
  cloudbuild: yaml('cloudbuild'),
  cocoapods: ['Podfile', 'Podfile.lock'],
  composer: [/(?:^|\/)[\w-]*composer\.json$/, 'composer.lock'],
  conan: ['conanfile.txt', 'conanfile.py', 'conan.lock'],
  copier: [/(?:^|\/)\.copier-answers(?:\.[^/]+)?\.ya?ml$/],
  cpanfile: ['cpanfile'],
  crow: [...yaml('.crow'), /(?:^|\/)\.crow\/.+\.ya?ml$/],
  deno: ['deno.json', 'deno.jsonc', 'deno.lock'],
  'deps-edn': ['deps.edn', 'bb.edn'],
  devbox: ['devbox.json'],
  devcontainer: ['.devcontainer.json', /(?:^|\/)\.devcontainer\/(?:[^/]+\/)?devcontainer\.json$/],
  'docker-compose': [/(?:^|\/)(?:docker-)?compose[^/]*\.ya?ml$/],
  dockerfile: dockerfileNames,
  droneci: yaml('.drone'),
  fleet: yaml('fleet'),
  flux: yaml('gotk-components'),
  fvm: ['.fvmrc', '.fvm/fvm_config.json'],
  gemspec: [/\.gemspec$/],
  'git-submodules': ['.gitmodules'],
  'github-actions': [
    ...yaml('action'),
    /(?:^|\/)(?:workflow-templates|\.(?:github|forgejo|gitea)\/(?:actions|workflows))\/.+\.ya?ml$/,
  ],
  gitlabci: gitlab,
  'gitlabci-include': gitlab,
  gleam: ['gleam.toml'],
  gomod: ['go.mod', 'go.work'],
  gradle: [
    'gradle.properties',
    'versions.props',
    'versions.lock',
    /\.(?:gradle(?:\.kts)?|versions\.toml)$/,
    /(?:^|\/)(?:gradle\/.+\.toml|buildSrc\/.+\.kt)$/,
  ],
  'gradle-wrapper': ['gradle/wrapper/gradle-wrapper.properties'],
  'haskell-cabal': [/\.cabal$/],
  'helm-requirements': yaml('requirements'),
  'helm-values': yaml('values'),
  helmfile: [/(?:^|\/)(?:helmfile|helmfile\.d\/.+)\.ya?ml(?:\.gotmpl)?$/],
  helmv3: yaml('Chart'),
  hermit: ['bin/hermit'],
  'homeassistant-manifest': ['manifest.json'],
  homebrew: [/^Formula\/(?:[^/]+\/)?[^/]+\.rb$/],
  html: [/\.html?$/],
  jenkins: ['plugins.txt', ...yaml('plugins'), 'Jenkinsfile'],
  'jsonnet-bundler': ['jsonnetfile.json'],
  julia: ['JuliaProject.toml', 'Project.toml'],
  'kotlin-script': [/\.main\.kts$/],
  kustomize: yaml('kustomization'),
  leiningen: ['project.clj'],
  maven: ['pom.xml', 'pom.template.xml', '.mvn/extensions.xml', /\.pom\.xml$/],
  'maven-wrapper': ['.mvn/wrapper/maven-wrapper.properties', 'mvnw', 'mvnw.cmd'],
  meteor: ['package.js'],
  mint: ['Mintfile'],
  mise: [
    /(?:^|\/)(?:\.?mise|\.rtx|\.?mise\/config)(?:\.[^/]+)?\.toml$/,
    /(?:^|\/)\.config\/mise\/conf\.d\/[^/]+\.toml$/,
  ],
  mix: ['mix.exs', 'mix.lock'],
  nix: ['flake.nix'],
  nodenv: ['.node-version'],
  npm: [
    'package.json',
    'pnpm-workspace.yaml',
    '.yarnrc.yml',
    'package-lock.json',
    'npm-shrinkwrap.json',
    'pnpm-lock.yaml',
    'yarn.lock',
  ],
  nuget: [
    'dotnet-tools.json',
    'global.json',
    'packages.lock.json',
    /\.(?:(?:cs|fs|vb|sql)proj|props|targets)$/,
  ],
  nvm: ['.nvmrc'],
  osgi: [/(?:^|\/)src\/main\/features\/.+\.json$/],
  paket: ['paket.dependencies'],
  pep621: ['pyproject.toml'],
  pip_requirements: [requirementsName],
  pip_setup: ['setup.py'],
  pipenv: ['Pipfile', 'Pipfile.lock'],
  pixi: ['pixi.toml', 'pyproject.toml'],
  poetry: ['pyproject.toml', 'poetry.lock'],
  'pre-commit': yaml('.pre-commit-config'),
  proto: ['.prototools'],
  pub: [...yaml('pubspec'), 'pubspec.lock'],
  puppet: ['Puppetfile'],
  pyenv: ['.python-version'],
  quadlet: [/\.(?:container|image|volume)$/],
  'renovate-config': renovateConfig,
  'ruby-version': ['.ruby-version'],
  'runtime-version': ['runtime.txt'],
  'rust-toolchain': ['rust-toolchain', 'rust-toolchain.toml'],
  sbt: [/\.sbt$/, /(?:^|\/)project\/[^/]+\.scala$/, 'project/build.properties', 'repositories'],
  scalafmt: ['.scalafmt.conf'],
  'setup-cfg': ['setup.cfg'],
  smithy: ['smithy-build.json'],
  swift: ['Package.swift', 'Package.resolved'],
  terraform: [/\.(?:tf|tofu)$/],
  'terraform-version': ['.terraform-version'],
  terragrunt: ['terragrunt.hcl'],
  'terragrunt-version': ['.terragrunt-version'],
  'tflint-plugin': ['.tflint.hcl'],
  travis: yaml('.travis'),
  typst: [/\.typ$/],
  unity3d: ['ProjectSettings/ProjectVersion.txt'],
  velaci: yaml('.vela'),
  vendir: yaml('vendir'),
  woodpecker: [...yaml('.woodpecker'), /(?:^|\/)\.woodpecker\/.+\.ya?ml$/],
  xcodegen: ['project.yml'],
};

export const managerCatalogue = Object.entries(managers).map(([id, entry]) => {
  const files = selectors[id as keyof typeof managers] ?? [];
  if (entry.automatic !== files.length > 0) throw new Error('Review file selectors for ' + id);
  return { id, ...entry, files };
});

const names = new Map<string, string[]>();
const patterns: [RegExp, string][] = [];
for (const { id, files } of managerCatalogue) {
  for (const file of files) {
    if (typeof file === 'string') names.set(file, [...(names.get(file) ?? []), id]);
    else patterns.push([file, id]);
  }
}

export const managerInputs: FileSelector[] = [
  ...names.keys(),
  ...patterns.map(([pattern]) => pattern),
  '.devcontainer/',
  '.azuredevops/',
  '.crow/',
  '.config/',
  '.woodpecker/',
  '.mvn/',
  '.mise/',
  '.gitea/',
  '.forgejo/',
  '.circleci/',
];

export function managersFor(file: string): string[] {
  const matches = new Set<string>();
  const parts = file.split('/');
  for (const suffix of [parts.slice(-1), parts.slice(-2), parts.slice(-3)]) {
    for (const id of names.get(suffix.join('/')) ?? []) matches.add(id);
  }
  for (const [pattern, id] of patterns) if (pattern.test(file)) matches.add(id);
  return [...matches].sort();
}
