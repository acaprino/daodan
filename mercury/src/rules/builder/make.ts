import { register } from '../../register.js';

// The names GNU Make looks for, in its order (gnu.org/software/make/manual/html_node/Makefile-Names.html); other makes
// read the last two. Left out: FreeBSD's BSDmakefile, the platform-only names of GNU Make's own Windows, Amiga and VMS
// builds, Automake's Makefile.am, which automake reads, and the Makefile.in it writes, which configure reads; make
// reads neither.
register({
  tech: 'make',
  name: 'GNU Make',
  type: 'builder',
  files: ['GNUmakefile', 'makefile', 'Makefile'],
});
