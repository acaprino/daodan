import { expect, test } from 'vitest';

import '../../../autoload.js';
import { analyser } from '../../../analyser/index.js';
import { flatten } from '../../../payload/helpers.js';
import { FakeProvider } from '../../../provider/fake.js';

test('recognizes Apache Ant in each module and cites the manifest that declares it', async () => {
  const provider = new FakeProvider({
    paths: {
      '/': ['cassandra/', 'tomcat/'],
      '/cassandra': ['build.xml'],
      '/tomcat': ['build.xml'],
    },
    files: {
      // apache/cassandra at b0226c8ea122c3e5ea8680efb0744d33924fd732
      '/cassandra/build.xml':
        '<project name="apache-cassandra" default="check" xmlns:if="ant:if">' +
        '<target name="check"/><target name="jar"/><import file=".build/build-resolver.xml"/>' +
        '</project>',
      // apache/tomcat at 975b37687cf3985b006ed92aeaca69ae79595147
      '/tomcat/build.xml':
        '<project name="Tomcat 11.0" default="deploy" xmlns:jacoco="antlib:org.jacoco.ant">' +
        '<target name="deploy"/><target name="test"/><jacoco:coverage/>' +
        '</project>',
    },
  });
  const result = flatten(await analyser({ provider }), { merge: true });

  expect(
    result.childs
      .filter((child) => child.techs.has('ant'))
      .map((child) => child.name)
      .sort()
  ).toStrictEqual(['Tomcat 11.0', 'apache-cassandra']);
  expect(
    result.evidence
      .filter(({ tech }) => tech === 'ant')
      .map(({ path }) => path)
      .sort()
  ).toStrictEqual(['/cassandra/build.xml', '/tomcat/build.xml']);
});

test.each([
  ['an imported project with no local targets', '<project><import file="other.xml"/></project>'],
  [
    'Ant default namespace',
    '<project xmlns="antlib:org.apache.tools.ant"><target name="build"/></project>',
  ],
])('recognizes %s in the default build file', async (_label, content) => {
  const provider = new FakeProvider({
    paths: { '/': ['build.xml'] },
    files: { '/build.xml': content },
  });
  const result = flatten(await analyser({ provider }), { merge: true });

  expect(result.techs).toContain('ant');
});

test.each([
  ['an unrelated project', '<project><modelVersion>4.0.0</modelVersion></project>'],
  [
    'an unrelated namespace',
    '<project xmlns="https://example.org"><target name="build"/></project>',
  ],
  [
    'a nested target and a commented target',
    '<project><example><target name="x"/></example><!-- <target name="y"/> --></project>',
  ],
  ['an unnamed target', '<project><target/></project>'],
  ['a document type declaration', '<!DOCTYPE project><project><target name="build"/></project>'],
  ['invalid XML', '<project><target name="build"/>'],
])('ignores %s in build.xml', async (_label, content) => {
  const provider = new FakeProvider({
    paths: { '/': ['build.xml'] },
    files: { '/build.xml': content },
  });
  const result = flatten(await analyser({ provider }), { merge: true });

  expect(result.techs).not.toContain('ant');
});
