/* eslint-disable vitest/no-conditional-expect */
import fs from 'node:fs';
import path from 'node:path';

import { describe, expect, it } from 'vitest';

import { dependencies, rawList } from '../loader.js';
import { registeredRules } from '../register.js';
import { PLATFORM_PACKAGE } from './spec/php/component.js';
import '../autoload.js';

const RULES_DIR = import.meta.dirname;

// These published adapters and starters explicitly name both technologies. Keep the exception on
// the complete coordinate so other packages from the same publisher still have to be unambiguous.
const integrations: Record<string, string[]> = {
  'golang:github.com/getsentry/sentry-go/otel': ['opentelemetry', 'sentry'],
  'golang:go.opentelemetry.io/otel/exporters/zipkin': ['opentelemetry', 'zipkin'],
  // Bootstrap components for React and Angular need Bootstrap's CSS.
  'npm:@ng-bootstrap/ng-bootstrap': ['bootstrap', 'ng-bootstrap'],
  'npm:@netlify/plugin-nextjs': ['netlify', 'nextjs'],
  // Mongoose is a technology of its own and works only with MongoDB.
  'npm:mongoose': ['mongodb', 'mongoose'],
  'npm:react-bootstrap': ['bootstrap', 'react-bootstrap'],
  'npm:reactstrap': ['bootstrap', 'reactstrap'],
  // https://pypi.org/pypi/mkdocs-material/json lists MkDocs under requires_dist.
  'python:mkdocs-material': ['mkdocs', 'mkdocs-material'],
  // Sign-in with Okta runs against an Okta organisation.
  'php:socialiteproviders/okta': ['okta', 'okta.oauth'],
  // Every artifact of the group io.quarkus is also quarkus.
  'maven:io.quarkus:quarkus-apicurio-registry-avro': ['avro', 'quarkus'],
  'maven:io.quarkus:quarkus-hibernate-orm': ['hibernate', 'quarkus'],
  'maven:io.quarkus:quarkus-hibernate-orm-panache': ['hibernate', 'panache', 'quarkus'],
  'maven:io.quarkus:quarkus-hibernate-orm-panache-kotlin': ['hibernate', 'panache', 'quarkus'],
  'maven:io.quarkus:quarkus-hibernate-reactive-panache': [
    'hibernate-reactive',
    'panache',
    'quarkus',
  ],
  'maven:io.quarkus:quarkus-junit': ['junit-jupiter', 'quarkus'],
  'maven:io.quarkus:quarkus-junit-mockito': ['mockito', 'quarkus'],
  'maven:io.quarkus:quarkus-junit5': ['junit-jupiter', 'quarkus'],
  'maven:io.quarkus:quarkus-messaging-kafka': ['quarkus', 'smallrye-reactive-messaging'],
  'maven:io.quarkus:quarkus-mongodb-panache': ['panache', 'quarkus'],
  'maven:io.quarkus:quarkus-rest': ['quarkus', 'quarkus-rest'],
  'maven:io.quarkus:quarkus-rest-jackson': ['quarkus', 'quarkus-rest'],
  'maven:io.quarkus:quarkus-rest-qute': ['quarkus', 'quarkus-rest', 'qute'],
  'maven:io.quarkus:quarkus-websockets-next': ['quarkus', 'quarkus-websockets-next'],
  // The JUnit Jupiter support of another project brings JUnit Jupiter with it.
  'maven:io.micronaut.test:micronaut-test-junit5': ['junit-jupiter', 'micronaut'],
  'maven:org.jetbrains.kotlin:kotlin-test-junit': ['junit', 'kotlin-test'],
  'maven:org.jetbrains.kotlin:kotlin-test-junit5': ['junit-jupiter', 'kotlin-test'],
  'maven:org.jetbrains.kotlin:kotlin-test-testng': ['kotlin-test', 'testng'],
  'maven:org.mockito:mockito-junit-jupiter': ['junit-jupiter', 'mockito'],
  'maven:org.testcontainers:junit-jupiter': ['junit-jupiter', 'testcontainers'],
  'maven:org.testcontainers:testcontainers-junit-jupiter': ['junit-jupiter', 'testcontainers'],
  // spring-boot-starter-test holds Mockito, and every Spring Boot 4 test starter depends on it.
  'maven:org.springframework.boot:spring-boot-starter-test': ['mockito', 'spring-boot'],
  // A starter that brings the driver of one server gives that server as well.
  'maven:org.springframework.boot:spring-boot-starter-amqp': [
    'rabbitmq',
    'spring-amqp',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-cassandra': [
    'apache_cassandra',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-cassandra-reactive': [
    'apache_cassandra',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-couchbase': ['couchbase', 'spring-boot'],
  'maven:org.springframework.boot:spring-boot-starter-data-couchbase-reactive': [
    'couchbase',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-elasticsearch': [
    'elasticsearch',
    'spring-boot',
    'spring-data-elasticsearch',
  ],
  // "Starter for using Spring Data JPA with Hibernate".
  'maven:org.springframework.boot:spring-boot-starter-data-jpa': [
    'hibernate',
    'spring-boot',
    'spring-data-jpa',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-mongodb': [
    'mongodb',
    'spring-boot',
    'spring-data-mongodb',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-mongodb-reactive': [
    'mongodb',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-neo4j': ['neo4j', 'spring-boot'],
  'maven:org.springframework.boot:spring-boot-starter-data-redis': [
    'redis',
    'spring-boot',
    'spring-data-redis',
  ],
  'maven:org.springframework.boot:spring-boot-starter-data-redis-reactive': [
    'redis',
    'spring-boot',
  ],
  'maven:org.springframework.boot:spring-boot-starter-security': ['spring-boot', 'spring-security'],
  'maven:org.springframework.boot:spring-boot-starter-thymeleaf': ['spring-boot', 'thymeleaf'],
  'maven:org.springframework.boot:spring-boot-starter-web': ['spring-boot', 'spring-mvc'],
  'maven:org.springframework.boot:spring-boot-starter-webflux': ['spring-boot', 'spring-webflux'],
  'maven:org.springframework.boot:spring-boot-starter-webmvc': ['spring-boot', 'spring-mvc'],
  'nuget:Aspire.Azure.AI.OpenAI': ['azure.openai', 'dotnet-aspire'],
  'nuget:Aspire.Hosting.Azure.AppContainers': ['azure.containerapps', 'dotnet-aspire'],
  'nuget:Aspire.Hosting.PostgreSQL': ['dotnet-aspire', 'postgresql'],
  'nuget:Aspire.Hosting.RabbitMQ': ['dotnet-aspire', 'rabbitmq'],
  'nuget:Aspire.Hosting.Redis': ['dotnet-aspire', 'redis'],
  'nuget:Aspire.Hosting.SqlServer': ['dotnet-aspire', 'microsoft-sql-server'],
  'nuget:Aspire.Hosting.Yarp': ['dotnet-aspire', 'yarp'],
  'nuget:Aspire.Npgsql': ['dotnet-aspire', 'postgresql'],
  'nuget:Aspire.Npgsql.EntityFrameworkCore.PostgreSQL': [
    'dotnet-aspire',
    'entity-framework-core',
    'postgresql',
  ],
  'nuget:Aspire.RabbitMQ.Client': ['dotnet-aspire', 'rabbitmq'],
  'nuget:Aspire.StackExchange.Redis': ['dotnet-aspire', 'redis'],
  'nuget:Microsoft.AspNetCore.Components.Web': ['aspnetcore', 'blazor'],
  'nuget:Microsoft.AspNetCore.Components.WebAssembly': ['aspnetcore', 'blazor'],
  'nuget:Microsoft.EntityFrameworkCore.Sqlite': ['entity-framework-core', 'sqlite'],
  'nuget:Microsoft.EntityFrameworkCore.SqlServer': [
    'entity-framework-core',
    'microsoft-sql-server',
  ],
  'nuget:MudBlazor': ['blazor', 'mudblazor'],
  'nuget:Npgsql.EntityFrameworkCore.PostgreSQL': ['entity-framework-core', 'postgresql'],
};

function getTypeFromFile(filePath: string): null | string {
  const content = fs.readFileSync(filePath, 'utf8');
  // Simple regex to extract type: 'value' or type: "value"
  const match = content.match(/type:\s*['"]([a-zA-Z0-9_]+)['"]/);
  return match ? match[1] : null;
}

describe('folder matches rule type', () => {
  const entries = fs.readdirSync(RULES_DIR, { withFileTypes: true });
  for (const entry of entries) {
    if (!entry.isDirectory()) {
      continue;
    }
    // The spec folder holds manifest parsers and shared helpers.
    if (entry.name === '__snapshots__' || entry.name === 'spec') {
      continue;
    }

    const folder = entry.name;
    const folderPath = path.join(RULES_DIR, folder);
    const files = fs.readdirSync(folderPath);
    for (const file of files) {
      if (!file.endsWith('.ts')) {
        continue;
      }
      if (file === 'index.ts') {
        continue;
      }

      const filePath = path.join(folderPath, file);

      it(`${path.basename(filePath)} type = '${folder}'`, () => {
        const type = getTypeFromFile(filePath);

        expect(type).toBe(folder);
      });
    }
  }
});

describe('no duplicate', () => {
  it('should not list multiple times the same name', () => {
    const names = new Set<string>();
    for (const rule of registeredRules) {
      if (names.has(rule.name)) {
        expect(rule.name).toBe(false);

        continue;
      }

      names.add(rule.name);
    }
  });

  it('should not list multiple times the same dependencies', () => {
    const deps = new Map<string, string>();
    for (const rule of registeredRules) {
      if (!rule.dependencies) {
        continue;
      }

      for (const dep of rule.dependencies) {
        // An expression stands for the package of its example: the table of integrations names packages. The same
        // expression with another example is the same dependency all the same.
        const str = `${dep.type}:${'example' in dep ? dep.example : dep.name}`;
        const keys =
          typeof dep.name === 'string' ? [str] : [str, `${dep.type}:${String(dep.name)}`];
        for (const key of keys) {
          const prior = deps.get(key);
          if (prior) {
            expect(prior).not.toBe(rule.tech);
            expect(integrations[str], str).toStrictEqual(
              expect.arrayContaining([prior, rule.tech])
            );
          }
          deps.set(key, rule.tech);
        }
      }
    }
  });

  it('should not match multiple techs', () => {
    const remaining = new Set(Object.keys(integrations));
    for (const [name, matchers] of Object.entries(dependencies)) {
      const examples = new Set<string>();

      for (const item of rawList) {
        if (item.type !== 'dependency' || item.ref.type !== name) {
          continue;
        }

        const ex = 'example' in item.ref ? item.ref.example : item.ref.name;
        if (examples.has(ex)) {
          expect(integrations[`${name}:${ex}`], ex).toBeDefined();
        }

        examples.add(ex);
      }

      for (const ex of examples) {
        // Only some examples have an expected integration.
        const expected = integrations[`${name}:${ex}`] as string[] | undefined;
        if (expected !== undefined) {
          const hits = matchers
            .filter((matcher) => matcher.match.test(ex))
            .map((matcher) => matcher.tech);

          expect(new Set(hits), ex).toStrictEqual(new Set(expected));

          remaining.delete(`${name}:${ex}`);
          continue;
        }
        let matched: null | string = null;
        for (const matcher of matchers) {
          if (!matcher.match.test(ex)) {
            continue;
          }
          if (matched) {
            if (matched.split('.')[0] === matcher.tech.split('.')[0]) {
              // Skip hosting
              continue;
            }
            throw new Error(
              `Dependency "${ex}" (${name}) was already matched by "${matched}", and again by "${matcher.tech}"`
            );
          }
          matched = matcher.tech;
        }
      }
    }

    expect([...remaining]).toStrictEqual([]);
  });
});

describe('dependency names', () => {
  it('should not begin or end with whitespace', () => {
    // A name with a space around it is compared as written and so can never match a real package.
    const padded: string[] = [];
    for (const rule of registeredRules) {
      for (const dep of rule.dependencies ?? []) {
        if (typeof dep.name === 'string' && dep.name !== dep.name.trim()) {
          padded.push(`${rule.tech} ${dep.type}:${JSON.stringify(dep.name)}`);
        }
      }
    }

    expect(padded).toStrictEqual([]);
  });

  it('should not give a Composer package an npm scope', () => {
    // Composer names are vendor/package without `@` (https://getcomposer.org/doc/04-schema.md#name). A scoped
    // npm name under php never matches composer.json and leaves the npm package unrecognized.
    const scoped: string[] = [];
    for (const rule of registeredRules) {
      for (const dep of rule.dependencies ?? []) {
        if (dep.type === 'php' && typeof dep.name === 'string' && dep.name.startsWith('@')) {
          scoped.push(`${rule.tech} php:${dep.name}`);
        }
      }
    }

    expect(scoped).toStrictEqual([]);
  });

  it('should give a Composer package a vendor/package name or a platform name', () => {
    // Composer's own check of a name in `require` (ValidatingArrayLoader::hasPackageNamingError, composer/composer
    // 2.11.4, src/Composer/Package/Loader/ValidatingArrayLoader.php), its possessive quantifiers written as in
    // PLATFORM_PACKAGE: the same names. Composer warns on any other name and Packagist holds none: a class, a module
    // or another ecosystem's package under php never matches composer.json.
    const composerName = /^[a-z0-9]+(?:[_.-][a-z0-9]+)*\/[a-z0-9]+(?:(?:[_.]|-{1,2})[a-z0-9]+)*$/i;
    const unnamed: string[] = [];
    for (const rule of registeredRules) {
      for (const dep of rule.dependencies ?? []) {
        if (
          dep.type === 'php' &&
          typeof dep.name === 'string' &&
          !composerName.test(dep.name) &&
          !PLATFORM_PACKAGE.test(dep.name)
        ) {
          unnamed.push(`${rule.tech} php:${dep.name}`);
        }
      }
    }

    expect(unnamed).toStrictEqual([]);
  });
});

// Shared parsers emit these IDs directly. Parent products can be inferred from a
// registered child. The remaining historical product names have no direct detector.
const sharedReaderIds = [
  'cargo',
  'phpcomposer',
  'exunit',
  'ffmpeg',
  'googlefonts',
  'mapkit',
  'msbuild',
  'pypi',
  'swiftpm',
  'swiftui',
  'uikit',
  'winforms',
  'wpf',
];
const parentIds = ['adobe', 'microsoft'];
const catalogueOnly = [
  'fabric',
  'meilisearchcloud',
  'railway.mongodb',
  'railway.mysql',
  'railway.postgres',
  'railway.redis',
  'replit.postgres',
  'typesensecloud',
  'apple.maps',
  'vialink',
];
const indirect = new Set([...sharedReaderIds, ...parentIds, ...catalogueOnly]);

describe('rule completeness', () => {
  for (const rule of registeredRules) {
    it(`${rule.tech} has working examples or an explicit indirect status`, () => {
      const direct =
        Boolean(rule.detect ?? rule.files) ||
        [rule.extensions, rule.dotenv, rule.hosts, rule.dependencies, rule.pythonImports].some(
          (list) => (list?.length ?? 0) > 0
        );

      expect(direct, rule.tech).toBe(!indirect.has(rule.tech));

      if (rule.files instanceof RegExp && 'example' in rule) {
        expect(rule.example).toMatch(rule.files);
      }
      for (const dep of rule.dependencies ?? []) {
        if ('example' in dep) expect(dep.example).toMatch(dep.name);
      }
    });
  }
});
