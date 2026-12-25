// What is wrong in a form that asks for a password (`password-form.tsx`): the one a file has, or a new one. It draws nothing.
export const LEAST_PASSWORD = 8;  // the server's (`sealing.LEAST_PASSWORD`), which checks it again

export type PasswordErrors = { password?: string; again?: string };
// A new password is written twice: a slip of the hand would lose what it protects.
export function passwordErrors(ask: 'current' | 'new', password: string, again: string): PasswordErrors {
  if (ask === 'current') return password ? {} : { password: 'Scrivi la password.' };
  if ([...password.normalize('NFC')].length < LEAST_PASSWORD) return { password: `Servono almeno ${LEAST_PASSWORD} caratteri.` };  // counted as the server does
  return password === again ? {} : { again: 'Le due password non sono uguali.' };
}
