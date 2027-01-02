import path from 'node:path';

import { describe, expect, it } from 'vitest';

import { analyser } from '../../../analyser/index.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';
import '../../../autoload.js';

import type { AnalyserJson, Declaration } from '../../../types/index.js';

async function scan(files: Record<string, string>): Promise<AnalyserJson> {
  const folders = new Map<string, Set<string>>();
  for (const file of Object.keys(files)) {
    let folder = '/';
    const parts = file.split('/');
    for (const [index, part] of parts.entries()) {
      const entries = folders.get(folder) ?? new Set<string>();
      entries.add(index === parts.length - 1 ? part : `${part}/`);
      folders.set(folder, entries);
      folder = path.posix.join(folder, part);
    }
  }
  const provider = new FakeProvider({
    paths: Object.fromEntries([...folders].map(([name, entries]) => [name, [...entries]])),
    files: Object.fromEntries(Object.entries(files).map(([name, text]) => ['/' + name, text])),
  });
  return flatten(await analyser({ provider }), { merge: true }).toJson('/', true);
}

/** The NuGet declarations in the order of their files and lines, without the two fields that never change. */
async function declared(files: Record<string, string>): Promise<Partial<Declaration>[]> {
  const { declarations = [] } = await scan(files);
  return declarations
    .filter((item) => item.type === 'nuget')
    .map(({ type: _type, source: _source, ...item }) => item)
    .sort(
      (a, b) =>
        a.path.localeCompare(b.path) ||
        (a.line ?? 0) - (b.line ?? 0) ||
        a.name.localeCompare(b.name)
    );
}

const sdk = { group: 'msbuild-sdks' };

