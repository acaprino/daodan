import type { AllowedLicenses } from './licenses.js';
import type { SupportedDeps } from './rule.js';
import type { AllowedKeys } from './techs.js';
import type { Modify } from './utils.js';
import type { Payload } from '../payload/index.js';

export interface GraphEdge {
  target: Payload;
  read: boolean;
  write: boolean;
}

export type Dependency = [SupportedDeps, string, string];

export interface HostMention {
  tech: AllowedKeys;
  host: string;
  /** Path relative to the analysed project. */
  path: string;
  line: number;
}

/** A possible catalogue endpoint, never a literal mention. */
export interface HostHint extends HostMention {
  basis: 'domain' | 'variable';
}

export interface HostGap {
  path: string;
  reason: 'invalid' | 'parser' | 'too-large' | 'unreadable';
}

/** What a file that records exact releases holds, as OSV-SCALIBR reads it. */
export interface Lockfile {
  /** Path relative to the analysed project. */
  path: string;
  /** The type its packages have in a package URL (`npm`, `pypi`, `cargo`). Absent when it holds none. */
  type?: string;
  /** Name and version, then the groups that need the package (`prod`, `dev`, `optional`) when the lockfile says them. */
  packages: [name: string, version: string, ...groups: string[]][];
  /**
   * The packages by where the lockfile takes them from: the scheme and the host of an address, `file:` for a folder, and
   * nothing for those without either. Absent when no package has one.
   */
  origins?: Record<string, string[]>;
  /** Local indices into packages followed by uv extras. No descriptor or source URL crosses the boundary. */
  edges?: [number, number][];
  roots?: [number, string][];
  /** uv links use a root group or a vertex as source. An empty marker stays unresolved. */
  conditional?: [source: 'dev' | 'prod' | number, target: number, marker: number][];
  markers?: string[];
  /** Whether each extra's dependencies could be linked. Unselected extras do not affect completeness. */
  extraComplete?: boolean[];
  partial?: boolean;
  /** Entries left out: without an exact version, or from a repository, a folder or an address that `origins` would not say. */
  ignored?: number;
  /** Why packages are missing. */
  reason?: HostGap['reason'];
}

export type EvidenceKind =
  | 'action'
  | 'env'
  | 'extension'
  | 'file'
  | 'image'
  | 'package'
  | 'source'
  | 'terraform';

export interface Evidence {
  tech: AllowedKeys;
  kind: EvidenceKind;
  /** The package, image, action, resource, file, extension, variable or symbol that was found. */
  value: string;
  /** Absolute during the analysis; `toJson(root)` renders it relative to the analysed root. */
  path: string;
  line?: number;
  /** Who read it: `stack-analyser`, or the source of an incoming declaration. */
  source: string;
}

/** Evidence as a reader reports it: `tech` comes from the receiver, a missing `source` means `stack-analyser`. */
export type EvidenceItem = { source?: string } & Omit<Evidence, 'source' | 'tech'>;

/** A package, image or action that another tool has already read from the project. */
export interface Declaration {
  type: SupportedDeps;
  name: string;
  version?: string;
  marker?: string;
  /** Relative to the analysed root, with `/`. */
  path: string;
  line?: number;
  /** The manifest section that states it (Cargo's `dev-dependencies`, `workspace.dependencies`; `msbuild-sdks` for an
   * MSBuild project SDK, wherever it is named): each its own declaration. */
  group?: string;
  /** Cargo's local package, to identify its entries in a workspace lock. */
  crate?: string;
  /** The platform condition of the section, as the manifest writes it (Cargo's `cfg(unix)`, MSBuild's `Condition`). */
  target?: string;
  /** The key the manifest names the package by, where it differs from `name`. */
  alias?: string;
  /** The requirement is taken from the workspace's shared table (Cargo's `workspace = true`, global.json's SDKs). */
  inherited?: boolean;
  /** What a declaration that is no dependency is: a BOM that the build imports for the versions it manages, or the parent
   * of a pom. */
  role?: 'bom' | 'parent';
  /** Who read it: reported as is in the evidence. */
  source: string;
}

export interface Analyser {
  /** Service endpoints referred to in source or configuration, with their evidence. */
  mentions?: HostMention[];
  /**
   * Structured proof of why each technology was recognised, next to the `reason` sentences.
   */
  evidence: Evidence[];
  /**
   * Unique random id for this payload
   */
  id: string;

  /**
   * Best-effort name of this payload
   */
  name: string;

  /**
   * Where this payload was found.
   * When flatten() it will contain all path that were deduplicated
   */
  path: Set<string>;

  /**
   * If this payload is a specific Technology.
   * e.g: if it's a Postgresql database, the tech will be: "postgresql"
   */
  tech: AllowedKeys | null;

  /**
   * List matched tech from the rules.
   * Computed with the dependencies and languages.
   */
  techs: Set<AllowedKeys>;

  /**
   * If this payload is hosted by another payload.
   * e.g: we found a vercel dependency at the same level, this payload will be considered in the component Vercel.
   */
  inComponent: null | Payload;

  /**
   * List all childs of this payload
   */
  childs: Payload[];

  /**
   * List all languages found in this folder.
   * This list is computed using file extensions.
   */
  languages: Record<string, number>;

  /**
   * List all languages found in this folder.
   * This list is computed using file extensions.
   */
  licenses: Set<AllowedLicenses>;

  /**
   * List all relationship from this Payload to another one.
   * e.g:
   * this is a package.json and we found a Postgresql at the same level,
   * we will add an edge from this payload to the Postgresql's one.
   */
  edges: GraphEdge[];

  /**
   * List all dependencies wether or not they matched a rule.
   */
  dependencies: Dependency[];
}

export type AnalyserJson = Modify<
  Analyser,
  {
    declarations?: Declaration[];
    childs: AnalyserJson[];
    path: string[];
    techs: AllowedKeys[];
    licenses: AllowedLicenses[];
    inComponent: null | string;
    edges: Modify<GraphEdge, { target: string }>[];
    reason: string[];
  }
>;
