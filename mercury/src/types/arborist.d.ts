// The parts of npm's Arborist that npmTree.ts and overrides.ts use. The package has no types, and those of
// DefinitelyTyped describe only its public class.

declare module '@npmcli/arborist/lib/override-set.js' {
  /** One rule of `overrides`, with the rules written inside it. The set of the manifest has no parent. */
  export default class OverrideSet {
    constructor(options: { overrides: Record<string, unknown> });
    readonly children: ReadonlyMap<string, OverrideSet>;
    readonly isRoot: boolean;
    readonly name: string;
    /** The range of the key, `*` when it has none. */
    readonly keySpec: string;
    /** What npm asks for instead of the original request. `*` leaves the request as it is. */
    readonly value: string;
    /** This rule, then each one that contains it, up to the set of the manifest. */
    ancestry(): Iterable<OverrideSet>;
  }
}

declare module '@npmcli/arborist/lib/shrinkwrap.js' {
  export interface LockEntry {
    link?: boolean;
    resolved?: string;
    /** npm 11 and earlier: the package came with a lock of its own. */
    hasShrinkwrap?: boolean;
    /** Only a peer request needs the package. */
    peer?: boolean;
  }
  export default class Shrinkwrap {
    constructor(options: { path: string });
    readonly data: { packages: Record<string, LockEntry> };
    readonly loadingError: Error | null;
    /** The texts of `package-lock.json` and `yarn.lock`. */
    protected get loadFiles(): Promise<[lock: string, yarn: string]>;
    load(): Promise<this>;
  }
}

declare module '@npmcli/arborist/lib/node.js' {
  import type OverrideSet from '@npmcli/arborist/lib/override-set.js';
  import type Shrinkwrap from '@npmcli/arborist/lib/shrinkwrap.js';

  export interface Edge {
    readonly name: string;
    /** The request after npm applied its rule. */
    readonly spec: string;
    readonly to: Node | null;
    readonly peer: boolean;
    /** `prod`, `dev`, `optional`, `peer`, `peerOptional` or `workspace`. */
    readonly type: string;
    /** The rule npm applies, or the set it looked in when none matches. */
    readonly overrides?: OverrideSet;
    /** Whether npm accepts the package in this slot, with the rule and the original request. */
    readonly satisfiedBy: (node: Node) => boolean;
  }
  export default class Node {
    constructor(options: {
      path: string;
      pkg: unknown;
      loadOverrides?: boolean;
      legacyPeerDeps: boolean;
    });
    meta: Shrinkwrap;
    /** The rules of the manifest. */
    readonly overrides?: OverrideSet;
    workspaces: ReadonlyMap<string, string>;
    /** Every node of the tree by its location. Only the root has them. */
    readonly inventory: ReadonlyMap<string, Node>;
    readonly edgesOut: ReadonlyMap<string, Edge>;
    /** Nothing in the project needs it: npm would prune it. */
    readonly extraneous: boolean;
    /** It comes inside the archive of another package. npm does not apply overrides to it. */
    readonly inDepBundle: boolean;
    readonly isLink: boolean;
    readonly location: string;
    readonly packageName: null | string;
    /** The manifest. A new one replaces every request of the node. */
    package: unknown;
    /** The node that holds this one in its `node_modules`. */
    readonly parent: Node | null;
    /** Throws `EOVERRIDE` when a rule contradicts a direct dependency. */
    assertRootOverrides(): void;
    resetDepFlags(): void;
  }
}

declare module '@npmcli/arborist/lib/link.js' {
  import Node from '@npmcli/arborist/lib/node.js';

  export default class Link extends Node {
    constructor(options: {
      path: string;
      realpath: string;
      target: Node;
      pkg: unknown;
      legacyPeerDeps: boolean;
    });
    readonly target: Node;
  }
}

declare module '@npmcli/arborist/lib/calc-dep-flags.js' {
  import type Node from '@npmcli/arborist/lib/node.js';

  /** Clears `extraneous` on what the project needs. Every node starts from `resetDepFlags`. */
  export default function calcDepFlags(root: Node): void;
}

declare module '@npmcli/arborist/lib/dep-valid.js' {
  import type Node from '@npmcli/arborist/lib/node.js';

  /** Whether the release of `child` is one that the request accepts. */
  export default function depValid(
    ...args: [child: Node, requested: string, accept: string | undefined, requestor: Node]
  ): boolean;
}

declare module '@npmcli/arborist/lib/arborist/load-virtual.js' {
  import type Node from '@npmcli/arborist/lib/node.js';

  export default function virtualLoader<
    T extends new (path: string, legacyPeerDeps: boolean) => object,
  >(
    base: T
  ): new (...args: ConstructorParameters<T>) => {
    loadVirtual: (options: { root: Node }) => Promise<Node>;
  };
}

declare module '@npmcli/map-workspaces' {
  const mapWorkspaces: {
    virtual: (options: { cwd: string; lockfile: unknown }) => Map<string, string>;
  };
  export default mapWorkspaces;
}

/** The comparisons that npm, pnpm and Yarn make. */
declare module 'semver' {
  export function intersects(a: string, b: string): boolean;
  export function satisfies(version: string, range: string): boolean;
  export function validRange(range: string): null | string;
}
