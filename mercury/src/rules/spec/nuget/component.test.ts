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

  it('should take a version of blanks for none, and the others without the blanks around them', async () => {
    expect(
      await declared({
        'global.json': '{ "msbuild-sdks": { "Example.Blank": " ", "Example.Testing": " 4.0.2 " } }',
        'App/App.csproj':
          '<Project Sdk="Example.Testing"><Sdk Name="Example.Blank" Version=" " /><Sdk Name="Example.Publish" Version=" 1.0.0 " /></Project>',
      })
    ).toStrictEqual([
      { name: 'Example.Publish', path: 'App/App.csproj', version: '1.0.0', line: 1, ...sdk },
      { name: 'Example.Testing', path: 'App/App.csproj', line: 1, inherited: true, ...sdk },
      { name: 'Example.Testing', path: 'global.json', version: '4.0.2', line: 1, ...sdk },
    ]);
  });

  it('should take no version from a global.json that NuGet cannot read, and accept its byte order mark', async () => {
    const text = '{ "msbuild-sdks": { "Example.Testing": "1.0.0" } }';

    expect(await declared({ 'global.json': text.slice(0, -7) })).toStrictEqual([]);
    expect(await declared({ 'global.json': `\uFEFF${text}` })).toStrictEqual([
      { name: 'Example.Testing', path: 'global.json', version: '1.0.0', line: 1, ...sdk },
    ]);
  });

  it('should survive a global.json that is not one', async () => {
    for (const text of ['', '{', '[]', '{"msbuild-sdks": "1.0"}', '{"msbuild-sdks": {"A": 1}}'])
      expect(
        await declared({ 'global.json': text, 'App/App.csproj': '<Project Sdk="Example.Sdk" />' })
      ).toStrictEqual([]);
  });
});

const net8 = "'$(TargetFramework)' == 'net8.0'";
const net9 = "'$(TargetFramework)' == 'net9.0'";

/** The name, version and condition of each reference in a project whose elements are `rows`. */
async function references(...rows: string[]): Promise<Partial<Declaration>[]> {
  const found = await declared({
    'App/App.csproj': ['<Project>', ...rows, '</Project>'].join('\n'),
  });
  return found.map(({ path: _path, ...item }) => item);
}

/** A condition of this length. */
function long(length: number): string {
  return `'$(Kit)' == '${'k'.repeat(length - 14)}'`;
}

function many(size: number, row: (i: number) => string): string {
  return Array.from({ length: size }, (_, i) => row(i)).join('\n');
}

function inner(i: number): string {
  return `<Version Condition="'$(Kit)' == '${i}'">1.0.${i}</Version>`;
}

