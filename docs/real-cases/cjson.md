# cJSON (`cjson`)

Written by `python tests/references/case_pages.py` from the references in `examples/cjson/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/DaveGamble/cJSON |
| commit | 6d9f2443ab071f86e5d9b43025a40929ec41c46c |
| licence | MIT |
| why | cJSON is a single-file ANSI C JSON parser and printer with an optional JSON Pointer/Patch utilities library, built by both CMake and a deprecated Makefile with Unity tests that include the library source directly, vendored test frameworks and data, AFL and OSS-Fuzz harnesses and three CI systems, and the case proves Daodan maps a C library with zero starts, build-target units shared between two build systems, and CI-only variables. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 38 |
| flows | 20 |
| flow steps | 80 |
| modules | 1 |
| entry points | 66 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 7 |
| declared commands | 29 |
| proposed commands | 0 |
| environment variables | 19 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cJSON | altro |  |  |  | Ultralightweight ANSI C JSON parser and printer with an optional JSON Pointer/Patch utilities library, its Unity tests, fuzzing harnesses, two build systems and three CI configurations. | . | `[{"at": "CMakeLists.txt:4", "has": "project(cJSON"}, {"at": "README.md:1", "has": "# cJSON"}]` |  |  |  |  |  |
| Core library | servizio o API |  | cJSON |  | The cJSON C library (one source file and one header): parses JSON text into a tree of cJSON items, builds and edits that tree, prints it back to text and minifies text. | cJSON.c, cJSON.h | `[{"at": "cJSON.c:1227", "has": "cJSON_Parse(const char *value)"}, {"at": "cJSON.h:82", "has": "CJSON_VERSION_MAJOR"}]` |  |  |  |  |  |
| Utils library | servizio o API |  | cJSON |  | The optional cJSON_Utils library on top of the core: RFC 6901 JSON Pointer, RFC 6902 JSON Patch, RFC 7386 JSON Merge Patch and key sorting. | cJSON_Utils.c, cJSON_Utils.h | `[{"at": "cJSON_Utils.c:1038", "has": "cJSONUtils_ApplyPatches("}, {"at": "CMakeLists.txt:174", "has": "ENABLE_CJSON_UTILS"}]` |  |  |  |  |  |
| Demo program | altro |  | cJSON |  | The small cJSON_test program that prints the library version and builds, prints and frees sample JSON documents; both build systems build it and run it as a test. | test.c | `[{"at": "test.c:259", "has": "main(void)"}, {"at": "test.c:262", "has": "cJSON_Version()"}]` |  |  |  |  |  |
| Test suite | altro |  | cJSON |  | Unity-based unit tests of the core and utils libraries, the vendored Unity framework and the JSON inputs they read. | tests | `[{"at": "tests/CMakeLists.txt:42", "has": "set(unity_tests"}, {"at": "tests/CMakeLists.txt:85", "has": "COMMAND \"./${unity_test}\""}]` |  |  |  |  |  |
| Fuzzing harnesses | altro |  | cJSON |  | AFL driver and libFuzzer target that feed generated input to the parser, printer and minifier, with their build scripts and seed corpus. | fuzzing | `[{"at": "fuzzing/CMakeLists.txt:1", "has": "ENABLE_FUZZING"}, {"at": "fuzzing/cjson_read_fuzzer.c:13", "has": "LLVMFuzzerTestOneInput"}]` |  |  |  |  |  |
| Build and packaging | altro |  | cJSON |  | The CMake build with its package-config templates and valgrind suppressions, and the deprecated GNU Makefile. | CMakeLists.txt, Makefile, library_config, valgrind.supp | `[{"at": "CMakeLists.txt:130", "has": "add_library"}, {"at": "Makefile:71", "has": "all: shared static tests"}]` |  |  |  |  |  |
| Repository automation | altro |  | cJSON |  | GitHub Actions workflows (build and test matrix, CIFuzz) and the Travis CI and AppVeyor configurations. | .github, .travis.yml, appveyor.yml | `[{"at": ".github/workflows/CI.yml:1", "has": "name: CI"}, {"at": ".travis.yml:23", "has": "script:"}]` |  |  |  |  |  |
| JSON parser | funzionalità |  | Core library |  | Turns JSON text into a tree of cJSON items, with optional length, null-termination check and the position of the first error. | cJSON.c::cJSON_ParseWithLengthOpts, cJSON.c::cJSON_ParseWithOpts, cJSON.c::cJSON_Parse, cJSON.c::cJSON_ParseWithLength, cJSON.c::parse_value, cJSON.c::cJSON_GetErrorPtr | `[{"at": "cJSON.c:1147", "has": "cJSON_ParseWithLengthOpts("}, {"at": "cJSON.c:1368", "has": "static cJSON_bool parse_value("}]` |  |  |  |  |  |
| JSON printer | funzionalità |  | Core library |  | Renders a cJSON item tree to formatted or compact JSON text, into a new buffer or a caller-supplied one. | cJSON.c::print, cJSON.c::cJSON_Print, cJSON.c::cJSON_PrintUnformatted, cJSON.c::cJSON_PrintBuffered, cJSON.c::cJSON_PrintPreallocated, cJSON.c::print_value | `[{"at": "cJSON.c:1239", "has": "static unsigned char *print("}, {"at": "cJSON.c:1307", "has": "cJSON_Print(const cJSON *item)"}]` |  |  |  |  |  |
| Item tree API | funzionalità |  | Core library |  | Creates, reads, adds, detaches, replaces, duplicates, compares and frees cJSON items. | cJSON.c::cJSON_CreateObject, cJSON.c::cJSON_CreateArray, cJSON.c::cJSON_CreateString, cJSON.c::cJSON_AddItemToObject, cJSON.c::cJSON_AddItemToArray, cJSON.c::cJSON_GetObjectItem, cJSON.c::cJSON_DetachItemViaPointer, cJSON.c::cJSON_ReplaceItemViaPointer, cJSON.c::cJSON_Duplicate, cJSON.c::cJSON_Compare, cJSON.c::cJSON_Delete | `[{"at": "cJSON.c:2609", "has": "cJSON_CreateObject(void)"}, {"at": "cJSON.c:2119", "has": "cJSON_AddItemToObject("}]` |  |  |  |  |  |
| Minifier | funzionalità |  | Core library |  | Removes whitespace and comments from JSON text in place. | cJSON.c::cJSON_Minify | `[{"at": "cJSON.c:2924", "has": "cJSON_Minify(char *json)"}]` |  |  |  |  |  |
| Memory hooks | funzionalità |  | Core library |  | The allocator the library uses for every item and buffer: malloc/free by default, or the caller's functions set with cJSON_InitHooks. | cJSON.c::cJSON_InitHooks, cJSON.c::global_hooks, cJSON.c::cJSON_New_Item, cJSON.c::cJSON_malloc, cJSON.c::cJSON_free | `[{"at": "cJSON.c:209", "has": "cJSON_InitHooks(cJSON_Hooks* hooks)"}, {"at": "cJSON.c:186", "has": "static internal_hooks global_hooks"}]` |  |  |  |  |  |
| JSON Pointer | funzionalità |  | Utils library |  | Resolves an RFC 6901 JSON Pointer to an item, and finds the pointer of an item inside a document. | cJSON_Utils.c::cJSONUtils_GetPointer, cJSON_Utils.c::cJSONUtils_GetPointerCaseSensitive, cJSON_Utils.c::cJSONUtils_FindPointerFromObjectTo, cJSON_Utils.c::get_item_from_pointer | `[{"at": "cJSON_Utils.c:348", "has": "cJSONUtils_GetPointer("}, {"at": "cJSON_Utils.c:301", "has": "get_item_from_pointer("}]` |  |  |  |  |  |
| JSON Patch | funzionalità |  | Utils library |  | Applies RFC 6902 patch operations (add, remove, replace, move, copy, test) to a document and generates the patch between two documents. | cJSON_Utils.c::cJSONUtils_ApplyPatches, cJSON_Utils.c::cJSONUtils_ApplyPatchesCaseSensitive, cJSON_Utils.c::apply_patch, cJSON_Utils.c::cJSONUtils_GeneratePatches, cJSON_Utils.c::cJSONUtils_GeneratePatchesCaseSensitive, cJSON_Utils.c::create_patches, cJSON_Utils.c::compose_patch, cJSON_Utils.c::cJSONUtils_AddPatchToArray | `[{"at": "cJSON_Utils.c:1038", "has": "cJSONUtils_ApplyPatches("}, {"at": "cJSON_Utils.c:1281", "has": "cJSONUtils_GeneratePatches("}]` |  |  |  |  |  |
| JSON Merge Patch | funzionalità |  | Utils library |  | Applies an RFC 7386 merge patch to a document and generates the merge patch between two documents. | cJSON_Utils.c::cJSONUtils_MergePatch, cJSON_Utils.c::cJSONUtils_MergePatchCaseSensitive, cJSON_Utils.c::merge_patch, cJSON_Utils.c::cJSONUtils_GenerateMergePatch, cJSON_Utils.c::generate_merge_patch | `[{"at": "cJSON_Utils.c:1385", "has": "cJSONUtils_MergePatch("}, {"at": "cJSON_Utils.c:1477", "has": "cJSONUtils_GenerateMergePatch("}]` |  |  |  |  |  |
| Object sorting | funzionalità |  | Utils library |  | Sorts the members of an object by key, case-sensitively or not. | cJSON_Utils.c::cJSONUtils_SortObject, cJSON_Utils.c::cJSONUtils_SortObjectCaseSensitive, cJSON_Utils.c::sort_object, cJSON_Utils.c::sort_list | `[{"at": "cJSON_Utils.c:1311", "has": "cJSONUtils_SortObject("}, {"at": "cJSON_Utils.c:595", "has": "static void sort_object("}]` |  |  |  |  |  |
| Core unit tests | altro |  | Test suite |  | Eighteen Unity test executables of parsing, printing, building, comparing and minifying; tests/common.h includes cJSON.c itself to reach its internals. | tests/common.h, tests/unity_setup.c, tests/parse_examples.c, tests/parse_number.c, tests/parse_hex4.c, tests/parse_string.c, tests/parse_array.c, tests/parse_object.c, tests/parse_value.c, tests/print_string.c, tests/print_number.c, tests/print_array.c, tests/print_object.c, tests/print_value.c, tests/misc_tests.c, tests/parse_with_opts.c, tests/compare_tests.c, tests/cjson_add.c, tests/readme_examples.c, tests/minify_tests.c | `[{"at": "tests/parse_examples.c:280", "has": "main(void)"}, {"at": "tests/common.h:26", "has": "#include \"../cJSON.c\""}]` |  |  |  |  |  |
| Utils unit tests | altro |  | Test suite |  | Three Unity test executables of JSON Pointer, Patch, Merge Patch and sorting, built only with ENABLE_CJSON_UTILS. | tests/json_patch_tests.c, tests/old_utils_tests.c, tests/misc_utils_tests.c | `[{"at": "tests/json_patch_tests.c:99", "has": "cJSONUtils_ApplyPatchesCaseSensitive"}, {"at": "tests/CMakeLists.txt:91", "has": "if (ENABLE_CJSON_UTILS)"}]` |  |  |  |  |  |
| Unity test framework | altro |  | Test suite |  | Vendored copy of the ThrowTheSwitch Unity C test framework, built as the static library unity. | tests/unity | `[{"at": "tests/CMakeLists.txt:2", "has": "add_library(unity STATIC unity/src/unity.c)"}]` |  |  |  |  |  |
| Test input files | filesystem |  | Test suite |  | JSON inputs with their expected printed output, and the vendored JSON Patch test cases, which CMake copies into the build folder and the tests read at run time. | tests/inputs, tests/json-patch-tests | `[{"at": "tests/parse_examples.c:61", "has": "TEST_DIR_PATH \"inputs/\""}, {"at": "tests/json_patch_tests.c:185", "has": "json-patch-tests/tests.json"}]` |  |  |  |  |  |
| AFL fuzz driver | altro |  | Fuzzing harnesses |  | The afl-main program that parses (and optionally prints) one input file, the afl CMake target that runs afl-fuzz on it, and the scripts that build it and tune the machine. | fuzzing/afl.c, fuzzing/afl.sh, fuzzing/afl-prepare-linux.sh, fuzzing/CMakeLists.txt | `[{"at": "fuzzing/afl.c:85", "has": "int main(int argc, char** argv)"}, {"at": "fuzzing/afl.sh:9", "has": "make afl"}]` |  |  |  |  |  |
| libFuzzer target | altro |  | Fuzzing harnesses |  | The LLVMFuzzerTestOneInput target that OSS-Fuzz builds with fuzzing/ossfuzz.sh, and fuzz_main, a driver that replays one file through it without libFuzzer. | fuzzing/cjson_read_fuzzer.c, fuzzing/fuzz_main.c, fuzzing/ossfuzz.sh | `[{"at": "fuzzing/cjson_read_fuzzer.c:13", "has": "LLVMFuzzerTestOneInput"}, {"at": "fuzzing/ossfuzz.sh:11", "has": "cjson_read_fuzzer.c"}]` |  |  |  |  |  |
| Fuzzing seed corpus | filesystem |  | Fuzzing harnesses |  | Seed inputs and the JSON token dictionary that afl-fuzz and OSS-Fuzz start from. | fuzzing/inputs, fuzzing/json.dict | `[{"at": "fuzzing/CMakeLists.txt:24", "has": "json.dict"}, {"at": "fuzzing/ossfuzz.sh:15", "has": "fuzzing/inputs"}]` |  |  |  |  |  |
| CMake build | altro |  | Build and packaging |  | The supported build: library targets with their options, pkg-config and CMake package files, install and uninstall targets, and the CTest tests with an optional valgrind run. | CMakeLists.txt, tests/CMakeLists.txt, fuzzing/CMakeLists.txt, library_config, valgrind.supp | `[{"at": "CMakeLists.txt:2", "has": "cmake_minimum_required(VERSION 3.5)"}, {"at": "CMakeLists.txt:260", "has": "add_custom_target(check"}]` |  |  |  |  |  |
| Legacy Makefile build | altro |  | Build and packaging |  | The deprecated GNU Makefile that builds static and shared core and utils libraries and the demo program in the source folder, and installs them. | Makefile | `[{"at": "Makefile:71", "has": "all: shared static tests"}, {"at": "Makefile:80", "has": "./$(CJSON_TEST)"}]` |  |  |  |  |  |
| GitHub CI workflow | altro |  | Repository automation | Github Actions | Linux and macOS jobs that build and test with GCC and Clang under valgrind, sanitizers or neither. | .github/workflows/CI.yml | `[{"at": ".github/workflows/CI.yml:16", "has": "linux:"}, {"at": ".github/workflows/CI.yml:62", "has": "macos:"}]` |  |  |  |  |  |
| CIFuzz workflow | altro |  | Repository automation | Github Actions | Pull-request workflow that builds and runs the OSS-Fuzz cjson fuzzers for 600 seconds and uploads crashes. | .github/workflows/ci-fuzz.yml | `[{"at": ".github/workflows/ci-fuzz.yml:1", "has": "name: CIFuzz"}, {"at": ".github/workflows/ci-fuzz.yml:8", "has": "build_fuzzers@master"}]` |  |  |  |  |  |
| Travis CI configuration | altro |  | Repository automation | TravisCI | Travis matrix that builds with utils and runs the tests with GCC and Clang, with valgrind or sanitizers. | .travis.yml | `[{"at": ".travis.yml:3", "has": "language: c"}, {"at": ".travis.yml:26", "has": "cmake .. -DENABLE_CJSON_UTILS=On"}]` |  |  |  |  |  |
| AppVeyor configuration | altro |  | Repository automation | AppVeyor | Windows matrix that builds shared and static libraries with Visual Studio 2008 to 2015 for x86 and x64, tests disabled. | appveyor.yml | `[{"at": "appveyor.yml:78", "has": "build_script:"}, {"at": "appveyor.yml:80", "has": "-DENABLE_CJSON_TEST=%ENABLE_CJSON_TEST%"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | A programmer who includes cJSON in a C program and calls its API, or builds, tests and fuzzes the library. |  | `[{"at": "README.md:184", "has": "#include <cjson/cJSON.h>"}]` | README.md:184, README.md:97 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Runs the CI and CIFuzz workflows on Ubuntu and macOS runners and keeps the crash artifacts. |  | `[{"at": ".github/workflows/CI.yml:17", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/CI.yml:3, .github/workflows/ci-fuzz.yml:2 | github.actions | provider | CI runner for the build, test and fuzzing workflows | workflow files triggered by push and pull request events |
| TravisCI | servizio o API | external |  |  | Runs the Travis matrix on Ubuntu Trusty. |  | `[{"at": ".travis.yml:1", "has": "dist: trusty"}]` | .travis.yml:1 | travisci | provider | legacy CI runner for the Linux build and tests | repository configuration file read on push |
| AppVeyor | servizio o API | external |  |  | Builds the Windows matrix on its Visual Studio 2015 image. |  | `[{"at": "appveyor.yml:1", "has": "os: Visual Studio 2015"}]` | appveyor.yml:1 | appveyor | provider | Windows CI runner | repository configuration file read on push |
| OSS-Fuzz | servizio o API | external |  |  | Google's fuzzing infrastructure, whose cjson project builds the libFuzzer target and runs it. |  | `[{"at": ".github/workflows/ci-fuzz.yml:10", "has": "oss-fuzz-project-name: 'cjson'"}]` | .github/workflows/ci-fuzz.yml:8, fuzzing/ossfuzz.sh:4 |  | provider | continuous fuzzing service | CIFuzz actions on pull requests and a build script its project image runs |
| Ubuntu APT repositories | servizio o API | external |  |  | Supplies clang-14 and valgrind to the GitHub Linux job. |  | `[{"at": ".github/workflows/CI.yml:34", "has": "sudo apt-get install clang-14 valgrind"}]` | .github/workflows/CI.yml:34 |  | provider | package source for clang and valgrind on CI runners | apt-get install in the Linux CI job |
| Build artifacts | filesystem | external |  |  | Files the builds write: libraries, executables and generated libcjson.pc and cJSONConfig.cmake in the CMake build folder, objects and libraries in the source folder for the Makefile, and AFL findings. |  | `[{"at": "CMakeLists.txt:143", "has": "libcjson.pc"}, {"at": "Makefile:93", "has": "$(AR) rcs $@ $<"}]` | CMakeLists.txt:143, tests/CMakeLists.txt:40, Makefile:93, fuzzing/CMakeLists.txt:24 |  |  |  |  |
| Install location | filesystem | external |  |  | The installed headers, libraries, pkg-config and CMake package files under the install prefix (/usr/local by default). |  | `[{"at": "Makefile:18", "has": "PREFIX ?= /usr/local"}, {"at": "CMakeLists.txt:145", "has": "install(FILES cJSON.h"}]` | CMakeLists.txt:145, Makefile:129, library_config/uninstall.cmake:3 |  |  |  |  |

## 4. Flows

### JSON text parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON parser, Memory hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON parser | cJSON_Parse, cJSON_ParseWithLength or cJSON_ParseWithOpts call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | item tree owned by the caller, freed with cJSON_Delete |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON parser | JSON text | attiva | cJSON.c:1227 | cJSON_Parse(const char *value) |
| 2 | JSON parser | Memory hooks | allocation of each parsed item | chiama | cJSON.c:1166 | cJSON_New_Item(&global_hooks) |
| 3 | JSON parser | Developer | root item of the parsed tree, or NULL with the error position | trasferisce | cJSON.c:1192 | return item; |

### JSON text printing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON printer, Memory hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON printer | cJSON_Print, cJSON_PrintUnformatted, cJSON_PrintBuffered or cJSON_PrintPreallocated call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | JSON text the caller frees |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON printer | item tree and format choice | attiva | cJSON.c:1307 | cJSON_Print(const cJSON *item) |
| 2 | JSON printer | Memory hooks | output buffer allocation | chiama | cJSON.c:1248 | hooks->allocate(default_buffer_size) |
| 3 | JSON printer | Developer | JSON text string | trasferisce | cJSON.c:1288 | return printed; |

### JSON document building

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Item tree API, Memory hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Item tree API | cJSON_Create*, cJSON_Add*, cJSON_Replace* or cJSON_Detach* call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | item tree built or changed in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Item tree API | values, keys and items to add | attiva | cJSON.c:2119 | cJSON_AddItemToObject( |
| 2 | Item tree API | Memory hooks | allocation of a new item | chiama | cJSON.c:2611 | cJSON_New_Item(&global_hooks) |
| 3 | Item tree API | Developer | new item | trasferisce | cJSON.c:2617 | return item; |

### JSON text minification

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Minifier |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Minifier | cJSON_Minify call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Developer | minified text in the caller's buffer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Minifier | JSON text buffer | attiva | cJSON.c:2924 | cJSON_Minify(char *json) |
| 2 | Minifier | Developer | the same buffer without whitespace and comments | trasferisce | cJSON.c:2969 | *into = '\0'; |

### Custom allocator setup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Developer, Memory hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Memory hooks | cJSON_InitHooks call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memory hooks | global_hooks used by every later allocation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Memory hooks | malloc and free functions of the caller | attiva | cJSON.c:209 | cJSON_InitHooks(cJSON_Hooks* hooks) |

### JSON Pointer lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON Pointer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON Pointer | cJSONUtils_GetPointer call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | the addressed item inside the document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON Pointer | document and RFC 6901 pointer | attiva | cJSON_Utils.c:348 | cJSONUtils_GetPointer( |
| 2 | JSON Pointer | Developer | item the pointer names, or NULL | trasferisce | cJSON_Utils.c:345 | return current_element; |

### JSON Patch application

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON Patch, JSON Pointer, Item tree API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON Patch | cJSONUtils_ApplyPatches call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Developer | patched document, or a non-zero status at the first failing operation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON Patch | document and array of RFC 6902 operations | attiva | cJSON_Utils.c:1038 | cJSONUtils_ApplyPatches( |
| 2 | JSON Patch | JSON Pointer | path of each operation | chiama | cJSON_Utils.c:971 | get_item_from_pointer(object, (char*)parent_pointer |
| 3 | JSON Patch | Item tree API | copied or moved values inserted into the document | chiama | cJSON_Utils.c:1015 | cJSON_AddItemToObject(parent |
| 4 | JSON Patch | Developer | status code, the document changed in place | trasferisce | cJSON_Utils.c:1064 | return 0; |

### JSON Patch generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON Patch, Object sorting, Item tree API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON Patch | cJSONUtils_GeneratePatches call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | RFC 6902 patch from the source to the target |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON Patch | source and target documents | attiva | cJSON_Utils.c:1281 | cJSONUtils_GeneratePatches( |
| 2 | JSON Patch | Object sorting | objects of both documents to sort by key | chiama | cJSON_Utils.c:1219 | sort_object(from, case_sensitive); |
| 3 | JSON Patch | Item tree API | new patch operation objects | chiama | cJSON_Utils.c:1105 | patch = cJSON_CreateObject(); |
| 4 | JSON Patch | Developer | array of patch operations | trasferisce | cJSON_Utils.c:1293 | return patches; |

### JSON Merge Patch application

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON Merge Patch, Item tree API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON Merge Patch | cJSONUtils_MergePatch call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | target with the merge patch applied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON Merge Patch | target document and RFC 7386 merge patch | attiva | cJSON_Utils.c:1385 | cJSONUtils_MergePatch( |
| 2 | JSON Merge Patch | Item tree API | duplicated patch values | chiama | cJSON_Utils.c:1331 | cJSON_Duplicate(patch, 1) |
| 3 | JSON Merge Patch | Developer | merged target document | trasferisce | cJSON_Utils.c:1382 | return target; |

### JSON Merge Patch generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, JSON Merge Patch, Object sorting, Item tree API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON Merge Patch | cJSONUtils_GenerateMergePatch call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Developer | RFC 7386 merge patch from the source to the target |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JSON Merge Patch | source and target documents | attiva | cJSON_Utils.c:1477 | cJSONUtils_GenerateMergePatch( |
| 2 | JSON Merge Patch | Object sorting | objects of both documents to sort by key | chiama | cJSON_Utils.c:1410 | sort_object(from, case_sensitive); |
| 3 | JSON Merge Patch | Item tree API | new merge patch object | chiama | cJSON_Utils.c:1415 | patch = cJSON_CreateObject(); |
| 4 | JSON Merge Patch | Developer | merge patch, or NULL when the documents are equal | trasferisce | cJSON_Utils.c:1474 | return patch; |

### Object key sorting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Object sorting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Object sorting | cJSONUtils_SortObject call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Object sorting | object members reordered by key in place |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Object sorting | object to sort | attiva | cJSON_Utils.c:1311 | cJSONUtils_SortObject( |

### Library build and installation with CMake

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CMake build, Core library, Utils library, Build artifacts, Install location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CMake build | cmake .., make and make install in a build folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build artifacts | built libraries in the build folder |
| state change | Install location | installed library under the prefix |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CMake build | cmake configure, build and install commands with options | attiva | CMakeLists.txt:130 | add_library |
| 2 | CMake build | Core library | cJSON.c compiled into the cjson target | usa | CMakeLists.txt:115 | set(SOURCES cJSON.c) |
| 3 | CMake build | Utils library | cJSON_Utils.c compiled into the cjson_utils target | usa | CMakeLists.txt:179 | set(SOURCES_UTILS cJSON_Utils.c) |
| 4 | CMake build | Build artifacts | libraries and generated libcjson.pc and cJSONConfig.cmake | scrive | CMakeLists.txt:143 | libcjson.pc |
| 5 | CMake build | Install location | headers, libraries, pkg-config and CMake package files | scrive | CMakeLists.txt:145 | install(FILES cJSON.h |

### Unit test run with CTest

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CMake build, Core unit tests, Utils unit tests, Demo program, Test input files, Unity test framework, JSON parser, JSON printer, JSON Patch, JSON Merge Patch, Item tree API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CMake build | make check (ctest --output-on-failure) or make test in the build folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Core unit tests | pass or fail of each core test |
| returned value | Utils unit tests | pass or fail of each utils test |
| returned value | JSON printer | printed sample documents of the demo program |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CMake build | make check or make test | attiva | CMakeLists.txt:261 | --output-on-failure |
| 2 | CMake build | Core unit tests | each Unity test executable run as a CTest test | attiva | tests/CMakeLists.txt:85 | COMMAND "./${unity_test}" |
| 3 | CMake build | Utils unit tests | each utils test executable run as a CTest test | attiva | tests/CMakeLists.txt:113 | COMMAND "./${cjson_utils_test}" |
| 4 | CMake build | Demo program | cJSON_test run as a CTest test | attiva | CMakeLists.txt:248 | add_test(NAME ${TEST_CJSON} |
| 5 | Test input files | Core unit tests | JSON inputs and their expected output | legge | tests/parse_examples.c:34 | read_file(filename) |
| 6 | Test input files | Utils unit tests | JSON Patch test cases | legge | tests/json_patch_tests.c:185 | json-patch-tests/tests.json |
| 7 | Core unit tests | Unity test framework | assertions and test results | usa | tests/parse_examples.c:282 | UNITY_BEGIN(); |
| 8 | Core unit tests | JSON parser | test input text | chiama | tests/parse_examples.c:36 | cJSON_Parse(content) |
| 9 | Core unit tests | JSON printer | parsed tree to compare with the expected text | chiama | tests/parse_examples.c:80 | cJSON_Print(tree) |
| 10 | Utils unit tests | JSON Patch | documents and patches of the test cases | chiama | tests/json_patch_tests.c:99 | cJSONUtils_ApplyPatchesCaseSensitive |
| 11 | Utils unit tests | JSON Merge Patch | documents and merge patches | chiama | tests/old_utils_tests.c:181 | cJSONUtils_MergePatch( |
| 12 | Demo program | Item tree API | sample objects and arrays | chiama | test.c:168 | cJSON_CreateObject() |
| 13 | Demo program | JSON printer | sample documents to print | chiama | test.c:53 | cJSON_Print(root) |

### Library build with the legacy Makefile

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Legacy Makefile build, Core library, Utils library, Build artifacts, Install location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Legacy Makefile build | make all or make install in the source folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build artifacts | libraries in the source folder |
| state change | Install location | installed headers and shared libraries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Legacy Makefile build | make all, then make install | attiva | Makefile:71 | all: shared static tests |
| 2 | Legacy Makefile build | Core library | cJSON.c compiled to cJSON.o | usa | Makefile:108 | $(CJSON_OBJ): cJSON.c cJSON.h |
| 3 | Legacy Makefile build | Utils library | cJSON_Utils.c compiled to cJSON_Utils.o | usa | Makefile:110 | $(UTILS_OBJ): cJSON_Utils.c |
| 4 | Legacy Makefile build | Build artifacts | static and shared libraries and the demo program in the source folder | scrive | Makefile:93 | $(AR) rcs $@ $< |
| 5 | Legacy Makefile build | Install location | headers and shared libraries | scrive | Makefile:129 | $(INSTALL) cJSON.h $(INSTALL_INCLUDE_PATH) |

### CI build and test on GitHub Actions

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, GitHub CI workflow, Ubuntu APT repositories, CMake build, Core unit tests, Utils unit tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master or pull request opened or updated |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Core unit tests | results with GCC and Clang under valgrind, sanitizers or neither |
| returned value | Utils unit tests | utils results in the same matrix |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | GitHub CI workflow | push to master or pull request | attiva | .github/workflows/CI.yml:4 | push: |
| 2 | GitHub CI workflow | Ubuntu APT repositories | request for clang-14 and valgrind | chiama | .github/workflows/CI.yml:34 | sudo apt-get install clang-14 valgrind |
| 3 | GitHub CI workflow | CMake build | matrix options for utils, valgrind, safe stack and sanitizers | attiva | .github/workflows/CI.yml:57 | cmake .. $EVENT_CMAKE_OPTIONS |
| 4 | CMake build | Core unit tests | test executables run by make test | attiva | tests/CMakeLists.txt:82 | "${MEMORYCHECK_COMMAND}" |
| 5 | CMake build | Utils unit tests | utils test executables run by make test | attiva | tests/CMakeLists.txt:110 | "${MEMORYCHECK_COMMAND}" |

### CI build and test on Travis CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | TravisCI, Travis CI configuration, CMake build, Core unit tests, Utils unit tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | TravisCI | push of a commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Core unit tests | results with gcc and clang |
| returned value | Utils unit tests | utils results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | TravisCI | Travis CI configuration | build of a pushed commit | attiva | .travis.yml:23 | script: |
| 2 | Travis CI configuration | CMake build | valgrind and sanitizer options of the matrix | attiva | .travis.yml:26 | cmake .. -DENABLE_CJSON_UTILS=On |
| 3 | CMake build | Core unit tests | test executables run by make test | attiva | tests/CMakeLists.txt:85 | COMMAND "./${unity_test}" |
| 4 | CMake build | Utils unit tests | utils test executables run by make test | attiva | tests/CMakeLists.txt:113 | COMMAND "./${cjson_utils_test}" |

### Windows build on AppVeyor

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | AppVeyor, AppVeyor configuration, CMake build, Build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | AppVeyor | push of a commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build artifacts | x86 and x64 Release libraries built with Visual Studio 2008 to 2015, tests off |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AppVeyor | AppVeyor configuration | build of a pushed commit for each generator and platform | attiva | appveyor.yml:78 | build_script: |
| 2 | AppVeyor configuration | CMake build | Visual Studio generator and library type | attiva | appveyor.yml:80 | cmake "-G%GENERATOR%%CMAKE_GEN_SUFFIX%" |
| 3 | CMake build | Build artifacts | Release libraries | scrive | CMakeLists.txt:130 | add_library |

### Pull-request fuzzing with OSS-Fuzz

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CIFuzz workflow, OSS-Fuzz, libFuzzer target, Fuzzing seed corpus, JSON parser, JSON printer, Minifier |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | failed check with the crash artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CIFuzz workflow | pull request | attiva | .github/workflows/ci-fuzz.yml:2 | on: [pull_request] |
| 2 | CIFuzz workflow | OSS-Fuzz | build and 600-second run of the cjson fuzzers | chiama | .github/workflows/ci-fuzz.yml:8 | build_fuzzers@master |
| 3 | OSS-Fuzz | libFuzzer target | build script run in the cjson project image | attiva | fuzzing/ossfuzz.sh:4 | projects/cjson/Dockerfile |
| 4 | Fuzzing seed corpus | libFuzzer target | seed corpus zip and dictionary | legge | fuzzing/ossfuzz.sh:15 | fuzzing/inputs |
| 5 | libFuzzer target | JSON parser | generated input | chiama | fuzzing/cjson_read_fuzzer.c:34 | cJSON_ParseWithOpts( |
| 6 | libFuzzer target | JSON printer | parsed tree | chiama | fuzzing/cjson_read_fuzzer.c:40 | cJSON_PrintBuffered( |
| 7 | libFuzzer target | Minifier | copy of the input | chiama | fuzzing/cjson_read_fuzzer.c:64 | cJSON_Minify( |
| 8 | CIFuzz workflow | Github Actions | crash artifacts on failure | trasferisce | .github/workflows/ci-fuzz.yml:19 | actions/upload-artifact@v4 |

### Local fuzzing with AFL

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, AFL fuzz driver, Fuzzing seed corpus, JSON parser, JSON printer, Build artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | AFL fuzz driver | fuzzing/afl.sh, which runs make afl |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build artifacts | AFL findings in afl-build/fuzzing/findings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AFL fuzz driver | afl.sh run | attiva | fuzzing/afl.sh:8 | CC=afl-clang-fast cmake ../.. |
| 2 | Fuzzing seed corpus | AFL fuzz driver | seed inputs and json.dict | legge | fuzzing/CMakeLists.txt:24 | json.dict |
| 3 | AFL fuzz driver | JSON parser | mutated input file | chiama | fuzzing/afl.c:116 | cJSON_Parse(json + 2) |
| 4 | AFL fuzz driver | JSON printer | parsed tree | chiama | fuzzing/afl.c:140 | cJSON_Print(item) |
| 5 | AFL fuzz driver | Build artifacts | crashes and hangs in the findings folder | scrive | fuzzing/CMakeLists.txt:24 | findings |

### Library version number

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Core library, CMake build, Legacy Makefile build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Core library | CJSON_VERSION_MAJOR, MINOR and PATCH in cJSON.h, checked by cJSON.c |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CMake build | PROJECT_VERSION in the shared-library version, libcjson.pc and cJSONConfigVersion.cmake |
| state change | Legacy Makefile build | shared-library file name libcjson.so.1.7.19 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Core library | CMake build | version 1.7.19 | stessa informazione | CMakeLists.txt:5 | VERSION 1.7.19 |
| 2 | Core library | Legacy Makefile build | version 1.7.19 | stessa informazione | Makefile:11 | LIBVERSION = 1.7.19 |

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
| makefile | . | Makefile |

## 6. Modules

| name | type | root | tool | manifest | also_manifests | lockfile | languages | toolchains | technologies | targets | build | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cJSON | library | . | cmake | CMakeLists.txt | tests/CMakeLists.txt, fuzzing/CMakeLists.txt, Makefile |  | c, cmake, makefile, shell | `[{"tool": "cmake", "version": "3.5", "declared_in": "CMakeLists.txt:2"}, {"tool": "gcc", "version": null, "declared_in": "Makefile:27"}, {"tool": "clang", "version": null, "declared_in": ".github/workflows/CI.yml:48"}, {"tool": "msvc", "version": "Visual Studio 9 2008 to 14 2015", "declared_in": "appveyor.yml:15"}]` | c, cmake, ctest, make, unity, valgrind, addresssanitizer, undefinedbehaviorsanitizer, afl, libfuzzer, pkg-config, github-actions, travis-ci, appveyor, oss-fuzz, apt, msvc, safestack, powershell | cjson, cjson-static, cjson_utils, cjson_utils-static, cJSON_test, check, uninstall, unity, parse_examples, parse_number, parse_hex4, parse_string, parse_array, parse_object, parse_value, print_string, print_number, print_array, print_object, print_value, misc_tests, parse_with_opts, compare_tests, cjson_add, readme_examples, minify_tests, json_patch_tests, old_utils_tests, misc_utils_tests, afl-main, afl, fuzz_main, libcjson.a, libcjson_utils.a, libcjson.so.1.7.19, libcjson_utils.so.1.7.19 | `{"command": "cmake --build .", "declared_in": ".github/workflows/CI.yml:58"}` | `{"command": "make test", "declared_in": ".github/workflows/CI.yml:60", "runner": "ctest"}` | no | Ultralightweight JSON parser and printer in ANSI C, with the optional cJSON_Utils library for JSON Pointer, Patch and Merge Patch, built with CMake or Make. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/CI.yml:3, .github/workflows/ci-fuzz.yml:2 | github.actions | .github/workflows/CI.yml, .github/workflows/ci-fuzz.yml |
|  | servizio o API | .travis.yml:1 | travisci | .travis.yml |
|  | servizio o API | appveyor.yml:1 | appveyor | appveyor.yml |
| OSS-Fuzz | servizio o API | .github/workflows/ci-fuzz.yml:8, .github/workflows/ci-fuzz.yml:13, fuzzing/ossfuzz.sh:4 |  | .github/workflows/ci-fuzz.yml, fuzzing/ossfuzz.sh |
| Ubuntu APT repositories | servizio o API | .github/workflows/CI.yml:33, .github/workflows/CI.yml:34, .travis.yml:13 |  | .github/workflows/CI.yml, .travis.yml |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| cJSON | test.c::main | test.c:259 | demo program cJSON_test, built by both build systems and run by make test and ctest |
| cJSON | fuzzing/afl.c::main | fuzzing/afl.c:85 | afl-main, run by afl-fuzz through the afl target with an input file and an optional yes/no printing flag |
| cJSON | fuzzing/fuzz_main.c::main | fuzzing/fuzz_main.c:9 | fuzz_main, replays one input file through LLVMFuzzerTestOneInput; built with the tests, run by hand |

### fuzz

| module | symbol | at | how |
| --- | --- | --- | --- |
| cJSON | fuzzing/cjson_read_fuzzer.c::LLVMFuzzerTestOneInput | fuzzing/cjson_read_fuzzer.c:13 | libFuzzer target cjson_read_fuzzer built by fuzzing/ossfuzz.sh for OSS-Fuzz |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| cJSON | test.c:259 | test.c::main | ctest |
| cJSON | tests/parse_examples.c:280 | tests/parse_examples.c::main | ctest |
| cJSON | tests/parse_number.c:118 | tests/parse_number.c::main | ctest |
| cJSON | tests/parse_hex4.c:67 | tests/parse_hex4.c::main | ctest |
| cJSON | tests/parse_string.c:122 | tests/parse_string.c::main | ctest |
| cJSON | tests/parse_array.c:156 | tests/parse_array.c::main | ctest |
| cJSON | tests/parse_object.c:165 | tests/parse_object.c::main | ctest |
| cJSON | tests/parse_value.c:99 | tests/parse_value.c::main | ctest |
| cJSON | tests/print_string.c:68 | tests/print_string.c::main | ctest |
| cJSON | tests/print_number.c:112 | tests/print_number.c::main | ctest |
| cJSON | tests/print_array.c:90 | tests/print_array.c::main | ctest |
| cJSON | tests/print_object.c:91 | tests/print_object.c::main | ctest |
| cJSON | tests/print_value.c:93 | tests/print_value.c::main | ctest |
| cJSON | tests/misc_tests.c:802 | tests/misc_tests.c::main | ctest |
| cJSON | tests/parse_with_opts.c:100 | tests/parse_with_opts.c::main | ctest |
| cJSON | tests/compare_tests.c:192 | tests/compare_tests.c::main | ctest |
| cJSON | tests/cjson_add.c:425 | tests/cjson_add.c::main | ctest |
| cJSON | tests/readme_examples.c:249 | tests/readme_examples.c::main | ctest |
| cJSON | tests/minify_tests.c:161 | tests/minify_tests.c::main | ctest |
| cJSON | tests/json_patch_tests.c:234 | tests/json_patch_tests.c::main | ctest |
| cJSON | tests/old_utils_tests.c:247 | tests/old_utils_tests.c::main | ctest |
| cJSON | tests/misc_utils_tests.c:73 | tests/misc_utils_tests.c::main | ctest |
| cJSON | Makefile:79 | test.c::main | make |
| cJSON | fuzzing/CMakeLists.txt:23 | fuzzing/afl.c::main | afl-fuzz |

### library_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| cJSON | parses null-terminated JSON text into an item tree | cJSON.c::cJSON_Parse | cJSON.c:1227 |
| cJSON | parses JSON text of a given length | cJSON.c::cJSON_ParseWithLength | cJSON.c:1232 |
| cJSON | parses with an end pointer and a null-termination check | cJSON.c::cJSON_ParseWithOpts | cJSON.c:1131 |
| cJSON | parses with length, end pointer and null-termination check | cJSON.c::cJSON_ParseWithLengthOpts | cJSON.c:1147 |
| cJSON | returns the position of the last parse error | cJSON.c::cJSON_GetErrorPtr | cJSON.c:94 |
| cJSON | prints an item tree as formatted JSON | cJSON.c::cJSON_Print | cJSON.c:1307 |
| cJSON | prints an item tree as compact JSON | cJSON.c::cJSON_PrintUnformatted | cJSON.c:1312 |
| cJSON | prints with a buffer size guess | cJSON.c::cJSON_PrintBuffered | cJSON.c:1317 |
| cJSON | prints into a buffer the caller owns | cJSON.c::cJSON_PrintPreallocated | cJSON.c:1348 |
| cJSON | frees an item tree | cJSON.c::cJSON_Delete | cJSON.c:253 |
| cJSON | sets the allocator functions | cJSON.c::cJSON_InitHooks | cJSON.c:209 |
| cJSON | returns the library version string | cJSON.c::cJSON_Version | cJSON.c:124 |
| cJSON | looks up an object member by key, case-insensitively | cJSON.c::cJSON_GetObjectItem | cJSON.c:1983 |
| cJSON | looks up an object member by exact key | cJSON.c::cJSON_GetObjectItemCaseSensitive | cJSON.c:1988 |
| cJSON | returns an array element by index | cJSON.c::cJSON_GetArrayItem | cJSON.c:1941 |
| cJSON | creates an empty object | cJSON.c::cJSON_CreateObject | cJSON.c:2609 |
| cJSON | creates an empty array | cJSON.c::cJSON_CreateArray | cJSON.c:2598 |
| cJSON | creates a string item | cJSON.c::cJSON_CreateString | cJSON.c:2531 |
| cJSON | creates a number item | cJSON.c::cJSON_CreateNumber | cJSON.c:2505 |
| cJSON | adds an item to an object under a key | cJSON.c::cJSON_AddItemToObject | cJSON.c:2119 |
| cJSON | appends an item to an array | cJSON.c::cJSON_AddItemToArray | cJSON.c:2061 |
| cJSON | detaches an item from its parent | cJSON.c::cJSON_DetachItemViaPointer | cJSON.c:2258 |
| cJSON | replaces an item inside its parent | cJSON.c::cJSON_ReplaceItemViaPointer | cJSON.c:2368 |
| cJSON | copies an item, optionally recursively | cJSON.c::cJSON_Duplicate | cJSON.c:2784 |
| cJSON | compares two item trees | cJSON.c::cJSON_Compare | cJSON.c:3072 |
| cJSON | removes whitespace and comments from JSON text in place | cJSON.c::cJSON_Minify | cJSON.c:2924 |
| cJSON | resolves an RFC 6901 JSON Pointer | cJSON_Utils.c::cJSONUtils_GetPointer | cJSON_Utils.c:348 |
| cJSON | returns the JSON Pointer of an item inside a document | cJSON_Utils.c::cJSONUtils_FindPointerFromObjectTo | cJSON_Utils.c:198 |
| cJSON | applies an RFC 6902 JSON Patch | cJSON_Utils.c::cJSONUtils_ApplyPatches | cJSON_Utils.c:1038 |
| cJSON | generates the JSON Patch between two documents | cJSON_Utils.c::cJSONUtils_GeneratePatches | cJSON_Utils.c:1281 |
| cJSON | appends one patch operation to a patch array | cJSON_Utils.c::cJSONUtils_AddPatchToArray | cJSON_Utils.c:1136 |
| cJSON | applies an RFC 7386 merge patch | cJSON_Utils.c::cJSONUtils_MergePatch | cJSON_Utils.c:1385 |
| cJSON | generates the merge patch between two documents | cJSON_Utils.c::cJSONUtils_GenerateMergePatch | cJSON_Utils.c:1477 |
| cJSON | sorts object members by key | cJSON_Utils.c::cJSONUtils_SortObject | cJSON_Utils.c:1311 |

### workflow

| module | what | at |
| --- | --- | --- |
| cJSON | Linux and macOS build and test matrix on push to master and pull requests | .github/workflows/CI.yml:1 |
| cJSON | CIFuzz build and 600-second OSS-Fuzz run on pull requests | .github/workflows/ci-fuzz.yml:1 |
| cJSON | Travis build and test matrix with valgrind and sanitizers | .travis.yml:23 |
| cJSON | AppVeyor Windows build matrix, tests off | appveyor.yml:78 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Ubuntu APT repositories | installs clang-14 and valgrind on the Linux runner | .github/workflows/CI.yml:34 |
| OSS-Fuzz | builds the cjson fuzzers through the CIFuzz action | .github/workflows/ci-fuzz.yml:8 |
| OSS-Fuzz | runs the cjson fuzzers for 600 seconds | .github/workflows/ci-fuzz.yml:13 |
| Github Actions | uploads crash artifacts when the fuzz run fails | .github/workflows/ci-fuzz.yml:19 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/global_hooks | process-wide allocator functions (allocate, deallocate, reallocate) | cJSON.c:186 | funzionalità | cJSON.c::cJSON_InitHooks | cJSON.c::cJSON_New_Item, cJSON.c::cJSON_ParseWithLengthOpts, cJSON.c::cJSON_Print, cJSON.c::cJSON_Delete, cJSON.c::cJSON_malloc, cJSON.c::cJSON_free |
| memory/global_error | process-wide position of the last parse error | cJSON.c:92 | funzionalità | cJSON.c::cJSON_ParseWithLengthOpts | cJSON.c::cJSON_GetErrorPtr |
| files/test_inputs | JSON inputs, expected outputs and JSON Patch test cases, copied into the build folder by CMake and read by the tests | tests/CMakeLists.txt:40, tests/CMakeLists.txt:95 | filesystem | tests/CMakeLists.txt:40, tests/CMakeLists.txt:95 | tests/common.h::read_file, tests/parse_examples.c::do_test, tests/json_patch_tests.c::parse_test_file |
| files/fuzz_corpus | seed inputs and token dictionary of the fuzzers | fuzzing/CMakeLists.txt:24, fuzzing/ossfuzz.sh:15 | filesystem |  | fuzzing/CMakeLists.txt:24, fuzzing/ossfuzz.sh:15, fuzzing/ossfuzz.sh:18 |
| files/fuzz_input | one input file given on the command line of a fuzz driver | fuzzing/afl.c:37, fuzzing/fuzz_main.c:21 | filesystem |  | fuzzing/afl.c::read_file, fuzzing/fuzz_main.c::main |
| files/build_output | libraries, executables, generated libcjson.pc, libcjson_utils.pc, cJSONConfig.cmake and AFL findings | CMakeLists.txt:143, CMakeLists.txt:228, Makefile:93, fuzzing/CMakeLists.txt:24 | filesystem | CMakeLists.txt:142, CMakeLists.txt:193, CMakeLists.txt:226, CMakeLists.txt:229, Makefile:93, Makefile:101, fuzzing/CMakeLists.txt:24 | CMakeLists.txt:235 |
| files/install_prefix | installed headers, libraries, pkg-config and CMake package files | CMakeLists.txt:145, Makefile:18 | filesystem | CMakeLists.txt:145, CMakeLists.txt:147, Makefile:129, Makefile:130 | library_config/uninstall.cmake:9 |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| CMake option, default ON | CMakeLists.txt:18 | ENABLE_CUSTOM_COMPILER_FLAGS | CMakeLists.txt:19 |
| CMake option, default OFF | CMakeLists.txt:64 | ENABLE_SANITIZERS | CMakeLists.txt:65, CMakeLists.txt:79, fuzzing/CMakeLists.txt:11 |
| CMake option, default OFF | CMakeLists.txt:77 | ENABLE_SAFE_STACK | CMakeLists.txt:78 |
| CMake option, default On | CMakeLists.txt:87 | ENABLE_PUBLIC_SYMBOLS | CMakeLists.txt:88 |
| CMake option, default Off | CMakeLists.txt:92 | ENABLE_HIDDEN_SYMBOLS | CMakeLists.txt:93 |
| CMake option, default ON | CMakeLists.txt:108, appveyor.yml:16 | BUILD_SHARED_LIBS | CMakeLists.txt:122 |
| CMake option, default ON | CMakeLists.txt:109 | ENABLE_TARGET_EXPORT | CMakeLists.txt:161, CMakeLists.txt:212, CMakeLists.txt:233 |
| CMake option, default Off | CMakeLists.txt:117 | BUILD_SHARED_AND_STATIC_LIBS | CMakeLists.txt:129, CMakeLists.txt:154, CMakeLists.txt:181, CMakeLists.txt:203 |
| CMake option, default OFF | CMakeLists.txt:118 | CJSON_OVERRIDE_BUILD_SHARED_LIBS | CMakeLists.txt:122 |
| CMake option, default ON | CMakeLists.txt:119 | CJSON_BUILD_SHARED_LIBS | CMakeLists.txt:122 |
| CMake option, default ON | CMakeLists.txt:120 | ENABLE_CJSON_VERSION_SO | CMakeLists.txt:166, CMakeLists.txt:217 |
| CMake option, default OFF | CMakeLists.txt:174 | ENABLE_CJSON_UTILS | CMakeLists.txt:175, tests/CMakeLists.txt:91 |
| CMake option, default ON | CMakeLists.txt:240, appveyor.yml:17 | ENABLE_CJSON_TEST | CMakeLists.txt:241, tests/CMakeLists.txt:1, fuzzing/CMakeLists.txt:30 |
| CMake option, default ON | CMakeLists.txt:266 | ENABLE_CJSON_UNINSTALL | CMakeLists.txt:267 |
| CMake option, default ON, that defines the C macro of the same name | CMakeLists.txt:273 | ENABLE_LOCALES | CMakeLists.txt:274, cJSON.c:48, cJSON.c:281 |
| CMake option, default OFF | tests/CMakeLists.txt:63 | ENABLE_VALGRIND | tests/CMakeLists.txt:64 |
| CMake option, default Off | fuzzing/CMakeLists.txt:1 | ENABLE_FUZZING | fuzzing/CMakeLists.txt:2 |
| CMake option, default On | fuzzing/CMakeLists.txt:15 | ENABLE_FUZZING_PRINT | fuzzing/CMakeLists.txt:17 |
| C macro, default 1000 | cJSON.h:137 | CJSON_NESTING_LIMIT | cJSON.c:1502, cJSON.c:1606, cJSON.c:1667 |
| C macro, default 10000 | cJSON.h:143 | CJSON_CIRCULAR_LIMIT | cJSON.c:2836 |
| C macro | CMakeLists.txt:94 | CJSON_HIDE_SYMBOLS | cJSON.h:59, cJSON.h:63 |
| C macro | CMakeLists.txt:90, cJSON.h:60 | CJSON_EXPORT_SYMBOLS | cJSON.h:65 |
| C macro | cJSON.h:41 | CJSON_IMPORT_SYMBOLS | cJSON.h:59, cJSON.h:67 |
| C macro | CMakeLists.txt:90 | CJSON_API_VISIBILITY | cJSON.h:74 |
| Make variable, default /usr/local | Makefile:18 | PREFIX | Makefile:22, Makefile:23 |
| Make variable, default include/cjson | Makefile:19 | INCLUDE_PATH | Makefile:22 |
| Make variable, default lib | Makefile:20 | LIBRARY_PATH | Makefile:23 |
| Make variable, default cp -a | Makefile:25 | INSTALL | Makefile:129, Makefile:130, Makefile:133, Makefile:134 |
| Make variable | Makefile:22 | DESTDIR | Makefile:22, Makefile:23 |
| Make variable appended to the compiler flags | Makefile:34 | CFLAGS | Makefile:40 |
| Make variable | Makefile:101 | LDFLAGS | Makefile:101, Makefile:104 |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | note | shell | also_in | runner | scope | from_docs | configured_in | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | cJSON |  | . | sudo, apt-get, update | ci | dichiarato | .github/workflows/CI.yml:33 | sudo apt-get update | Refreshes the package index on the Ubuntu runner of the Linux CI job. | `{"tools": [{"name": "apt-get", "at": ".github/workflows/CI.yml:33"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | cJSON |  | . | sudo, apt-get, install, clang-14, valgrind | ci | dichiarato | .github/workflows/CI.yml:34 | sudo apt-get install clang-14 valgrind | Installs clang-14 and valgrind on the Ubuntu runner. | `{"tools": [{"name": "apt-get", "at": ".github/workflows/CI.yml:34"}]}` | not measured | `[{"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": ".github/workflows/CI.yml:33"}]` | The macOS job installs nothing; its ENABLE_VALGRIND entry still configures with -DENABLE_VALGRIND=ON. |  |  |  |  |  |  |  |
| prepares | cJSON |  | build | cmake, .., $EVENT_CMAKE_OPTIONS, \|\|, (rm, -rf, *, &&, cmake, .., $EVENT_CMAKE_OPTIONS) | ci | dichiarato | .github/workflows/CI.yml:57 | cmake .. $EVENT_CMAKE_OPTIONS \|\| (rm -rf * && cmake .. $EVENT_CMAKE_OPTIONS) | Configures the CMake build folder with utils on and the valgrind, safe-stack or sanitizer options of the matrix entry, retrying once from an empty folder. | `{"env": [{"name": "EVENT_CMAKE_OPTIONS", "at": ".github/workflows/CI.yml:39"}, {"name": "CC", "at": ".github/workflows/CI.yml:46"}], "tools": [{"name": "cmake", "at": ".github/workflows/CI.yml:57"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "build"], "declared_in": ".github/workflows/CI.yml:54"}]` |  | yes | .github/workflows/CI.yml:99 |  |  |  |  |  |
| builds | cJSON |  | build | cmake, --build, . | ci | dichiarato | .github/workflows/CI.yml:58 | cmake --build . | Builds the libraries, the demo program, the Unity tests and fuzz_main in CI. | `{"tools": [{"name": "cmake", "at": ".github/workflows/CI.yml:58"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "build"], "declared_in": ".github/workflows/CI.yml:54"}, {"root": "build", "argv": ["cmake", "..", "$EVENT_CMAKE_OPTIONS"], "declared_in": ".github/workflows/CI.yml:57"}]` |  |  | .github/workflows/CI.yml:100 |  |  |  |  |  |
| builds | cJSON |  | build | make | ci | dichiarato | .github/workflows/CI.yml:59 | make | Runs the generated Makefile again after cmake --build; nothing is left to build. | `{"tools": [{"name": "make", "at": ".github/workflows/CI.yml:59"}]}` | not measured | `[{"root": "build", "argv": ["cmake", "--build", "."], "declared_in": ".github/workflows/CI.yml:58"}]` |  |  | .github/workflows/CI.yml:101 |  |  |  |  |  |
| tests | cJSON |  | build | make, test | ci | dichiarato | .github/workflows/CI.yml:60 | make test | Runs CTest on cJSON_test, the 18 core and 3 utils Unity tests, under valgrind or sanitizers in the matching matrix entries. | `{"env": [{"name": "CTEST_PARALLEL_LEVEL", "at": ".github/workflows/CI.yml:52"}, {"name": "CTEST_OUTPUT_ON_FAILURE", "at": ".github/workflows/CI.yml:53"}], "tools": [{"name": "valgrind", "at": ".github/workflows/CI.yml:34"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "-p", "build"], "declared_in": ".github/workflows/CI.yml:54"}, {"root": "build", "argv": ["cmake", "..", "$EVENT_CMAKE_OPTIONS"], "declared_in": ".github/workflows/CI.yml:57"}, {"root": "build", "argv": ["cmake", "--build", "."], "declared_in": ".github/workflows/CI.yml:58"}]` |  |  | .github/workflows/CI.yml:102 | ctest | unit |  |  |  |
| prepares | cJSON |  | build | cmake, .., -DENABLE_CJSON_UTILS=On, -DENABLE_VALGRIND="${VALGRIND}", -DENABLE_SAFE_STACK="${VALGRIND}", -DENABLE_SANITIZERS="${SANITIZERS}" | ci | dichiarato | .travis.yml:26 | cmake .. -DENABLE_CJSON_UTILS=On -DENABLE_VALGRIND="${VALGRIND}" | Configures the Travis build with utils on and the valgrind or sanitizer switches of the matrix entry. | `{"env": [{"name": "VALGRIND", "at": ".travis.yml:6"}, {"name": "SANITIZERS", "at": ".travis.yml:6"}], "tools": [{"name": "cmake", "at": ".travis.yml:26"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".travis.yml:24"}]` |  | yes |  |  |  |  |  |  |
| builds | cJSON |  | build | make | ci | dichiarato | .travis.yml:27 | - make | Builds everything in the Travis build folder. | `{"tools": [{"name": "make", "at": ".travis.yml:27"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": ".travis.yml:24"}, {"root": "build", "argv": ["cmake", "..", "-DENABLE_CJSON_UTILS=On", "-DENABLE_VALGRIND=\"${VALGRIND}\"", "-DENABLE_SAFE_STACK=\"${VALGRIND}\"", "-DENABLE_SANITIZERS=\"${SANITIZERS}\""], "declared_in": ".travis.yml:26"}]` |  |  |  |  |  |  |  |  |
| tests | cJSON |  | build | make, test, CTEST_OUTPUT_ON_FAILURE=On | ci | dichiarato | .travis.yml:28 | make test CTEST_OUTPUT_ON_FAILURE=On | Runs the CTest suite on Travis, printing the output of failing tests. | `{"tools": [{"name": "valgrind", "at": ".travis.yml:15"}]}` | not measured | `[{"root": "build", "argv": ["cmake", "..", "-DENABLE_CJSON_UTILS=On", "-DENABLE_VALGRIND=\"${VALGRIND}\"", "-DENABLE_SAFE_STACK=\"${VALGRIND}\"", "-DENABLE_SANITIZERS=\"${SANITIZERS}\""], "declared_in": ".travis.yml:26"}, {"root": "build", "argv": ["make"], "declared_in": ".travis.yml:27"}]` |  |  |  | ctest | unit |  |  |  |
| prepares | cJSON |  | . | cmake, "-G%GENERATOR%%CMAKE_GEN_SUFFIX%", -DBUILD_SHARED_LIBS=%BUILD_SHARED_LIBS%, -DENABLE_CJSON_TEST=%ENABLE_CJSON_TEST%, -H., -Bbuild | ci | dichiarato | appveyor.yml:80 | cmake "-G%GENERATOR%%CMAKE_GEN_SUFFIX%" | Generates a Visual Studio solution in build for the generator, platform and library type of the AppVeyor matrix entry. | `{"env": [{"name": "PLATFORM", "at": "appveyor.yml:79"}, {"name": "GENERATOR", "at": "appveyor.yml:15"}, {"name": "CMAKE_GEN_SUFFIX", "at": "appveyor.yml:79"}, {"name": "BUILD_SHARED_LIBS", "at": "appveyor.yml:16"}, {"name": "ENABLE_CJSON_TEST", "at": "appveyor.yml:17"}], "tools": [{"name": "cmake", "at": "appveyor.yml:80"}]}` | not measured | `[{"root": ".", "argv": ["if($env:PLATFORM", "-eq", "\"x64\")", "{", "$env:CMAKE_GEN_SUFFIX=\"", "Win64\"", "}"], "declared_in": "appveyor.yml:79"}]` | ENABLE_CJSON_UTILS is set in the matrix but never passed to cmake. | yes |  |  |  |  |  |  |
| builds | cJSON |  | . | cmake, --build, build, --config, "%CONFIGURATION%" | ci | dichiarato | appveyor.yml:81 | cmake --build build --config "%CONFIGURATION%" | Builds the Release libraries with MSBuild on AppVeyor; no test runs there. | `{"env": [{"name": "CONFIGURATION", "at": "appveyor.yml:74"}], "tools": [{"name": "cmake", "at": "appveyor.yml:81"}]}` | not measured | `[{"root": ".", "argv": ["if($env:PLATFORM", "-eq", "\"x64\")", "{", "$env:CMAKE_GEN_SUFFIX=\"", "Win64\"", "}"], "declared_in": "appveyor.yml:79"}, {"root": ".", "argv": ["cmake", "\"-G%GENERATOR%%CMAKE_GEN_SUFFIX%\"", "-DBUILD_SHARED_LIBS=%BUILD_SHARED_LIBS%", "-DENABLE_CJSON_TEST=%ENABLE_CJSON_TEST%", "-H.", "-Bbuild"], "declared_in": "appveyor.yml:80"}]` |  | yes |  |  |  |  |  |  |
| builds | cJSON |  | . | make, all | project | dichiarato | Makefile:71 | all: shared static tests | Builds the static and shared core and utils libraries and the cJSON_test demo program in the source folder with the deprecated Makefile. | `{"env": [{"name": "CFLAGS", "at": "Makefile:40"}, {"name": "LDFLAGS", "at": "Makefile:101"}], "tools": [{"name": "gcc", "at": "Makefile:27"}]}` | not measured |  | README.md:144 documents the same command; the Makefile is the default target too, so plain make does the same. |  |  |  |  |  |  |  |
| builds | cJSON |  | . | make, shared | project | dichiarato | Makefile:73 | shared: $(CJSON_SHARED) $(UTILS_SHARED) | Builds libcjson.so and libcjson_utils.so (.dylib on macOS) with their version symlinks. | `{"tools": [{"name": "gcc", "at": "Makefile:27"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| builds | cJSON |  | . | make, static | project | dichiarato | Makefile:75 | static: $(CJSON_STATIC) $(UTILS_STATIC) | Builds libcjson.a and libcjson_utils.a. | `{"tools": [{"name": "gcc", "at": "Makefile:27"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| builds | cJSON |  | . | make, tests | project | dichiarato | Makefile:77 | tests: $(CJSON_TEST) | Compiles cJSON.c and test.c into the cJSON_test demo program. | `{"tools": [{"name": "gcc", "at": "Makefile:27"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | cJSON |  | . | make, test | project | dichiarato | Makefile:79 | test: tests | Builds and runs the cJSON_test demo program; the Unity suite is not part of the Makefile. | `{"tools": [{"name": "gcc", "at": "Makefile:27"}]}` | not measured |  |  |  |  | make | unit |  |  |  |
| tests | cJSON |  | build | make, check | project | dichiarato | CMakeLists.txt:260 | add_custom_target(check | Builds cJSON_test and every Unity test, then runs ctest --output-on-failure. | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:2"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "README.md:95"}, {"root": "build", "argv": ["cmake", ".."], "declared_in": "README.md:97"}]` | The utils tests are added to check only when CMake is configured with -DENABLE_CJSON_UTILS=On (tests/CMakeLists.txt:117). |  |  | ctest | unit |  |  |  |
| prepares | cJSON |  | build | cmake, .. | project | dichiarato | README.md:97 | cmake .. | Configures an out-of-tree CMake build with the default options (shared cjson, tests on, utils off). | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:2"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "README.md:95"}]` |  |  |  |  |  | yes | CMakeLists.txt:4 |  |
| builds | cJSON |  | build | make | project | dichiarato | README.md:103 | make | Builds the CMake-generated Makefile: libraries, demo program, Unity tests and fuzz_main. | `{"tools": [{"name": "make", "at": "README.md:103"}]}` | not measured | `[{"root": "build", "argv": ["cmake", ".."], "declared_in": "README.md:97"}]` |  |  |  |  |  | yes | CMakeLists.txt:130 |  |
| prepares | cJSON |  | build | cmake, .., -DENABLE_CJSON_UTILS=On, -DENABLE_CJSON_TEST=Off, -DCMAKE_INSTALL_PREFIX=/usr | project | dichiarato | README.md:128 | cmake .. -DENABLE_CJSON_UTILS=On -DENABLE_CJSON_TEST=Off -DCMAKE_INSTALL_PREFIX=/usr | Configures the build a Linux distribution packager would use: utils on, tests off, prefix /usr. | `{"tools": [{"name": "cmake", "at": "CMakeLists.txt:2"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "README.md:126"}]` |  |  |  |  |  | yes | CMakeLists.txt:174 |  |
| tests | cJSON |  | fuzzing | ./afl.sh | project | dichiarato | fuzzing/afl.sh:1 | #!/bin/bash | Builds cJSON with afl-clang-fast and sanitizers in fuzzing/afl-build and starts afl-fuzz on afl-main. | `{"tools": [{"name": "afl-clang-fast", "at": "fuzzing/afl.sh:8"}, {"name": "afl-fuzz", "at": "fuzzing/CMakeLists.txt:3"}]}` | not measured |  | It empties afl-build first (rm -r -- * at fuzzing/afl.sh:6) and runs until stopped; findings go to afl-build/fuzzing/findings. |  |  | afl-fuzz |  |  |  |  |
| prepares | cJSON | fuzzing/afl.sh | fuzzing/afl-build | cmake, ../.., -DENABLE_FUZZING=On, -DENABLE_SANITIZERS=On, -DBUILD_SHARED_LIBS=Off | project | dichiarato | fuzzing/afl.sh:8 | CC=afl-clang-fast cmake ../.. -DENABLE_FUZZING=On | Configures a static, sanitized AFL build with the fuzzing targets. | `{"tools": [{"name": "afl-clang-fast", "at": "fuzzing/afl.sh:8"}, {"name": "cmake", "at": "fuzzing/afl.sh:8"}]}` | not measured | `[{"root": "fuzzing", "argv": ["mkdir", "-p", "afl-build"], "declared_in": "fuzzing/afl.sh:3"}]` |  |  |  |  |  |  |  | `{"CC": "afl-clang-fast"}` |
| tests | cJSON | fuzzing/afl.sh | fuzzing/afl-build | make, afl | project | dichiarato | fuzzing/afl.sh:9 | make afl | Builds afl-main and runs afl-fuzz with the seed inputs and json.dict (fuzzing/CMakeLists.txt:24). | `{"tools": [{"name": "afl-fuzz", "at": "fuzzing/CMakeLists.txt:3"}]}` | not measured | `[{"root": "fuzzing/afl-build", "argv": ["cmake", "../..", "-DENABLE_FUZZING=On", "-DENABLE_SANITIZERS=On", "-DBUILD_SHARED_LIBS=Off"], "declared_in": "fuzzing/afl.sh:8"}]` |  |  |  | afl-fuzz |  |  |  |  |
| prepares | cJSON |  | fuzzing | ./afl-prepare-linux.sh | project | dichiarato | fuzzing/afl-prepare-linux.sh:1 | #!/bin/bash | Sets the Linux core pattern and the CPU governor that afl-fuzz expects. | `{"tools": [{"name": "sudo", "at": "fuzzing/afl-prepare-linux.sh:4"}]}` | not measured |  | Changes kernel settings of the machine it runs on. |  |  |  |  |  |  |  |
| prepares | cJSON | fuzzing/afl-prepare-linux.sh | fuzzing | echo, core, \|, sudo, tee, /proc/sys/kernel/core_pattern | project | dichiarato | fuzzing/afl-prepare-linux.sh:4 | echo core \| sudo tee /proc/sys/kernel/core_pattern | Makes the kernel write plain core files, which afl-fuzz requires. | `{"tools": [{"name": "sudo", "at": "fuzzing/afl-prepare-linux.sh:4"}]}` | not measured |  |  | yes |  |  |  |  |  |  |
| prepares | cJSON | fuzzing/afl-prepare-linux.sh | fuzzing | echo, performance, \|, sudo, tee, /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor | project | dichiarato | fuzzing/afl-prepare-linux.sh:5 | echo performance \| sudo tee | Sets every CPU to the performance governor for fuzzing. | `{"tools": [{"name": "sudo", "at": "fuzzing/afl-prepare-linux.sh:5"}]}` | not measured |  |  | yes |  |  |  |  |  |  |
| prepares | cJSON | fuzzing/ossfuzz.sh | build | cmake, -DBUILD_SHARED_LIBS=OFF, -DENABLE_CJSON_TEST=OFF, .. | project | dichiarato | fuzzing/ossfuzz.sh:8 | cmake -DBUILD_SHARED_LIBS=OFF -DENABLE_CJSON_TEST=OFF .. | Configures a static library build without tests inside the OSS-Fuzz builder. | `{"tools": [{"name": "cmake", "at": "fuzzing/ossfuzz.sh:8"}]}` | not measured | `[{"root": ".", "argv": ["mkdir", "build"], "declared_in": "fuzzing/ossfuzz.sh:6"}]` | fuzzing/ossfuzz.sh is run by the OSS-Fuzz project Dockerfile (fuzzing/ossfuzz.sh:4), outside this repository. |  |  |  |  |  |  |  |
| builds | cJSON | fuzzing/ossfuzz.sh | build | make, -j$(nproc) | project | dichiarato | fuzzing/ossfuzz.sh:9 | make -j$(nproc) | Builds libcjson.a for the fuzzer. | `{"tools": [{"name": "make", "at": "fuzzing/ossfuzz.sh:9"}]}` | not measured | `[{"root": "build", "argv": ["cmake", "-DBUILD_SHARED_LIBS=OFF", "-DENABLE_CJSON_TEST=OFF", ".."], "declared_in": "fuzzing/ossfuzz.sh:8"}]` |  | yes |  |  |  |  |  |  |
| builds | cJSON | fuzzing/ossfuzz.sh | build | $CXX, $CXXFLAGS, $SRC/cjson/fuzzing/cjson_read_fuzzer.c, -I., -o, $OUT/cjson_read_fuzzer, $LIB_FUZZING_ENGINE, $SRC/cjson/build/libcjson.a | project | dichiarato | fuzzing/ossfuzz.sh:11 | $CXX $CXXFLAGS $SRC/cjson/fuzzing/cjson_read_fuzzer.c | Links the libFuzzer target cjson_read_fuzzer against libcjson.a into the OSS-Fuzz output folder. | `{"env": [{"name": "CXX", "at": "fuzzing/ossfuzz.sh:11"}, {"name": "CXXFLAGS", "at": "fuzzing/ossfuzz.sh:11"}, {"name": "SRC", "at": "fuzzing/ossfuzz.sh:11"}, {"name": "OUT", "at": "fuzzing/ossfuzz.sh:12"}, {"name": "LIB_FUZZING_ENGINE", "at": "fuzzing/ossfuzz.sh:13"}]}` | not measured | `[{"root": "build", "argv": ["make", "-j$(nproc)"], "declared_in": "fuzzing/ossfuzz.sh:9"}]` | The script then zips fuzzing/inputs as the seed corpus and copies json.dict next to the fuzzer (fuzzing/ossfuzz.sh:15-18). | yes |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CC | C compiler CMake picks when it configures the project (gcc, clang or afl-clang-fast); the Makefile ignores it and uses gcc -std=c89. | no | cJSON | prepares, builds | CMakeLists.txt:4 | no |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:46", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:48", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:88", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:90", "how": "literal"}, {"where": "ci", "at": ".travis.yml:9", "how": "literal"}, {"where": "script", "at": "fuzzing/afl.sh:8", "how": "literal"}]` |
| EVENT_CMAKE_OPTIONS | CMake options of the CI matrix entry: utils on, and valgrind with safe stack, sanitizers or neither. | no | cJSON | prepares | .github/workflows/CI.yml:57 | no |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:39", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:41", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:43", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:81", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:83", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:85", "how": "literal"}]` |
| CTEST_PARALLEL_LEVEL | Number of tests ctest runs in parallel, taken from JOBS=20. | no | cJSON | tests | .github/workflows/CI.yml:60 | no |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:52", "how": "reference"}, {"where": "ci", "at": ".github/workflows/CI.yml:94", "how": "reference"}]` |
| CTEST_OUTPUT_ON_FAILURE | Makes ctest print the output of failing tests. | no | cJSON | tests | .github/workflows/CI.yml:60, .travis.yml:28 | no |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:53", "how": "literal"}, {"where": "ci", "at": ".github/workflows/CI.yml:95", "how": "literal"}, {"where": "ci", "at": ".travis.yml:28", "how": "literal"}]` |
| VALGRIND | On or Off for ENABLE_VALGRIND and ENABLE_SAFE_STACK in the Travis matrix. | no | cJSON | prepares | .travis.yml:26 | no |  | `[{"where": "ci", "at": ".travis.yml:6", "how": "literal"}, {"where": "ci", "at": ".travis.yml:7", "how": "literal"}, {"where": "ci", "at": ".travis.yml:8", "how": "literal"}]` |
| SANITIZERS | On or Off for ENABLE_SANITIZERS in the Travis matrix. | no | cJSON | prepares | .travis.yml:26 | no |  | `[{"where": "ci", "at": ".travis.yml:6", "how": "literal"}, {"where": "ci", "at": ".travis.yml:7", "how": "literal"}, {"where": "ci", "at": ".travis.yml:8", "how": "literal"}]` |
| GENERATOR | Visual Studio CMake generator of the AppVeyor matrix entry (2008 to 2015). | no | cJSON | prepares | appveyor.yml:80 | yes |  | `[{"where": "ci", "at": "appveyor.yml:15", "how": "literal"}]` |
| CMAKE_GEN_SUFFIX | " Win64" appended to the generator name on x64 builds. | no | cJSON | prepares | appveyor.yml:80 | no |  | `[{"where": "ci", "at": "appveyor.yml:79", "how": "literal"}]` |
| PLATFORM | AppVeyor platform of the build, x86 or x64. | no | cJSON | prepares | appveyor.yml:79 | no |  | `[{"where": "ci", "at": "appveyor.yml:66", "how": "literal"}]` |
| BUILD_SHARED_LIBS | ON or OFF for a shared or static cjson in the AppVeyor matrix. | no | cJSON | prepares | appveyor.yml:80 | no | CMakeLists.txt:108 | `[{"where": "ci", "at": "appveyor.yml:16", "how": "literal"}]` |
| ENABLE_CJSON_TEST | Turns the tests off in every AppVeyor build. | no | cJSON | prepares | appveyor.yml:80 | no | CMakeLists.txt:240 | `[{"where": "ci", "at": "appveyor.yml:17", "how": "literal"}]` |
| CONFIGURATION | MSBuild configuration AppVeyor builds, Release. | no | cJSON | builds | appveyor.yml:81 | no |  | `[{"where": "ci", "at": "appveyor.yml:74", "how": "literal"}]` |
| CXX | C++ compiler the OSS-Fuzz builder provides for linking the fuzzer. | no | cJSON | builds | fuzzing/ossfuzz.sh:11 | yes |  |  |
| CXXFLAGS | Sanitizer and coverage flags the OSS-Fuzz builder provides. | no | cJSON | builds | fuzzing/ossfuzz.sh:11 | no |  |  |
| SRC | Folder of the OSS-Fuzz builder that holds the cjson checkout. | no | cJSON | builds | fuzzing/ossfuzz.sh:11, fuzzing/ossfuzz.sh:15, fuzzing/ossfuzz.sh:18 | yes |  |  |
| OUT | Output folder of the OSS-Fuzz builder for the fuzzer, its seed corpus and dictionary. | no | cJSON | builds | fuzzing/ossfuzz.sh:12, fuzzing/ossfuzz.sh:16, fuzzing/ossfuzz.sh:18 | yes |  |  |
| LIB_FUZZING_ENGINE | Fuzzing engine library (libFuzzer or another) the OSS-Fuzz builder links in. | no | cJSON | builds | fuzzing/ossfuzz.sh:13 | yes |  |  |
| CFLAGS | Extra C compiler flags appended by the Makefile to its own. | no | cJSON | builds | Makefile:40 | no |  |  |
| LDFLAGS | Extra linker flags for the Makefile's shared libraries. | no | cJSON | builds | Makefile:101, Makefile:104 | no |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, CHANGELOG.md, CONTRIBUTORS.md, SECURITY.md, LICENSE and .github/CONTRIBUTING.md have no node of their own. | Documentation. |
| .editorconfig, .gitattributes, .gitignore and fuzzing/.gitignore have no node of their own. | Repository metadata, not code. |
| tests/unity (with its own rakefile, test Makefile and Ruby/Python helpers) and tests/json-patch-tests (with its own package.json) are one node each and their insides are not mapped; neither is listed in packages. | Vendored copies of the Unity framework and of the json-patch test suite; the project builds only tests/unity/src/unity.c and reads the JSON files. |
| No screen or device node. | cJSON is a library; the demo program, the tests and the fuzz drivers are command-line programs without an interface. |
| The OSS-Fuzz project image that runs fuzzing/ossfuzz.sh and the steps of the CIFuzz actions are not mapped. | They live in the google/oss-fuzz repository (fuzzing/ossfuzz.sh:4, .github/workflows/ci-fuzz.yml:8). |
| fuzz_main, which replays one file through LLVMFuzzerTestOneInput (fuzzing/fuzz_main.c:48), is in no flow. | CMake builds it with the tests (fuzzing/CMakeLists.txt:31) but no test, script or workflow runs it. |
| The uninstall target (library_config/uninstall.cmake, reading install_manifest.txt) and the error-position state read by cJSON_GetErrorPtr are not drawn as flows. | Minor machinery: the first removes what install wrote, the second is part of the JSON parser node. |

### Of the graph

| what | class |
| --- | --- |
| Two build systems at the root (CMakeLists.txt with tests/ and fuzzing/ as subdirectories, and the deprecated Makefile) compile the same cJSON.c and cJSON_Utils.c; they are one module, cJSON, rather than one module per build system or per target. | shared_root |
| tests/unity and tests/json-patch-tests are vendored; only tests/unity/src/unity.c is built (tests/CMakeLists.txt:2) and the json-patch-tests package.json is not a module. | vendored |
| entry_points.library_api lists 34 principal functions; the remaining exported variants declared in cJSON.h and cJSON_Utils.h (cJSON_Is*, cJSON_Add*ToObject, cJSON_Create*Array, cJSON_*CaseSensitive, cJSON_SetValuestring, ...) are not enumerated. | not_enumerated |
| The library reads no environment variable (no getenv in the C sources); the variables of commands.json are read by CI files and build scripts only. | note |
| fuzzing/ossfuzz.sh is run by the OSS-Fuzz project Dockerfile, and the CIFuzz actions are defined, in the google/oss-fuzz repository. | outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| cJSON | cJSON is not started. | It is a C library; cJSON_test, the Unity tests, afl-main and fuzz_main are one-shot programs run by the tests or the fuzzers, not services or applications. | not_started |
|  | No whole-system start. | Nothing in the project runs as a service or application, so there are no parts to start together. | not_started |
| cJSON | No debug command or configuration. | Nothing is started and the repository has no debugger configuration; the valgrind and sanitizer options (tests/CMakeLists.txt:63, CMakeLists.txt:64) only instrument the test runs. | no_debug |
|  | The system has no login. | A JSON library has no users, accounts or network interface. | no_login |
| cJSON | make install, install-cjson, install-utils, uninstall, uninstall-cjson, uninstall-utils, remove-dir and clean (Makefile:127-163); the CMake install and uninstall targets (CMakeLists.txt:145, CMakeLists.txt:268); make DESTDIR=$pkgdir install (README.md:130); vcpkg install cjson (README.md:174). | Installation, removal and cleanup are none of the five kinds. | other_kind |
| cJSON | The CIFuzz steps build_fuzzers and run_fuzzers (.github/workflows/ci-fuzz.yml:8, .github/workflows/ci-fuzz.yml:13) and the call of fuzzing/ossfuzz.sh with its variables CXX, CXXFLAGS, SRC, OUT and LIB_FUZZING_ENGINE. | They are defined by google/oss-fuzz (the cifuzz actions and projects/cjson/Dockerfile named at fuzzing/ossfuzz.sh:4), not in this repository. | outside_repository |
| cJSON | How fuzz_main is meant to be run. | CMake builds it with the tests (fuzzing/CMakeLists.txt:31) and it takes one input file (fuzzing/fuzz_main.c:21), but no test, script, workflow or document runs it. | not_established |
