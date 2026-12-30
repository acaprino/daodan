import { dockerfile } from './rules/spec/docker/dockerfile.js';
import { envTemplate } from './rules/spec/dotenv/index.js';
import { elixirFile, mixLock } from './rules/spec/hex/component.js';
import { configFile } from './rules/spec/hosts/index.js';
import { grammars } from './rules/spec/hosts/source.js';
import { pageFile } from './rules/spec/html/index.js';
import { sbtFile } from './rules/spec/jvm/index.js';
import { projectFile } from './rules/spec/nuget/component.js';
import { pubLock } from './rules/spec/pub/component.js';
import { pythonFile } from './rules/spec/python/imports.js';
import { requirementsName, requirementsText } from './rules/spec/python/lockfile.js';
import { gemspecFile, locks } from './rules/spec/ruby/lockfile.js';
import { sharedExtensions } from './rules/spec/sharedExtensions/index.js';
import { swiftFile, swiftLock } from './rules/spec/swiftpm/component.js';
import { terraformFile } from './rules/spec/terraform/resource.js';

/** Extra inventory inputs. Only the reader can tell whether their contents identify a technology. */
export function readerInputs(): { files: string[]; extensions: string[]; patterns: RegExp[] } {
  // The host reader looks up a lower-case extension. A bare dotfile has none.
  const source = new RegExp(`[^/]\\.(?:${[...grammars.keys()].join('|')})$`, 'i');
  return {
    files: [...locks.keys(), ...locks.values(), mixLock, pubLock, swiftLock],
    extensions: [...sharedExtensions],
    patterns: [
      configFile,
      dockerfile,
      elixirFile,
      envTemplate,
      gemspecFile,
      pageFile,
      projectFile,
      pythonFile,
      requirementsName,
      requirementsText,
      sbtFile,
      source,
      swiftFile,
      terraformFile,
    ],
  };
}
