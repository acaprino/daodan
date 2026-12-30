import type { AllowedKeys, TechType } from './techs.js';
import type { MaybePromise } from './utils.js';
import type { Payload } from '../payload/index.js';
import type { BaseProvider, ProviderFile } from '../provider/base.js';

export type SupportedDeps =
  | 'deno'
  | 'docker'
  | 'githubAction'
  | 'golang'
  | 'hex'
  | 'maven'
  | 'npm'
  | 'nuget'
  | 'php'
  | 'pub'
  | 'python'
  | 'ruby'
  | 'rust'
  | 'swiftpm'
  | 'terraform.resource'
  | 'terraform';

export type RuleDependency = {
  type: SupportedDeps;
} & (
  | { name: RegExp; example: string }
  | {
      name: string;
    }
);

export type Rule = {
  tech: AllowedKeys;
  name: string;
  type: TechType;
  /** Exact HTTP(S) endpoint hostnames; a reference alone does not establish a dependency. */
  hosts?: string[];
  /** Matching one of this rule's files identifies a deployment target for the owning module. */
  deploymentConfig?: boolean;
  /** Variable names. A trailing underscore declares a namespace. */
  dotenv?: string[];
  dependencies?: RuleDependency[];
  /** Absolute Python import names, case-sensitive. A prefix matches its submodules. */
  pythonImports?: string[];
  extensions?: string[];
  // eslint-disable-next-line @typescript-eslint/no-redundant-type-constituents
} & RuleReader &
  (never | RuleFiles);

/**
 * A file a reader opens: its name (`Cargo.lock`), the end of its name (`*.tf`) or of its path
 * (`gradle/libs.versions.toml`), any file directly in a folder (`.github/workflows/`), or an expression for its name or
 * its path from the root. Case counts only in an expression and in a selector with capitals.
 */
export type FileSelector = RegExp | string;

/** A rule with a reader lists the files it opens: Daodan collects those, and nothing else tells it to. */
type RuleReader =
  | { detect: ComponentMatcher | ComponentMatcher[]; reads: FileSelector[] }
  | { detect?: never; reads?: never };

export type RuleFiles =
  | {
      /** Literal filenames or directory names with a trailing slash. */
      files: string[];
      matchFullPath?: boolean;
    }
  | {
      files: RegExp;
      example: string;
    }
  | {
      files?: never;
    }
  | {
      matchFullPath: boolean;
      files: RegExp;
      example: string;
    };

export type RuleWithFile = Pick<Rule, 'tech'> & RuleFiles;
export type RuleWithDotEnv = { dotenv: string[] } & Pick<Rule, 'tech'>;

export type ComponentMatcher = (
  files: ProviderFile[],
  provider: BaseProvider
) => MaybePromise<false | Payload | Payload[]>;

/** The rule, the name its reason shows, and the absolute path of the file or directory that matched. */
export type TechMatcher = (
  files: ProviderFile[],
  basePath?: string
) => [Rule, string, string] | false;
export type ExtensionMatcher = (list: Set<string>) => [Rule, string] | false;
export type DotEnvMatcher = (variables: readonly string[]) => [Rule, string] | false;
