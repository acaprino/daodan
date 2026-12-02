// Browser-kept view preferences for the map page: nature filter selection, highlight/hide mode and compact node face.
import { normalizeNatureMode, normalizeNatures } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';

export const MAP_STORAGE = 'daodan-map-v1';
export type MapKept = { natures: Nature[]; natureMode: NatureMode; compact: boolean };
export const MAP_DEFAULTS: MapKept = { natures: [], natureMode: 'highlight', compact: false };
export type StorageLike = Pick<Storage, 'getItem' | 'setItem'>;

const browserStorage = (): StorageLike | null => (typeof localStorage === 'undefined' ? null : localStorage);

export function readMapKept(storage: () => StorageLike | null = browserStorage): MapKept {
  try {
    const raw = storage()?.getItem(MAP_STORAGE);
    if (!raw) return { ...MAP_DEFAULTS };
    const stored = JSON.parse(raw);
    if (!stored || typeof stored !== 'object' || Array.isArray(stored)) return { ...MAP_DEFAULTS };
    const record = stored as Record<string, unknown>;
    return {
      natures: normalizeNatures(record.natures),
      natureMode: normalizeNatureMode(record.natureMode),
      compact: record.compact === true,
    };
  } catch {
    return { ...MAP_DEFAULTS };
  }
}

export function writeMapKept(kept: MapKept, storage: () => StorageLike | null = browserStorage): void {
  try {
    storage()?.setItem(MAP_STORAGE, JSON.stringify({
      natures: normalizeNatures(kept.natures),
      natureMode: normalizeNatureMode(kept.natureMode),
      compact: Boolean(kept.compact),
    }));
  } catch {
    // Browser storage unavailable or full: preferences stay for this tab only.
  }
}
