/* eslint-disable vitest/no-conditional-expect */
import { describe, expect, it } from 'vitest';

import { analyser } from '../analyser/index.js';
import { matchAllFiles } from '../matchAllFiles.js';
import { FakeProvider } from '../provider/fake.js';
import { registeredRules } from '../register.js';

import '../autoload.js';

describe('all', () => {
  it('should recognize actual filenames, directory markers and repository-root configuration', () => {
    const cases: [string, 'dir' | 'file', string, boolean][] = [
      ['Jenkinsfile', 'file', 'jenkins', true],
      ['Caddyfile', 'file', 'caddy', true],
      ['dev.Caddyfile', 'file', 'caddy', true],
      ['.golangci.yml', 'file', 'golangcilint', true],
      ['bitbucket-pipelines.yml', 'file', 'atlassian.bitbucketpipelines', true],
      ['bitbucket-pipeline.yml', 'file', 'atlassian.bitbucketpipelines', false],
      ['tsconfig.build.test.json', 'file', 'typescript', true],
      ['tsconfigXjson.bak', 'file', 'typescript', false],
      ['loader.mts', 'file', 'typescript', true],
      ['folder.ts', 'dir', 'typescript', false],
      ['cypress.config.js.bak', 'file', 'cypressci', false],
      ['.github/dependabot.yaml', 'file', 'dependabot', true],
      ['notgithub/dependabot.yaml.bak', 'file', 'dependabot', false],
      ['examples/.github/dependabot.yml', 'file', 'dependabot', false],
      ['.config/nextest.toml', 'file', 'cargo-nextest', true],
      ['crates/cli/.config/nextest.toml', 'file', 'cargo-nextest', true],
      ['.config/nextest.toml', 'dir', 'cargo-nextest', false],
      ['nextest.toml', 'file', 'cargo-nextest', false],
      ['config/nextest.toml', 'file', 'cargo-nextest', false],
      ['app.config/nextest.toml', 'file', 'cargo-nextest', false],
      ['.config/nextest.toml.bak', 'file', 'cargo-nextest', false],
      ['.config/nextest/config.toml', 'file', 'cargo-nextest', false],
      ['.storybook', 'dir', 'storybook', true],
      ['.storybook', 'file', 'storybook', false],
      ['_config.yml', 'file', 'github.pages', false],
      ['_config.yaml', 'file', 'github.pages', false],
      ['.golangcit.yml', 'file', 'golangcilint', false],
      ['sonar-project.properties', 'file', 'sonarqube', true],
      ['.sonar-project.properties', 'file', 'sonarqube', false],
      ['regex', 'file', 'jest', false],
      ['main.rs.in', 'file', 'rust', true],
      ['wails.json', 'file', 'wails', true],
      ['wails.json', 'dir', 'wails', false],
      ['poe_tasks.toml', 'file', 'poethepoet', true],
      ['poe.toml', 'file', 'poethepoet', false],
      ['hatch.toml', 'file', 'hatch', true],
      ['hatchling.toml', 'file', 'hatch', false],
      ['pdm.lock', 'file', 'pdm', true],
      ['pdm.toml', 'file', 'pdm', false],
      ['Pipfile', 'file', 'pipenv', true],
      ['Pipfile.lock', 'file', 'pipenv', true],
      ['Pipfile.bak', 'file', 'pipenv', false],
      ['.foreman', 'file', 'foreman-procfile', true],
      ['.foreman.bak', 'file', 'foreman-procfile', false],
      ['.overmind.env', 'file', 'overmind', true],
      ['.overmind', 'file', 'overmind', false],
      ['.build.yml', 'file', 'sourcehut', true],
      ['examples/.build.yml', 'file', 'sourcehut', false],
      ['.builds', 'dir', 'sourcehut', true],
      ['examples/.builds', 'dir', 'sourcehut', false],
      ['.build', 'dir', 'sourcehut', false],
      ['.devcontainer/devcontainer.json', 'file', 'devcontainers', true],
      ['web/.devcontainer/api/devcontainer.json', 'file', 'devcontainers', true],
      ['.devcontainer.json', 'file', 'devcontainers', true],
      ['devcontainer.json', 'file', 'devcontainers', false],
      ['.devcontainer/a/b/devcontainer.json', 'file', 'devcontainers', false],
      ['.devcontainer/devcontainer-lock.json', 'file', 'devcontainers', false],
      ['my.devcontainer.json', 'file', 'devcontainers', false],
      ['.devcontainer/.devcontainer.json', 'file', 'devcontainers', false],
      ['.renovaterc', 'file', 'renovate', true],
      ['.renovaterc.jsonc', 'file', 'renovate', true],
      ['.renovaterc.json5', 'file', 'renovate', true],
      ['renovate.json', 'file', 'renovate', true],
      ['.gitlab/renovate.jsonc', 'file', 'renovate', true],
      ['renovate.yaml', 'file', 'renovate', false],
      ['my-renovate.json', 'file', 'renovate', false],
      ['renovaterc.json', 'file', 'renovate', false],
    ];
    for (const [relative, type, tech, expected] of cases) {
      const name = relative.split('/').pop()!;
      const found = [...matchAllFiles([{ fp: '/repo/' + relative, name, type }], '/repo').keys()];

      expect(found.includes(tech as (typeof found)[number]), relative).toBe(expected);
    }
  });

  // The registry writes a directory marker without the slash that the rules use for a directory.
  it.each([
    ['.builds', 'sourcehut'],
    ['.circleci', 'circleci'],
    ['.github', 'github'],
    ['.lego', 'goacmelego'],
    ['.jekyll-cache', 'jekyll'],
    ['.jenkins', 'jenkins'],
    ['.meteor', 'meteorjs'],
    ['.nango', 'nango'],
    ['.sonarlint', 'sonarlint'],
    ['.storybook', 'storybook'],
    ['.teamcity', 'teamcity'],
    ['.terraform', 'terraform'],
    ['.vercel', 'vercel'],
    ['.vitepress', 'vitepress'],
    ['.vuepress', 'vuepress'],
  ] as const)(
    'should recognize the directory %s as %s and not a file of that name',
    (name, tech) => {
      const found = (type: 'dir' | 'file'): string[] => [
        ...matchAllFiles([{ fp: '/repo/' + name, name, type }], '/repo').keys(),
      ];

      expect(found('dir')).toContain(tech);
      expect(found('file')).not.toContain(tech);
    }
  );

  it('should not list multiple times the same files', () => {
    const files = new Set<string>();
    for (const rule of registeredRules) {
      if (!rule.files) {
        continue;
      }
      if (rule.files instanceof RegExp) {
        const str = rule.files.toString();
        if (files.has(str)) {
          expect(rule.files).toBe(false);

          continue;
        }

        files.add(str);
        continue;
      }

      for (const file of rule.files) {
        if (files.has(file)) {
          expect(file).toBe(false);

          continue;
        }

        files.add(file);
      }
    }
  });

  it('should not match case insensitive', async () => {
    const res = await analyser({
      provider: new FakeProvider({
        paths: {
          '/': ['oPenApi.yaml'],
        },
        files: {
          '/oPenApi.yaml': '',
        },
      }),
    });

    expect(res.toJson('').techs).toStrictEqual([]);
  });
});
