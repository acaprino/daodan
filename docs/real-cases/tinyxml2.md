# TinyXML-2 (`tinyxml2`)

Written by `python tests/references/case_pages.py` from the references in `examples/tinyxml2/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/leethomason/tinyxml2.git |
| commit | 9148bdf719e997d1f474be6bcc7943881046dba1 |
| licence | Zlib |
| why | Zero-dependency C++ XML DOM library built by three parallel root build systems (CMake, Meson, GNU Make) plus a nested downstream CMake find_package test project, exercising shared-root multi-target units, build variants, checked-in Doxygen docs, and filesystem I/O without network services. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 24 |
| flows | 12 |
| flow steps | 52 |
| modules | 2 |
| entry points | 22 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 5 |
| declared commands | 34 |
| proposed commands | 0 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TinyXML-2 | altro |  |  |  | Zero-dependency C++ XML DOM parser and serializer library with its standalone test suite, HTML5 printer example, three parallel build systems, release/documentation tooling, and CI workflow. | . | `[{"at": "readme.md:1", "has": "TinyXML-2"}, {"at": "CMakeLists.txt:2", "has": "project(tinyxml2 VERSION 11.0.0)"}]` |  |  |  |  |  |
| Core library | funzionalità |  | TinyXML-2 |  | Single-header, single-source C++ library (namespace tinyxml2) implementing UTF-8 XML parsing, pool-allocated DOM manipulation, visitor traversal, and XML serialization without STL, RTTI, or exceptions. | tinyxml2.h, tinyxml2.cpp | `[{"at": "tinyxml2.h:114", "has": "namespace tinyxml2"}, {"at": "CMakeLists.txt:22", "has": "add_library(tinyxml2 tinyxml2.cpp tinyxml2.h)"}]` |  |  |  |  |  |
| XML parser | funzionalità |  | Core library |  | Document facade and recursive-descent parser that loads XML from disk or memory buffers, handles UTF-8 BOM, character entities, newline/whitespace normalization, nesting-depth limits, and error diagnostics. | tinyxml2.h::XMLDocument, tinyxml2.cpp::XMLDocument, tinyxml2.h::XMLUtil, tinyxml2.cpp::XMLUtil, tinyxml2.h::StrPair, tinyxml2.cpp::StrPair | `[{"at": "tinyxml2.h:1719", "has": "class TINYXML2_LIB XMLDocument"}, {"at": "tinyxml2.cpp:2344", "has": "XMLDocument::LoadFile( const char* filename )"}, {"at": "tinyxml2.cpp:2447", "has": "XMLDocument::Parse( const char* xml, size_t nBytes )"}]` |  |  |  |  |  |
| DOM model | funzionalità |  | Core library |  | In-memory XML tree of pool-allocated nodes and attributes supporting typed attribute/text queries, tree mutation, deep cloning, null-safe handle navigation, and visitor traversal. | tinyxml2.h::XMLNode, tinyxml2.cpp::XMLNode, tinyxml2.h::XMLElement, tinyxml2.cpp::XMLElement, tinyxml2.h::XMLAttribute, tinyxml2.cpp::XMLAttribute, tinyxml2.h::XMLText, tinyxml2.cpp::XMLText, tinyxml2.h::XMLComment, tinyxml2.cpp::XMLComment, tinyxml2.h::XMLDeclaration, tinyxml2.cpp::XMLDeclaration, tinyxml2.h::XMLUnknown, tinyxml2.cpp::XMLUnknown, tinyxml2.h::XMLHandle, tinyxml2.h::XMLConstHandle, tinyxml2.h::XMLVisitor, tinyxml2.h::MemPoolT | `[{"at": "tinyxml2.h:670", "has": "class TINYXML2_LIB XMLNode"}, {"at": "tinyxml2.h:1266", "has": "class TINYXML2_LIB XMLElement"}, {"at": "tinyxml2.cpp:1072", "has": "XMLNode::ParseDeep("}]` |  |  |  |  |  |
| XML printer | funzionalità |  | Core library |  | XMLVisitor implementation and standalone streaming writer that formats pretty or compact XML with entity escaping and optional UTF-8 BOM to a FILE*, stdout, or an in-memory buffer. | tinyxml2.h::XMLPrinter, tinyxml2.cpp::XMLPrinter | `[{"at": "tinyxml2.h:2240", "has": "class TINYXML2_LIB XMLPrinter : public XMLVisitor"}, {"at": "tinyxml2.cpp:2580", "has": "XMLPrinter::XMLPrinter( FILE* file, bool compact, int depth )"}]` |  |  |  |  |  |
| Test suite | altro |  | TinyXML-2 |  | Standalone test runner, checked-in XML fixture corpus, round-trip output directory, and downstream CMake find_package consumer test project. | xmltest.cpp, resources, test | `[{"at": "xmltest.cpp:300", "has": "int main( int argc, const char ** argv )"}, {"at": "test/CMakeLists.txt:2", "has": "project(tinyxml2-test)"}]` |  |  |  |  |  |
| xmltest runner | altro |  | Test suite |  | Executable that verifies parsing, DOM APIs, UTF-8 round-trips, XMLPrinter streaming, depth limits, fuzz regressions, line tracking, and benchmarks dream.xml, or times loading a single XML file passed via argv[1]. | xmltest.cpp | `[{"at": "xmltest.cpp:300", "has": "int main( int argc, const char ** argv )"}, {"at": "xmltest.cpp:2769", "has": "Pass %d, Fail %d"}]` |  |  |  |  |  |
| Test XML fixtures | filesystem |  | Test suite |  | Checked-in XML input and expected-output files under resources/ read by xmltest from the repository working directory. | resources/dream.xml, resources/empty.xml, resources/utf8test.xml, resources/utf8testverify.xml, resources/xmltest-5330.xml, resources/xmltest-4636783552757760.xml, resources/xmltest-5662204197076992.xml, resources/xmltest-5720541257269248.xml | `[{"at": "xmltest.cpp:334", "has": "resources/dream.xml"}, {"at": "xmltest.cpp:670", "has": "resources/utf8test.xml"}, {"at": "xmltest.cpp:2438", "has": "./resources/xmltest-5330.xml"}]` |  |  |  |  |  |
| Test output directory | filesystem |  | Test suite |  | Working directory folder (resources/out/) where xmltest writes serialized XML and text files and reads them back to verify round-trip fidelity. | resources/out | `[{"at": "resources/out/readme.txt:1", "has": "create this output directory"}, {"at": "xmltest.cpp:524", "has": "./resources/out/pretty.xml"}]` |  |  |  |  |  |
| Installed package test | altro |  | Test suite |  | Nested standalone CMake project (tinyxml2-test) that locates an installed tinyxml2 via find_package(tinyxml2 REQUIRED) and builds and runs ../xmltest.cpp against it. | test | `[{"at": "test/CMakeLists.txt:2", "has": "project(tinyxml2-test)"}, {"at": "test/CMakeLists.txt:6", "has": "find_package(tinyxml2 REQUIRED)"}]` |  |  |  |  |  |
| HTML5 printer example | altro |  | TinyXML-2 |  | Contributed standalone C++ example subclassing XMLPrinter to avoid self-closing non-void HTML5 elements (its zero-argument CloseElement() no longer overrides XMLPrinter::CloseElement(bool)); not compiled by any build definition. | contrib | `[{"at": "contrib/html5-printer.cpp:58", "has": "class\tXMLPrinterHTML5 : public XMLPrinter"}, {"at": "contrib/html5-printer.cpp:93", "has": "int\tmain (void)"}]` |  |  |  |  |  |
| Build and packaging definitions | altro |  | TinyXML-2 |  | Three parallel build systems (CMake with package-config and pkg-config templates, Meson, and GNU Make) building the tinyxml2 library and xmltest executable. | CMakeLists.txt, cmake, meson.build, meson_options.txt, Makefile | `[{"at": "CMakeLists.txt:2", "has": "project(tinyxml2 VERSION 11.0.0)"}, {"at": "meson.build:22", "has": "project("}, {"at": "Makefile:24", "has": "all: xmltest staticlib"}]` |  |  |  |  |  |
| CMake build and package config | altro |  | Build and packaging definitions |  | Primary CMake build defining static or shared tinyxml2, optional CTest xmltest target, install rules, CMake config/targets export scripts, and pkg-config generation. | CMakeLists.txt, cmake | `[{"at": "CMakeLists.txt:22", "has": "add_library(tinyxml2 tinyxml2.cpp tinyxml2.h)"}, {"at": "cmake/tinyxml2-config.cmake:3", "has": "set(tinyxml2_known_comps static shared)"}, {"at": "cmake/tinyxml2.pc.in:6", "has": "Name: TinyXML2"}]` |  |  |  |  |  |
| Meson build | altro |  | Build and packaging definitions |  | Meson build defining library tinyxml2, dependency override, optional xmltest test target, header installation, and pkg-config metadata generation. | meson.build, meson_options.txt | `[{"at": "meson.build:44", "has": "lib_tinyxml2 = library("}, {"at": "meson_options.txt:22", "has": "option("}]` |  |  |  |  |  |
| GNU Make build | altro |  | Build and packaging definitions |  | GNU-style Makefile building static archive libtinyxml2.a and xmltest, with strict GCC warning target effc, test/check targets, and install/uninstall rules. | Makefile | `[{"at": "Makefile:53", "has": "libtinyxml2.a: tinyxml2.o"}, {"at": "Makefile:44", "has": "test: xmltest"}]` |  |  |  |  |  |
| Release and documentation tooling | altro |  | TinyXML-2 |  | Version synchronization helper script, Doxygen configuration, and checked-in HTML API reference documentation. | setversion.py, dox, docs | `[{"at": "setversion.py:33", "has": "usage: %prog major minor build"}, {"at": "dox:35", "has": "PROJECT_NAME           = \"TinyXML-2\""}]` |  |  |  |  |  |
| Version bump script | altro |  | Release and documentation tooling |  | Python 3 release helper that rewrites major, minor, and patch version numbers in tinyxml2.h, dox, CMakeLists.txt, and meson.build. | setversion.py | `[{"at": "setversion.py:69", "has": "fileProcess( \"tinyxml2.h\", engineRule )"}, {"at": "setversion.py:133", "has": "fileProcess(\"meson.build\", mesonRule)"}]` |  |  |  |  |  |
| API documentation | altro |  | Release and documentation tooling | Github Pages | Doxygen configuration (dox) and generated static HTML/JS/CSS API reference under docs/, configured with Jekyll include rules for GitHub Pages. | dox, docs | `[{"at": "dox:1082", "has": "HTML_OUTPUT            = docs"}, {"at": "docs/_config.yml:2", "has": "\"_*.html\""}]` |  |  |  |  |  |
| Repository automation | altro |  | TinyXML-2 |  | GitHub repository workflow definitions. | .github | `[{"at": ".github/workflows/test.yml:1", "has": "name: Test"}]` |  |  |  |  |  |
| CI test workflow | altro |  | Repository automation | Github Actions | GitHub Actions matrix workflow building, testing, installing, and find_package-verifying static/shared Debug and Release CMake+Ninja variants across Windows, macOS, and Ubuntu. | .github/workflows/test.yml | `[{"at": ".github/workflows/test.yml:9", "has": "os: [ windows-2019, macos-latest, ubuntu-20.04 ]"}, {"at": ".github/workflows/test.yml:90", "has": "ctest --build-and-test test test-static-dbg"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | The C++ developer or maintainer who integrates TinyXML-2, builds and runs xmltest or examples, updates release versions, generates docs, or pushes changes. |  | `[{"at": "readme.md:268", "has": "include the tinyxml2.cpp and"}, {"at": "setversion.py:33", "has": "usage: %prog major minor build"}]` | readme.md:268, Makefile:44, setversion.py:33, .github/workflows/test.yml:2 |  |  |  |  |
| XML files on disk | filesystem | external |  |  | Arbitrary XML files on the host filesystem opened for reading by XMLDocument::LoadFile or for writing by XMLDocument::SaveFile and XMLPrinter. |  | `[{"at": "tinyxml2.cpp:2353", "has": "callfopen( filename, \"rb\" )"}, {"at": "tinyxml2.cpp:2425", "has": "callfopen( filename, \"w\" )"}]` | tinyxml2.cpp:2353, tinyxml2.cpp:2404, tinyxml2.cpp:2425, tinyxml2.cpp:2633 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Runs the cross-platform CMake+Ninja build, test, install, and find_package verification matrix. |  | `[{"at": ".github/workflows/test.yml:31", "has": "runs-on: ${{ matrix.os }}"}]` | .github/workflows/test.yml:2, .github/workflows/test.yml:31 | github.actions | provider | CI workflow runner | workflow YAML triggered by push, pull request, and manual dispatch |
| Github Pages | servizio o API | external |  |  | Hosts the online Doxygen HTML reference documentation at http://leethomason.github.io/tinyxml2/. |  | `[{"at": "docs/_config.yml:1", "has": "include:"}, {"at": "readme.md:13", "has": "http://leethomason.github.io/tinyxml2/"}]` | docs/_config.yml:1, readme.md:13 | github.pages | provider | static hosting for generated API documentation | Jekyll configuration serving checked-in HTML files from docs/ |

## 4. Flows

### XML file loading and parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | XML files on disk, XML parser, DOM model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | XML parser | XMLDocument::LoadFile(const char*) or XMLDocument::LoadFile(FILE*) called by a host C++ application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DOM model | pool-allocated DOM tree attached to the XMLDocument, or an XMLError and line number recorded on failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | XML files on disk | XML parser | raw UTF-8 XML bytes read via fopen/fopen_s and fread | legge | tinyxml2.cpp:2404 | fread( _charBuffer, 1, size, fp ) |
| 2 | XML parser | DOM model | parsed elements, attributes, text, comments, declarations, and unknown nodes | scrive | tinyxml2.cpp:2563 | ParseDeep(p, 0, &_parseCurLineNum ) |

### In-memory XML parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | XML parser, DOM model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | XML parser | XMLDocument::Parse(const char*, size_t) called by a host C++ application |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | DOM model | in-memory DOM tree populated, or memory pools cleared with an XMLError on parse error or depth limit overflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | XML parser | DOM model | copied XML character buffer parsed after BOM and leading-whitespace handling | scrive | tinyxml2.cpp:2463 | Parse(); |
| 2 | DOM model | XML parser | node identification and nesting-depth check during recursive descent | chiama | tinyxml2.cpp:1099 | _document->Identify( p, &node, first ) |

### XML document serialization to disk

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | XML parser, DOM model, XML printer, XML files on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | XML parser | XMLDocument::SaveFile(const char*, bool) or XMLDocument::SaveFile(FILE*, bool) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | XML files on disk | serialized XML written to disk, or XML_ERROR_FILE_COULD_NOT_BE_OPENED returned when opening fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | XML parser | DOM model | document traversal request using an XMLPrinter visitor | chiama | tinyxml2.cpp:2442 | Print( &stream ); |
| 2 | DOM model | XML printer | visited document, element, attribute, text, comment, declaration, and unknown nodes | legge | tinyxml2.cpp:785 | visitor->VisitEnter( *this ) |
| 3 | XML printer | XML files on disk | pretty-printed or compact UTF-8 XML with escaped entities and optional BOM | scrive | tinyxml2.cpp:2633 | fwrite ( data , sizeof(char), size, _fp); |

### Streaming XML serialization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | XML printer, XML files on disk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | XML printer | XMLPrinter(FILE*, compact) with OpenElement, PushAttribute, PushText, and CloseElement |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | XML files on disk | XML written directly to the FILE* stream (or buffered in memory for CStr() when FILE* is null) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | XML printer | XML files on disk | streamed XML header, elements, attributes, text, comments, and declarations written directly without a DOM | scrive | tinyxml2.cpp:2633 | fwrite ( data , sizeof(char), size, _fp); |

### HTML5 printing example

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, HTML5 printer example, XML parser, DOM model, XML printer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | HTML5 printer example | main() in contrib/html5-printer.cpp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | HTML5 printer example | prints original input, standard XMLPrinter output, and XMLPrinterHTML5 output to stdout (XMLPrinterHTML5::CloseElement() at contrib/html5-printer.cpp:66 hides rather than overrides XMLPrinter::CloseElement(bool) at tinyxml2.h:2267, so VisitExit dispatches base XMLPrinter::CloseElement) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | HTML5 printer example | execution of the standalone html5-printer binary | attiva | contrib/html5-printer.cpp:93 | int	main (void) |
| 2 | HTML5 printer example | XML parser | inline HTML5 sample string | chiama | contrib/html5-printer.cpp:95 | doc.Parse (input); |
| 3 | XML parser | DOM model | parsed HTML5 node tree | scrive | tinyxml2.cpp:2463 | Parse(); |
| 4 | HTML5 printer example | DOM model | print requests with XMLPrinter and XMLPrinterHTML5 | chiama | contrib/html5-printer.cpp:104 | doc.Print (&html5); |
| 5 | DOM model | XML printer | visited nodes serialized into memory buffers | legge | tinyxml2.cpp:2481 | Accept( streamer ); |
| 6 | XML printer | HTML5 printer example | serialized XML strings via CStr() | legge | contrib/html5-printer.cpp:105 | html5.CStr() |

### Test suite execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, xmltest runner, Test XML fixtures, XML parser, DOM model, XML printer, Test output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | xmltest runner | xmltest run directly or via CTest, Meson test, or make test/check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Test output directory | nine output files written under resources/out/ |
| returned value | xmltest runner | prints Pass/Fail counts to stdout and returns gFail (0 on success) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | xmltest runner | invocation of xmltest without arguments from the repository root | attiva | Makefile:45 | ./xmltest |
| 2 | Test XML fixtures | xmltest runner | dream.xml presence check, utf8testverify.xml reference lines, and dream.xml benchmark buffer | legge | xmltest.cpp:334 | fopen( "resources/dream.xml", "r" ) |
| 3 | xmltest runner | XML parser | LoadFile and Parse calls across valid XML, malformed inputs, UTF-8, entities, and depth/fuzz regressions | chiama | xmltest.cpp:536 | doc.LoadFile( "resources/dream.xml" ) |
| 4 | Test XML fixtures | XML parser | dream.xml, empty.xml, utf8test.xml, and four depth/fuzz regression XML files | legge | xmltest.cpp:2445 | doc.LoadFile(TESTS[i]) |
| 5 | XML parser | DOM model | parsed DOM trees verified by assertions | scrive | tinyxml2.cpp:2563 | ParseDeep(p, 0, &_parseCurLineNum ) |
| 6 | xmltest runner | DOM model | node creation, query, mutation, deletion, deep copy, and visitor line-number checks | chiama | xmltest.cpp:2603 | doc.Accept(this) |
| 7 | xmltest runner | XML printer | SaveFile, Print, and direct streaming printer calls | chiama | xmltest.cpp:969 | XMLPrinter printer(printerfp) |
| 8 | DOM model | XML printer | DOM nodes serialized in pretty, compact, UTF-8, entity, and BOM tests | legge | tinyxml2.cpp:2481 | Accept( streamer ); |
| 9 | XML printer | Test output directory | serialized XML and text output files under resources/out/ | scrive | xmltest.cpp:539 | doc.SaveFile( "resources/out/dreamout.xml" ) |
| 10 | Test output directory | XML parser | saved XML output files reloaded for round-trip assertions | legge | xmltest.cpp:554 | doc2.LoadFile( "resources/out/dreamout.xml" ) |
| 11 | Test output directory | xmltest runner | utf8testout.xml and textfile.txt read back for byte-by-byte verification | legge | xmltest.cpp:698 | fopen( "resources/out/utf8testout.xml", "r" ) |

### Single-file load timing via xmltest

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, devops |
| nodes | Developer, xmltest runner, XML parser, XML files on disk, DOM model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | xmltest runner | xmltest <filename> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | xmltest runner | prints ErrorID and load, delete, and total clock timings to stdout and exits 0 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | xmltest runner | XML file path passed as argv[1] | attiva | xmltest.cpp:316 | if ( argc > 1 ) |
| 2 | xmltest runner | XML parser | timed LoadFile(argv[1]) call and document deletion | chiama | xmltest.cpp:319 | doc->LoadFile( argv[1] ); |
| 3 | XML files on disk | XML parser | contents of the target XML file | legge | tinyxml2.cpp:2404 | fread( _charBuffer, 1, size, fp ) |
| 4 | XML parser | DOM model | parsed DOM tree built and then deleted to measure load and delete time | scrive | tinyxml2.cpp:2563 | ParseDeep(p, 0, &_parseCurLineNum ) |

### CI matrix build, install, and package verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI test workflow, CMake build and package config, Core library, xmltest runner, Installed package test |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI test workflow | push, pull_request, or workflow_dispatch event on GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI test workflow | pass or fail across 6 OS x CMake matrix jobs, each verifying 4 build variants and 4 find_package runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push, pull request, or manual workflow dispatch | attiva | .github/workflows/test.yml:2 | on: [ push, pull_request, workflow_dispatch ] |
| 2 | Github Actions | CI test workflow | six matrix jobs across windows-2019, macos-latest, and ubuntu-20.04 with CMake 3.15 and 3.x | attiva | .github/workflows/test.yml:9 | os: [ windows-2019, macos-latest, ubuntu-20.04 ] |
| 3 | CI test workflow | CMake build and package config | Ninja configure, build, test, and install steps for static/shared Debug and Release variants | attiva | .github/workflows/test.yml:43 | cmake -G Ninja -S . -B build-static-dbg |
| 4 | CMake build and package config | Core library | compilation of tinyxml2.cpp/tinyxml2.h and installation of library, header, CMake config, and pkg-config files | usa | CMakeLists.txt:22 | add_library(tinyxml2 tinyxml2.cpp tinyxml2.h) |
| 5 | CMake build and package config | xmltest runner | compilation and CTest execution of xmltest against each built variant | usa | CMakeLists.txt:46 | add_executable(xmltest xmltest.cpp) |
| 6 | CI test workflow | Installed package test | ctest --build-and-test invocations against the joint install prefix for static/shared Debug and Release | attiva | .github/workflows/test.yml:90 | ctest --build-and-test test test-static-dbg |
| 7 | Installed package test | CMake build and package config | find_package(tinyxml2 REQUIRED) loading installed tinyxml2-config.cmake and exported targets | usa | test/CMakeLists.txt:6 | find_package(tinyxml2 REQUIRED) |
| 8 | Installed package test | xmltest runner | build and CTest run of ../xmltest.cpp linked to installed tinyxml2::tinyxml2 | usa | test/CMakeLists.txt:8 | add_executable(xmltest ../xmltest.cpp) |

### Meson library build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Meson build, Core library, xmltest runner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Meson build | meson setup, meson compile, and meson test |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Meson build | compiled tinyxml2 library, pkg-config metadata, and xmltest result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Meson build | Meson setup, compile, and test commands | attiva | meson.build:22 | project( |
| 2 | Meson build | Core library | compilation of tinyxml2.cpp, header install, and pkg-config file generation | usa | meson.build:44 | lib_tinyxml2 = library( |
| 3 | Meson build | xmltest runner | build and test execution of xmltest when the tests option is enabled | usa | meson.build:65 | test( |

### GNU Make static library build and test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GNU Make build, Core library, xmltest runner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | GNU Make build | make all, make test, or make check |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GNU Make build | static archive libtinyxml2.a, xmltest binary, and test output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GNU Make build | make all, staticlib, effc, test, check, or install target | attiva | Makefile:24 | all: xmltest staticlib |
| 2 | GNU Make build | Core library | compilation of tinyxml2.cpp and archiving into libtinyxml2.a | usa | Makefile:53 | libtinyxml2.a: tinyxml2.o |
| 3 | GNU Make build | xmltest runner | compilation and execution of ./xmltest | usa | Makefile:44 | test: xmltest |

### Version bump across release files

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Version bump script, Core library, API documentation, CMake build and package config, Meson build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Version bump script | python3 setversion.py <major> <minor> <build> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core library | version constants and macros updated in tinyxml2.h |
| state change | API documentation | PROJECT_NUMBER updated in dox |
| state change | CMake build and package config | project version updated in CMakeLists.txt |
| state change | Meson build | project version updated in meson.build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Version bump script | major, minor, and build version arguments | attiva | setversion.py:33 | usage: %prog major minor build |
| 2 | Version bump script | Core library | TIXML2_*_VERSION constants and TINYXML2_*_VERSION macros in tinyxml2.h | scrive | setversion.py:69 | fileProcess( "tinyxml2.h", engineRule ) |
| 3 | Version bump script | API documentation | PROJECT_NUMBER in dox | scrive | setversion.py:107 | fileProcess( "dox", doxRule ) |
| 4 | Version bump script | CMake build and package config | project(tinyxml2 VERSION ...) in CMakeLists.txt | scrive | setversion.py:123 | fileProcess( "CMakeLists.txt", cmakeRule ) |
| 5 | Version bump script | Meson build | project version string in meson.build | scrive | setversion.py:133 | fileProcess("meson.build", mesonRule) |

### API documentation generation and publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Core library, xmltest runner, API documentation, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API documentation | Doxygen generation from dox and commit of docs/ for GitHub Pages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Github Pages | static HTML API reference published at http://leethomason.github.io/tinyxml2/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API documentation | Doxygen run against dox configuration | attiva | dox:35 | PROJECT_NAME           = "TinyXML-2" |
| 2 | Core library | API documentation | Doxygen docstrings and class declarations from tinyxml2.h | legge | dox:783 | INPUT                  = tinyxml2.h |
| 3 | xmltest runner | API documentation | Example_1 through Example_4 snippets from xmltest.cpp | legge | dox:784 | xmltest.cpp |
| 4 | API documentation | Github Pages | checked-in HTML pages and Jekyll _config.yml read and served under leethomason.github.io/tinyxml2/ | legge | docs/_config.yml:2 | "_*.html" |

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
| cmake-project | test | test/CMakeLists.txt |
| meson-project | . | meson.build |
| make-project | . | Makefile |

## 6. Modules

| name | root | tool | manifest | lockfile | build_tools | targets | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tinyxml2 | . | cmake | CMakeLists.txt |  | `[{"tool": "cmake", "manifest": "CMakeLists.txt", "targets": ["tinyxml2", "xmltest"]}, {"tool": "meson", "manifest": "meson.build", "targets": ["tinyxml2", "xmltest"], "declared_in": ["meson_options.txt:22"]}, {"tool": "make", "manifest": "Makefile", "targets": ["libtinyxml2.a", "xmltest"]}]` | tinyxml2, libtinyxml2.a, xmltest | cpp, cmake, meson, makefile, python | `[{"tool": "cmake", "version": "3.15", "declared_in": "CMakeLists.txt:1"}, {"tool": "cmake", "version": "3.15 and 3.x (CI matrix)", "declared_in": ".github/workflows/test.yml:10"}, {"tool": "meson", "version": ">= 0.49.0", "declared_in": "meson.build:26"}, {"tool": "make", "version": null, "declared_in": "Makefile:1"}, {"tool": "ninja", "version": null, "declared_in": ".github/workflows/test.yml:36"}, {"tool": "msvc", "version": null, "declared_in": ".github/workflows/test.yml:15"}, {"tool": "gcc", "version": null, "declared_in": "Makefile:31"}, {"tool": "python", "version": "3", "declared_in": "setversion.py:1"}]` | cpp, cmake, meson, gnu-make, ctest, pkg-config, ninja, msvc, gcc, github-actions, doxygen, jekyll, github-pages, python | `{"command": "ctest --output-on-failure", "declared_in": "CMakeLists.txt:49", "runner": "ctest", "source": "ci", "also": ["meson test -C builddir", "make test"]}` |
| tinyxml2-test | test | cmake | test/CMakeLists.txt |  |  | xmltest | cpp, cmake | `[{"tool": "cmake", "version": "3.15", "declared_in": "test/CMakeLists.txt:1"}, {"tool": "ninja", "version": null, "declared_in": ".github/workflows/test.yml:91"}]` | cpp, cmake, ctest, ninja | `{"command": "ctest --output-on-failure", "declared_in": "test/CMakeLists.txt:11", "runner": "ctest", "source": "ci"}` |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| find_package (installed CMake package) | tinyxml2-test | tinyxml2 | test/CMakeLists.txt:6 |
| compiles ../xmltest.cpp from the root tree | tinyxml2-test | tinyxml2 | test/CMakeLists.txt:8 |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| servizio o API | .github/workflows/test.yml:1 | github.actions | .github/workflows/test.yml |
| servizio o API | docs/_config.yml:1, readme.md:13 | github.pages | docs/_config.yml |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| tinyxml2 | xmltest.cpp::main | xmltest.cpp:300 | test suite and single-file load timer executable, built as xmltest by CMakeLists.txt:46, meson.build:68, Makefile:28, and test/CMakeLists.txt:8 |
|  | contrib/html5-printer.cpp::main | contrib/html5-printer.cpp:93 | contributed HTML5 XMLPrinter subclass example, not compiled by any build system (manual g++ command in comment at contrib/html5-printer.cpp:1) |
|  | setversion.py | setversion.py:1 | Python 3 CLI release helper that updates major.minor.build in tinyxml2.h, dox, CMakeLists.txt, and meson.build |

### public_api

| module | symbol | at | how |
| --- | --- | --- | --- |
| tinyxml2 | tinyxml2.h::XMLDocument | tinyxml2.h:1719 | exported document facade: LoadFile, SaveFile, Parse, Print, Accept, NewElement/NewText/NewComment/NewDeclaration/NewUnknown, DeleteNode, DeepCopy, Clear |
| tinyxml2 | tinyxml2.h::XMLPrinter | tinyxml2.h:2240 | exported XMLVisitor and streaming serializer to FILE*, stdout, or memory buffer (CStr) |
| tinyxml2 | tinyxml2.h::XMLNode | tinyxml2.h:670 | exported DOM tree base node class |
| tinyxml2 | tinyxml2.h::XMLElement | tinyxml2.h:1266 | exported element class with typed attribute and text queries and mutators |
| tinyxml2 | tinyxml2.h::XMLAttribute | tinyxml2.h:1142 | exported attribute name/value class with typed getters and setters |
| tinyxml2 | tinyxml2.h::XMLText | tinyxml2.h:993 | exported text and CDATA node class |
| tinyxml2 | tinyxml2.h::XMLComment | tinyxml2.h:1033 | exported XML comment node class |
| tinyxml2 | tinyxml2.h::XMLDeclaration | tinyxml2.h:1072 | exported XML declaration node class |
| tinyxml2 | tinyxml2.h::XMLUnknown | tinyxml2.h:1107 | exported unknown/DOCTYPE node class |
| tinyxml2 | tinyxml2.h::XMLVisitor | tinyxml2.h:477 | exported hierarchical visitor interface for DOM traversal |
| tinyxml2 | tinyxml2.h::XMLHandle | tinyxml2.h:2055 | exported null-safe DOM navigation wrapper |
| tinyxml2 | tinyxml2.h::XMLConstHandle | tinyxml2.h:2136 | exported const null-safe DOM navigation wrapper |
| tinyxml2 | tinyxml2.h::XMLUtil | tinyxml2.h:547 | exported UTF-8, BOM, entity, and scalar conversion utilities |
| tinyxml2 | tinyxml2.h::StrPair | tinyxml2.h:133 | exported internal string-slice wrapper marked TINYXML2_LIB |

### test

| name | module | at | symbol | runner | how |
| --- | --- | --- | --- | --- | --- |
| xmltest | tinyxml2 | CMakeLists.txt:49 | xmltest.cpp::main | ctest | CTest xmltest target running xmltest from repository root with PASS_REGULAR_EXPRESSION ', Fail 0' |
| xmltest | tinyxml2 | meson.build:65 | xmltest.cpp::main | meson test | Meson test xmltest gated by option tests (default true), workdir set to repository root |
| test / check | tinyxml2 | Makefile:44 | xmltest.cpp::main | xmltest | Makefile test (Makefile:44) and check (Makefile:48) targets executing ./xmltest |
| xmltest | tinyxml2-test | test/CMakeLists.txt:11 | xmltest.cpp::main | ctest | CTest xmltest target in standalone find_package test project running ../xmltest.cpp with working directory .. |

### workflow

| name | module | at | triggers | how |
| --- | --- | --- | --- | --- |
| Test |  | .github/workflows/test.yml:1 | push, pull_request, workflow_dispatch | GitHub Actions matrix across windows-2019, macos-latest, and ubuntu-20.04 with CMake 3.15 and 3.x using Ninja |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github.actions | checks out repository sources via actions/checkout@v4 | .github/workflows/test.yml:34 |
| github.actions | configures MSVC developer toolchain on Windows via ilammy/msvc-dev-cmd@v1 | .github/workflows/test.yml:35 |
| github.actions | installs Ninja build tool via seanmiddleditch/gha-setup-ninja@master | .github/workflows/test.yml:36 |
| github.actions | installs matrix CMake 3.15 or 3.x via jwlawson/actions-setup-cmake@v2 | .github/workflows/test.yml:37 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/xml-documents | caller-specified XML files on the host filesystem, opened via fopen/fopen_s for binary reads (LoadFile) or text/binary writes (SaveFile, XMLPrinter) | tinyxml2.cpp:2344, tinyxml2.cpp:2417, tinyxml2.cpp:2580 | filesystem | tinyxml2.cpp::XMLDocument::SaveFile, tinyxml2.cpp::XMLPrinter::Print, tinyxml2.cpp::XMLPrinter::Write, tinyxml2.cpp::XMLPrinter::Putc | tinyxml2.cpp::XMLDocument::LoadFile |
| files/test-resources | checked-in XML test fixtures under resources/ (dream.xml, empty.xml, utf8test.xml, utf8testverify.xml, and four depth/fuzz regression XML files) | resources/dream.xml, resources/empty.xml, resources/utf8test.xml, resources/utf8testverify.xml, resources/xmltest-5330.xml, resources/xmltest-4636783552757760.xml, resources/xmltest-5662204197076992.xml, resources/xmltest-5720541257269248.xml | filesystem |  | xmltest.cpp::example_1, xmltest.cpp::main, xmltest.cpp::TestFileLines |
| files/test-output | output files written and reloaded by xmltest under resources/out/ (pretty.xml, compact.xml, dreamout.xml, utf8testout.xml, printer.xml, printer_1.xml, textfile.txt, test7.xml, bomtest.xml) | resources/out/readme.txt, .gitignore:5 | filesystem | xmltest.cpp::main | xmltest.cpp::main |
| files/version-metadata | source and build metadata files rewritten in-place by setversion.py (tinyxml2.h, dox, CMakeLists.txt, meson.build) | setversion.py:69, setversion.py:107, setversion.py:123, setversion.py:133 | filesystem | setversion.py::fileProcess | setversion.py::fileProcess |
| files/doxygen-html | checked-in Doxygen static HTML documentation under docs/ configured by dox and docs/_config.yml | dox:1082, docs/_config.yml:1 | filesystem |  |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| CMake build option | CMakeLists.txt:12, CMakeLists.txt:32, CMakeLists.txt:88 | BUILD_SHARED_LIBS | cmake/tinyxml2-config.cmake:45, .github/workflows/test.yml:52, .github/workflows/test.yml:70 |  |
| CMake override variable | CMakeLists.txt:11 | tinyxml2_SHARED_LIBS | CMakeLists.txt:12, cmake/tinyxml2-config.cmake:41, .github/workflows/test.yml:92 |  |
| CMake option (defaults to BUILD_TESTING) | CMakeLists.txt:5 | tinyxml2_BUILD_TESTING | CMakeLists.txt:45 |  |
| CMake option | CMakeLists.txt:67 | tinyxml2_INSTALL_PKGCONFIG | CMakeLists.txt:126 | yes |
| CMake cache path | CMakeLists.txt:69 | tinyxml2_INSTALL_PKGCONFIGDIR | CMakeLists.txt:131 |  |
| CMake cache string | CMakeLists.txt:72 | tinyxml2_INSTALL_CMAKEDIR | CMakeLists.txt:96, CMakeLists.txt:112 |  |
| Meson boolean option | meson_options.txt:22 | tests | meson.build:64 | yes |
| compile-time preprocessor macro | tinyxml2.h:55, CMakeLists.txt:31, meson.build:41 | TINYXML2_DEBUG | tinyxml2.h:80, tinyxml2.h:403, tinyxml2.cpp:2231, tinyxml2.cpp:2247, xmltest.cpp:302, xmltest.cpp:2740, xmltest.cpp:2754 |  |
| compile-time MSVC export macro | CMakeLists.txt:40, meson.build:37 | TINYXML2_EXPORT | tinyxml2.h:65 |  |
| compile-time MSVC import macro | CMakeLists.txt:32 | TINYXML2_IMPORT | tinyxml2.h:67 |  |
| compile-time large-file macro | CMakeLists.txt:34, Makefile:13 | _FILE_OFFSET_BITS |  | 64 |
| compile-time MSVC warning suppression macro | CMakeLists.txt:33, meson.build:33, xmltest.cpp:3 | _CRT_SECURE_NO_WARNINGS |  |  |
| overridable assertion macro | tinyxml2.h:79 | TIXMLASSERT | tinyxml2.h:153, tinyxml2.cpp:2312, xmltest.cpp:313 |  |
| compile-time nesting limit constant | tinyxml2.h:112 | TINYXML2_MAX_ELEMENT_DEPTH | tinyxml2.cpp:2569 | 500 |
| compiler environment variable | .github/workflows/test.yml:29 | CXX | .github/workflows/test.yml:43, Makefile:28 |  |
| compiler environment variable | .github/workflows/test.yml:30 | CC | .github/workflows/test.yml:43 |  |
| CTest runtime library search path for installed shared DLL | test/CMakeLists.txt:20 | PATH | test/CMakeLists.txt:20 |  |
| Makefile install prefix | Makefile:19 | prefix | Makefile:20, Makefile:21, Makefile:22, Makefile:60 | /usr/local |
| Makefile staging directory variable | Makefile:60 | DESTDIR | Makefile:60, Makefile:67, Makefile:68, Makefile:69, Makefile:73 |  |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | shell | configured_in | needs | in_daodan | before | runner | scope | targets | evidence | also_in | note | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | tinyxml2 |  | . | cmake, -G, Ninja, -S, ., -B, build-static-dbg, -DCMAKE_BUILD_TYPE=Debug, -DCMAKE_DEBUG_POSTFIX=d${{matrix.static_postfix}} | ci | dichiarato | .github/workflows/test.yml:43 | cmake -G Ninja -S . -B build-static-dbg | Configures the static Debug CMake build with Ninja. | yes | CMakeLists.txt:1 | `{"env": [{"name": "CXX", "at": ".github/workflows/test.yml:29"}, {"name": "CC", "at": ".github/workflows/test.yml:30"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | cmake, --build, build-static-dbg | ci | dichiarato | .github/workflows/test.yml:45 | cmake --build build-static-dbg | Builds the static Debug tinyxml2 library and xmltest executable. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:43"}]` |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | build-static-dbg | ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:47 | ctest --output-on-failure | Runs the xmltest suite against the static Debug CMake build. |  | CMakeLists.txt:49 | `{"tools": [{"name": "ctest", "at": ".github/workflows/test.yml:47"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:43"}, {"root": ".", "argv": ["cmake", "--build", "build-static-dbg"], "declared_in": ".github/workflows/test.yml:45"}]` | ctest | unit |  |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, -G, Ninja, -S, ., -B, build-shared-dbg, -DCMAKE_BUILD_TYPE=Debug, -DCMAKE_DEBUG_POSTFIX=d, -DBUILD_SHARED_LIBS=ON | ci | dichiarato | .github/workflows/test.yml:52 | cmake -G Ninja -S . -B build-shared-dbg | Configures the shared Debug CMake build with Ninja. |  | CMakeLists.txt:1 | `{"env": [{"name": "CXX", "at": ".github/workflows/test.yml:29"}, {"name": "CC", "at": ".github/workflows/test.yml:30"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | cmake, --build, build-shared-dbg | ci | dichiarato | .github/workflows/test.yml:54 | cmake --build build-shared-dbg | Builds the shared Debug tinyxml2 library and xmltest executable. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:52"}]` |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | build-shared-dbg | ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:56 | ctest --output-on-failure | Runs the xmltest suite against the shared Debug CMake build. |  | CMakeLists.txt:49 | `{"tools": [{"name": "ctest", "at": ".github/workflows/test.yml:56"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:52"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-dbg"], "declared_in": ".github/workflows/test.yml:54"}]` | ctest | unit |  |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, -G, Ninja, -S, ., -B, build-static-rel, -DCMAKE_BUILD_TYPE=Release, -DCMAKE_RELEASE_POSTFIX=${{matrix.static_postfix}} | ci | dichiarato | .github/workflows/test.yml:61 | cmake -G Ninja -S . -B build-static-rel | Configures the static Release CMake build with Ninja. | yes | CMakeLists.txt:1 | `{"env": [{"name": "CXX", "at": ".github/workflows/test.yml:29"}, {"name": "CC", "at": ".github/workflows/test.yml:30"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | cmake, --build, build-static-rel | ci | dichiarato | .github/workflows/test.yml:63 | cmake --build build-static-rel | Builds the static Release tinyxml2 library and xmltest executable. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-rel", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_RELEASE_POSTFIX=${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:61"}]` |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | build-static-rel | ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:65 | ctest --output-on-failure | Runs the xmltest suite against the static Release CMake build. |  | CMakeLists.txt:49 | `{"tools": [{"name": "ctest", "at": ".github/workflows/test.yml:65"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-rel", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_RELEASE_POSTFIX=${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:61"}, {"root": ".", "argv": ["cmake", "--build", "build-static-rel"], "declared_in": ".github/workflows/test.yml:63"}]` | ctest | unit |  |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, -G, Ninja, -S, ., -B, build-shared-rel, -DCMAKE_BUILD_TYPE=Release, -DBUILD_SHARED_LIBS=ON | ci | dichiarato | .github/workflows/test.yml:70 | cmake -G Ninja -S . -B build-shared-rel | Configures the shared Release CMake build with Ninja. |  | CMakeLists.txt:1 | `{"env": [{"name": "CXX", "at": ".github/workflows/test.yml:29"}, {"name": "CC", "at": ".github/workflows/test.yml:30"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | cmake, --build, build-shared-rel | ci | dichiarato | .github/workflows/test.yml:72 | cmake --build build-shared-rel | Builds the shared Release tinyxml2 library and xmltest executable. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-rel", "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:70"}]` |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | build-shared-rel | ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:74 | ctest --output-on-failure | Runs the xmltest suite against the shared Release CMake build. |  | CMakeLists.txt:49 | `{"tools": [{"name": "ctest", "at": ".github/workflows/test.yml:74"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-rel", "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:70"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-rel"], "declared_in": ".github/workflows/test.yml:72"}]` | ctest | unit |  |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, --install, build-shared-dbg, --prefix, install | ci | dichiarato | .github/workflows/test.yml:80 | cmake --install build-shared-dbg --prefix install | Installs the shared Debug tinyxml2 library, header, CMake config, and pkg-config file into install/. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:52"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-dbg"], "declared_in": ".github/workflows/test.yml:54"}]` |  |  | tinyxml2-test |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, --install, build-static-dbg, --prefix, install | ci | dichiarato | .github/workflows/test.yml:81 | cmake --install build-static-dbg --prefix install | Installs the static Debug tinyxml2 library and CMake export targets into install/. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:43"}, {"root": ".", "argv": ["cmake", "--build", "build-static-dbg"], "declared_in": ".github/workflows/test.yml:45"}]` |  |  | tinyxml2-test |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, --install, build-shared-rel, --prefix, install | ci | dichiarato | .github/workflows/test.yml:82 | cmake --install build-shared-rel --prefix install | Installs the shared Release tinyxml2 library and CMake export targets into install/. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-rel", "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:70"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-rel"], "declared_in": ".github/workflows/test.yml:72"}]` |  |  | tinyxml2-test |  |  |  |  |
| prepares | tinyxml2 |  | . | cmake, --install, build-static-rel, --prefix, install | ci | dichiarato | .github/workflows/test.yml:83 | cmake --install build-static-rel --prefix install | Installs the static Release tinyxml2 library and CMake export targets into install/. |  |  | `{"tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-rel", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_RELEASE_POSTFIX=${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:61"}, {"root": ".", "argv": ["cmake", "--build", "build-static-rel"], "declared_in": ".github/workflows/test.yml:63"}]` |  |  | tinyxml2-test |  |  |  |  |
| tests | tinyxml2-test |  | . | ctest, --build-and-test, test, test-static-dbg, --build-generator, Ninja, --build-options, -DCMAKE_BUILD_TYPE=Debug, -Dtinyxml2_SHARED_LIBS=NO, -DCMAKE_PREFIX_PATH=${{github.workspace}}/install, --test-command, ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:90 | ctest --build-and-test test test-static-dbg | Configures, builds, and tests test/ via find_package against the installed static Debug tinyxml2 package. | yes | test/CMakeLists.txt:11 | `{"env": [{"name": "PATH", "at": "test/CMakeLists.txt:20"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:43"}, {"root": ".", "argv": ["cmake", "--build", "build-static-dbg"], "declared_in": ".github/workflows/test.yml:45"}, {"root": ".", "argv": ["cmake", "--install", "build-static-dbg", "--prefix", "install"], "declared_in": ".github/workflows/test.yml:81"}]` | ctest | integration |  |  |  |  |  |
| tests | tinyxml2-test |  | . | ctest, --build-and-test, test, test-static-rel, --build-generator, Ninja, --build-options, -DCMAKE_BUILD_TYPE=Release, -Dtinyxml2_SHARED_LIBS=NO, -DCMAKE_PREFIX_PATH=${{github.workspace}}/install, --test-command, ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:96 | ctest --build-and-test test test-static-rel | Configures, builds, and tests test/ via find_package against the installed static Release tinyxml2 package. | yes | test/CMakeLists.txt:11 | `{"env": [{"name": "PATH", "at": "test/CMakeLists.txt:20"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-static-rel", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_RELEASE_POSTFIX=${{matrix.static_postfix}}"], "declared_in": ".github/workflows/test.yml:61"}, {"root": ".", "argv": ["cmake", "--build", "build-static-rel"], "declared_in": ".github/workflows/test.yml:63"}, {"root": ".", "argv": ["cmake", "--install", "build-static-rel", "--prefix", "install"], "declared_in": ".github/workflows/test.yml:83"}]` | ctest | integration |  |  |  |  |  |
| tests | tinyxml2-test |  | . | ctest, --build-and-test, test, test-shared-dbg, --build-generator, Ninja, --build-options, -DCMAKE_BUILD_TYPE=Debug, -Dtinyxml2_SHARED_LIBS=YES, -DCMAKE_PREFIX_PATH=${{github.workspace}}/install, --test-command, ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:102 | ctest --build-and-test test test-shared-dbg | Configures, builds, and tests test/ via find_package against the installed shared Debug tinyxml2 package. | yes | test/CMakeLists.txt:11 | `{"env": [{"name": "PATH", "at": "test/CMakeLists.txt:20"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-dbg", "-DCMAKE_BUILD_TYPE=Debug", "-DCMAKE_DEBUG_POSTFIX=d", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:52"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-dbg"], "declared_in": ".github/workflows/test.yml:54"}, {"root": ".", "argv": ["cmake", "--install", "build-shared-dbg", "--prefix", "install"], "declared_in": ".github/workflows/test.yml:80"}]` | ctest | integration |  |  |  |  |  |
| tests | tinyxml2-test |  | . | ctest, --build-and-test, test, test-shared-rel, --build-generator, Ninja, --build-options, -DCMAKE_BUILD_TYPE=Release, -Dtinyxml2_SHARED_LIBS=YES, -DCMAKE_PREFIX_PATH=${{github.workspace}}/install, --test-command, ctest, --output-on-failure | ci | dichiarato | .github/workflows/test.yml:108 | ctest --build-and-test test test-shared-rel | Configures, builds, and tests test/ via find_package against the installed shared Release tinyxml2 package. | yes | test/CMakeLists.txt:11 | `{"env": [{"name": "PATH", "at": "test/CMakeLists.txt:20"}], "tools": [{"name": "cmake", "at": ".github/workflows/test.yml:37"}, {"name": "ninja", "at": ".github/workflows/test.yml:36"}]}` | not measured | `[{"root": ".", "argv": ["cmake", "-G", "Ninja", "-S", ".", "-B", "build-shared-rel", "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=ON"], "declared_in": ".github/workflows/test.yml:70"}, {"root": ".", "argv": ["cmake", "--build", "build-shared-rel"], "declared_in": ".github/workflows/test.yml:72"}, {"root": ".", "argv": ["cmake", "--install", "build-shared-rel", "--prefix", "install"], "declared_in": ".github/workflows/test.yml:82"}]` | ctest | integration |  |  |  |  |  |
| prepares | tinyxml2 |  | . | meson, setup, builddir | convention | dichiarato | meson.build:22 | project( | Configures the Meson build directory for tinyxml2 and xmltest. |  | meson_options.txt:22 | `{"tools": [{"name": "meson", "at": "meson.build:26"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | meson, compile, -C, builddir | convention | dichiarato | meson.build:44 | lib_tinyxml2 = library( | Compiles the tinyxml2 library and xmltest executable with Meson. |  |  | `{"tools": [{"name": "meson", "at": "meson.build:26"}]}` | not measured | `[{"root": ".", "argv": ["meson", "setup", "builddir"], "declared_in": "meson.build:22"}]` |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | . | meson, test, -C, builddir | convention | dichiarato | meson.build:65 | test( | Runs the xmltest suite via Meson test with the repository root as working directory. |  |  | `{"tools": [{"name": "meson", "at": "meson.build:26"}]}` | not measured | `[{"root": ".", "argv": ["meson", "setup", "builddir"], "declared_in": "meson.build:22"}, {"root": ".", "argv": ["meson", "compile", "-C", "builddir"], "declared_in": "meson.build:44"}]` | meson test | unit |  | xmltest.cpp:300 |  |  |  |
| builds | tinyxml2 |  | . | make, all | project | dichiarato | Makefile:24 | all: xmltest staticlib | Builds libtinyxml2.a and xmltest using GNU Make. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | make, staticlib | project | dichiarato | Makefile:51 | staticlib: libtinyxml2.a | Builds the static library archive libtinyxml2.a from tinyxml2.o. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}, {"name": "ar", "at": "Makefile:8"}, {"name": "ranlib", "at": "Makefile:11"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | make, xmltest | project | dichiarato | Makefile:28 | xmltest: xmltest.cpp libtinyxml2.a | Builds the xmltest executable linked against libtinyxml2.a. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | make, rebuild | project | dichiarato | Makefile:26 | rebuild: clean all | Cleans build outputs and rebuilds xmltest and libtinyxml2.a. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 |  | . | make, effc | project | dichiarato | Makefile:30 | effc: | Compiles xmltest.cpp and tinyxml2.cpp with strict GCC warnings including -Werror and -Weffc++. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}, {"name": "gcc", "at": "Makefile:31"}]}` | not measured |  |  |  |  |  |  |  |  |
| builds | tinyxml2 | Makefile | . | gcc, -Werror, -Wall, -Wextra, -Wshadow, -Wpedantic, -Wformat-nonliteral, -Wformat-security, -Wswitch-default, -Wuninitialized, -Wundef, -Wpointer-arith, -Woverloaded-virtual, -Wctor-dtor-privacy, -Wnon-virtual-dtor, -Woverloaded-virtual, -Wsign-promo, -Wno-unused-parameter, -Weffc++, xmltest.cpp, tinyxml2.cpp, -o, xmltest | project | dichiarato | Makefile:31 | gcc -Werror -Wall -Wextra -Wshadow -Wpedantic | Strict warning-checked GCC compilation step inside the Makefile effc target. |  |  | `{"tools": [{"name": "gcc", "at": "Makefile:31"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | tinyxml2 |  | . | make, test | project | dichiarato | Makefile:44 | test: xmltest | Builds xmltest if needed and runs ./xmltest via the Makefile test target. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  | xmltest | unit |  |  |  |  |  |
| tests | tinyxml2 |  | . | make, check | project | dichiarato | Makefile:48 | check: xmltest | Builds xmltest if needed and runs ./xmltest via the GNU standard check target. |  |  | `{"tools": [{"name": "make", "at": "Makefile:1"}]}` | not measured |  | xmltest | unit |  |  |  |  |  |
| tests | tinyxml2 | Makefile | . | ./xmltest | project | dichiarato | Makefile:45 | ./xmltest | Runs the compiled xmltest suite binary from the repository root. |  |  | `{"commands": [{"name": "make xmltest", "at": "Makefile:28"}], "files": [{"name": "resources/dream.xml", "at": "xmltest.cpp:334"}]}` | not measured |  | xmltest | unit |  |  | Makefile:49 | Requires the repository root as working directory so resources/dream.xml and resources/out/ resolve; passing a file path runs single-file load timing instead (xmltest.cpp:316). |  |
| builds | tinyxml2 |  | . | g++, -Wall, -DTINYXML2_DEBUG, tinyxml2.cpp, xmltest.cpp, -o, gccxmltest.exe | project | dichiarato | tinyxml2.h:47 | g++ -Wall -DTINYXML2_DEBUG tinyxml2.cpp xmltest.cpp -o gccxmltest.exe | Single-command debug g++ build of tinyxml2.cpp and xmltest.cpp documented in tinyxml2.h and setversion.py. |  |  | `{"tools": [{"name": "g++", "at": "tinyxml2.h:47"}]}` | not measured |  |  |  |  |  | setversion.py:136 |  | yes |
| builds | tinyxml2 |  | . | g++, -Wall, -O2, contrib/html5-printer.cpp, -o, html5-printer, -ltinyxml2 | project | dichiarato | contrib/html5-printer.cpp:1 | g++ -Wall -O2 contrib/html5-printer.cpp -o html5-printer -ltinyxml2 | Compiles the standalone HTML5 printer example against an installed tinyxml2 library. |  |  | `{"tools": [{"name": "g++", "at": "contrib/html5-printer.cpp:1"}]}` | not measured |  |  |  |  |  |  | Not wired into CMake, Meson, Makefile, or CI. | yes |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CXX | C++ compiler command passed to CMake/Ninja in CI (set to cl on windows-2019) and used by GNU Make's implicit C++ rules. | no | tinyxml2, tinyxml2-test | prepares, builds, tests | .github/workflows/test.yml:29, Makefile:28 | no | selecting the C++ compiler (required for CMake 3.15 MSVC detection on Windows) |  | `[{"where": "ci", "at": ".github/workflows/test.yml:29", "how": "variable"}]` |
| CC | C compiler command set alongside CXX in CI so CMake 3.15 detects Visual Studio on Windows. | no | tinyxml2, tinyxml2-test | prepares, builds, tests | .github/workflows/test.yml:30 | no | selecting the C compiler for CMake 3.15 MSVC detection on Windows |  | `[{"where": "ci", "at": ".github/workflows/test.yml:30", "how": "variable"}]` |
| PATH | Overridden by CTest test properties in test/CMakeLists.txt to include $<TARGET_FILE_DIR:tinyxml2::tinyxml2>. | no | tinyxml2-test | tests | test/CMakeLists.txt:20 | no | locating the installed shared tinyxml2 library at xmltest runtime on Windows | test/CMakeLists.txt:20 | `[{"where": "script", "at": "test/CMakeLists.txt:20", "how": "reference"}]` |
| DESTDIR | Optional staging root prepended to prefix/bindir/libdir/includedir by Makefile install and uninstall targets. | no | tinyxml2 | prepares, release | Makefile:60, Makefile:67, Makefile:68, Makefile:69, Makefile:73 | no | staged installation prefix for make install and make uninstall |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Host C++ applications that integrate TinyXML-2 are outside this repository. | TinyXML-2 is a reusable library; the core parsing and serialization flows are entered by external callers via tinyxml2.h, exercised internally by xmltest.cpp and contrib/html5-printer.cpp. |
| readme.md, LICENSE.txt, TinyXML2_small.png, and .gitignore at the repository root have no dedicated node beyond the root TinyXML-2 node. | Documentation, license text, logo asset, and VCS ignore rules. |
| vcpkg is not modeled as a node of this repository. | readme.md:279 documents installing TinyXML-2 via Microsoft's external vcpkg port repository, which holds no configuration files in this checkout. |
| The GitHub Pages publishing branch/folder setting and Doxygen invocation are not configured in CI. | No workflow generates or deploys docs/; docs/ holds checked-in Doxygen 1.10.0 output (still showing version 10.0.0 at docs/index.html:26 while dox:41 is 11.0.0) with docs/_config.yml for Jekyll. |
| Three parallel build systems at the root (CMakeLists.txt, meson.build, Makefile) describe the same two artifacts (tinyxml2 and xmltest). | Only CMake is exercised by .github/workflows/test.yml; Meson and GNU Make are maintained alongside it without CI steps. |
| No C++ language standard is declared by any build file, and no fuzz harness exists in the repository. | CMakeLists.txt:26 comments out cxx_std_11, meson.build and Makefile declare no standard, and resources/xmltest-*.xml are static regression inputs rather than a live fuzz target. |
| contrib/html5-printer.cpp defines XMLPrinterHTML5::CloseElement() with no parameters, which hides rather than overrides XMLPrinter::CloseElement(bool compactMode=false). | contrib/html5-printer.cpp:66 declares virtual void CloseElement () while tinyxml2.h:2267 declares virtual void CloseElement( bool compactMode=false ) and tinyxml2.cpp:2988 calls CloseElement( CompactMode(element) ), so XMLPrinterHTML5::CloseElement() is not dispatched during doc.Print(&html5). |

### Of the graph

| what | class |
| --- | --- |
| Three parallel build systems at root '.' (CMakeLists.txt, meson.build, Makefile) build the same library and xmltest executable over the same sources: modeled as one root module tinyxml2 with all three tools in build_tools (CMakeLists.txt and meson.build both declare name 'tinyxml2', while Makefile declares no project name). | shared_root_build_systems |
| test/CMakeLists.txt (tinyxml2-test) is a separate nested CMake project that consumes an installed tinyxml2 via find_package(tinyxml2 REQUIRED) and compiles ../xmltest.cpp from the parent root. | nested_consumer_module |
| contrib/html5-printer.cpp is a standalone C++ example with its own main() compiled by no build system (only a manual g++ command in comment at contrib/html5-printer.cpp:1); additionally, XMLPrinterHTML5::CloseElement() at contrib/html5-printer.cpp:66 lacks the bool compactMode parameter of XMLPrinter::CloseElement(bool compactMode=false) at tinyxml2.h:2267 and hides rather than overrides it. | unbuilt_source |
| setversion.py is a standalone Python 3 release script not referenced by any build file or CI workflow. | tooling_outside_build |
| No C++ language standard is declared by CMakeLists.txt, test/CMakeLists.txt, meson.build, or Makefile (CMakeLists.txt:26 comments out target_compile_features(tinyxml2 PUBLIC cxx_std_11)). | undeclared_language_standard |
| tinyxml2.h uses the ambiguous .h extension while containing C++ code (namespace tinyxml2, classes, templates). | ambiguous_extension |
| docs/ holds checked-in Doxygen 1.10.0 HTML/JS/CSS/PNG output still displaying version 10.0.0 at docs/index.html:26 while dox:41, tinyxml2.h:99, CMakeLists.txt:2, and meson.build:25 are 11.0.0. | generated_documentation |
| Extracting a C++ compile database requires running CMake/Meson/Make inside Daodan's container; xmltest also requires the repository root as working directory so relative paths under resources/ and resources/out/ resolve. | needs_build |
| TinyXML-2 is a pure library with no HTTP routes, UI pages, databases, or runtime network services; XMLDocument::LoadFile and SaveFile access caller-specified filesystem paths or FILE* handles at runtime. | library_without_runtime_services |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| tinyxml2 | tinyxml2 (CMake, Meson, and Makefile builds) has no start command | TinyXML-2 is a reusable C++ library with a run-to-completion test binary (xmltest), not a server, daemon, or UI application | not_started |
| tinyxml2-test | tinyxml2-test has no start command | test/CMakeLists.txt builds only the find_package integration test executable xmltest | not_started |
| tinyxml2 | no debug launcher or attach command is declared for tinyxml2 | no IDE, debugger configuration, or Makefile debug target exists; Debug builds (-DCMAKE_BUILD_TYPE=Debug / TINYXML2_DEBUG) only enable assertions and MSVC heap leak checks | no_debug |
| tinyxml2-test | no debug command is declared for tinyxml2-test | test/CMakeLists.txt only defines a CTest target | no_debug |
|  | the system has no authentication or login flow | TinyXML-2 is a local C++ library and test suite with no user accounts, network endpoints, or interfaces | no_login |
| tinyxml2 | make clean (Makefile:37), make distclean (Makefile:41), make directories (Makefile:59), make install (Makefile:66), make uninstall (Makefile:72), AStyle.exe code formatting (tinyxml2.h:50), python3 setversion.py release version bumping (setversion.py:33), Doxygen generation from dox (dox:35), vcpkg installation instructions (readme.md:281-285), and CI install tree listing (.github/workflows/test.yml:85) | cleanup, system installation/uninstallation, formatting, release preparation, documentation generation, third-party package manager install, and diagnostic listing are none of the five command kinds | other_kind |
| tinyxml2 | whether meson.build, Makefile, or contrib/html5-printer.cpp currently pass with a C++ compiler | none of meson.build, Makefile, or contrib/html5-printer.cpp is run by .github/workflows/test.yml (and contrib/html5-printer.cpp:66 declares CloseElement() without bool compactMode from tinyxml2.h:2267), and no project code was executed | not_established |
