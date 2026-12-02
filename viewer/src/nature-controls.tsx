// Nature filter controls shared by the map and the App: multi-select «Nature» menu and «Evidenzia» / «Nascondi» switch (R14).
import {
  Button, DropdownMenu, DropdownMenuCheckboxItem, DropdownMenuContent, DropdownMenuTrigger, Icon, ToggleGroup, ToggleGroupItem,
} from '@acaprino/sigrid/primitives';
import { NATURE_LABEL, NATURE_MODE_LABEL, natureMenuLabel, NATURES } from './natures.ts';
import type { Nature, NatureMode } from './natures.ts';

type NatureControlsProps = {
  natures: readonly Nature[];
  mode: NatureMode;
  disabled: boolean;
  onToggle: (nature: Nature) => void;
  onMode: (mode: NatureMode) => void;
};

export function NatureControls({ natures, mode, disabled, onToggle, onMode }: NatureControlsProps) {
  return <>
    <DropdownMenu>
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
    </DropdownMenu>
    <ToggleGroup<NatureMode> aria-label="Modalità filtro per natura" value={mode} onValueChange={onMode}>
      <ToggleGroupItem value="highlight" disabled={disabled}>{NATURE_MODE_LABEL.highlight}</ToggleGroupItem>
      <ToggleGroupItem value="hide" disabled={disabled}>{NATURE_MODE_LABEL.hide}</ToggleGroupItem>
    </ToggleGroup>
  </>;
}