describe('package references of a project', () => {
  it('should declare one version for each condition, and choose none', async () => {
    expect(
      await references(
        '<ItemGroup>',
        `  <PackageReference Include="Example.Kit" Version="8.0.1" Condition="${net8}" />`,
        `  <PackageReference Include="Example.Kit" Version="$(KitVersion)" Condition="${net9}" />`,
        '  <PackageReference Include="Example.Plain" Version="1.0.0" Condition="true" />',
        '  <PackageReference Include="Example.Skipped" Version="1.0.0" Condition="\'false\'" />',
        '</ItemGroup>',
        `<ItemGroup Condition="${net8}">`,
        '  <PackageReference Include="Example.Nested" Version="1.0.0" Condition="\'$(CI)\' == \'\'" />',
        '</ItemGroup>'
      )
    ).toStrictEqual([
      { name: 'Example.Kit', version: '8.0.1', target: net8 },
      { name: 'Example.Kit', version: '$(KitVersion)', target: net9 },
      { name: 'Example.Nested', version: '1.0.0', target: `(${net8}) and ('$(CI)' == '')` },
      { name: 'Example.Plain', version: '1.0.0' },
    ]);
  });

  it('should count a condition on the version inside an item as one on the item', async () => {
    const inside = `<Version Condition="${net9}">9.0.0</Version>`;

    expect(
      await references(
        '<ItemGroup>',
        `  <PackageReference Include="Example.Both"><Version Condition="${net8}">8.0.1</Version>${inside}</PackageReference>`,
        `  <PackageReference Include="Example.Default" Version="1.0.0">${inside}</PackageReference>`,
        // MSBuild reads the attribute, then the elements, and the last one whose condition holds wins.
        `  <PackageReference Include="Example.Last" Version="1.0.0">${inside}<Version>2.0.0</Version></PackageReference>`,
        // The package is there whatever the condition of its version: a later version without one holds everywhere.
        `  <PackageReference Include="Example.Later">${inside}</PackageReference>`,
        '  <PackageReference Update="Example.Later" Version="2.0.0" />',
        `  <PackageReference Include="Example.Nested" Condition="'$(CI)' == ''">${inside}</PackageReference>`,
        `  <PackageReference Include="Example.Override" Version="1.0.0"><VersionOverride Condition="${net9}">9.0.0</VersionOverride></PackageReference>`,
        '  <PackageReference Include="Example.Updated" Version="1.0.0" />',
        '</ItemGroup>',
        `<ItemGroup><PackageReference Update="Example.Updated">${inside}</PackageReference></ItemGroup>`
      )
    ).toStrictEqual([
      { name: 'Example.Both', version: '8.0.1', target: net8 },
      { name: 'Example.Both', version: '9.0.0', target: net9 },
      { name: 'Example.Default', version: '1.0.0' },
      { name: 'Example.Default', version: '9.0.0', target: net9 },
      { name: 'Example.Last', version: '2.0.0' },
      { name: 'Example.Later', version: '2.0.0' },
      { name: 'Example.Later', version: '2.0.0', target: net9 },
      { name: 'Example.Nested', target: "'$(CI)' == ''" },
      { name: 'Example.Nested', version: '9.0.0', target: `('$(CI)' == '') and (${net9})` },
      { name: 'Example.Override', version: '1.0.0' },
      { name: 'Example.Override', version: '9.0.0', target: net9 },
      { name: 'Example.Updated', version: '1.0.0' },
      { name: 'Example.Updated', version: '9.0.0', target: net9 },
    ]);
  });

  it('should leave out the spaces around a version, as NuGet does', async () => {
    expect(
      await references(
        '<ItemGroup>',
        '  <PackageReference Include="Example.Attribute" Version=" 1.0.0 " />',
        '  <PackageReference Include="Example.Element"><Version> 1.0.0 </Version></PackageReference>',
        '</ItemGroup>'
      )
    ).toStrictEqual([
      { name: 'Example.Attribute', version: '1.0.0' },
      { name: 'Example.Element', version: '1.0.0' },
    ]);
  });

  it('should give a branch the condition that it writes, and the last one the negation of the others', async () => {
    expect(
      await references(
        '<Choose>',
        `  <When Condition="${net8}"><ItemGroup><PackageReference Include="Example.Kit" Version="8.0.1" /></ItemGroup></When>`,
        '  <When Condition="false"><ItemGroup><PackageReference Include="Example.Kit" Version="1.0.0" /></ItemGroup></When>',
        `  <When Condition="${net9}"><ItemGroup><PackageReference Include="Example.Kit" Version="9.0.0" /></ItemGroup></When>`,
        '  <Otherwise><ItemGroup><PackageReference Include="Example.Kit" Version="10.0.0" /></ItemGroup></Otherwise>',
        '</Choose>'
      )
    ).toStrictEqual([
      { name: 'Example.Kit', version: '8.0.1', target: net8 },
      { name: 'Example.Kit', version: '9.0.0', target: net9 },
      { name: 'Example.Kit', version: '10.0.0', target: `!(${net8}) and !(${net9})` },
    ]);
  });

  it('should read the items in the order of the file, as MSBuild does', async () => {
    expect(
      await references(
        '<ItemGroup>',
        '  <PackageReference Include="Example.First; Example.Second" Version="1.0.0" />',
        '  <PackageReference Include="Example.Updated" Version="1.0.0" />',
        '  <PackageReference Include="Example.Removed" Version="1.0.0" />',
        '  <PackageReference Include="Example.Sometimes" Version="1.0.0" />',
        // NuGet warns of the second reference to one package and keeps the first.
        '  <PackageReference Include="Example.Twice" Version="1.0.0" />',
        '  <PackageReference Include="example.twice" Version="2.0.0" />',
        '  <PackageReference Include="Example.Versionless" />',
        '</ItemGroup>',
        '<ItemGroup>',
        '  <PackageReference Update="example.updated" Version="1.5.0" />',
        '  <PackageReference Update="Example.First" PrivateAssets="all" />',
        `  <PackageReference Update="Example.Versionless" Version="8.0.1" Condition="${net8}" />`,
        // Another file includes it: this one declares no request for it.
        '  <PackageReference Update="Example.Elsewhere" Version="1.0.0" />',
        '  <PackageReference Remove="example.removed" />',
        `  <PackageReference Remove="Example.Sometimes" Condition="${net8}" />`,
        '</ItemGroup>'
      )
    ).toStrictEqual([
      { name: 'Example.First', version: '1.0.0' },
      { name: 'Example.Second', version: '1.0.0' },
      { name: 'Example.Sometimes', version: '1.0.0' },
      { name: 'Example.Twice', version: '1.0.0' },
      { name: 'Example.Updated', version: '1.5.0' },
      { name: 'Example.Versionless', version: '8.0.1', target: net8 },
    ]);
  });

  it('should leave out the condition that Daodan does not read, with the version that it gives', async () => {
    expect(
      await references(
        '<ItemGroup>',
        `  <PackageReference Include="Example.Kept" Version="1.0.0" Condition="${long(512)}" />`,
        `  <PackageReference Include="Example.Long" Version="1.0.0" Condition="${long(513)}" />`,
        // Each package of an item has all its versions: together their conditions are no longer than one can be.
        `  <PackageReference Include="Example.Many" Version="1.0.0">${many(40, inner)}</PackageReference>`,
        '  <PackageReference Include="Example.Updated" Version="1.0.0" />',
        // The version of before would seem to hold everywhere.
        `  <PackageReference Update="Example.Updated" Version="2.0.0" Condition="${long(513)}" />`,
        // An address can hold a credential.
        '  <PackageReference Include="Example.Fed" Version="1.0.0" />',
        `  <PackageReference Update="Example.Fed" Version="2.0.0" Condition="'$(Feed)' == 'https://packages.example.org/'" />`,
        '</ItemGroup>',
        `<ItemGroup Condition="${long(300)}">`,
        `  <PackageReference Include="Example.Nested" Version="1.0.0" Condition="${long(300)}" />`,
        `  <PackageReference Remove="Example.Kept" Condition="${long(300)}" />`,
        '</ItemGroup>'
      )
    ).toStrictEqual([
      { name: 'Example.Fed' },
      { name: 'Example.Kept', version: '1.0.0', target: long(512) },
      { name: 'Example.Long' },
      { name: 'Example.Many' },
      { name: 'Example.Nested' },
      { name: 'Example.Updated' },
    ]);
  });
});

