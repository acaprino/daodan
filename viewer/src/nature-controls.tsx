// Nature, density and profile controls shared by the map and the App (R14).
import {
  Button, DropdownMenu, DropdownMenuCheckboxItem, DropdownMenuContent, DropdownMenuTrigger, Icon, Select, ToggleGroup, ToggleGroupItem,
} from '@acaprino/sigrid/primitives';
import { NATURE_LABEL, NATURE_MODE_LABEL, natureMenuLabel, NATURES } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';
import { ALL_PROFILES, normalizeProfile, profileOptions } from './profiles.ts';

type NatureControlsProps = {
  natures: readonly Nature[];
  mode: NatureMode;
  disabled: boolean;
  onToggle: (nature: Nature) => void;
  onMode: (mode: NatureMode) => void;
};

// The natures to show, as a menu of checks.
export function NatureMenu({ natures, disabled, onToggle }: Pick<NatureControlsProps, 'natures' | 'disabled' | 'onToggle'>) {
  return <DropdownMenu>
    <DropdownMenuTrigger asChild>
      <Button variant="outline" size="sm" disabled={disabled}>
        <Icon name="filter" />{natureMenuLabel(natures)}<Icon name="chevronDown" />
      </Button>
    </DropdownMenuTrigger>
    <DropdownMenuContent align="start">
      {NATURES.map(nature => (
        <DropdownMenuCheckboxItem key={nature} value={nature} closeOnSelect={false}
          checked={natures.includes(nature)} onCheckedChange={() => onToggle(nature)}>
          {NATURE_LABEL[nature]}
        </DropdownMenuCheckboxItem>
      ))}
    </DropdownMenuContent>
  </DropdownMenu>;
}

// What the natures left out become: lit less, or gone.
export function NatureModeToggle({ mode, disabled, onMode }: Pick<NatureControlsProps, 'mode' | 'disabled' | 'onMode'>) {
  return <ToggleGroup<NatureMode> aria-label="Modalità filtro per natura" value={mode} onValueChange={onMode}>
    <ToggleGroupItem value="highlight" disabled={disabled}>{NATURE_MODE_LABEL.highlight}</ToggleGroupItem>
    <ToggleGroupItem value="hide" disabled={disabled}>{NATURE_MODE_LABEL.hide}</ToggleGroupItem>
  </ToggleGroup>;
}

export type DensityMode = 'full' | 'compact';

type CompactToggleProps = {
  compact: boolean;
  disabled: boolean;
  onCompact: (compact: boolean) => void;
};

// Shared compact-face switch (`T2.D.10`): stays in place in every state (R14).
export function CompactToggle({ compact, disabled, onCompact }: CompactToggleProps) {
  return <ToggleGroup<DensityMode> aria-label="Vista dei nodi" value={compact ? 'compact' : 'full'} onValueChange={value => onCompact(value === 'compact')}>
    <ToggleGroupItem value="full" disabled={disabled}>Estesa</ToggleGroupItem>
    <ToggleGroupItem value="compact" disabled={disabled}>Compatta</ToggleGroupItem>
  </ToggleGroup>;
}

type ProfileSelectProps = {
  profiles: readonly string[];
  profile: string | null;
  disabled: boolean;
  onProfile: (profile: string | null) => void;
};

// Shared profile selector (`T2.F.5`): shown when the project declares profiles, defaults to «Tutti i profili».
export function ProfileSelect({ profiles, profile, disabled, onProfile }: ProfileSelectProps) {
  if (profiles.length === 0) return null;
  return <Select size="sm" aria-label="Profilo" disabled={disabled} value={profile ?? ALL_PROFILES}
    options={profileOptions(profiles)} onValueChange={value => onProfile(normalizeProfile(value))} />;
}
