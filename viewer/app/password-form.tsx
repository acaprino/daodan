// The form of a password (`password.ts`): of the vault, of a protected file and of a copy to protect. What is typed stays here, and goes
// when the window closes. The button is in the footer of the window and names the form.
import { useEffect, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { Column, Input } from '@acaprino/sigrid/primitives';
import { FormField } from '@acaprino/sigrid/components';
import { passwordErrors } from './password.ts';
import type { PasswordErrors } from './password.ts';

// `ask`: the password that opens a file, a new one, or none. `help` goes under a new one, which with `keeps` can be left empty.
// `foreign`: the password is of who protected the file, so the field is not the one a browser fills with the password it saved for the
// vault. `children`: the fields before it.
export function PasswordForm({ id, ask, foreign = false, help, keeps = false, refused = '', children, onSend }: {
  id: string; ask: 'current' | 'new' | null; foreign?: boolean; help?: string; keeps?: boolean; refused?: string; children?: ReactNode;
  onSend: (password: string) => void;
}) {
  const [password, setPassword] = useState(''), [again, setAgain] = useState('');
  const [wrong, setWrong] = useState<PasswordErrors>({});
  const first = useRef<HTMLInputElement>(null), second = useRef<HTMLInputElement>(null);
  const made = ask === 'new', kind = made || foreign ? 'new-password' : 'current-password';
  useEffect(() => { if (refused) { first.current?.focus(); first.current?.select(); } }, [refused]);
  const send = () => {
    const found = ask === null || (keeps && !password && !again) ? {} : passwordErrors(ask, password, again);
    setWrong(found);
    if (found.password) first.current?.focus();
    else if (found.again) second.current?.focus();
    else onSend(password);
  };
  return <form id={id} noValidate onSubmit={event => { event.preventDefault(); send(); }}>
    <Column gap="md">
      {children}
      {ask !== null && <FormField label="Password" help={made ? help : undefined} error={wrong.password || refused || undefined}>
        <Input ref={first} autoFocus={!children} type="password" autoComplete={kind} value={password} onChange={event => setPassword(event.target.value)} />
      </FormField>}
      {made && <FormField label="Ripeti la password" error={wrong.again}>
        <Input ref={second} type="password" autoComplete={kind} value={again} onChange={event => setAgain(event.target.value)} />
      </FormField>}
    </Column>
  </form>;
}
