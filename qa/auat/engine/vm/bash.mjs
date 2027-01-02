import path from 'node:path';

/** The bash that runs vm.sh: Git's on Windows, the system's in a cloud session. */
export const bash = process.platform === 'win32' ? path.join(process.env.ProgramFiles, 'Git/bin/bash.exe') : 'bash';