describe('project SDKs of MSBuild', () => {
  it('should declare an SDK with a version at its own line, apart from the package references', async () => {
    expect(
      await declared({
        'App/App.csproj': [
          '<Project Sdk="Microsoft.NET.Sdk">',
          '',
          '  <Sdk Name="Example.Publish" Version="10.0.15-nightly.42.2" />',
          '',
          '  <ItemGroup><PackageReference Include="Example.Library" Version="1.2.3" /></ItemGroup>',
          '</Project>',
        ].join('\n'),
      })
    ).toStrictEqual([
      { name: 'Example.Library', path: 'App/App.csproj', version: '1.2.3' },
      {
        name: 'Example.Publish',
        path: 'App/App.csproj',
        version: '10.0.15-nightly.42.2',
        line: 3,
        ...sdk,
      },
    ]);
  });

  it('should read the three forms of a reference, in projects with no package of their own', async () => {
    expect(
      await declared({
        'Pack/Pack.csproj': '<Project Sdk="Example.NoTargets/3.5.6" />',
        'Many/Many.fsproj':
          '<Project Sdk="Microsoft.NET.Sdk; Example.First / 1.0.0 ;Example.Second/2.0.0-rc.1" />',
        'Explicit/Explicit.vbproj': [
          '<Project>',
          '  <Import Project="Sdk.props" Sdk="Example.Explicit" Version="4.0.0" />',
          '  <ImportGroup>',
          '    <Import Project="Sdk.props" Sdk="Example.Grouped" Version="5.0.0" />',
          '  </ImportGroup>',
          '  <Import Project="Sdk.targets" Sdk="Example.Explicit" Version="4.0.0" />',
          '</Project>',
        ].join('\n'),
      })
    ).toStrictEqual([
      {
        name: 'Example.Explicit',
        path: 'Explicit/Explicit.vbproj',
        version: '4.0.0',
        line: 2,
        ...sdk,
      },
      {
        name: 'Example.Grouped',
        path: 'Explicit/Explicit.vbproj',
        version: '5.0.0',
        line: 4,
        ...sdk,
      },
      { name: 'Example.First', path: 'Many/Many.fsproj', version: '1.0.0', line: 1, ...sdk },
      { name: 'Example.Second', path: 'Many/Many.fsproj', version: '2.0.0-rc.1', line: 1, ...sdk },
      { name: 'Example.NoTargets', path: 'Pack/Pack.csproj', version: '3.5.6', line: 1, ...sdk },
    ]);
  });

  it('should leave to the .NET SDK a reference that no version makes a NuGet package', async () => {
    const files = {
      'Web/Web.csproj': '<Project Sdk="Microsoft.NET.Sdk.Web" />',
      // A floor for the SDK that carries it: NuGet's resolver reads the version only.
      'Floor/Floor.csproj':
        '<Project Sdk="Microsoft.NET.Sdk/min=8.0.100"><Sdk Name="Example.Floor" MinimumVersion="1.0.0" /></Project>',
      'Computed/Computed.csproj': '<Project Sdk="$(OwnSdk)/1.0.0" />',
    };

    expect(await declared(files)).toStrictEqual([]);

    const { techs } = await scan(files);

    expect(techs).toContain('dotnet');
  });

  it('should take a version from the nearest global.json alone, and keep the entry no project uses', async () => {
    expect(
      await declared({
        'global.json': [
          '{',
          '  // The SDKs of the repository',
          '  "sdk": { "version": "10.0.100" },',
          '  "msbuild-sdks": {',
          '    "Example.Testing": "4.0.2",',
          '    "Example.Unused": "3.0.44",',
          '  },',
          '}',
        ].join('\n'),
        'quality/Unit/Unit.csproj': '<Project Sdk="example.testing" />',
        'quality/Own/Own.csproj': '<Project Sdk="Example.Testing/5.0.0" />',
        // The nearest file answers, also when it has no such entry.
        'samples/global.json': '{ "msbuild-sdks": { "Example.Other": "1.0.0" } }',
        'samples/One/One.csproj': '<Project Sdk="Example.Testing" />',
      })
    ).toStrictEqual([
      { name: 'Example.Testing', path: 'global.json', version: '4.0.2', line: 5, ...sdk },
      { name: 'Example.Unused', path: 'global.json', version: '3.0.44', line: 6, ...sdk },
      {
        name: 'Example.Testing',
        path: 'quality/Own/Own.csproj',
        version: '5.0.0',
        line: 1,
        ...sdk,
      },
      {
        name: 'example.testing',
        path: 'quality/Unit/Unit.csproj',
        line: 1,
        inherited: true,
        ...sdk,
      },
      { name: 'Example.Other', path: 'samples/global.json', version: '1.0.0', line: 1, ...sdk },
    ]);
  });

  it('should keep a reference whose condition or version only MSBuild evaluates, with what the file writes', async () => {
    expect(
      await declared({
        'App/App.csproj': [
          '<Project>',
          '  <Import Project="Sdk.props" Sdk="Example.Never" Version="1.0.0" Condition="false" />',
          '  <ImportGroup Condition="\'false\'"><Import Project="Sdk.props" Sdk="Example.Skipped" Version="1.0.0" /></ImportGroup>',
          '  <Import Project="Sdk.props" Sdk="Example.Maybe" Version="1.0.0" Condition="\'$(OS)\' == \'Windows_NT\'" />',
          "  <ImportGroup Condition=\"'$(CI)' == 'true'\">",
          '    <Import Project="Sdk.props" Sdk="Example.Nested" Version="$(NestedVersion)" Condition="\'$(Pack)\' != \'\'" />',
          '  </ImportGroup>',
          // MSBuild gives no condition to this element: its implicit imports are always there.
          '  <Sdk Name="Example.Always" Version="2.0.0" Condition="false" />',
          '</Project>',
        ].join('\n'),
      })
    ).toStrictEqual([
      {
        name: 'Example.Maybe',
        path: 'App/App.csproj',
        version: '1.0.0',
        line: 4,
        target: "'$(OS)' == 'Windows_NT'",
        ...sdk,
      },
      {
        name: 'Example.Nested',
        path: 'App/App.csproj',
        version: '$(NestedVersion)',
        line: 6,
        target: "('$(CI)' == 'true') and ('$(Pack)' != '')",
        ...sdk,
      },
      { name: 'Example.Always', path: 'App/App.csproj', version: '2.0.0', line: 8, ...sdk },
    ]);
  });

  it('should keep apart an SDK and a package with one name, and a project that declares nothing', async () => {
    const files = {
      'App/App.csproj':
        '<Project Sdk="Example.Tool/1.0.0"><ItemGroup><PackageReference Include="Example.Tool" Version="1.0.0" /></ItemGroup></Project>',
      'Empty/Empty.csproj': '<Project Sdk="Microsoft.NET.Sdk" />',
      'Loose/Loose.csproj':
        '<Project><Target Name="Show"><Message Text="Sdk" /></Target><ItemGroup><Sdk Name="Example.Item" Version="1.0.0" /></ItemGroup></Project>',
    };

    expect(await declared(files)).toStrictEqual([
      { name: 'Example.Tool', path: 'App/App.csproj', version: '1.0.0' },
      { name: 'Example.Tool', path: 'App/App.csproj', version: '1.0.0', line: 1, ...sdk },
    ]);

    // The list of the packages a project references stays without its SDKs.
    const { dependencies } = await scan(files);

    expect(dependencies).toStrictEqual([['nuget', 'Example.Tool', '1.0.0']]);
  });

  it('should survive a global.json that is not one', async () => {
    for (const text of ['', '{', '[]', '{"msbuild-sdks": "1.0"}', '{"msbuild-sdks": {"A": 1}}'])
      expect(
        await declared({ 'global.json': text, 'App/App.csproj': '<Project Sdk="Example.Sdk" />' })
      ).toStrictEqual([]);
  });
});

describe('global package references', () => {
  it('should declare the packages central management adds to every project, in the file that states them', async () => {
    const result = await scan({
      'Directory.Packages.props': [
        '<Project>',
        '  <ItemGroup>',
        '    <PackageVersion Include="Example.Central" Version="1.0.0" />',
        '    <GlobalPackageReference Include="Example.Analyzer" Version="$(AnalyzerVersion)" />',
        '    <GlobalPackageReference Include="xunit" Version="2.9.0" Condition="false" />',
        '  </ItemGroup>',
        '</Project>',
      ].join('\n'),
      'App/App.csproj': '<Project Sdk="Microsoft.NET.Sdk" />',
    });

    expect(result.declarations).toStrictEqual([
      {
        type: 'nuget',
        name: 'Example.Analyzer',
        path: 'Directory.Packages.props',
        version: '$(AnalyzerVersion)',
        source: 'stack-analyser',
      },
    ]);
    expect(result.techs).not.toContain('xunit');
  });
});
