# zlib (`zlib`)

Written by `python tests/references/case_pages.py` from the references in `examples/zlib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/madler/zlib.git |
| commit | 51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf |
| licence | Zlib |
| why | Pure C compression library with dual root build systems (configure/Makefile.in and CMakeLists.txt), generated headers (zconf.h), multi-platform legacy makefiles, multi-language contrib subprojects (minizip, untgz, blast, puff, DotZLib, Ada, Delphi/Pascal, Visual Studio, NuGet), and no network services or runtime environment variables. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 40 |
| flows | 24 |
| flow steps | 106 |
| modules | 9 |
| entry points | 107 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 4 |
| declared commands | 54 |
| proposed commands | 1 |
| environment variables | 27 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zlib | altro |  |  |  | General-purpose lossless data compression C library (deflate, inflate, gzip file I/O, checksums), its test suite, example programs, third-party contributions, multi-platform build scripts, and CI workflows. | . | `[{"at": "README:1", "has": "ZLIB DATA COMPRESSION LIBRARY"}, {"at": "zlib.h:40", "has": "#define ZLIB_VERSION \"1.3.1\""}]` |  |  |  |  |  |
| Compression library | servizio o API |  | zlib |  | Core C compression library (libz) built from the 15 root source files and public/private headers, providing RFC 1950/1951/1952 compression, decompression, gzip file I/O, and checksums. | zlib.h, zconf.h, zconf.h.in, zconf.h.cmakein, deflate.c, deflate.h, trees.c, trees.h, compress.c, inflate.c, inflate.h, infback.c, inftrees.c, inftrees.h, inffast.c, inffast.h, inffixed.h, uncompr.c, gzlib.c, gzread.c, gzwrite.c, gzclose.c, gzguts.h, adler32.c, crc32.c, crc32.h, zutil.c, zutil.h | `[{"at": "CMakeLists.txt:152", "has": "add_library(zlib SHARED"}, {"at": "Makefile.in:58", "has": "OBJC = $(OBJZ) $(OBJG)"}]` |  |  |  |  |  |
| Test suite | altro |  | zlib |  | C test and coverage executables (example, minigzip, infcover) built against static, shared, and 64-bit variants of libz. | test | `[{"at": "INDEX:10", "has": "test/example.c"}, {"at": "Makefile.in:82", "has": "test: all teststatic testshared"}]` |  |  |  |  |  |
| Example programs | altro |  | zlib |  | Standalone C sample programs and tutorial illustrating deflate/inflate streaming, inflateBack, gzip manipulation, crash-safe gzip logging, and random-access stream indexing. | examples | `[{"at": "examples/README.examples:1", "has": "examples of the use of zlib"}, {"at": "examples/zpipe.c:176", "has": "int main(int argc, char **argv)"}]` |  |  |  |  |  |
| Contributed packages | altro |  | zlib |  | Unsupported third-party libraries, CLI tools, language bindings, assembly optimizations, Visual Studio solutions, and NuGet packaging under contrib/. | contrib | `[{"at": "contrib/README.contrib:1", "has": "All files under this contrib directory are UNSUPPORTED"}, {"at": "README:36", "has": "contrib/"}]` |  |  |  |  |  |
| Build and platform scripts | altro |  | zlib |  | Primary configure/Make and CMake build systems, pkg-config templates, symbol version map, VMS DCL builder, XML source map, and platform-specific makefiles and packagers. | CMakeLists.txt, configure, Makefile.in, Makefile, zlib.map, zlib.pc.in, zlib.pc.cmakein, make_vms.com, treebuild.xml, win32, msdos, amiga, nintendods, os400, qnx, watcom, old | `[{"at": "CMakeLists.txt:4", "has": "project(zlib C)"}, {"at": "configure:2", "has": "configure script for zlib"}]` |  |  |  |  |  |
| Repository automation | altro |  | zlib |  | GitHub Actions workflows running CMake matrix builds, configure/cross-compile/coverage matrices, and OSS-Fuzz pull-request fuzzing. | .github | `[{"at": ".github/workflows/cmake.yml:1", "has": "name: CMake"}, {"at": ".github/workflows/configure.yml:1", "has": "name: Configure"}]` |  |  |  |  |  |
| Deflate compressor | funzionalità |  | Compression library |  | LZ77 and Huffman stream encoder (deflateInit/deflate/deflateEnd), tree emitter (trees.c), and one-shot memory compression wrappers (compress, compress2, compressBound). | deflate.c, deflate.h, trees.c, trees.h, compress.c | `[{"at": "deflate.c:946", "has": "int ZEXPORT deflate("}, {"at": "trees.c:995", "has": "void ZLIB_INTERNAL _tr_flush_block("}, {"at": "compress.c:22", "has": "int ZEXPORT compress2("}]` |  |  |  |  |  |
| Inflate decompressor | funzionalità |  | Compression library |  | Stream decoder (inflateInit/inflate/inflateEnd), callback-driven decoder (inflateBack), dynamic Huffman table builder (inflate_table), fast decode loop (inflate_fast), and one-shot memory decompression wrappers (uncompress, uncompress2). | inflate.c, inflate.h, infback.c, inftrees.c, inftrees.h, inffast.c, inffast.h, inffixed.h, uncompr.c | `[{"at": "inflate.c:590", "has": "int ZEXPORT inflate("}, {"at": "infback.c:242", "has": "int ZEXPORT inflateBack("}, {"at": "uncompr.c:27", "has": "int ZEXPORT uncompress2("}]` |  |  |  |  |  |
| Gzip file I/O | servizio o API |  | Compression library |  | Buffered stdio-like API (gzopen, gzdopen, gzread, gzwrite, gzprintf, gzseek, gzclose) for reading and writing gzip-formatted files over OS file descriptors. | gzlib.c, gzread.c, gzwrite.c, gzclose.c, gzguts.h | `[{"at": "gzlib.c:260", "has": "gzFile ZEXPORT gzopen("}, {"at": "gzread.c:345", "has": "int ZEXPORT gzread("}, {"at": "gzwrite.c:237", "has": "int ZEXPORT gzwrite("}]` |  |  |  |  |  |
| Checksums | funzionalità |  | Compression library |  | Adler-32 and CRC-32 checksum computation and stream-combining routines, plus the optional MAKECRCH table generator. | adler32.c, crc32.c, crc32.h | `[{"at": "adler32.c:128", "has": "uLong ZEXPORT adler32("}, {"at": "crc32.c:1015", "has": "unsigned long ZEXPORT crc32("}]` |  |  |  |  |  |
| Core utilities and public API | funzionalità |  | Compression library |  | Public C API headers, platform type configuration templates, version/compile-flag queries, error messages, and default memory allocators (zcalloc/zcfree). | zlib.h, zconf.h, zconf.h.in, zconf.h.cmakein, zutil.c, zutil.h | `[{"at": "zlib.h:86", "has": "typedef struct z_stream_s"}, {"at": "zutil.c:27", "has": "const char * ZEXPORT zlibVersion("}]` |  |  |  |  |  |
| Library self-test (example) | altro |  | Test suite |  | Self-test executable verifying compress/uncompress, gz* file I/O, small and large buffer deflate/inflate, full flush with inflateSync, and preset dictionaries. | test/example.c | `[{"at": "test/example.c:491", "has": "int main(int argc, char *argv[])"}, {"at": "test/example.c:525", "has": "test_gzio("}]` |  |  |  |  |  |
| Minigzip utility | altro |  | Test suite |  | Minimal command-line gzip utility compressing and decompressing files or stdin/stdout streams via the gz* API (or direct deflate/inflate under Z_SOLO). | test/minigzip.c | `[{"at": "test/minigzip.c:487", "has": "int main(int argc, char *argv[])"}, {"at": "test/minigzip.c:393", "has": "static void file_compress("}]` |  |  |  |  |  |
| Inflate coverage test (infcover) | altro |  | Test suite |  | Code-coverage test harness exercising error, boundary, dictionary, inflateBack, inflate_table, and inflate_fast branches in inf*.c. | test/infcover.c | `[{"at": "test/infcover.c:662", "has": "int main(void)"}, {"at": "Makefile.in:123", "has": "./infcover"}]` |  |  |  |  |  |
| Stream compression examples | altro |  | Example programs |  | Reference stdio compression/decompression filter (zpipe) with its HTML walkthrough, fixed-size block compressor (fitblk), and Huffman table-space calculator (enough). | examples/zpipe.c, examples/zlib_how.html, examples/fitblk.c, examples/enough.c | `[{"at": "examples/zpipe.c:36", "has": "int def(FILE *source, FILE *dest, int level)"}, {"at": "examples/fitblk.c:127", "has": "int main(int argc, char **argv)"}]` |  |  |  |  |  |
| Gzip manipulation examples | altro |  | Example programs |  | File-oriented gzip utilities and libraries: inflateBack decompressor (gun), in-place appender (gzappend), stream concatenator (gzjoin), crash-safe gzip log (gzlog), and stream normalizer (gznorm). | examples/gun.c, examples/gzappend.c, examples/gzjoin.c, examples/gzlog.c, examples/gzlog.h, examples/gznorm.c | `[{"at": "examples/gun.c:631", "has": "int main(int argc, char **argv)"}, {"at": "examples/gzlog.c:1", "has": "gzlog.c"}]` |  |  |  |  |  |
| Random-access index example (zran) | altro |  | Example programs |  | Builds sparse deflate checkpoints over a zlib or gzip file and extracts arbitrary byte ranges without decompressing from the start. | examples/zran.c, examples/zran.h | `[{"at": "examples/zran.c:466", "has": "int main(int argc, char **argv)"}, {"at": "examples/zran.c:491", "has": "deflate_index_build("}]` |  |  |  |  |  |
| MiniZip | altro |  | Contributed packages |  | Contributed ZIP and ZIP64 archive library (zip, unzip, ioapi, iowin32, mztools, traditional PKWARE crypt) and CLI archivers (minizip, miniunz) built on zlib. | contrib/minizip | `[{"at": "contrib/minizip/minizip.c:238", "has": "int main(int argc, char *argv[])"}, {"at": "contrib/minizip/miniunz.c:524", "has": "int main(int argc, char *argv[])"}, {"at": "contrib/minizip/Makefile.am:1", "has": "lib_LTLIBRARIES = libminizip.la"}]` |  |  |  |  |  |
| Tar-gzip extractor (untgz) | altro |  | Contributed packages |  | Contributed CLI utility that lists or extracts .tar.gz archives by reading through zlib's gz* API and writing extracted files to disk. | contrib/untgz | `[{"at": "contrib/untgz/untgz.c:599", "has": "int main(int argc,char **argv)"}, {"at": "contrib/untgz/Makefile:4", "has": "untgz: untgz.o ../../libz.a"}]` |  |  |  |  |  |
| Standalone decompressors (blast, puff, infback9) | funzionalità |  | Contributed packages |  | Contributed decompressors by Mark Adler: PKWare DCL explode decoder (blast), minimal reference deflate decoder (puff), and unsupported Deflate64 callback decoder (infback9). | contrib/blast, contrib/puff, contrib/infback9 | `[{"at": "contrib/blast/blast.c:383", "has": "int blast("}, {"at": "contrib/puff/puff.c:793", "has": "int puff("}, {"at": "contrib/infback9/infback9.h:23", "has": "inflateBack9("}]` |  |  |  |  |  |
| DotZLib (.NET wrapper) | altro |  | Contributed packages |  | Contributed C# P/Invoke wrapper around ZLIB1.dll providing Deflater, Inflater, GZipStream, and checksum classes with NUnit tests, VS.NET 2003 solution, and NAnt build. | contrib/dotzlib | `[{"at": "contrib/dotzlib/DotZLib/DotZLib.csproj:12", "has": "AssemblyName = \"DotZLib\""}, {"at": "contrib/dotzlib/DotZLib/UnitTests.cs:44", "has": "public class CircBufferTests"}]` |  |  |  |  |  |
| Ada, Pascal, Delphi, and C++ wrappers | funzionalità |  | Contributed packages |  | Contributed language bindings and stream adapters for Ada (GNAT project zlib.gpr), Delphi, Pascal, and three generations of C++ gzifstream/gzofstream iostream wrappers. | contrib/ada, contrib/delphi, contrib/pascal, contrib/iostream, contrib/iostream2, contrib/iostream3 | `[{"at": "contrib/ada/zlib.gpr:1", "has": "project Zlib is"}, {"at": "contrib/delphi/ZLib.pas:243", "has": "function deflate("}, {"at": "contrib/iostream3/zfstream.h:1", "has": "/*"}]` |  |  |  |  |  |
| Windows Visual Studio, NuGet, and assembly extras | altro |  | Contributed packages |  | Visual Studio solutions (vc9 through vc17) producing zlibwapi.dll with bundled minizip and testzlib benchmark tool, NuGet native package project (madler.zlib.redist), and GCC x86-64 assembly longest_match. | contrib/vstudio, contrib/nuget, contrib/testzlib, contrib/gcc_gvmat64 | `[{"at": "contrib/vstudio/vc17/zlibvc.sln:6", "has": "zlibvc.vcxproj"}, {"at": "contrib/nuget/nuget.csproj:5", "has": "<PackageId>madler.zlib.redist</PackageId>"}, {"at": "contrib/testzlib/testzlib.c:145", "has": "int main(int argc, char *argv[])"}]` |  |  |  |  |  |
| Unix configure and Make build | altro |  | Build and platform scripts |  | POSIX shell configure script and Makefile template that detect compiler and libc features, generate zconf.h, Makefile, and zlib.pc, compile static/shared libraries, and run tests and gcov coverage. | configure, Makefile.in, Makefile, zlib.map, zlib.pc.in | `[{"at": "configure:901", "has": "> Makefile"}, {"at": "Makefile.in:72", "has": "all: static shared"}]` |  |  |  |  |  |
| CMake build | altro |  | Build and platform scripts |  | Cross-platform CMake configuration generating zconf.h and zlib.pc, building zlib and zlibstatic libraries, and registering example and example64 CTest targets. | CMakeLists.txt, zlib.pc.cmakein | `[{"at": "CMakeLists.txt:4", "has": "project(zlib C)"}, {"at": "CMakeLists.txt:203", "has": "add_test(example example)"}]` |  |  |  |  |  |
| Platform makefiles and packaging | altro |  | Build and platform scripts |  | Platform-specific makefiles, build scripts, and packaging descriptors for Windows (GCC/MSVC/Borland), MS-DOS, Amiga, Nintendo DS (devkitARM), IBM OS/400 (make.sh + treebuild.xml), QNX, OpenWatcom, OpenVMS, and unmaintained legacy targets. | win32, msdos, amiga, nintendods, os400, qnx, watcom, old, make_vms.com, treebuild.xml | `[{"at": "win32/Makefile.gcc:69", "has": "all: $(STATICLIB) $(SHAREDLIB)"}, {"at": "os400/make.sh:158", "has": "treebuild.xml"}, {"at": "make_vms.com:1", "has": "make libz under VMS"}]` |  |  |  |  |  |
| CMake CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions matrix configuring, building, and running ctest across Ubuntu (GCC, Clang, out-of-source, -O3, Debug), Windows (MSVC Win32/x64, GCC+Ninja), and macOS (Clang, GCC-11). | .github/workflows/cmake.yml | `[{"at": ".github/workflows/cmake.yml:4", "has": "ci-cmake:"}, {"at": ".github/workflows/cmake.yml:78", "has": "ctest -C Release"}]` |  |  |  |  |  |
| Configure CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions matrix running ./configure --warn, make -j2, make test, and make cover natively on Ubuntu and macOS and under QEMU user-mode emulation for ARM, AArch64, PowerPC, and S390X. | .github/workflows/configure.yml | `[{"at": ".github/workflows/configure.yml:4", "has": "ci-configure:"}, {"at": ".github/workflows/configure.yml:123", "has": "make test"}]` |  |  |  |  |  |
| OSS-Fuzz workflow | altro |  | Repository automation | Github Actions | Pull-request CIFuzz workflow that builds and runs OSS-Fuzz zlib fuzz targets for 300 seconds and uploads crash artifacts on failure. | .github/workflows/fuzz.yml | `[{"at": ".github/workflows/fuzz.yml:8", "has": "build_fuzzers@master"}, {"at": ".github/workflows/fuzz.yml:14", "has": "run_fuzzers@master"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | Programmer or library integrator who calls the zlib C/managed API, configures and tests builds locally, or opens commits and pull requests. |  | `[{"at": "README:17", "has": "./configure; make test"}]` | README:17, zlib.h:48, .github/workflows/cmake.yml:2 |  |  |  |  |
| CLI user | attore | external |  |  | Person invoking standalone command-line utilities bundled in test/, examples/, or contrib/. |  | `[{"at": "test/minigzip.c:478", "has": "Usage:  minigzip"}]` | test/minigzip.c:478, contrib/minizip/minizip.c:238, contrib/minizip/miniunz.c:524, contrib/untgz/untgz.c:599, examples/zpipe.c:202 |  |  |  |  |
| Gzip files | filesystem | external |  |  | Compressed .gz and .tar.gz files on the host filesystem read, written, or sought by zlib's gz* layer and example/contrib tools. |  | `[{"at": "gzlib.c:235", "has": "open((const char *)path, oflag, 0666)"}, {"at": "gzwrite.c:108", "has": "write(state->fd, state->x.next, put)"}]` | gzlib.c:235, gzread.c:22, gzwrite.c:108, test/example.c:93, test/minigzip.c:415, contrib/untgz/untgz.c:652 |  |  |  |  |
| ZIP archives | filesystem | external |  |  | .zip and ZIP64 archive files on the host filesystem created and read by MiniZip via stdio or Win32 file I/O. |  | `[{"at": "contrib/minizip/ioapi.c:82", "has": "fopen_file_func"}, {"at": "contrib/minizip/zip.c:828", "has": "ZOPEN64(ziinit.z_filefunc"}]` | contrib/minizip/ioapi.c:82, contrib/minizip/iowin32.c:112, contrib/minizip/zip.c:828, contrib/minizip/unzip.c:523 |  |  |  |  |
| Local files | filesystem | external |  |  | Uncompressed input and extracted output files on the host filesystem processed by minigzip, MiniZip, untgz, gun, puff, and blast. |  | `[{"at": "test/minigzip.c:410", "has": "fopen(file, \"rb\")"}, {"at": "contrib/untgz/untgz.c:481", "has": "fopen(fname,\"wb\")"}]` | test/minigzip.c:410, test/minigzip.c:465, contrib/minizip/minizip.c:452, contrib/minizip/miniunz.c:423, contrib/untgz/untgz.c:481 |  |  |  |  |
| Generated build artifacts | filesystem | external |  |  | Files written in the build or source tree during configuration, compilation, coverage runs, or table generation (zconf.h, Makefile, zlib.pc, configure.log, libz libraries, executables, gcov files, crc32.h). |  | `[{"at": "configure:901", "has": "> Makefile"}, {"at": "CMakeLists.txt:83", "has": "configure_file("}]` | configure:568, configure:901, configure:926, CMakeLists.txt:81, CMakeLists.txt:83, crc32.c:352 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Runs the CMake, Configure, and OSS-Fuzz workflows on Ubuntu, Windows, and macOS runners and retains failure logs and crash artifacts. |  | `[{"at": ".github/workflows/cmake.yml:6", "has": "runs-on: ${{ matrix.os }}"}, {"at": ".github/workflows/fuzz.yml:5", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/cmake.yml:2, .github/workflows/configure.yml:2, .github/workflows/fuzz.yml:2 | github.actions | provider | CI and fuzzing workflow runner | workflow files triggered by push and pull request events |
| OSS-Fuzz | servizio o API | external |  |  | Google's OSS-Fuzz project infrastructure that supplies the zlib fuzz targets and runs CIFuzz builds and fuzzing sessions. |  | `[{"at": ".github/workflows/fuzz.yml:10", "has": "oss-fuzz-project-name: 'zlib'"}]` | .github/workflows/fuzz.yml:8, .github/workflows/fuzz.yml:14 |  | provider | continuous fuzzing harness and execution service | CIFuzz GitHub Actions on pull requests |
| Ubuntu APT repositories | servizio o API | external |  |  | Supplies GCC cross-compilers, C libraries, and qemu-user packages for ARM, AArch64, PowerPC, and S390X CI jobs. |  | `[{"at": ".github/workflows/configure.yml:104", "has": "sudo apt-get install -y"}]` | .github/workflows/configure.yml:103, .github/workflows/configure.yml:104 |  | provider | package source for cross-compilers and QEMU emulators | apt-get install during Ubuntu CI matrix jobs |
| Chocolatey | servizio o API | external |  |  | Installs the Ninja build tool on windows-latest GitHub Actions runners. |  | `[{"at": ".github/workflows/cmake.yml:66", "has": "choco install --no-progress ninja"}]` | .github/workflows/cmake.yml:66 |  | provider | Windows package source for Ninja | choco install during Windows CI matrix jobs |

## 4. Flows

### In-memory stream compression

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Deflate compressor, Checksums, Core utilities and public API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Deflate compressor | deflateInit/deflate/deflateEnd or compress/compress2 C API calls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | compressed byte stream in caller's output buffer with integrity trailer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Deflate compressor | uncompressed input buffer and compression level | attiva | compress.c:22 | int ZEXPORT compress2( |
| 2 | Deflate compressor | Core utilities and public API | default allocator setup for deflate_state | usa | deflate.c:397 | strm->zalloc = zcalloc; |
| 3 | Deflate compressor | Checksums | uncompressed input bytes for Adler-32 or CRC-32 update | chiama | deflate.c:228 | adler32(strm->adler, buf, len) |
| 4 | Deflate compressor | Developer | compressed zlib, raw deflate, or gzip stream bytes | trasferisce | compress.c:56 | *destLen = stream.total_out; |

### In-memory stream decompression

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Inflate decompressor, Checksums, Core utilities and public API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Inflate decompressor | inflateInit/inflate/inflateEnd or uncompress/uncompress2 C API calls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | decompressed byte buffer verified against stream checksum |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Inflate decompressor | compressed input buffer | attiva | uncompr.c:27 | int ZEXPORT uncompress2( |
| 2 | Inflate decompressor | Core utilities and public API | default allocator setup for inflate_state | usa | inflate.c:192 | strm->zalloc = zcalloc; |
| 3 | Inflate decompressor | Checksums | decoded output bytes for Adler-32 or CRC-32 verification | chiama | inflate.c:419 | crc32(check, buf, len) : adler32(check, buf, len) |
| 4 | Inflate decompressor | Developer | verified uncompressed bytes | trasferisce | uncompr.c:71 | *destLen = stream.total_out; |

### Gzip file writing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Gzip file I/O, Deflate compressor, Checksums, Gzip files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gzip file I/O | gzopen/gzdopen, gzwrite/gzprintf/gzputs, and gzclose API calls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Gzip files | RFC 1952 .gz file written and flushed on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Gzip file I/O | file path, write mode, and uncompressed data | attiva | gzlib.c:260 | gzFile ZEXPORT gzopen( |
| 2 | Gzip file I/O | Deflate compressor | buffered uncompressed bytes with gzip header settings | chiama | gzwrite.c:124 | ret = deflate(strm, flush); |
| 3 | Deflate compressor | Checksums | uncompressed bytes for gzip CRC-32 trailer | chiama | deflate.c:232 | crc32(strm->adler, buf, len) |
| 4 | Gzip file I/O | Gzip files | compressed gzip blocks and trailer written to file descriptor | scrive | gzwrite.c:108 | write(state->fd, state->x.next, put) |

### Gzip file reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Gzip file I/O, Gzip files, Inflate decompressor, Checksums |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gzip file I/O | gzopen/gzdopen, gzread/gzfread/gzgets, and gzclose API calls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | decompressed payload bytes (or transparent pass-through for non-gzip files) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Gzip file I/O | file path and read request | attiva | gzread.c:345 | int ZEXPORT gzread( |
| 2 | Gzip files | Gzip file I/O | raw compressed bytes read from OS file descriptor | legge | gzread.c:22 | ret = read(state->fd, buf + *have, get); |
| 3 | Gzip file I/O | Inflate decompressor | gzip stream input buffer | chiama | gzread.c:173 | ret = inflate(strm, Z_NO_FLUSH); |
| 4 | Inflate decompressor | Checksums | decoded bytes for CRC-32 check | chiama | inflate.c:419 | crc32(check, buf, len) |
| 5 | Gzip file I/O | Developer | decompressed bytes returned to caller buffer | trasferisce | gzread.c:366 | gz_read(state, buf, len) |

### File compression with minigzip

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Minigzip utility, Local files, Gzip file I/O, Gzip files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Minigzip utility | minigzip [-1..-9] [-f\|-h\|-r] FILE |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Gzip files | compressed FILE.gz created on disk |
| state change | Local files | original FILE unlinked after compression |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Minigzip utility | file path and compression flags | attiva | test/minigzip.c:573 | file_compress(*argv, outmode); |
| 2 | Local files | Minigzip utility | uncompressed input file bytes | legge | test/minigzip.c:410 | in = fopen(file, "rb"); |
| 3 | Minigzip utility | Gzip file I/O | output .gz path and input chunks | chiama | test/minigzip.c:415 | out = gzopen(outfile, mode); |
| 4 | Gzip file I/O | Gzip files | compressed .gz file bytes | scrive | gzwrite.c:108 | write(state->fd, state->x.next, put) |
| 5 | Minigzip utility | Local files | removal of original uncompressed file | scrive | test/minigzip.c:422 | unlink(file); |

### File decompression with minigzip

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Minigzip utility, Gzip file I/O, Gzip files, Local files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Minigzip utility | minigzip -d FILE.gz (or gunzip invocation) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local files | decompressed file written on disk |
| state change | Gzip files | source FILE.gz unlinked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Minigzip utility | compressed .gz file path with -d flag | attiva | test/minigzip.c:557 | file_uncompress(*argv); |
| 2 | Minigzip utility | Gzip file I/O | input .gz path to open and read | chiama | test/minigzip.c:460 | in = gzopen(infile, "rb"); |
| 3 | Gzip files | Gzip file I/O | compressed .gz bytes | legge | gzread.c:22 | ret = read(state->fd, buf + *have, get); |
| 4 | Gzip file I/O | Minigzip utility | decompressed chunks | trasferisce | test/minigzip.c:375 | len = gzread(in, buf, sizeof(buf)); |
| 5 | Minigzip utility | Local files | restored uncompressed file bytes | scrive | test/minigzip.c:379 | fwrite(buf, 1, (unsigned)len, out) |
| 6 | Minigzip utility | Gzip files | removal of source .gz file | scrive | test/minigzip.c:473 | unlink(infile); |

### ZIP archive creation with MiniZip

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, MiniZip, Local files, Deflate compressor, Checksums, ZIP archives |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | MiniZip | minizip [-o] [-a] [-0..-9] ARCHIVE FILES... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | ZIP archives | ZIP or ZIP64 archive created or appended on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | MiniZip | archive name, options, and input file paths | attiva | contrib/minizip/minizip.c:238 | int main(int argc, char *argv[]) |
| 2 | Local files | MiniZip | input file contents | legge | contrib/minizip/minizip.c:464 | size_read = fread(buf,1,size_buf,fin); |
| 3 | MiniZip | Checksums | input chunks for entry CRC-32 | chiama | contrib/minizip/zip.c:1376 | crc32(zi->ci.crc32,buf,(uInt)len) |
| 4 | MiniZip | Deflate compressor | raw deflate stream encoding of each entry | chiama | contrib/minizip/zip.c:1435 | err=deflate(&zi->ci.stream,  Z_NO_FLUSH); |
| 5 | MiniZip | ZIP archives | local headers, compressed payloads, and central directory | scrive | contrib/minizip/zip.c:1340 | ZWRITE64(zi->z_filefunc,zi->filestream |

### ZIP archive extraction with MiniZip

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, MiniZip, ZIP archives, Inflate decompressor, Checksums, Local files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | MiniZip | miniunz [-e\|-x\|-l] [-o] [-d DIR] ARCHIVE [FILE] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local files | archived entries extracted to disk (or listed to stdout with -l) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | MiniZip | archive path and extraction or list flags | attiva | contrib/minizip/miniunz.c:524 | int main(int argc, char *argv[]) |
| 2 | ZIP archives | MiniZip | central directory and compressed entry bytes | legge | contrib/minizip/unzip.c:1603 | ZREAD64(pfile_in_zip_read_info->z_filefunc |
| 3 | MiniZip | Inflate decompressor | raw deflate compressed entry stream | chiama | contrib/minizip/unzip.c:1721 | err=inflate(&pfile_in_zip_read_info->stream,flush); |
| 4 | MiniZip | Checksums | decompressed entry bytes for CRC-32 verification | chiama | contrib/minizip/unzip.c:1735 | crc32(pfile_in_zip_read_info->crc32,bufBefore |
| 5 | MiniZip | Local files | extracted files written to target directory | scrive | contrib/minizip/miniunz.c:445 | fwrite(buf,(unsigned)err,1,fout) |

### Tar-gzip archive extraction with untgz

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Tar-gzip extractor (untgz), Gzip file I/O, Gzip files, Local files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tar-gzip extractor (untgz) | untgz [-l] ARCHIVE.tgz [FILES...] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local files | tar archive members extracted to local filesystem |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Tar-gzip extractor (untgz) | .tar.gz archive path and optional member filters | attiva | contrib/untgz/untgz.c:599 | int main(int argc,char **argv) |
| 2 | Tar-gzip extractor (untgz) | Gzip file I/O | open request for .tar.gz file | chiama | contrib/untgz/untgz.c:652 | f = gzopen(TGZfile,"rb"); |
| 3 | Gzip files | Gzip file I/O | compressed .tar.gz bytes | legge | gzread.c:22 | ret = read(state->fd, buf + *have, get); |
| 4 | Gzip file I/O | Tar-gzip extractor (untgz) | 512-byte tar header and payload blocks | trasferisce | contrib/untgz/untgz.c:403 | len = gzread(in, &buffer, BLOCKSIZE); |
| 5 | Tar-gzip extractor (untgz) | Local files | extracted archive member files | scrive | contrib/untgz/untgz.c:532 | fwrite(&buffer,sizeof(char),bytes,outfile) |

### Callback-based gzip decompression (gun)

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Gzip manipulation examples, Gzip files, Inflate decompressor, Checksums, Local files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gzip manipulation examples | gun [-t] [FILE.gz ...] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Local files | decompressed file written on disk with metadata copied |
| state change | Gzip files | source compressed file unlinked after successful decompression |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Gzip manipulation examples | gzip or .Z file paths | attiva | examples/gun.c:631 | int main(int argc, char **argv) |
| 2 | Gzip files | Gzip manipulation examples | compressed input blocks read via callback | legge | examples/gun.c:103 | read(me->infile, next, ret) |
| 3 | Gzip manipulation examples | Inflate decompressor | callback-driven inflateBack decoding | chiama | examples/gun.c:475 | ret = inflateBack(strm, in, indp, out, &outd); |
| 4 | Gzip manipulation examples | Checksums | output blocks for CRC-32 trailer check | chiama | examples/gun.c:137 | me->crc = crc32(me->crc, buf, len); |
| 5 | Gzip manipulation examples | Local files | decompressed file output and metadata | scrive | examples/gun.c:145 | write(me->outfile, buf, ret) |
| 6 | Gzip manipulation examples | Gzip files | removal of source compressed file after successful decode | scrive | examples/gun.c:592 | unlink(inname); |

### Random-access stream indexing and extraction (zran)

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Random-access index example (zran), Gzip files, Inflate decompressor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Random-access index example (zran) | zran FILE [OFFSET] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CLI user | requested slice of decompressed data on stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Random-access index example (zran) | compressed file path and optional byte offset | attiva | examples/zran.c:466 | int main(int argc, char **argv) |
| 2 | Gzip files | Random-access index example (zran) | compressed stream bytes | legge | examples/zran.c:472 | FILE *in = fopen(argv[1], "rb"); |
| 3 | Random-access index example (zran) | Inflate decompressor | block-boundary inflate pass and dictionary-primed seek decode | chiama | examples/zran.c:187 | ret = inflate(&strm, Z_BLOCK); |
| 4 | Random-access index example (zran) | CLI user | extracted uncompressed slice written to stdout | trasferisce | examples/zran.c:523 | fwrite(buf, 1, got, stdout); |

### Standard-stream piping with zpipe

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Stream compression examples, Deflate compressor, Inflate decompressor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Stream compression examples | zpipe [-d] < source > dest |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CLI user | transformed zlib stream on stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Stream compression examples | stdin bytes and optional -d flag | attiva | examples/zpipe.c:176 | int main(int argc, char **argv) |
| 2 | Stream compression examples | Deflate compressor | 16 KB input chunks for compression | chiama | examples/zpipe.c:67 | ret = deflate(&strm, flush); |
| 3 | Stream compression examples | Inflate decompressor | 16 KB compressed chunks for decompression | chiama | examples/zpipe.c:125 | ret = inflate(&strm, Z_NO_FLUSH); |
| 4 | Stream compression examples | CLI user | compressed or decompressed stream on stdout | trasferisce | examples/zpipe.c:70 | fwrite(out, 1, have, dest) |

### Managed .NET compression via DotZLib

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, DotZLib (.NET wrapper), Deflate compressor, Inflate decompressor, Gzip file I/O, Checksums |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | DotZLib (.NET wrapper) | C# API calls to Deflater, Inflater, GZipStream, CRC32Checksum, and AdlerChecksum |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Deflate compressor | compressed bytes delivered via DataAvailable event |
| returned value | Inflate decompressor | decompressed bytes delivered via DataAvailable event |
| state change | Gzip file I/O | gzip files read or written through native ZLIB1.dll |
| returned value | Checksums | updated CRC-32 or Adler-32 value |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | DotZLib (.NET wrapper) | managed byte buffers or GZipStream file paths | attiva | contrib/dotzlib/DotZLib/Deflater.cs:54 | public override void Add( |
| 2 | DotZLib (.NET wrapper) | Deflate compressor | P/Invoke deflate calls into ZLIB1.dll | chiama | contrib/dotzlib/DotZLib/Deflater.cs:69 | err = deflate(ref _ztream |
| 3 | DotZLib (.NET wrapper) | Inflate decompressor | P/Invoke inflate calls into ZLIB1.dll | chiama | contrib/dotzlib/DotZLib/Inflater.cs:67 | err = inflate(ref _ztream |
| 4 | DotZLib (.NET wrapper) | Gzip file I/O | P/Invoke gzopen/gzread/gzwrite calls into ZLIB1.dll | chiama | contrib/dotzlib/DotZLib/GZipStream.cs:56 | gzopen(fileName |
| 5 | DotZLib (.NET wrapper) | Checksums | P/Invoke crc32 and adler32 calls into ZLIB1.dll | chiama | contrib/dotzlib/DotZLib/ChecksumImpl.cs:140 | _current = crc32( |

### Standalone deflate and DCL decompression (puff and blast)

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, Standalone decompressors (blast, puff, infback9), Local files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Standalone decompressors (blast, puff, infback9) | puff -w FILE or blast < FILE.pk |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CLI user | decompressed output written to stdout without linking libz |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | Standalone decompressors (blast, puff, infback9) | compressed deflate or PKWare DCL input file | attiva | contrib/puff/pufftest.c:88 | int main(int argc, char **argv) |
| 2 | Local files | Standalone decompressors (blast, puff, infback9) | raw compressed stream bytes | legge | contrib/puff/pufftest.c:70 | fopen(name, "rb") |
| 3 | Standalone decompressors (blast, puff, infback9) | CLI user | decompressed bytes on stdout | trasferisce | contrib/puff/pufftest.c:158 | fwrite(dest, 1, destlen, stdout); |

### Unix configure, build, and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Unix configure and Make build, Generated build artifacts, Library self-test (example), Minigzip utility, Deflate compressor, Inflate decompressor, Gzip file I/O, Gzip files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Unix configure and Make build | ./configure && make test |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | compiled libz static/shared libraries and test binaries |
| state change | Gzip files | temporary test gzip file created and removed by test target |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Unix configure and Make build | ./configure and make test commands | attiva | Makefile.in:6 | ./configure; make test |
| 2 | Unix configure and Make build | Generated build artifacts | generated zconf.h, Makefile, zlib.pc, libz.a, and libz.so.1.3.1 | scrive | configure:901 | > Makefile |
| 3 | Unix configure and Make build | Minigzip utility | pipe round-trip test of static, shared, and 64-bit minigzip | attiva | Makefile.in:86 | ./minigzip \| ${QEMU_RUN} ./minigzip -d |
| 4 | Unix configure and Make build | Library self-test (example) | self-test execution with temporary .gz path | attiva | Makefile.in:86 | ./example $$TMPST |
| 5 | Library self-test (example) | Deflate compressor | small, large, flush, and dictionary compression checks | chiama | test/example.c:183 | err = deflate(&c_stream, Z_NO_FLUSH); |
| 6 | Library self-test (example) | Inflate decompressor | decompression, sync, and dictionary verification | chiama | test/example.c:221 | err = inflate(&d_stream, Z_NO_FLUSH); |
| 7 | Library self-test (example) | Gzip file I/O | gzopen/gzwrite/gzread/gzseek round-trip check | chiama | test/example.c:93 | file = gzopen(fname, "wb"); |
| 8 | Gzip file I/O | Gzip files | temporary test .gz file written and read back | scrive | gzwrite.c:108 | write(state->fd, state->x.next, put) |

### Inflate branch coverage testing (make cover)

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Unix configure and Make build, Inflate coverage test (infcover), Inflate decompressor, Generated build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Unix configure and Make build | ./configure --cover && make cover |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | gcov coverage files produced for inflate sources |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Unix configure and Make build | make cover invocation | attiva | Makefile.in:121 | cover: infcover |
| 2 | Unix configure and Make build | Inflate coverage test (infcover) | execution of ./infcover binary | attiva | Makefile.in:123 | ./infcover |
| 3 | Inflate coverage test (infcover) | Inflate decompressor | crafted compressed streams and OOM fault injections | chiama | test/infcover.c:422 | ret = inflate(&strm, Z_NO_FLUSH); |
| 4 | Unix configure and Make build | Generated build artifacts | gcov branch coverage reports for inf*.c | scrive | Makefile.in:124 | gcov inf*.c |

### CMake configuration, build, and CTest run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CMake build, Generated build artifacts, Library self-test (example) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CMake build | cmake -S . -B build && cmake --build build && ctest |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | compiled zlib/zlibstatic libraries and example/minigzip executables |
| returned value | Library self-test (example) | CTest pass/fail exit status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CMake build | cmake configure and build commands | attiva | CMakeLists.txt:4 | project(zlib C) |
| 2 | CMake build | Generated build artifacts | generated zconf.h, zlib.pc, shared/static libraries, and test binaries | scrive | CMakeLists.txt:83 | configure_file( |
| 3 | CMake build | Library self-test (example) | CTest execution of example and example64 | attiva | CMakeLists.txt:203 | add_test(example example) |

### CMake CI matrix build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CMake CI workflow, Chocolatey, CMake build, Library self-test (example) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CMake CI workflow | push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CMake CI workflow | matrix pass/fail status and CMake error logs on failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request event | attiva | .github/workflows/cmake.yml:2 | on: [push, pull_request] |
| 2 | Github Actions | CMake CI workflow | matrix jobs across Ubuntu, Windows, and macOS | attiva | .github/workflows/cmake.yml:4 | ci-cmake: |
| 3 | CMake CI workflow | Chocolatey | Ninja installation on Windows runners | usa | .github/workflows/cmake.yml:66 | choco install --no-progress ninja |
| 4 | CMake CI workflow | CMake build | cmake generate and build invocations | attiva | .github/workflows/cmake.yml:69 | cmake -S |
| 5 | CMake CI workflow | Library self-test (example) | ctest test execution | attiva | .github/workflows/cmake.yml:78 | ctest -C Release |

### Configure CI matrix build, cross-compilation, and coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Configure CI workflow, Ubuntu APT repositories, Unix configure and Make build, Inflate coverage test (infcover) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Configure CI workflow | push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Configure CI workflow | matrix pass/fail status and configure.log artifact on failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request event | attiva | .github/workflows/configure.yml:2 | on: [push, pull_request] |
| 2 | Github Actions | Configure CI workflow | 11 native and cross-architecture matrix jobs | attiva | .github/workflows/configure.yml:4 | ci-configure: |
| 3 | Configure CI workflow | Ubuntu APT repositories | cross-compiler and QEMU package installs | usa | .github/workflows/configure.yml:104 | sudo apt-get install -y |
| 4 | Configure CI workflow | Unix configure and Make build | ./configure --warn, make -j2, and make test | attiva | .github/workflows/configure.yml:110 | /configure ${{ matrix.configure-args }} |
| 5 | Configure CI workflow | Inflate coverage test (infcover) | make cover execution (under QEMU when cross-compiling) | attiva | .github/workflows/configure.yml:124 | make cover |

### Pull-request fuzzing with OSS-Fuzz

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, OSS-Fuzz workflow, OSS-Fuzz |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | OSS-Fuzz workflow | pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | OSS-Fuzz workflow | fuzzing pass/fail status and crash artifact upload on failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request event | attiva | .github/workflows/fuzz.yml:2 | on: [pull_request] |
| 2 | Github Actions | OSS-Fuzz workflow | Fuzzing job dispatch | attiva | .github/workflows/fuzz.yml:4 | Fuzzing: |
| 3 | OSS-Fuzz workflow | OSS-Fuzz | CIFuzz build and 300-second fuzzing run for project zlib | chiama | .github/workflows/fuzz.yml:14 | run_fuzzers@master |

### Platform-specific library builds

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Platform makefiles and packaging, Compression library, Generated build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Platform makefiles and packaging | make -f win32/Makefile.gcc, nmake -f win32/Makefile.msc, sh os400/make.sh, or @make_vms.com |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | target-platform library archive/DLL and test executables |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Platform makefiles and packaging | target-specific make, nmake, wmake, DCL, or OS/400 shell invocation | attiva | win32/Makefile.gcc:12 | make -fwin32/Makefile.gcc |
| 2 | Platform makefiles and packaging | Compression library | compilation of the 15 root C library sources | usa | win32/Makefile.gcc:65 | OBJS = adler32.o compress.o crc32.o |
| 3 | Platform makefiles and packaging | Generated build artifacts | platform-specific static/shared library and test binaries | scrive | win32/Makefile.gcc:90 | $(SHAREDLIB): win32/zlib.def |

### Static CRC table header generation (MAKECRCH)

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Checksums, Generated build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Checksums | standalone binary compiled from crc32.c with -DMAKECRCH |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | regenerated crc32.h lookup table header |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Checksums | compilation and execution of crc32.c with -DMAKECRCH | attiva | crc32.c:516 | int main(void) |
| 2 | Checksums | Generated build artifacts | generated 32-bit and 64-bit CRC-32 lookup tables written to crc32.h | scrive | crc32.c:352 | out = fopen("crc32.h", "w"); |

### C++, Ada, and Delphi/Pascal wrapper calls

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Ada, Pascal, Delphi, and C++ wrappers, Gzip file I/O, Deflate compressor, Inflate decompressor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Ada, Pascal, Delphi, and C++ wrappers | C++ gzofstream/gzifstream, Ada ZLib package, or Delphi/Pascal ZLib calls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Gzip file I/O | gzip files read or written via C++ streams |
| returned value | Deflate compressor | compressed stream returned to foreign-language caller |
| returned value | Inflate decompressor | decompressed stream returned to foreign-language caller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Ada, Pascal, Delphi, and C++ wrappers | C++ iostream, Ada, or Pascal/Delphi compression calls | attiva | contrib/iostream3/zfstream.cc:51 | gzfilebuf::open( |
| 2 | Ada, Pascal, Delphi, and C++ wrappers | Gzip file I/O | gzopen/gzread/gzwrite calls from C++ gzfilebuf | chiama | contrib/iostream3/zfstream.cc:67 | gzopen(name, char_mode) |
| 3 | Ada, Pascal, Delphi, and C++ wrappers | Deflate compressor | deflate calls from Delphi/Pascal and Ada wrappers | chiama | contrib/delphi/ZLib.pas:304 | deflate(strm, Z_FINISH) |
| 4 | Ada, Pascal, Delphi, and C++ wrappers | Inflate decompressor | inflate calls from Ada and Delphi/Pascal wrappers | chiama | contrib/ada/zlib.adb:362 | Thin.Inflate_Init |

### Visual Studio zlibwapi DLL and NuGet packaging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Windows Visual Studio, NuGet, and assembly extras, Compression library, MiniZip, Generated build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Windows Visual Studio, NuGet, and assembly extras | Visual Studio solution build (vc9..vc17) and NuGet pack of contrib/nuget/nuget.csproj |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated build artifacts | zlibwapi.dll, static libs, test binaries, and platform NuGet .nupkg artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Windows Visual Studio, NuGet, and assembly extras | Visual Studio build and dotnet/MSBuild NuGet pack invocation | attiva | contrib/vstudio/readme.txt:21 | vcbuild /rebuild |
| 2 | Windows Visual Studio, NuGet, and assembly extras | Compression library | compilation of core zlib C sources into zlibwapi.dll and zlibstat.lib | usa | contrib/vstudio/vc17/zlibvc.vcxproj:820 | deflate.c |
| 3 | Windows Visual Studio, NuGet, and assembly extras | MiniZip | compilation of zip, unzip, ioapi, and iowin32 into zlibwapi.dll | usa | contrib/vstudio/vc17/zlibvc.vcxproj:843 | zip.c |
| 4 | Windows Visual Studio, NuGet, and assembly extras | Generated build artifacts | zlibwapi.dll, PDB symbols, and madler.zlib.redist NuGet package | scrive | contrib/nuget/nuget.csproj:24 | zlibwapi.dll |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cmake-project | . | CMakeLists.txt |
| makefile | . | Makefile.in |
| makefile | contrib/minizip | contrib/minizip/Makefile |
| autotools-project | contrib/minizip | contrib/minizip/Makefile.am |
| makefile | contrib/blast | contrib/blast/Makefile |
| makefile | contrib/puff | contrib/puff/Makefile |
| makefile | contrib/untgz | contrib/untgz/Makefile |
| makefile | contrib/untgz | contrib/untgz/Makefile.msc |
| gnat-project | contrib/ada | contrib/ada/zlib.gpr |
| dotnet-project | contrib/dotzlib/DotZLib | contrib/dotzlib/DotZLib/DotZLib.csproj |
| nant-project | contrib/dotzlib | contrib/dotzlib/DotZLib.build |
| dotnet-project | contrib/nuget | contrib/nuget/nuget.csproj |
| makefile | contrib/delphi | contrib/delphi/zlibd32.mak |
| makefile | contrib/pascal | contrib/pascal/zlibd32.mak |
| visual-studio-solution | contrib/vstudio/vc9 | contrib/vstudio/vc9/zlibvc.sln |
| visual-studio-solution | contrib/vstudio/vc10 | contrib/vstudio/vc10/zlibvc.sln |
| visual-studio-solution | contrib/vstudio/vc11 | contrib/vstudio/vc11/zlibvc.sln |
| visual-studio-solution | contrib/vstudio/vc12 | contrib/vstudio/vc12/zlibvc.sln |
| visual-studio-solution | contrib/vstudio/vc14 | contrib/vstudio/vc14/zlibvc.sln |
| visual-studio-solution | contrib/vstudio/vc17 | contrib/vstudio/vc17/zlibvc.sln |
| makefile | win32 | win32/Makefile.gcc |
| makefile | win32 | win32/Makefile.msc |
| makefile | win32 | win32/Makefile.bor |
| makefile | msdos | msdos/Makefile.bor |
| makefile | msdos | msdos/Makefile.dj2 |
| makefile | msdos | msdos/Makefile.emx |
| makefile | msdos | msdos/Makefile.msc |
| makefile | msdos | msdos/Makefile.tc |
| makefile | amiga | amiga/Makefile.pup |
| makefile | amiga | amiga/Makefile.sas |
| makefile | watcom | watcom/watcom_f.mak |
| makefile | watcom | watcom/watcom_l.mak |
| makefile | nintendods | nintendods/Makefile |
| makefile | old | old/Makefile.emx |
| makefile | old | old/Makefile.riscos |
| makefile | old | old/descrip.mms |
| makefile | old/os2 | old/os2/Makefile.os2 |

## 6. Modules

| name | root | tool | manifest | also_manifests | lockfile | languages | toolchains | technologies | targets | build | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zlib | . | cmake | CMakeLists.txt | Makefile.in, configure, win32/Makefile.gcc, win32/Makefile.msc, win32/Makefile.bor, msdos/Makefile.bor, msdos/Makefile.dj2, msdos/Makefile.emx, msdos/Makefile.msc, msdos/Makefile.tc, amiga/Makefile.pup, amiga/Makefile.sas, watcom/watcom_f.mak, watcom/watcom_l.mak, nintendods/Makefile, os400/make.sh, make_vms.com, old/Makefile.emx, old/Makefile.riscos, old/descrip.mms, old/os2/Makefile.os2, contrib/delphi/zlibd32.mak, contrib/pascal/zlibd32.mak |  | c, assembly, cmake, makefile, shell, dcl, xml | `[{"tool": "cmake", "version": "2.4.4...3.15.0", "declared_in": "CMakeLists.txt:1"}, {"tool": "gcc", "version": "11 (macOS CI matrix)", "declared_in": ".github/workflows/cmake.yml:57"}, {"tool": "clang", "version": null, "declared_in": ".github/workflows/cmake.yml:29"}, {"tool": "msvc", "version": null, "declared_in": ".github/workflows/cmake.yml:38"}, {"tool": "ninja", "version": null, "declared_in": ".github/workflows/cmake.yml:49"}, {"tool": "make", "version": null, "declared_in": ".github/workflows/configure.yml:118"}, {"tool": "gcov", "version": null, "declared_in": "Makefile.in:124"}]` | c, cmake, ctest, make, nmake, posix-shell, gcc, clang, msvc, ninja, mingw, pkg-config, gcov, qemu, github-actions, oss-fuzz, chocolatey, apt, devkitarm, openwatcom, borland-cpp, djgpp, sas-c, os400-qshell, openvms-dcl, qnx-qpg | zlib (SHARED), zlibstatic (STATIC), example, minigzip, example64, minigzip64, libz.a, libz.so.1.3.1, examplesh, minigzipsh, infcover | `{"command": "cmake --build . --config Release", "declared_in": ".github/workflows/cmake.yml:75"}` | `{"command": "ctest -C Release --output-on-failure --max-width 120", "declared_in": ".github/workflows/cmake.yml:78", "runner": "ctest"}` |
| minizip | contrib/minizip | make | contrib/minizip/Makefile | contrib/minizip/configure.ac, contrib/minizip/Makefile.am, contrib/minizip/make_vms.com |  | c, makefile, autoconf, automake, dcl | `[{"tool": "cc", "version": null, "declared_in": "contrib/minizip/Makefile:1"}, {"tool": "autoconf", "version": null, "declared_in": "contrib/minizip/configure.ac:4"}, {"tool": "automake", "version": null, "declared_in": "contrib/minizip/configure.ac:6"}, {"tool": "libtool", "version": null, "declared_in": "contrib/minizip/configure.ac:7"}]` | c, make, autoconf, automake, libtool, pkg-config, win32-api, zlib, bzip2-optional | miniunz, minizip, libminizip.la, miniunzip | `{"command": "make", "declared_in": "contrib/minizip/Makefile:10"}` | `{"command": "make test", "declared_in": "contrib/minizip/Makefile:18", "runner": "make"}` |
| blast | contrib/blast | make | contrib/blast/Makefile |  |  | c, makefile | `[{"tool": "cc", "version": null, "declared_in": "contrib/blast/Makefile:2"}]` | c, make | blast | `{"command": "make blast", "declared_in": "contrib/blast/Makefile:1"}` | `{"command": "make test", "declared_in": "contrib/blast/Makefile:4", "runner": "make"}` |
| puff | contrib/puff | make | contrib/puff/Makefile |  |  | c, makefile | `[{"tool": "cc", "version": null, "declared_in": "contrib/puff/Makefile:13"}, {"tool": "gcov", "version": null, "declared_in": "contrib/puff/Makefile:39"}]` | c, make, gcov | puff, puft | `{"command": "make puff", "declared_in": "contrib/puff/Makefile:3"}` | `{"command": "make test", "declared_in": "contrib/puff/Makefile:9", "runner": "make"}` |
| untgz | contrib/untgz | make | contrib/untgz/Makefile | contrib/untgz/Makefile.msc |  | c, makefile | `[{"tool": "cc", "version": null, "declared_in": "contrib/untgz/Makefile:1"}, {"tool": "msvc", "version": null, "declared_in": "contrib/untgz/Makefile.msc:1"}]` | c, make, nmake, zlib | untgz, untgz.exe | `{"command": "make", "declared_in": "contrib/untgz/Makefile:4"}` |  |
| DotZLib | contrib/dotzlib/DotZLib | dotnet | contrib/dotzlib/DotZLib/DotZLib.csproj | contrib/dotzlib/DotZLib.sln, contrib/dotzlib/DotZLib.build |  | csharp, xml | `[{"tool": "dotnet-framework", "version": "1.1.4322 (Visual Studio .NET 2003)", "declared_in": "contrib/dotzlib/DotZLib/DotZLib.csproj:70"}, {"tool": "nant", "version": null, "declared_in": "contrib/dotzlib/DotZLib.build:2"}]` | csharp, dotnet, pinvoke, nunit, nant, visual-studio, zlib |  | `{"command": "nant", "declared_in": "contrib/dotzlib/readme.txt:48"}` |  |
| nuget | contrib/nuget | dotnet | contrib/nuget/nuget.csproj | contrib/nuget/nuget.sln |  | xml | `[{"tool": "dotnet", "version": "net6.0", "declared_in": "contrib/nuget/nuget.csproj:4"}, {"tool": "msbuild", "version": "Microsoft.Build.NoTargets/3.5.6", "declared_in": "contrib/nuget/nuget.csproj:1"}]` | dotnet, msbuild, nuget, zlib |  |  |  |
| Zlib | contrib/ada | gnat | contrib/ada/zlib.gpr |  |  | ada | `[{"tool": "gnatmake", "version": "3.15+", "declared_in": "contrib/ada/readme.txt:39"}]` | ada, gnat, zlib | test.adb, mtest.adb, read.adb, buffer_demo | `{"command": "gnatmake -Pzlib.gpr", "declared_in": "contrib/ada/readme.txt:41"}` |  |
|  | contrib/vstudio | msbuild | contrib/vstudio/vc17/zlibvc.sln | contrib/vstudio/vc9/zlibvc.sln, contrib/vstudio/vc10/zlibvc.sln, contrib/vstudio/vc11/zlibvc.sln, contrib/vstudio/vc12/zlibvc.sln, contrib/vstudio/vc14/zlibvc.sln |  | c, xml | `[{"tool": "msvc", "version": "vc9..vc17 (v143 in vc17)", "declared_in": "contrib/vstudio/vc17/zlibvc.vcxproj:62"}]` | c, msbuild, visual-studio, win32-api, zlib, minizip | zlibvc, zlibstat, testzlib, testzlibdll, minizip, miniunz |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | note |
| --- | --- | --- | --- | --- |
| links | minizip | zlib | contrib/minizip/Makefile:4 | Links ../../libz.a in Makefile and -lz in Makefile.am:25 |
| links | untgz | zlib | contrib/untgz/Makefile:4 | Links ../../libz.a (or ..\..\zlib.lib in Makefile.msc:4) and builds root zlib if missing |
| ffi | DotZLib | zlib | contrib/dotzlib/DotZLib/Deflater.cs:21 | P/Invoke bindings against ZLIB1.dll across Deflater.cs, Inflater.cs, GZipStream.cs, ChecksumImpl.cs, and DotZLib.cs |
| links | Zlib | zlib | contrib/ada/zlib.gpr:13 | Ada thin/thick binding linking -lz |
| compiles | contrib/vstudio | zlib | contrib/vstudio/vc17/zlibvc.vcxproj:817 | Compiles the 15 root zlib C sources into zlibwapi.dll and zlibstat.lib |
| compiles | contrib/vstudio | minizip | contrib/vstudio/vc17/zlibvc.vcxproj:829 | Bundles ioapi.c, iowin32.c, unzip.c, zip.c into zlibwapi.dll and builds minizip/miniunz projects |
| packages | nuget | contrib/vstudio | contrib/nuget/nuget.csproj:24 | Packages Windows zlibwapi.dll and zlibwapi.pdb from ../vstudio/vc17/ |
| packages | nuget | zlib | contrib/nuget/nuget.csproj:34 | Packages prebuilt Linux libz.so and macOS libz.dylib binaries into madler.zlib.redist |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/cmake.yml:2, .github/workflows/configure.yml:2, .github/workflows/fuzz.yml:2 | github.actions | .github/workflows/cmake.yml, .github/workflows/configure.yml, .github/workflows/fuzz.yml |
| OSS-Fuzz | servizio o API | .github/workflows/fuzz.yml:8, .github/workflows/fuzz.yml:14 |  | .github/workflows/fuzz.yml |
| Ubuntu APT repositories | servizio o API | .github/workflows/configure.yml:103, .github/workflows/configure.yml:104 |  | .github/workflows/configure.yml |
| Chocolatey | servizio o API | .github/workflows/cmake.yml:66 |  | .github/workflows/cmake.yml |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| zlib | test/example.c::main | test/example.c:491 | self-test executable run by make test and ctest |
| zlib | test/minigzip.c::main | test/minigzip.c:487 | minimal gzip CLI run by make test and directly by users |
| zlib | test/infcover.c::main | test/infcover.c:662 | inflate branch-coverage harness run by make cover |
| zlib | crc32.c::main | crc32.c:516 | conditional table generator compiled only with -DMAKECRCH |
| zlib | configure | configure:1 | POSIX shell script generating zconf.h, Makefile, and zlib.pc |
| zlib | os400/make.sh | os400/make.sh:1 | OS/400 Qshell build script compiling modules and service program from treebuild.xml |
| zlib | make_vms.com | make_vms.com:1 | OpenVMS DCL build procedure |
| minizip | contrib/minizip/minizip.c::main | contrib/minizip/minizip.c:238 | ZIP/ZIP64 archive creation CLI |
| minizip | contrib/minizip/miniunz.c::main | contrib/minizip/miniunz.c:524 | ZIP/ZIP64 archive listing and extraction CLI |
| blast | contrib/blast/blast.c::main | contrib/blast/blast.c:446 | PKWare DCL explode CLI filter compiled with -DTEST |
| puff | contrib/puff/pufftest.c::main | contrib/puff/pufftest.c:88 | standalone deflate test driver (puff and coverage binary puft) |
| untgz | contrib/untgz/untgz.c::main | contrib/untgz/untgz.c:599 | .tar.gz archive listing and extraction CLI |
| contrib/vstudio | contrib/testzlib/testzlib.c::main | contrib/testzlib/testzlib.c:145 | Windows benchmark/test executable built by testzlib and testzlibdll projects |
| Zlib | contrib/ada/test.adb::Test | contrib/ada/test.adb:25 | Ada binding test executable declared in contrib/ada/zlib.gpr:6 |
| Zlib | contrib/ada/mtest.adb::MTest | contrib/ada/mtest.adb:20 | Ada memory-buffer test executable declared in contrib/ada/zlib.gpr:6 |
| Zlib | contrib/ada/read.adb::Read | contrib/ada/read.adb:19 | Ada stream-reading demo declared in contrib/ada/zlib.gpr:6 |
| Zlib | contrib/ada/buffer_demo.adb::Buffer_Demo | contrib/ada/buffer_demo.adb:25 | Ada buffer demo declared in contrib/ada/zlib.gpr:6 |
|  | examples/enough.c::main | examples/enough.c:498 | standalone Huffman table space calculator (no build manifest) |
|  | examples/fitblk.c::main | examples/fitblk.c:127 | standalone fixed-output-size compression example |
|  | examples/gun.c::main | examples/gun.c:631 | standalone inflateBack gzip/.Z decompressor example |
|  | examples/gzappend.c::main | examples/gzappend.c:466 | standalone in-place gzip appender example |
|  | examples/gzjoin.c::main | examples/gzjoin.c:427 | standalone gzip stream concatenator example |
|  | examples/gznorm.c::main | examples/gznorm.c:458 | standalone multi-member gzip normalizer example |
|  | examples/zpipe.c::main | examples/zpipe.c:176 | canonical stdin/stdout deflate/inflate example |
|  | examples/zran.c::main | examples/zran.c:466 | standalone random-access stream indexer example |
|  | contrib/iostream/test.cpp::main | contrib/iostream/test.cpp:4 | legacy C++ iostream wrapper test (no build manifest) |
|  | contrib/iostream2/zstream_test.cpp::main | contrib/iostream2/zstream_test.cpp:6 | legacy C++ zstream wrapper test (no build manifest) |
|  | contrib/iostream3/test.cc::main | contrib/iostream3/test.cc:11 | standard C++ gzifstream/gzofstream test (no build manifest) |
|  | contrib/pascal/example.pas::example | contrib/pascal/example.pas:14 | Pascal port of test/example.c (no build manifest) |

### library_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| zlib | initializes deflate stream with default wrapper | deflate.c::deflateInit_ | deflate.c:371 |
| zlib | initializes deflate stream with configurable windowBits, memLevel, and strategy | deflate.c::deflateInit2_ | deflate.c:379 |
| zlib | incremental LZ77+Huffman compression step | deflate.c::deflate | deflate.c:946 |
| zlib | frees deflate stream state | deflate.c::deflateEnd | deflate.c:1258 |
| zlib | resets deflate state without reallocating | deflate.c::deflateReset | deflate.c:695 |
| zlib | updates compression level and strategy mid-stream | deflate.c::deflateParams | deflate.c:752 |
| zlib | loads preset compression dictionary | deflate.c::deflateSetDictionary | deflate.c:550 |
| zlib | attaches custom RFC 1952 gzip header | deflate.c::deflateSetHeader | deflate.c:705 |
| zlib | one-shot memory buffer compression | compress.c::compress | compress.c:63 |
| zlib | one-shot memory buffer compression with level | compress.c::compress2 | compress.c:22 |
| zlib | upper bound on compressed output size | compress.c::compressBound | compress.c:72 |
| zlib | initializes inflate stream | inflate.c::inflateInit_ | inflate.c:218 |
| zlib | initializes inflate stream for zlib, gzip, or raw deflate | inflate.c::inflateInit2_ | inflate.c:178 |
| zlib | incremental decompression step | inflate.c::inflate | inflate.c:590 |
| zlib | frees inflate stream state | inflate.c::inflateEnd | inflate.c:1266 |
| zlib | resets inflate state | inflate.c::inflateReset | inflate.c:130 |
| zlib | supplies preset dictionary on Z_NEED_DICT | inflate.c::inflateSetDictionary | inflate.c:1298 |
| zlib | skips corrupt bytes until next full flush point | inflate.c::inflateSync | inflate.c:1375 |
| zlib | initializes callback-based inflateBack decoder | infback.c::inflateBackInit_ | infback.c:25 |
| zlib | callback-driven raw deflate decompression | infback.c::inflateBack | infback.c:242 |
| zlib | frees inflateBack state | infback.c::inflateBackEnd | infback.c:621 |
| zlib | one-shot memory buffer decompression | uncompr.c::uncompress | uncompr.c:82 |
| zlib | one-shot memory decompression reporting consumed input length | uncompr.c::uncompress2 | uncompr.c:27 |
| zlib | opens a .gz file on disk for reading, writing, or appending | gzlib.c::gzopen | gzlib.c:260 |
| zlib | 64-bit-offset alias for gzopen | gzlib.c::gzopen64 | gzlib.c:265 |
| zlib | attaches a gzFile stream to an existing file descriptor | gzlib.c::gzdopen | gzlib.c:270 |
| zlib | sets internal I/O buffer size for a gzFile | gzlib.c::gzbuffer | gzlib.c:294 |
| zlib | reads decompressed bytes from a gzFile | gzread.c::gzread | gzread.c:345 |
| zlib | stdio fread-compatible read from a gzFile | gzread.c::gzfread | gzread.c:377 |
| zlib | reads a line from a gzFile | gzread.c::gzgets | gzread.c:499 |
| zlib | compresses and writes bytes to a gzFile | gzwrite.c::gzwrite | gzwrite.c:237 |
| zlib | stdio fwrite-compatible write to a gzFile | gzwrite.c::gzfwrite | gzwrite.c:261 |
| zlib | formatted printf-style write to a gzFile | gzwrite.c::gzprintf | gzwrite.c:430 |
| zlib | dispatches close to gzclose_r or gzclose_w | gzclose.c::gzclose | gzclose.c:11 |
| zlib | computes running Adler-32 checksum | adler32.c::adler32 | adler32.c:128 |
| zlib | combines two Adler-32 checksums | adler32.c::adler32_combine | adler32.c:158 |
| zlib | computes running CRC-32 checksum | crc32.c::crc32 | crc32.c:1015 |
| zlib | combines two CRC-32 checksums | crc32.c::crc32_combine | crc32.c:1029 |
| zlib | returns runtime library version string | zutil.c::zlibVersion | zutil.c:27 |
| zlib | returns bitmask of compile-time types and build options | zutil.c::zlibCompileFlags | zutil.c:31 |
| zlib | maps zlib status code to human-readable message | zutil.c::zError | zutil.c:131 |
| minizip | creates or opens a ZIP/ZIP64 archive for writing | contrib/minizip/zip.c::zipOpen2_64 | contrib/minizip/zip.c:897 |
| minizip | starts a new compressed or encrypted entry in a ZIP archive | contrib/minizip/zip.c::zipOpenNewFileInZip3_64 | contrib/minizip/zip.c:1265 |
| minizip | writes data to the current ZIP entry | contrib/minizip/zip.c::zipWriteInFileInZip | contrib/minizip/zip.c:1365 |
| minizip | writes ZIP central directory and closes archive | contrib/minizip/zip.c::zipClose | contrib/minizip/zip.c:1833 |
| minizip | opens a ZIP/ZIP64 archive for reading | contrib/minizip/unzip.c::unzOpen64 | contrib/minizip/unzip.c:702 |
| minizip | opens current ZIP entry with optional password | contrib/minizip/unzip.c::unzOpenCurrentFilePassword | contrib/minizip/unzip.c:1517 |
| minizip | reads decompressed bytes from current ZIP entry | contrib/minizip/unzip.c::unzReadCurrentFile | contrib/minizip/unzip.c:1552 |
| minizip | closes ZIP archive opened for reading | contrib/minizip/unzip.c::unzClose | contrib/minizip/unzip.c:711 |
| blast | decompresses PKWare DCL imploded stream via callbacks | contrib/blast/blast.c::blast | contrib/blast/blast.c:383 |
| puff | minimal reference raw-deflate decompressor | contrib/puff/puff.c::puff | contrib/puff/puff.c:793 |
|  | unsupported Deflate64 callback decompressor | contrib/infback9/infback9.c::inflateBack9 | contrib/infback9/infback9.c:212 |
|  | opens or recovers a crash-safe appendable gzip log file | examples/gzlog.c::gzlog_open | examples/gzlog.c:867 |
|  | appends an entry to a crash-safe gzip log | examples/gzlog.c::gzlog_write | examples/gzlog.c:997 |
|  | builds a sparse random-access index over a deflate/gzip stream | examples/zran.c::deflate_index_build | examples/zran.c:132 |
|  | extracts uncompressed bytes starting at an arbitrary offset | examples/zran.c::deflate_index_extract | examples/zran.c:330 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| zlib | test/example.c:491 | test/example.c::main | ctest |
| zlib | test/minigzip.c:487 | test/minigzip.c::main | make |
| zlib | test/infcover.c:662 | test/infcover.c::main | make |
| minizip | contrib/minizip/Makefile:18 | contrib/minizip/minizip.c::main | make |
| blast | contrib/blast/Makefile:4 | contrib/blast/blast.c::main | make |
| puff | contrib/puff/Makefile:9 | contrib/puff/pufftest.c::main | make |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:48 | contrib/dotzlib/DotZLib/UnitTests.cs::CircBufferTests.SinglePutGet | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:62 | contrib/dotzlib/DotZLib/UnitTests.cs::CircBufferTests.BlockPutGet | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:85 | contrib/dotzlib/DotZLib/UnitTests.cs::ChecksumTests.CRC32_Null | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:98 | contrib/dotzlib/DotZLib/UnitTests.cs::ChecksumTests.CRC32_Data | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:119 | contrib/dotzlib/DotZLib/UnitTests.cs::ChecksumTests.Adler_Null | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:132 | contrib/dotzlib/DotZLib/UnitTests.cs::ChecksumTests.Adler_Data | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:156 | contrib/dotzlib/DotZLib/UnitTests.cs::InfoTests.Info_Version | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:173 | contrib/dotzlib/DotZLib/UnitTests.cs::DeflateInflateTests.Deflate_Init | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:193 | contrib/dotzlib/DotZLib/UnitTests.cs::DeflateInflateTests.Deflate_Compress | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:213 | contrib/dotzlib/DotZLib/UnitTests.cs::DeflateInflateTests.Inflate_Init | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:227 | contrib/dotzlib/DotZLib/UnitTests.cs::DeflateInflateTests.Inflate_Expand | nunit |
| DotZLib | contrib/dotzlib/DotZLib/UnitTests.cs:248 | contrib/dotzlib/DotZLib/UnitTests.cs::GZipStreamTests.GZipStream_WriteRead | nunit |
| Zlib | contrib/ada/test.adb:25 | contrib/ada/test.adb::Test | ada-binary |

### workflow

| module | what | at |
| --- | --- | --- |
| zlib | CMake matrix build and CTest on push and pull_request | .github/workflows/cmake.yml:2 |
| zlib | Configure, native/QEMU cross-build, make test, and make cover on push and pull_request | .github/workflows/configure.yml:2 |
| zlib | OSS-Fuzz CIFuzz build and 300-second fuzz run on pull_request | .github/workflows/fuzz.yml:2 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Chocolatey | installs Ninja on Windows GitHub Actions runners | .github/workflows/cmake.yml:66 |
| Ubuntu APT repositories | updates package index and installs cross-compilers and QEMU user-mode emulators | .github/workflows/configure.yml:103 |
| OSS-Fuzz | builds OSS-Fuzz fuzz targets for project zlib via CIFuzz action | .github/workflows/fuzz.yml:8 |
| OSS-Fuzz | runs OSS-Fuzz fuzzers for 300 seconds via CIFuzz action | .github/workflows/fuzz.yml:14 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/gzip | .gz and .tar.gz files on the local filesystem accessed through OS open/read/write/lseek by the gz* layer and example/contrib tools | gzlib.c:235, gzread.c:22, gzwrite.c:108 | filesystem | gzwrite.c::gz_comp, gzlib.c::gz_open, test/example.c::test_gzio, test/minigzip.c::file_compress, contrib/dotzlib/DotZLib/GZipStream.cs::GZipStream, contrib/iostream3/zfstream.cc::gzfilebuf::open, examples/gzappend.c::main, examples/gzlog.c::gzlog_write, examples/gun.c::gunzip | gzread.c::gz_load, gzlib.c::gz_open, test/example.c::test_gzio, test/minigzip.c::file_uncompress, contrib/untgz/untgz.c::main, contrib/dotzlib/DotZLib/GZipStream.cs::GZipStream, contrib/iostream3/zfstream.cc::gzfilebuf::open, examples/gun.c::gunzip, examples/gzappend.c::gzscan, examples/gzjoin.c::gzcopy, examples/gzlog.c::log_open, examples/zran.c::main |
| files/zip | .zip and ZIP64 archive files read and written by MiniZip through stdio (ioapi.c) or Win32 CreateFile APIs (iowin32.c) | contrib/minizip/ioapi.c:100, contrib/minizip/iowin32.c:119 | filesystem | contrib/minizip/zip.c::zipOpen2_64, contrib/minizip/zip.c::zipWriteInFileInZip, contrib/minizip/zip.c::zipClose, contrib/minizip/ioapi.c::fopen64_file_func, contrib/minizip/iowin32.c::win32_open64_file_funcA | contrib/minizip/unzip.c::unzOpenInternal, contrib/minizip/unzip.c::unzReadCurrentFile, contrib/minizip/ioapi.c::fopen64_file_func, contrib/minizip/iowin32.c::win32_open64_file_funcA |
| files/plain | Uncompressed input and extracted output files on the local filesystem | test/minigzip.c:410, contrib/minizip/minizip.c:452, contrib/untgz/untgz.c:481 | filesystem | test/minigzip.c::file_uncompress, contrib/minizip/miniunz.c::do_extract_currentfile, contrib/untgz/untgz.c::tar, examples/gun.c::gunzip | test/minigzip.c::file_compress, contrib/minizip/minizip.c::main, contrib/puff/pufftest.c::load, contrib/testzlib/testzlib.c::ReadFileMemory |
| files/generated_build | Build-time generated headers and configuration files (zconf.h, Makefile, zlib.pc, configure.log, crc32.h) | configure:568, configure:901, CMakeLists.txt:83, crc32.c:352 | filesystem | configure:568, configure:901, configure:926, CMakeLists.txt:81, CMakeLists.txt:83, crc32.c::make_crc_table | zlib.h:34, crc32.c:145 |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| build environment variable | configure:94, Makefile.in:15, contrib/minizip/Makefile:1, .github/workflows/cmake.yml:71, .github/workflows/configure.yml:112 | CC | configure:175, Makefile.in:116, contrib/minizip/Makefile:8 |  |
| build environment variable | configure:95, Makefile.in:17, contrib/minizip/Makefile:2, contrib/puff/Makefile:1, contrib/untgz/Makefile:2, .github/workflows/cmake.yml:72, .github/workflows/configure.yml:113 | CFLAGS | configure:199, Makefile.in:116, contrib/minizip/Makefile:8, contrib/untgz/Makefile:5 |  |
| Make build variable | Makefile.in:23, configure:200 | SFLAGS | Makefile.in:203, Makefile.in:278 |  |
| build environment variable | Makefile.in:24, .github/workflows/configure.yml:114 | LDFLAGS | configure:203, Makefile.in:278 |  |
| build environment variable | Makefile.in:26 | LDSHARED | configure:235, Makefile.in:278 |  |
| build environment variable | configure:74, Makefile.in:39 | LDSHAREDLIBC | configure:74, Makefile.in:278 |  |
| cross-compilation prefix environment variable | configure:34, .github/workflows/configure.yml:115 | CHOST | configure:34 |  |
| build environment variable | configure:52, Makefile.in:35 | AR | configure:52, Makefile.in:127 |  |
| build environment variable | configure:58, Makefile.in:36 | ARFLAGS | configure:58, Makefile.in:127 |  |
| build environment variable | configure:60, Makefile.in:37 | RANLIB | configure:60, Makefile.in:128 |  |
| build environment variable | configure:66 | NM | configure:66 |  |
| build environment variable | configure:73, Makefile.in:38 | LDCONFIG | configure:73, Makefile.in:321 |  |
| build environment variable for --cover builds | configure:622 | GCC_CLASSIC | configure:622 |  |
| test runner prefix for cross-compiled tests | Makefile.in:86, .github/workflows/configure.yml:127 | QEMU_RUN | Makefile.in:86, Makefile.in:99, Makefile.in:108, Makefile.in:123 |  |
| install prefix environment variable | configure:76, Makefile.in:44, win32/Makefile.gcc:62 | prefix | configure:76, Makefile.in:45 |  |
| install exec_prefix environment variable | configure:77, Makefile.in:45, win32/Makefile.gcc:63 | exec_prefix | configure:77, Makefile.in:46 |  |
| install library directory environment variable | configure:78, Makefile.in:46 | libdir | configure:78, Makefile.in:47 |  |
| install shared library directory environment variable | configure:79, Makefile.in:47 | sharedlibdir | configure:79, Makefile.in:305 |  |
| install header directory environment variable | configure:80, Makefile.in:48 | includedir | configure:80, Makefile.in:333 |  |
| install man page directory environment variable | configure:81, Makefile.in:49 | mandir | configure:81, Makefile.in:50 |  |
| staged installation root variable | Makefile.in:303, win32/Makefile.gcc:123 | DESTDIR | Makefile.in:303, win32/Makefile.gcc:123 |  |
| Windows/DJGPP install header directory | win32/Makefile.gcc:123, msdos/Makefile.dj2:83 | INCLUDE_PATH | win32/Makefile.gcc:123, msdos/Makefile.dj2:83 |  |
| Windows/DJGPP install library directory | win32/Makefile.gcc:123, msdos/Makefile.dj2:84 | LIBRARY_PATH | win32/Makefile.gcc:123, msdos/Makefile.dj2:84 |  |
| Windows MinGW DLL install directory | win32/Makefile.gcc:123 | BINARY_PATH | win32/Makefile.gcc:123 |  |
| MinGW Makefile switch to install zlib1.dll | win32/Makefile.gcc:35 | SHARED_MODE | win32/Makefile.gcc:129 |  |
| extra preprocessor flags for Borland and MS-DOS makefiles | win32/Makefile.bor:12, msdos/Makefile.bor:21, msdos/Makefile.msc:18 | LOCAL_ZLIB | win32/Makefile.bor:12, msdos/Makefile.bor:21, msdos/Makefile.msc:18 |  |
| required toolchain path for Nintendo DS build | nintendods/Makefile:5 | DEVKITARM | nintendods/Makefile:5, nintendods/Makefile:9 |  |
| Nintendo DS library directory variable | nintendods/Makefile:44 | LIBNDS | nintendods/Makefile:44 |  |
| CMake option | CMakeLists.txt:8 | ZLIB_BUILD_EXAMPLES | CMakeLists.txt:200 | ON |
| CMake cache variable | CMakeLists.txt:10 | CMAKE_INSTALL_PREFIX | CMakeLists.txt:10 |  |
| compile-time macro disabling gz* and default allocators | configure:611, zconf.h.in:33 | Z_SOLO | zconf.h.in:243, deflate.c:394, inflate.c:190, test/example.c:37, test/minigzip.c:145 |  |
| compile-time macro prefixing all exported symbols with z_ | configure:602, zconf.h.in:17 | Z_PREFIX | zconf.h.in:17 |  |
| compile-time macro adding const to z_stream.next_in | configure:211, zconf.h.in:237 | ZLIB_CONST | zconf.h.in:237 |  |
| compile-time macro enabling internal debug traces and asserts | configure:223, zutil.h:220 | ZLIB_DEBUG | zutil.h:220 |  |
| compile-time macro for Windows CDECL DLL export/import | CMakeLists.txt:156, zconf.h.in:334 | ZLIB_DLL | zconf.h.in:334 |  |
| compile-time macro for Visual Studio WINAPI DLL export | zconf.h.in:347, contrib/vstudio/readme.txt:53 | ZLIB_WINAPI | zconf.h.in:347 |  |
| compile-time macro omitting gz* compression write paths | gzlib.c:121 | NO_GZCOMPRESS | gzlib.c:121, gzclose.c:12, test/example.c:85 |  |
| compile-time macro enabling BZip2 method in MiniZip | contrib/minizip/zip.c:129 | HAVE_BZIP2 | contrib/minizip/zip.c:129 |  |
| compile-time macro selecting Win32 CreateFile I/O in MiniZip | contrib/minizip/minizip.c:64 | USEWIN32IOAPI | contrib/minizip/minizip.c:362, contrib/minizip/miniunz.c:592 |  |
| C# conditional compilation symbol enabling DotZLib unit tests | contrib/dotzlib/DotZLib/UnitTests.cs:14, contrib/dotzlib/DotZLib.build:29 | nunit | contrib/dotzlib/DotZLib/UnitTests.cs:14 |  |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | shell | needs | in_daodan | before | runner | scope | note | also_in | from_docs | configured_in | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | zlib | . | choco, install, --no-progress, ninja, ${{ matrix.packages }} | ci | dichiarato | .github/workflows/cmake.yml:66 | choco install --no-progress ninja | Installs Ninja on Windows GitHub Actions runners before the CMake matrix build. | yes | `{"tools": [{"name": "choco", "at": ".github/workflows/cmake.yml:66"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | zlib | . | cmake, -S, ${{ matrix.src-dir \|\| '.' }}, -B, ${{ matrix.build-dir \|\| '.' }}, ${{ matrix.cmake-args }}, -D, CMAKE_BUILD_TYPE=${{ matrix.build-config \|\| 'Release' }} | ci | dichiarato | .github/workflows/cmake.yml:69 | cmake -S ${{ matrix.src-dir \|\| '.' }} | Configures the CMake build directory and generates zconf.h and zlib.pc in CI. | yes | `{"env": [{"name": "CC", "at": ".github/workflows/cmake.yml:71"}, {"name": "CFLAGS", "at": ".github/workflows/cmake.yml:72"}], "tools": [{"name": "cmake", "at": ".github/workflows/cmake.yml:69"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | zlib | . | cmake, --build, ${{ matrix.build-dir \|\| '.' }}, --config, ${{ matrix.build-config \|\| 'Release' }} | ci | dichiarato | .github/workflows/cmake.yml:75 | cmake --build ${{ matrix.build-dir \|\| '.' }} | Builds the zlib, zlibstatic, example, minigzip, and 64-bit CMake targets in CI. | yes | `{"tools": [{"name": "cmake", "at": ".github/workflows/cmake.yml:75"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-S", "${{ matrix.src-dir \|\| '.' }}", "-B", "${{ matrix.build-dir \|\| '.' }}", "${{ matrix.cmake-args }}", "-D", "CMAKE_BUILD_TYPE=${{ matrix.build-config \|\| 'Release' }}"], "declared_in": ".github/workflows/cmake.yml:69"}]` |  |  |  |  |  |  |  |
| tests | zlib | . | ctest, -C, Release, --output-on-failure, --max-width, 120 | ci | dichiarato | .github/workflows/cmake.yml:78 | ctest -C Release --output-on-failure --max-width 120 | Runs the CTest example and example64 test targets in CI. |  | `{"tools": [{"name": "ctest", "at": ".github/workflows/cmake.yml:78"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-S", "${{ matrix.src-dir \|\| '.' }}", "-B", "${{ matrix.build-dir \|\| '.' }}", "${{ matrix.cmake-args }}", "-D", "CMAKE_BUILD_TYPE=${{ matrix.build-config \|\| 'Release' }}"], "declared_in": ".github/workflows/cmake.yml:69"}, {"root": ".", "argv": ["cmake", "--build", "${{ matrix.build-dir \|\| '.' }}", "--config", "${{ matrix.build-config \|\| 'Release' }}"], "declared_in": ".github/workflows/cmake.yml:75"}]` | ctest | unit | Runs in ${{ matrix.build-dir \|\| '.' }} (in-source or ../build for the OSB matrix job). |  |  |  |  |
| prepares | zlib | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, ${{ matrix.packages }} | ci | dichiarato | .github/workflows/configure.yml:103 | sudo apt-get update | Installs cross-compilers and QEMU user-mode emulators on Ubuntu CI runners for cross-architecture matrix jobs. | yes | `{"tools": [{"name": "apt-get", "at": ".github/workflows/configure.yml:103"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | zlib | . | ${{ matrix.src-dir \|\| '.' }}/configure, ${{ matrix.configure-args }} | ci | dichiarato | .github/workflows/configure.yml:110 | /configure ${{ matrix.configure-args }} | Runs the POSIX configure script in CI to generate Makefile, zconf.h, and zlib.pc. | yes | `{"env": [{"name": "CC", "at": ".github/workflows/configure.yml:112"}, {"name": "CFLAGS", "at": ".github/workflows/configure.yml:113"}, {"name": "LDFLAGS", "at": ".github/workflows/configure.yml:114"}, {"name": "CHOST", "at": ".github/workflows/configure.yml:115"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | zlib | . | make, -j2 | ci | dichiarato | .github/workflows/configure.yml:118 | make -j2 | Compiles static, shared, and 64-bit zlib libraries and test binaries in CI. |  | `{"tools": [{"name": "make", "at": ".github/workflows/configure.yml:118"}]}` | not measured | `[{"root": ".", "argv": ["${{ matrix.src-dir \|\| '.' }}/configure", "${{ matrix.configure-args }}"], "declared_in": ".github/workflows/configure.yml:110"}]` |  |  |  |  |  |  |  |
| tests | zlib | . | make, test | ci | dichiarato | .github/workflows/configure.yml:123 | make test | Runs static, shared, and 64-bit example and minigzip tests in CI (under QEMU for cross-compiled targets). |  | `{"env": [{"name": "QEMU_RUN", "at": ".github/workflows/configure.yml:127"}], "tools": [{"name": "make", "at": ".github/workflows/configure.yml:123"}]}` | not measured | `[{"root": ".", "argv": ["${{ matrix.src-dir \|\| '.' }}/configure", "${{ matrix.configure-args }}"], "declared_in": ".github/workflows/configure.yml:110"}, {"root": ".", "argv": ["make", "-j2"], "declared_in": ".github/workflows/configure.yml:118"}]` | make | unit |  |  |  |  |  |
| tests | zlib | . | make, cover | ci | dichiarato | .github/workflows/configure.yml:124 | make cover | Builds and executes ./infcover and invokes gcov on inf*.c in CI. |  | `{"env": [{"name": "QEMU_RUN", "at": ".github/workflows/configure.yml:127"}], "tools": [{"name": "make", "at": ".github/workflows/configure.yml:124"}, {"name": "gcov", "at": "Makefile.in:124"}]}` | not measured | `[{"root": ".", "argv": ["${{ matrix.src-dir \|\| '.' }}/configure", "${{ matrix.configure-args }}"], "declared_in": ".github/workflows/configure.yml:110"}, {"root": ".", "argv": ["make", "-j2"], "declared_in": ".github/workflows/configure.yml:118"}]` | make | unit |  |  |  |  |  |
| prepares | zlib | . | ./configure | project | dichiarato | Makefile.in:6 | ./configure; make test | Probes compiler and platform headers and generates Makefile, zconf.h, and zlib.pc. |  | `{"files": [{"name": "Makefile.in", "at": "configure:871"}, {"name": "zconf.h.in", "at": "configure:568"}, {"name": "zlib.pc.in", "at": "configure:904"}]}` | not measured |  |  |  | Accepts flags including --static, --solo, --cover, --zprefix, --const, --warn, --debug, --sanitize, and --memory. | Makefile:2, README:17 |  |  |  |
| prepares | zlib | . | ./configure, --static | project | dichiarato | Makefile.in:8 | ./configure --static | Configures the build for the static library libz.a only. |  |  | not measured |  |  |  |  | configure:5 |  |  |  |
| prepares | zlib | . | ./configure, --cover | project | dichiarato | configure:135 | --cover) | Configures the build with -fprofile-arcs -ftest-coverage flags for gcov coverage analysis. |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | zlib | . | cmake, -S, ., -B, build | convention | dichiarato | CMakeLists.txt:4 | project(zlib C) | Generates an out-of-source CMake build directory and writes build/zconf.h and build/zlib.pc. |  | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:1"}]}` | not measured |  |  |  | Out-of-source CMake renames any root zconf.h to zconf.h.included (CMakeLists.txt:76). |  |  |  |  |
| builds | zlib | . | make | project | dichiarato | Makefile.in:72 | all: static shared | Compiles static and shared zlib libraries (libz.a, libz.so.1.3.1) and example/minigzip binaries. |  | `{"tools": [{"name": "make", "at": "Makefile.in:1"}]}` | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` |  |  |  |  |  |  |  |
| builds | zlib | . | make, all64 | project | dichiarato | Makefile.in:78 | all64: example64$(EXE) minigzip64$(EXE) | Builds example64 and minigzip64 with -D_FILE_OFFSET_BITS=64. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` |  |  |  |  |  |  |  |
| builds | zlib | . | make, infcover | project | dichiarato | Makefile.in:118 | infcover: infcover.o libz.a | Compiles and links the infcover inflate branch-coverage executable against libz.a. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` |  |  |  |  |  |  |  |
| builds | zlib | . | cmake, --build, build | convention | dichiarato | CMakeLists.txt:152 | add_library(zlib SHARED | Compiles zlib, zlibstatic, example, minigzip, and (if off64_t exists) example64 and minigzip64 via CMake. |  | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:1"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build"], "declared_in": "CMakeLists.txt:4"}]` |  |  |  |  |  |  |  |
| tests | zlib | . | make, test | project | dichiarato | Makefile.in:82 | test: all teststatic testshared | Builds and runs static, shared, and (when off64_t is detected) 64-bit minigzip and example self-tests. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` | make | unit |  | Makefile.in:6, README:17 |  |  |  |
| tests | zlib | . | make, teststatic | project | dichiarato | Makefile.in:84 | teststatic: static | Runs the statically linked minigzip pipe round-trip and example self-test. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` | make | unit |  |  |  |  |  |
| tests | zlib | . | make, testshared | project | dichiarato | Makefile.in:93 | testshared: shared | Runs the shared-library minigzipsh and examplesh self-tests with local library search paths. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` | make | unit |  |  |  |  |  |
| tests | zlib | . | make, test64 | project | dichiarato | Makefile.in:106 | test64: all64 | Runs the 64-bit file-offset minigzip64 and example64 self-tests. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` | make | unit |  |  |  |  |  |
| tests | zlib | . | make, cover | project | dichiarato | Makefile.in:121 | cover: infcover | Runs ./infcover and produces gcov branch-coverage statistics for inf*.c. |  | `{"tools": [{"name": "gcov", "at": "Makefile.in:124"}]}` | not measured | `[{"root": ".", "argv": ["./configure", "--cover"], "declared_in": "configure:135"}]` | make | unit |  |  |  |  |  |
| tests | zlib | . | make, minizip-test | project | dichiarato | Makefile.in:362 | minizip-test: static | Root wrapper target that builds static libz.a and runs make test inside contrib/minizip. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}]` | make | integration |  |  |  |  |  |
| tests | zlib | . | ctest, --test-dir, build, --output-on-failure | project | dichiarato | CMakeLists.txt:203 | add_test(example example) | Runs the CTest targets (example and, when off64_t exists, example64) declared in CMakeLists.txt. |  | `{"tools": [{"name": "ctest", "at": "CMakeLists.txt:20"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-S", ".", "-B", "build"], "declared_in": "CMakeLists.txt:4"}, {"root": ".", "argv": ["cmake", "--build", "build"], "declared_in": "CMakeLists.txt:152"}]` | ctest | unit |  |  |  |  |  |
| builds | zlib | . | make, -fwin32/Makefile.gcc | project | dichiarato | win32/Makefile.gcc:12 | make -fwin32/Makefile.gcc | Builds libz.a, zlib1.dll, libz.dll.a, and static/DLL test executables with MinGW/Cygwin GCC. |  | `{"tools": [{"name": "gcc", "at": "win32/Makefile.gcc:40"}, {"name": "windres", "at": "win32/Makefile.gcc:52"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | zlib | . | make, test, testdll, -fwin32/Makefile.gcc | project | dichiarato | win32/Makefile.gcc:12 | make test testdll -fwin32/Makefile.gcc | Runs static and DLL example and minigzip tests built by win32/Makefile.gcc. |  |  | not measured | `[{"root": ".", "argv": ["make", "-fwin32/Makefile.gcc"], "declared_in": "win32/Makefile.gcc:12"}]` | make | unit |  |  |  |  |  |
| builds | zlib | . | nmake, -f, win32/Makefile.msc | project | dichiarato | win32/Makefile.msc:5 | nmake -f win32/Makefile.msc | Builds zlib.lib, zlib1.dll, zdll.lib, and static/DLL test binaries with MSVC nmake. |  | `{"tools": [{"name": "cl", "at": "win32/Makefile.msc:20"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | zlib | . | nmake, -f, win32/Makefile.msc, test, testdll | project | dichiarato | win32/Makefile.msc:139 | test: example.exe minigzip.exe | Runs static and DLL example and minigzip tests built with MSVC. |  |  | not measured | `[{"root": ".", "argv": ["nmake", "-f", "win32/Makefile.msc"], "declared_in": "win32/Makefile.msc:5"}]` | nmake | unit |  |  |  |  |  |
| builds | zlib | . | make, -f, win32/Makefile.bor | project | dichiarato | win32/Makefile.bor:5 | make -f win32/Makefile.bor | Builds zlib.lib, example.exe, and minigzip.exe with Borland C++ for Win32. |  | `{"tools": [{"name": "bcc32", "at": "win32/Makefile.bor:14"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | zlib | . | make, -f, win32/Makefile.bor, test | project | dichiarato | win32/Makefile.bor:91 | test: example.exe minigzip.exe | Runs example and minigzip tests built by win32/Makefile.bor. |  |  | not measured | `[{"root": ".", "argv": ["make", "-f", "win32/Makefile.bor"], "declared_in": "win32/Makefile.bor:5"}]` | make | unit |  |  |  |  |  |
| builds | zlib | . | make, -fmakefile.dj2 | project | dichiarato | msdos/Makefile.dj2:7 | make -fmakefile.dj2 | Builds libz.a, example.exe, and minigzip.exe for MS-DOS with DJGPP. |  |  | not measured |  |  |  | msdos/ also contains Makefile.bor, Makefile.emx, Makefile.msc, and Makefile.tc; amiga/ has Makefile.pup and Makefile.sas. |  |  |  |  |
| tests | zlib | . | make, test, -fmakefile.dj2 | project | dichiarato | msdos/Makefile.dj2:7 | make test -fmakefile.dj2 | Runs example and minigzip tests for DJGPP MS-DOS builds. |  |  | not measured |  | make | unit |  |  |  |  |  |
| builds | zlib | . | wmake, -f, watcom_f.mak | project | dichiarato | watcom/watcom_f.mak:5 | wmake -f watcom_f.mak | Builds zlib_f.lib (flat model), example.exe, and minigzip.exe with OpenWatcom. |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | zlib | . | wmake, -f, watcom_l.mak | project | dichiarato | watcom/watcom_l.mak:5 | wmake -f watcom_l.mak | Builds zlib_l.lib (large model), example.exe, and minigzip.exe with OpenWatcom. |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | zlib | nintendods | make | project | dichiarato | nintendods/Makefile:89 | all: $(BUILD) | Cross-compiles libz.a for Nintendo DS ARM9 using devkitARM. |  | `{"env": [{"name": "DEVKITARM", "at": "nintendods/Makefile:5"}], "tools": [{"name": "devkitARM", "at": "nintendods/README:1"}]}` | not measured |  |  |  | nintendods/README:1 and nintendods/Makefile:20 assume the Makefile sits in contrib/nds (SOURCES := ../../). |  |  |  |  |
| builds | zlib | os400 | sh, make.sh | project | dichiarato | os400/README400:24 | sh make.sh | Compiles zlib modules and builds the OS/400 ZLIB service program and binding directories under Qshell. |  | `{"files": [{"name": "treebuild.xml", "at": "os400/make.sh:158"}]}` | not measured |  |  |  |  |  | yes | os400/make.sh:1 |  |
| prepares | minizip | contrib/minizip | autoreconf, -i | convention | dichiarato | contrib/minizip/configure.ac:4 | AC_INIT([minizip] | Generates the Autotools configure script and Makefile.in for libminizip.la. |  | `{"files": [{"name": "contrib/minizip/Makefile.am", "at": "contrib/minizip/configure.ac:31"}], "tools": [{"name": "autoconf", "at": "contrib/minizip/configure.ac:1"}, {"name": "automake", "at": "contrib/minizip/configure.ac:6"}, {"name": "libtool", "at": "contrib/minizip/configure.ac:7"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | minizip | contrib/minizip | make | project | dichiarato | contrib/minizip/Makefile:10 | all: miniunz minizip | Builds the minizip and miniunz executables linked against ../../libz.a. |  | `{"files": [{"name": "libz.a", "at": "contrib/minizip/Makefile:4"}]}` | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}, {"root": ".", "argv": ["make"], "declared_in": "Makefile.in:72"}]` |  |  |  |  |  |  |  |
| tests | minizip | contrib/minizip | make, test | project | dichiarato | contrib/minizip/Makefile:18 | test:	miniunz minizip | Runs a round-trip test zipping test.txt with ./minizip, listing with ./miniunz -l, extracting, and comparing bytes. |  |  | not measured | `[{"root": ".", "argv": ["./configure"], "declared_in": "Makefile.in:6"}, {"root": ".", "argv": ["make"], "declared_in": "Makefile.in:72"}]` | make | integration |  |  |  |  |  |
| builds | blast | contrib/blast | make, blast | project | dichiarato | contrib/blast/Makefile:1 | blast: blast.c blast.h | Compiles the standalone blast test executable with -DTEST. |  |  | not measured |  |  |  |  |  |  |  |  |
| tests | blast | contrib/blast | make, test | project | dichiarato | contrib/blast/Makefile:4 | test: blast | Decompresses test.pk through blast and compares the output against test.txt. |  |  | not measured | `[{"root": "contrib/blast", "argv": ["make", "blast"], "declared_in": "contrib/blast/Makefile:1"}]` | make | unit |  |  |  |  |  |
| builds | puff | contrib/puff | make, puff | project | dichiarato | contrib/puff/Makefile:3 | puff: puff.o pufftest.o | Compiles the standalone puff deflate decompressor test driver. |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | puff | contrib/puff | make, puft | project | dichiarato | contrib/puff/Makefile:12 | puft: puff.c puff.h pufftest.o | Compiles the gcov-instrumented puft coverage binary for puff.c. |  |  | not measured |  |  |  |  |  |  |  |  |
| tests | puff | contrib/puff | make, test | project | dichiarato | contrib/puff/Makefile:9 | test: puff | Runs puff on zeros.raw to verify basic deflate decompression. |  |  | not measured | `[{"root": "contrib/puff", "argv": ["make", "puff"], "declared_in": "contrib/puff/Makefile:3"}]` | make | unit |  |  |  |  |  |
| tests | puff | contrib/puff | make, cov | project | dichiarato | contrib/puff/Makefile:16 | cov: puft | Runs 21 deflate error/success test invocations through puft and checks gcov coverage of puff.c. |  | `{"tools": [{"name": "xxd", "at": "contrib/puff/Makefile:19"}, {"name": "gcov", "at": "contrib/puff/Makefile:39"}]}` | not measured | `[{"root": "contrib/puff", "argv": ["make", "puft"], "declared_in": "contrib/puff/Makefile:12"}]` | make | unit |  |  |  |  |  |
| builds | untgz | contrib/untgz | make | project | dichiarato | contrib/untgz/Makefile:4 | untgz: untgz.o ../../libz.a | Compiles untgz linked against ../../libz.a (invoking root ./configure and make if libz.a is missing). |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | untgz | contrib/untgz | nmake, -f, Makefile.msc | project | dichiarato | contrib/untgz/Makefile.msc:4 | untgz.exe: untgz.obj ..\..\zlib.lib | Compiles untgz.exe with MSVC linked against ..\..\zlib.lib. |  | `{"tools": [{"name": "cl", "at": "contrib/untgz/Makefile.msc:1"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | DotZLib | contrib/dotzlib | nant | project | dichiarato | contrib/dotzlib/readme.txt:48 | nant | Builds a debug DotZLib.dll with NUnit tests included using NAnt. |  | `{"tools": [{"name": "nant", "at": "contrib/dotzlib/DotZLib.build:2"}]}` | not measured |  |  |  |  |  | yes | contrib/dotzlib/DotZLib.build:18 |  |
| builds | DotZLib | contrib/dotzlib | nant, -D:debug=false, -D:nunit=false | project | dichiarato | contrib/dotzlib/readme.txt:46 | nant -D:debug=false -D:nunit=false | Builds a release DotZLib.dll without NUnit unit tests using NAnt. |  | `{"tools": [{"name": "nant", "at": "contrib/dotzlib/DotZLib.build:2"}]}` | not measured |  |  |  |  |  | yes | contrib/dotzlib/DotZLib.build:18 |  |
| tests | DotZLib | contrib/dotzlib/DotZLib | nunit-console, bin/debug/DotZLib.dll | convention | dichiarato | contrib/dotzlib/DotZLib/DotZLib.csproj:83 | nunit.framework | Runs the 12 NUnit 2 unit tests compiled into DotZLib.dll when the nunit symbol is defined. |  | `{"tools": [{"name": "nunit", "at": "contrib/dotzlib/DotZLib/UnitTests.cs:20"}]}` | not measured | `[{"root": "contrib/dotzlib", "argv": ["nant"], "declared_in": "contrib/dotzlib/readme.txt:48"}]` | nunit | unit | Requires ZLIB1.dll on PATH and NUnit 2.1+ (not vendored in the repository; DotZLib.csproj:85 points to a local E:\ path). |  |  |  | contrib/dotzlib/DotZLib/UnitTests.cs:47 |
| builds | nuget | contrib/nuget | dotnet, pack | convention | dichiarato | contrib/nuget/nuget.csproj:1 | Microsoft.Build.NoTargets/3.5.6 | Packages prebuilt native zlib libraries (zlibwapi.dll, libz.so, or libz.dylib) into the madler.zlib.redist NuGet package. |  | `{"tools": [{"name": "dotnet", "at": "contrib/nuget/nuget.csproj:4"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | Zlib | contrib/ada | gnatmake, -Pzlib.gpr | project | dichiarato | contrib/ada/readme.txt:41 | gnatmake -Pzlib.gpr | Builds the Ada binding and its four demo/test executables (test, mtest, read, buffer_demo) linked against -lz. |  | `{"tools": [{"name": "gnatmake", "at": "contrib/ada/readme.txt:41"}]}` | not measured |  |  |  | readme.txt:41 passes -L<directory where libz.a is> to locate a prebuilt libz.a. |  | yes | contrib/ada/zlib.gpr:1 |  |
| builds | contrib/vstudio | . | vcbuild, /rebuild, contrib\vstudio\vc9\zlibvc.sln, Release\|Win32 | project | dichiarato | contrib/vstudio/readme.txt:21 | vcbuild /rebuild contrib\vstudio\vc9\zlibvc.sln | Rebuilds the Visual Studio 2008 solution producing zlibwapi.dll, zlibstat, minizip, miniunz, testzlib, and testzlibdll. |  | `{"tools": [{"name": "vcbuild", "at": "contrib/vstudio/readme.txt:21"}]}` | not measured |  |  |  |  |  | yes | contrib/vstudio/vc9/zlibvc.sln:2 |  |
| builds | contrib/vstudio | . | msbuild, contrib/vstudio/vc17/zlibvc.sln | convention | dichiarato | contrib/vstudio/vc17/zlibvc.sln:2 | Microsoft Visual Studio Solution File | Builds the Visual Studio 2022 (vc17) solution for zlibwapi.dll, zlibstat, minizip, miniunz, testzlib, and testzlibdll. |  | `{"tools": [{"name": "msbuild", "at": "contrib/vstudio/vc17/zlibvc.vcxproj:2"}]}` | not measured |  |  |  | Parallel solutions also exist under vc10, vc11, vc12, and vc14. |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | runner | scope | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | Zlib | contrib/ada | ./test | proposal | proposto | Runs the compiled Ada ZLib.Ada compression/decompression test binary. | contrib/ada/zlib.gpr builds test.adb and mtest.adb as main programs, and no file declares a command to execute them. | ada-binary | integration | `[{"root": "contrib/ada", "argv": ["gnatmake", "-Pzlib.gpr"], "declared_in": "contrib/ada/readme.txt:41"}]` | contrib/ada/zlib.gpr:6, contrib/ada/test.adb:25, contrib/ada/mtest.adb:20 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CC | C compiler executable used by configure, CMake, and Makefiles. | no | zlib, minizip, untgz | prepares, builds | configure:94, configure:175, Makefile.in:15, contrib/minizip/Makefile:1, contrib/untgz/Makefile:1 | no | configure:178 | `[{"where": "ci", "at": ".github/workflows/cmake.yml:71", "how": "variable"}, {"where": "ci", "at": ".github/workflows/configure.yml:112", "how": "variable"}]` |  |
| CFLAGS | C compiler flags passed during configuration and compilation. | no | zlib, minizip, puff, untgz | prepares, builds | configure:95, configure:199, Makefile.in:17, contrib/minizip/Makefile:2, contrib/puff/Makefile:1, contrib/untgz/Makefile:2 | no | configure:199 | `[{"where": "ci", "at": ".github/workflows/cmake.yml:72", "how": "variable"}, {"where": "ci", "at": ".github/workflows/configure.yml:113", "how": "variable"}]` |  |
| LDFLAGS | Linker flags for building shared libraries and test binaries. | no | zlib | prepares, builds | configure:203, Makefile.in:24 | no | Makefile.in:24 | `[{"where": "ci", "at": ".github/workflows/configure.yml:114", "how": "variable"}]` |  |
| CHOST | Target triplet prefix used by ./configure to pick cross-compiler, ar, ranlib, and nm. | no | zlib | prepares | configure:34 | no |  | `[{"where": "ci", "at": ".github/workflows/configure.yml:115", "how": "variable"}]` | cross-compilation toolchain prefix |
| QEMU_RUN | Emulator command prefix prepended before ./minigzip, ./example, and ./infcover during make test and make cover. | no | zlib | tests | Makefile.in:86, Makefile.in:99, Makefile.in:108, Makefile.in:123 | no |  | `[{"where": "ci", "at": ".github/workflows/configure.yml:127", "how": "variable"}]` | running cross-compiled tests under QEMU |
| AR | Archiver command used to create libz.a. | no | zlib | prepares, builds | configure:52, Makefile.in:35 | no | configure:52 |  |  |
| ARFLAGS | Flags passed to AR when archiving libz.a. | no | zlib | prepares, builds | configure:58, Makefile.in:36 | no | configure:58 |  |  |
| RANLIB | Archive index generator run on libz.a. | no | zlib | prepares, builds | configure:60, Makefile.in:37 | no | configure:60 |  |  |
| NM | Symbol-list utility detected by ./configure. | no | zlib | prepares | configure:66 | no | configure:66 |  |  |
| LDSHARED | Linker command used to build the shared library libz.so/libz.dylib. | no | zlib | prepares, builds | configure:235, Makefile.in:26 | no | configure:235 |  |  |
| LDSHAREDLIBC | C runtime library flag linked into the shared library. | no | zlib | prepares, builds | configure:74, Makefile.in:39 | no | configure:74 |  |  |
| LDCONFIG | Dynamic linker cache updater invoked during make install-libs. | no | zlib | prepares, release | configure:73, Makefile.in:38 | no | configure:73 |  |  |
| GCC_CLASSIC | Optional older GCC compiler override used when ./configure --cover is requested. | no | zlib | prepares | configure:622 | no |  |  | alternate compiler for --cover coverage builds |
| prefix | Installation prefix for libraries, headers, man page, and zlib.pc. | no | zlib | prepares, release | configure:76, Makefile.in:44, win32/Makefile.gcc:62 | no | configure:76 |  |  |
| exec_prefix | Architecture-dependent installation prefix defaulting to ${prefix}. | no | zlib | prepares, release | configure:77, Makefile.in:45, win32/Makefile.gcc:63 | no | configure:77 |  |  |
| libdir | Installation directory for static library and pkg-config file. | no | zlib | prepares, release | configure:78, Makefile.in:46 | no | configure:78 |  |  |
| sharedlibdir | Installation directory for shared libraries defaulting to ${libdir}. | no | zlib | prepares, release | configure:79, Makefile.in:47 | no | configure:79 |  |  |
| includedir | Installation directory for public header files zlib.h and zconf.h. | no | zlib | prepares, release | configure:80, Makefile.in:48 | no | configure:80 |  |  |
| mandir | Installation directory for manual pages (man3/zlib.3). | no | zlib | prepares, release | configure:81, Makefile.in:49 | no | configure:81 |  |  |
| DESTDIR | Staged installation root directory prepended during make install. | no | zlib | release | Makefile.in:303, win32/Makefile.gcc:123 | no |  |  |  |
| INCLUDE_PATH | Target header install directory required by make install -fwin32/Makefile.gcc and msdos/Makefile.dj2. | no | zlib | release | win32/Makefile.gcc:123, msdos/Makefile.dj2:83 | no |  |  | MinGW and DJGPP make install |
| LIBRARY_PATH | Target library install directory required by make install -fwin32/Makefile.gcc and msdos/Makefile.dj2. | no | zlib | release | win32/Makefile.gcc:123, msdos/Makefile.dj2:84 | no |  |  | MinGW and DJGPP make install |
| BINARY_PATH | Target DLL install directory required by make install -fwin32/Makefile.gcc. | no | zlib | release | win32/Makefile.gcc:123 | no |  |  | MinGW make install |
| SHARED_MODE | Set to 1 to install the MinGW shared DLL alongside libz.a. | no | zlib | release | win32/Makefile.gcc:129 | no | win32/Makefile.gcc:35 |  | installing zlib1.dll and libz.dll.a under MinGW |
| LOCAL_ZLIB | Optional extra C preprocessor flags read by Borland and MS-DOS makefiles. | no | zlib | builds | win32/Makefile.bor:12, msdos/Makefile.bor:21, msdos/Makefile.msc:18 | no |  |  | extra preprocessor flags in Borland and MS-DOS makefiles |
| DEVKITARM | Path to the devkitARM installation required only by nintendods/Makefile. | no | zlib | builds | nintendods/Makefile:5, nintendods/Makefile:9 | no |  |  | Nintendo DS cross-compilation (nintendods/Makefile) |
| LIBNDS | Path to libnds headers referenced by nintendods/Makefile. | no | zlib | builds | nintendods/Makefile:44 | no |  |  | Nintendo DS library include path |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| doc/ and root documentation files (README, ChangeLog, FAQ, INDEX, LICENSE, zlib.3, zlib.3.pdf, .gitignore) have no node of their own. | Documentation, RFC specifications (rfc1950, rfc1951, rfc1952), man pages, and repository metadata rather than executable code. |
| No graphical or web interface (schermata) or device (dispositivo) node is modeled. | zlib is a C compression library with CLI test, example, and contributed archive utilities and no GUI or web surface. |
| The OSS-Fuzz fuzzing harness source files for zlib are outside the repository. | .github/workflows/fuzz.yml delegates build_fuzzers and run_fuzzers to google/oss-fuzz for oss-fuzz-project-name 'zlib', whose fuzz target sources live in the external google/oss-fuzz repository. |
| The NuGet package source for Microsoft.Build.NoTargets/3.5.6 is not an external service node. | contrib/nuget/nuget.csproj declares the MSBuild SDK version without naming a registry URL; MSBuild resolves it from the tool's default NuGet source. |
| old/Makefile.riscos, old/os2/Makefile.os2, and old/descrip.mms cannot build this commit as written. | They still reference c.gzio/gzio.o/gzio.obj (split into gzlib.c, gzread.c, gzwrite.c, and gzclose.c) as well as removed infblock, infcodes, and infutil sources. |
| contrib/minizip optional BZip2 compression (HAVE_BZIP2) and traditional ZIP password encryption (crypt.h) are not modeled as external integrations or authentication. | HAVE_BZIP2 is disabled by default with no bzip2 dependency declared in the repository, and ZIP encryption is archive-level symmetric obfuscation on CLI rather than user identity authentication. |
| contrib/dotzlib/DotZLib/DotZLib.csproj references nunit.framework via a machine-local HintPath (E:\apps\NUnit V2.1\bin\nunit.framework.dll) and requires uncommenting or defining -d:nunit. | The NUnit assembly is not vendored or fetched by any manifest in the repository. |

### Of the graph

| what | class |
| --- | --- |
| Dual primary build systems at the repository root (CMakeLists.txt and configure + Makefile.in) plus 21 platform-specific makefiles and build scripts all compile the same 15 root C files; they are modeled under the single root module 'zlib' rather than duplicating the library into separate modules. | shared_root |
| The root Makefile is a 5-line placeholder printing 'Please use ./configure first.' until ./configure overwrites it from Makefile.in. | build_generates_code |
| Both ./configure and CMakeLists.txt generate zconf.h (CMake renames any source-tree zconf.h to zconf.h.included and writes zconf.h into the build directory from zconf.h.cmakein). | build_generates_code |
| contrib/vstudio contains six parallel Visual Studio toolset directories (vc9, vc10, vc11, vc12, vc14, vc17) with 6 projects each (36 project files total: zlibvc, zlibstat, testzlib, testzlibdll, minizip, miniunz); they are grouped under one contrib/vstudio module pointing at vc17/zlibvc.sln with vc9..vc14 listed in also_manifests. | build_variants |
| Unmaintained legacy makefiles old/Makefile.riscos, old/os2/Makefile.os2, and old/descrip.mms still reference c.gzio/gzio.o/gzio.obj (split into gzlib.c, gzread.c, gzwrite.c, and gzclose.c) and removed infblock, infcodes, and infutil sources. | missing_file |
| examples/ (9 C files: 8 standalone programs and gzlog.c), contrib/iostream*, contrib/infback9, contrib/gcc_gvmat64, contrib/delphi/*.pas, and contrib/pascal/*.pas have no build manifests compiling them (contrib/delphi/zlibd32.mak and contrib/pascal/zlibd32.mak only compile the root C library, test/example.c, and test/minigzip.c with Borland bcc32). | no_manifest |
| entry_points.library_api lists the 56 principal exported C API functions across zlib, minizip, blast, puff, infback9, gzlog, and zran; ~30 additional minor 64-bit, keep, tune, and low-level convenience variants declared in zlib.h and zlib.map (e.g. gzputc, gzgetc_, deflateResetKeep, inflateResetKeep, deflateTune, crc32_combine_gen/op) are omitted to avoid redundancy. | not_enumerated |
| No runtime environment variables exist in any C, C++, C#, Ada, or Pascal source file (zero getenv calls); all entries in config are build-time environment variables, CMake options, or C/C# preprocessor macros. | note |
| OSS-Fuzz fuzz target sources for oss-fuzz-project-name 'zlib' live outside this repository in google/oss-fuzz. | outside_repository |
| nintendods/Makefile assumes it resides in contrib/nds (SOURCES := ../../), so running it from nintendods/ fails to locate the root C sources unless copied or adjusted. | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | zlib has no login or authentication mechanism | The repository is a C compression library and local CLI utilities with no user accounts, network services, or sessions. | no_login |
|  | no whole-system start command exists | zlib is a static/shared library with standalone CLI test and contrib executables rather than a running multi-service system. | not_started |
| zlib | zlib is not started as a service or interactive app | It compiles to a C library (libz) and one-shot CLI test/example binaries. | not_started |
| minizip | minizip is not started as a service | It compiles to a library (libminizip.la) and one-shot CLI archive utilities (minizip, miniunz). | not_started |
| blast | blast is not started as a service | It is a C library routine and one-shot stdin/stdout test filter. | not_started |
| puff | puff is not started as a service | It is a reference C routine and one-shot CLI test driver. | not_started |
| untgz | untgz is not started as a service | It is a one-shot CLI .tar.gz archive extractor. | not_started |
| DotZLib | DotZLib is not started as a service | It is a .NET class library (DotZLib.dll) wrapping ZLIB1.dll. | not_started |
| nuget | nuget is not started as a service | It is a NoTargets MSBuild packaging project producing a NuGet package. | not_started |
| Zlib | Zlib (contrib/ada) is not started as a service | It is an Ada binding library with one-shot demo/test programs. | not_started |
| contrib/vstudio | contrib/vstudio is not started as a service | It builds Windows DLL/static libraries and one-shot CLI utilities. | not_started |
| untgz | contrib/untgz has no test target or test fixtures | contrib/untgz/Makefile and Makefile.msc declare only build and clean targets. | no_tests |
| nuget | contrib/nuget has no tests | nuget.csproj only packages prebuilt native libraries and compiles no source code. | no_tests |
| contrib/vstudio | contrib/vstudio has no automated test command | The solutions build testzlib and testzlibdll, which are manual CLI benchmark utilities requiring an input file path. | no_tests |
| zlib | no interactive debug launcher is declared for zlib | zlib is not a started service and no IDE debug configuration exists; ./configure --debug (configure:143) and CMAKE_BUILD_TYPE=Debug (.github/workflows/cmake.yml:34) only enable debug symbols and -DZLIB_DEBUG assertions at build time. | no_debug |
| minizip | no debug command is declared for minizip | minizip is a library and one-shot CLI with no debug launcher. | no_debug |
| blast | no debug command is declared for blast | blast is a C library routine and one-shot CLI with no debug launcher. | no_debug |
| puff | no debug command is declared for puff | puff is a C library routine and one-shot CLI with no debug launcher. | no_debug |
| untgz | no debug command is declared for untgz | untgz is a one-shot CLI with no debug launcher (CFLAGS=-g in contrib/untgz/Makefile:2 only emits debug symbols). | no_debug |
| DotZLib | no debug command is declared for DotZLib | DotZLib is a .NET class library with no started executable or debug launcher. | no_debug |
| nuget | no debug command is declared for nuget | nuget.csproj is a NoTargets packaging project with no executable code. | no_debug |
| Zlib | no debug command is declared for Zlib (contrib/ada) | ZLib.Ada is a library and one-shot demo programs with no debug launcher. | no_debug |
| contrib/vstudio | no debug launcher command is declared for contrib/vstudio | The Visual Studio solutions define Debug build configurations but no CLI debugger invocation or started service. | no_debug |
| zlib | make install, make install-libs, make uninstall, make docs (zlib.3.pdf via groff/ps2pdf), make zconf, make zconf.h.cmakein, make clean, make mostlyclean, make distclean, make maintainer-clean, make tags (Makefile.in:302-390), plus install/uninstall/clean targets in win32/Makefile.gcc, win32/Makefile.msc, win32/Makefile.bor, msdos/*, amiga/*, watcom/*, and QNX packaging (qnx/package.qpg) | Installation, documentation generation, cleanup, editor tags, and OS packaging targets are outside the five command kinds. | other_kind |
| minizip | make clean (contrib/minizip/Makefile:28) and OpenVMS DCL build/test script contrib/minizip/make_vms.com | Cleanup target and VMS DCL helper are outside the five standard command kinds. | other_kind |
| blast | make clean (contrib/blast/Makefile:7) | Cleanup target is outside the five command kinds. | other_kind |
| puff | make clean (contrib/puff/Makefile:41) | Cleanup target is outside the five command kinds. | other_kind |
| untgz | make clean (contrib/untgz/Makefile:13) and nmake -f Makefile.msc clean (contrib/untgz/Makefile.msc:15) | Cleanup targets are outside the five command kinds. | other_kind |
| DotZLib | nant clean (contrib/dotzlib/DotZLib.build:14, contrib/dotzlib/readme.txt:50) | Cleanup target is outside the five command kinds. | other_kind |
| zlib | OSS-Fuzz fuzzer build and run in .github/workflows/fuzz.yml:8,14 | The workflow delegates to google/oss-fuzz/infra/cifuzz/actions for oss-fuzz-project-name 'zlib'; the fuzz target sources and build script live in the external google/oss-fuzz repository. | outside_repository |
| DotZLib | nunit.framework.dll dependency for DotZLib unit tests | contrib/dotzlib/DotZLib/DotZLib.csproj:85 and contrib/dotzlib/DotZLib.build:5 reference local paths outside the repository (E:\apps\NUnit V2.1 and c:/program files/NUnit V2.1/bin). | outside_repository |
| zlib | build and test commands for examples/, contrib/iostream*, contrib/infback9, contrib/gcc_gvmat64, contrib/delphi/ZLib.pas, and contrib/pascal/example.pas | None of these directories declares a build manifest compiling those files; old/Makefile.riscos, old/os2/Makefile.os2, and old/descrip.mms also cannot build this commit because they still reference removed c.gzio/gzio.o/gzio.obj and infblock/infcodes/infutil sources. | not_established |