function kit(i: number, condition = 'true'): string {
  return `<PackageReference Include="Example.Kit${i}" Version="1.0.0" Condition="${condition}" />`;
}

function branch(i: number, content = ''): string {
  return `<When Condition="'$(Kit)' == '${i}'"><ItemGroup>${content}</ItemGroup></When>`;
}

describe('a large file of an untrusted repository', () => {
  it.each([
    { about: 'its branches', rows: `<Choose>${many(1000, (i) => branch(i, kit(i)))}</Choose>` },
    {
      about: 'its last branch',
      rows: `<Choose>${many(1000, (i) => branch(i))}<Otherwise><ItemGroup>${many(1000, (i) => kit(i))}</ItemGroup></Otherwise></Choose>`,
    },
    {
      about: 'a group with a long condition',
      rows: `<ItemGroup Condition="'$(Kit)' == '${'k'.repeat(50_000)}'">${many(1000, (i) => kit(i, `'$(CI)' == '${i}'`))}</ItemGroup>`,
    },
    {
      about: 'an item with many names and versions',
      rows: `<ItemGroup><PackageReference Include="${many(1000, (i) => `Example.Kit${i};`)}">${many(1000, inner)}</PackageReference></ItemGroup>`,
    },
  ])('should declare the packages of $about in less text than the file', async ({ rows }) => {
    const found = await references(rows);

    expect(found).toHaveLength(1000);
    expect(JSON.stringify(found).length).toBeLessThan(rows.length);
  });

  it.each<{ about: string; file: string; text: string; last: Partial<Declaration> }>([
    {
      about: 'the updates of a package with many conditions',
      file: 'App.csproj',
      text: `<Project><ItemGroup>${many(40_000, (i) => `<PackageReference Include="Example.Kit" Version="1.0.0" Condition="'$(Kit)' == '${i}'" />`)}${many(40_000, (i) => `<PackageReference Update="Example.Kit" Version="2.0.${i}" />`)}</ItemGroup></Project>`,
      last: { name: 'Example.Kit', version: '2.0.39999', target: "'$(Kit)' == '39999'" },
    },
    {
      about: 'the SDKs of a global.json',
      file: 'global.json',
      text: `{ "msbuild-sdks": {\n${many(100_000, (i) => `"Example.Kit${i}": "1.0.0",`)}\n} }`,
      last: { name: 'Example.Kit99999', version: '1.0.0', line: 100_001, ...sdk },
    },
  ])(
    'should read $about in a time that grows with the file',
    { timeout: 60_000 },
    async ({ file, text, last }) => {
      const found = await declared({ [file]: text });

      expect(found.at(-1)).toStrictEqual({ path: file, ...last });
    }
  );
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

  it('should declare none where the file turns central management off', async () => {
    const off = '<ManagePackageVersionsCentrally>false</ManagePackageVersionsCentrally>';
    const given = { name: 'Example.Analyzer', path: 'Directory.Packages.props', version: '1.0.0' };
    const cases: [settings: string, declarations: object[]][] = [
      ['', [given]],
      [off, []],
      // Another value, or a condition, leaves it to MSBuild.
      [off.replace('>', ` Condition="${net8}">`), [given]],
      [off + off.replace('false', 'true').replace('>', ` Condition="${net8}">`), [given]],
    ];
    for (const [settings, declarations] of cases)
      expect(
        await declared({
          'Directory.Packages.props': `<Project><PropertyGroup>${settings}</PropertyGroup><ItemGroup><GlobalPackageReference Include="Example.Analyzer" Version="1.0.0" /></ItemGroup></Project>`,
        })
      ).toStrictEqual(declarations);
  });
});
