# Todo (`android-architecture`)

Written by `python tests/references/case_pages.py` from the references in `examples/android-architecture/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/android/architecture-samples |
| commit | ee66e1526b84c026615df032c705842b7d2a521f |
| licence | Apache-2.0 |
| why | Official Android Architecture Samples to-do mobile app in Kotlin using Jetpack Compose, Navigation Compose, Hilt, Room SQLite, Kotlin Coroutines/Flow, and a multi-module Gradle build (:app and :shared-test). |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 31 |
| flows | 16 |
| flow steps | 121 |
| modules | 3 |
| entry points | 128 |
| routes joined to callers | 0 |
| external calls | 11 |
| stores | 3 |
| declared commands | 7 |
| proposed commands | 3 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Todo | altro |  |  |  | Android Architecture Samples Todo application: a single-activity Kotlin and Jetpack Compose app with local Room SQLite persistence, a simulated in-memory network data source, Hilt dependency injection, shared test harness, and Gradle/GitHub Actions automation. | app, shared-test, gradle, .github, .google, spotless, settings.gradle.kts, build.gradle.kts, gradle.properties, gradlew, gradlew.bat, renovate.json | `[{"at": "app/src/main/res/values/strings.xml:18", "has": "<string name=\"app_name\">Todo</string>"}, {"at": "settings.gradle.kts:32", "has": "include(\":app\")"}]` |  |  |  |  |  |
| Android app | applicazione |  | Todo | Android device | The installable Android Todo mobile application built with Jetpack Compose, Navigation Compose, Material 3, ViewModels, Hilt, and an offline-first repository. | app/src/main, app/src/debug, app/build.gradle.kts, app/proguard-rules.pro | `[{"at": "app/build.gradle.kts:18", "has": "alias(libs.plugins.android.application)"}, {"at": "app/build.gradle.kts:30", "has": "applicationId = \"com.example.android.architecture.blueprints.main\""}]` |  |  |  |  |  |
| Local tasks database | database |  | Todo | SQLite, Android device | Room database (ToDoDatabase, file Tasks.db) and TaskDao providing reactive Flow queries and suspend CRUD operations on the task table. | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/ToDoDatabase.kt:27", "has": "entities = [LocalTask::class]"}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:63", "has": "\"Tasks.db\""}]` |  |  |  |  |  |
| Task | entità |  | Local tasks database | Local tasks database | A to-do item with id, title, description, and completion status, mapped between Room entity LocalTask (table task), domain model Task, and simulated remote model NetworkTask. | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/Task.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/LocalTask.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/NetworkTask.kt, store:Tasks.db/task | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/LocalTask.kt:30", "has": "tableName = \"task\""}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/Task.kt:30", "has": "data class Task("}]` |  |  |  |  |  |
| Test suite | altro |  | Todo |  | Local JVM unit tests, on-device Android instrumentation and Compose UI tests, and the shared-test library of fakes and Hilt test modules. | app/src/test, app/src/androidTest, app/proguardTest-rules.pro, shared-test | `[{"at": "app/build.gradle.kts:36", "has": "CustomTestRunner"}, {"at": "app/build.gradle.kts:179", "has": "project(\":shared-test\")"}]` |  |  |  |  |  |
| Unit tests | altro |  | Test suite |  | 46 local JVM JUnit 4 tests covering ViewModels, DefaultTaskRepository, and StatisticsUtils using fakes from :shared-test. | app/src/test | `[{"at": "app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:43", "has": "class TasksViewModelTest"}, {"at": "app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:34", "has": "class DefaultTaskRepositoryTest"}]` |  |  |  |  |  |
| Instrumentation tests | altro |  | Test suite | Android device | 38 AndroidJUnit4 instrumentation tests covering TaskDao against an in-memory Room database and Compose screen and navigation UI flows hosted in HiltTestActivity. | app/src/androidTest, app/src/debug | `[{"at": "app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:67", "has": "createAndroidComposeRule<HiltTestActivity>()"}, {"at": "app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:43", "has": "inMemoryDatabaseBuilder"}]` |  |  |  |  |  |
| Shared test harness | altro |  | Test suite |  | The :shared-test Android library supplying CustomTestRunner, MainCoroutineRule, FakeTaskRepository, FakeTaskDao, FakeNetworkDataSource, and Hilt @TestInstallIn replacement modules. | shared-test | `[{"at": "shared-test/build.gradle.kts:17", "has": "alias(libs.plugins.android.library)"}, {"at": "shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/CustomTestRunner.kt:24", "has": "class CustomTestRunner"}]` |  |  |  |  |  |
| Build and repository automation | altro |  | Todo |  | Gradle build configuration, version catalog, wrapper, Spotless formatting script, GitHub Actions workflows, Renovate configuration, and Google sample packaging metadata. | build.gradle.kts, settings.gradle.kts, gradle.properties, gradlew, gradlew.bat, gradle, .github, .google, spotless, renovate.json | `[{"at": "build.gradle.kts:16", "has": "plugins {"}, {"at": "gradle/wrapper/gradle-wrapper.properties:3", "has": "gradle-8.11.1-bin.zip"}]` |  |  |  |  |  |
| CI test workflow | altro |  | Build and repository automation | Github Actions | GitHub Actions workflow that configures JDK 17, Gradle, Android SDK, and an API 29 x86 emulator to run :app:connectedCheck and upload test reports. | .github/workflows/build_test.yaml, .github/ci-gradle.properties | `[{"at": ".github/workflows/build_test.yaml:1", "has": "name: build_test"}, {"at": ".github/workflows/build_test.yaml:52", "has": "./gradlew :app:connectedCheck --stacktrace"}]` |  |  |  |  |  |
| Branch mirror workflow | altro |  | Build and repository automation | Github Actions | GitHub Actions workflow that merges origin/main into the legacy master branch and pushes it back to GitHub on every push to main or manual dispatch. | .github/workflows/copy-branch.yml | `[{"at": ".github/workflows/copy-branch.yml:3", "has": "Duplicates main to old master branch"}, {"at": ".github/workflows/copy-branch.yml:31", "has": "git merge origin/main"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Build and repository automation |  | Renovate Bot configuration scheduling daily dependency update checks against main with grouped Kotlin/KSP/Compose compiler rules. | renovate.json | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}, {"at": "renovate.json:7", "has": "\"schedule:daily\""}]` |  |  |  |  |  |
| Code formatting script | altro |  | Build and repository automation |  | Standalone Gradle init script configuring Spotless 6.25.0 with ktlint 0.44.0 and Apache-2.0 license headers for Kotlin, Kotlin script, and XML files. | gradle/init.gradle.kts, spotless | `[{"at": "gradle/init.gradle.kts:31", "has": "spotless-plugin-gradle"}, {"at": "gradle/init.gradle.kts:37", "has": "SpotlessPlugin"}]` |  |  |  |  |  |
| App shell and navigation | funzionalità |  | Android app | Android device | Application bootstrap (TodoApplication with Hilt and debug Timber logging), single Activity host (TodoActivity), Navigation Compose NavHost, modal navigation drawer, shared top app bars, theme, and Android resources. | app/src/main/AndroidManifest.xml, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoApplication.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoActivity.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoTheme.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/ComposeUtils.kt, app/src/main/res | `[{"at": "app/src/main/AndroidManifest.xml:27", "has": "TodoActivity"}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:60", "has": "NavHost("}]` |  |  |  |  |  |
| Task List | schermata |  | Android app | Android device | Start screen showing all, active, or completed tasks with completion checkboxes, filter dropdown, clear completed and refresh actions, pull-to-refresh, snackbar feedback, and an add-task button (route tasks?userMessage={userMessage}). | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:68", "has": "fun TasksScreen("}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:52", "has": "TASKS_ROUTE"}]` |  |  |  |  |  |
| Task Details | schermata |  | Android app | Android device | Detail screen displaying one task's title, description, and completion checkbox with pull-to-refresh, delete action, and edit button (route task/{taskId}). | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:53", "has": "fun TaskDetailScreen("}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:54", "has": "TASK_DETAIL_ROUTE"}]` |  |  |  |  |  |
| New / Edit Task | schermata |  | Android app | Android device | Form screen for creating a new task or editing an existing task's title and description with empty-field validation and save button (route addEditTask/{title}?taskId={taskId}). | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:61", "has": "fun AddEditTaskScreen("}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:55", "has": "ADD_EDIT_TASK_ROUTE"}]` |  |  |  |  |  |
| Statistics | schermata |  | Android app | Android device | Screen computing and displaying the percentage of active and completed tasks with pull-to-refresh and an empty-tasks state (route statistics). | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt:44", "has": "fun StatisticsScreen("}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:53", "has": "STATISTICS_ROUTE"}]` |  |  |  |  |  |
| Task repository | funzionalità |  | Android app |  | Offline-first single entry point to the data layer (DefaultTaskRepository) coordinating Room queries/writes, UUID generation, model conversions, and asynchronous sync with the simulated network source. | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/TaskRepository.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/ModelMappingExt.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/CoroutinesModule.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/Async.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/CoroutinesUtils.kt, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/SimpleCountingIdlingResource.kt | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:44", "has": "class DefaultTaskRepository"}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:41", "has": "bindTaskRepository"}]` |  |  |  |  |  |
| Simulated network data source | funzionalità |  | Android app |  | In-memory fake remote data source (TaskNetworkDataSource) guarded by a coroutine Mutex with a 2-second simulated latency and two preloaded sample tasks; performs no real network I/O. | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt:24", "has": "class TaskNetworkDataSource"}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt:42", "has": "delay(SERVICE_LATENCY_IN_MILLIS)"}]` |  |  |  |  |  |
| Saved filter state | entità |  | Android app | Android device | Active task filter selection (ALL_TASKS, ACTIVE_TASKS, or COMPLETED_TASKS) persisted across process recreation in SavedStateHandle. | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TASKS_FILTER_SAVED_STATE_KEY, store:SavedStateHandle/TASKS_FILTER_SAVED_STATE_KEY | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:64", "has": "savedStateHandle.getStateFlow(TASKS_FILTER_SAVED_STATE_KEY"}, {"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:189", "has": "const val TASKS_FILTER_SAVED_STATE_KEY"}]` |  |  |  |  |  |
| User | attore | external |  |  | The person interacting with the Todo app on an Android device. |  | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:92", "has": "SmallFloatingActionButton(onClick = onAddTask)"}]` | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:92, app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:74 |  |  |  |  |
| Developer | attore | external |  |  | The engineer who opens the project in Android Studio, runs Gradle builds, tests, or Spotless formatting, or pushes changes to GitHub. |  | `[{"at": "README.md:43", "has": "Android Studio"}, {"at": ".github/workflows/build_test.yaml:5", "has": "push:"}]` | README.md:43, .github/workflows/build_test.yaml:5, gradle/init.gradle.kts:17 |  |  |  |  |
| Android device | dispositivo | external |  |  | An Android phone, tablet, or emulator (API 21 to API 35) hosting the Todo application and its local SQLite database. |  | `[{"at": "app/build.gradle.kts:27", "has": "compileSdk = libs.versions.compileSdk.get().toInt()"}, {"at": "app/src/main/AndroidManifest.xml:31", "has": "android.intent.action.MAIN"}]` | app/build.gradle.kts:27, app/src/main/AndroidManifest.xml:26, .github/workflows/build_test.yaml:47 | android |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite engine provided by the Android runtime, storing the Tasks.db database created by Room. |  | `[{"at": "app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60", "has": "Room.databaseBuilder("}]` | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/ToDoDatabase.kt:27 | sqlite | provider | on-device relational database engine | embedded Android SQLite database accessed through Jetpack Room |
| Github Actions | servizio o API | external |  |  | Runs the Android emulator instrumentation test workflow and the main-to-master branch mirroring workflow. |  | `[{"at": ".github/workflows/build_test.yaml:14", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/build_test.yaml:14, .github/workflows/copy-branch.yml:17 | github.actions | provider | CI workflow runner | workflow YAML files executed on push, pull request, or manual dispatch |
| GitHub | servizio o API | external |  |  | Hosts the android/architecture-samples Git repository whose main and master branches are updated by automation. |  | `[{"at": ".github/workflows/copy-branch.yml:32", "has": "git push"}]` | .github/workflows/copy-branch.yml:31, renovate.json:10 | github | provider | Git repository host | git merge and push from workflow and pull requests from Renovate |
| Renovate | servizio o API | external |  |  | Automated bot that checks Gradle and version catalog dependencies daily and opens update pull requests against main. |  | `[{"at": "renovate.json:2", "has": "renovate-schema.json"}]` | renovate.json:2, renovate.json:7 | renovate | provider | automated dependency update bot | renovate.json configuration read on a daily schedule |
| Google Maven | servizio o API | external |  |  | Google's Maven repository serving Android Gradle Plugin, Jetpack Compose, Room, Navigation, and AndroidX test artifacts. |  | `[{"at": "settings.gradle.kts:27", "has": "google()"}]` | settings.gradle.kts:19, settings.gradle.kts:27 |  | provider | AndroidX and Android Gradle Plugin artifact repository | Gradle dependency and plugin resolution at build time |
| Maven Central | servizio o API | external |  |  | Maven Central repository serving Kotlin, Coroutines, Hilt, JUnit, Truth, Timber, Spotless, and ktlint artifacts. |  | `[{"at": "settings.gradle.kts:28", "has": "mavenCentral()"}]` | settings.gradle.kts:20, settings.gradle.kts:28, gradle/init.gradle.kts:27 |  | provider | JVM and Kotlin artifact repository | Gradle dependency and init-script plugin resolution at build time |
| Gradle Plugin Portal | servizio o API | external |  |  | Gradle Plugin Portal configured in pluginManagement for resolving Gradle plugins during builds. |  | `[{"at": "settings.gradle.kts:21", "has": "gradlePluginPortal()"}]` | settings.gradle.kts:21 |  | provider | Gradle plugin repository | Gradle pluginManagement resolution at build time |

## 4. Flows

### Application startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Android device, App shell and navigation, Local tasks database, Task List |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App shell and navigation | Android launches TodoApplication and TodoActivity via MAIN/LAUNCHER intent |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task List | Task List screen rendered as initial destination |
| state change | Local tasks database | Room opens or creates on-device Tasks.db |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Android device | App shell and navigation | launcher intent starting TodoApplication and TodoActivity | attiva | app/src/main/AndroidManifest.xml:31 | android.intent.action.MAIN |
| 2 | App shell and navigation | Task List | navigation to start destination tasks | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:52 | TodoDestinations.TASKS_ROUTE |
| 3 | App shell and navigation | Local tasks database | Hilt singleton creation of Room database Tasks.db | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60 | Room.databaseBuilder( |

### Task list display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task List, Task repository, Local tasks database, Task, Saved filter state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task List | TasksScreen collects TasksViewModel.uiState |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task List | Filtered list of tasks, empty state, or loading error snackbar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task List | viewing the task list screen | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:97 | viewModel.uiState.collectAsStateWithLifecycle() |
| 2 | Task List | Task repository | subscription to tasks Flow | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:70 | taskRepository.getTasksStream() |
| 3 | Task repository | Local tasks database | observation of all task rows | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:87 | localDataSource.observeAll() |
| 4 | Task | Local tasks database | all rows from task table | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:35 | SELECT * FROM task |
| 5 | Local tasks database | Task repository | stream of LocalTask records | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:87 | observeAll().map |
| 6 | Task repository | Task List | stream of mapped Task models | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:89 | tasks.toExternal() |
| 7 | Saved filter state | Task List | active TasksFilterType | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:64 | savedStateHandle.getStateFlow(TASKS_FILTER_SAVED_STATE_KEY |
| 8 | Task List | User | filtered task list or empty-state illustration | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:163 | items(tasks) |

### Task list filtering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, App shell and navigation, Task List, Saved filter state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | FilterTasksMenu items (All, Active, Completed) in TasksTopAppBar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Saved filter state | Filter selection persisted in SavedStateHandle |
| shown value | Task List | Tasks and header label updated for selected filter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App shell and navigation | selection of All, Active, or Completed in Filter menu | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:91 | onFilterAllTasks() |
| 2 | App shell and navigation | Task List | requested TasksFilterType | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:84 | viewModel.setFiltering(ALL_TASKS) |
| 3 | Task List | Saved filter state | new filter value saved under TASKS_FILTER_SAVED_STATE_KEY | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:103 | savedStateHandle[TASKS_FILTER_SAVED_STATE_KEY] = requestType |
| 4 | Saved filter state | Task List | updated filter flow emission | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:70 | combine(taskRepository.getTasksStream(), _savedFilterType) |
| 5 | Task List | User | re-filtered task list and heading label | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:155 | stringResource(currentFilteringLabel) |

### Task creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task List, App shell and navigation, New / Edit Task, Task repository, Local tasks database, Task, Simulated network data source |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task List | New Task floating action button |
| controllo dell'interfaccia | New / Edit Task | Save task floating action button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | New task row inserted in Tasks.db/task |
| state change | Simulated network data source | In-memory network task list updated asynchronously |
| shown value | New / Edit Task | Tasks cannot be empty snackbar when title or description is empty |
| shown value | Task List | Task added snackbar and updated list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task List | tap on New Task floating action button | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:92 | SmallFloatingActionButton(onClick = onAddTask) |
| 2 | Task List | App shell and navigation | navigation request to New Task screen | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:75 | navigateToAddEditTask(R.string.add_task, null) |
| 3 | App shell and navigation | New / Edit Task | New Task title argument and null taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:94 | AddEditTaskScreen( |
| 4 | User | New / Edit Task | task title, description, and tap on Save button | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:74 | onClick = viewModel::saveTask |
| 5 | New / Edit Task | Task repository | validated title and description | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt:103 | taskRepository.createTask( |
| 6 | Task repository | Local tasks database | new LocalTask with generated UUID | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:62 | localDataSource.upsert(task.toLocal()) |
| 7 | Local tasks database | Task | inserted row in task table | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:69 | @Upsert |
| 8 | Task repository | Simulated network data source | asynchronous backup of all tasks | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:63 | saveTasksToNetwork() |
| 9 | New / Edit Task | App shell and navigation | completion callback with ADD_EDIT_RESULT_OK | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:98 | ADD_EDIT_RESULT_OK |
| 10 | App shell and navigation | Task List | navigation back to tasks with result message code | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:97 | navActions.navigateToTasks( |
| 11 | Task List | User | Task added confirmation snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:127 | successfully_added_task_message |

### Task detail viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task List, App shell and navigation, Task Details, Task repository, Local tasks database, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task List | Tap on a TaskItem row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Task Details | Task detail screen displaying title, description, and completion checkbox, or Task not found error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task List | tap on a task row | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:189 | .clickable { onTaskClick(task) } |
| 2 | Task List | App shell and navigation | selected task id | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:76 | navigateToTaskDetail(task.id) |
| 3 | App shell and navigation | Task Details | navigation to task/{taskId} | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:105 | TaskDetailScreen( |
| 4 | Task Details | Task repository | task id stream subscription | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt:62 | taskRepository.getTaskStream(taskId) |
| 5 | Task repository | Local tasks database | single-task Flow observation | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:99 | localDataSource.observeById(taskId) |
| 6 | Task | Local tasks database | task row matching taskId | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:44 | SELECT * FROM task WHERE id = :taskId |
| 7 | Local tasks database | Task repository | LocalTask stream emission | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:99 | observeById(taskId).map |
| 8 | Task repository | Task Details | mapped Task model | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:99 | it.toExternal() |
| 9 | Task Details | User | task title, description, and completion state | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:139 | task.title |

### Task editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task Details, App shell and navigation, New / Edit Task, Task repository, Local tasks database, Task, Simulated network data source, Task List |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task Details | Edit floating action button |
| controllo dell'interfaccia | New / Edit Task | Save task floating action button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | Existing task row updated in Tasks.db/task |
| state change | Simulated network data source | In-memory network task list updated asynchronously |
| shown value | Task List | Task saved snackbar and updated list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task Details | tap on Edit floating action button | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:67 | onEditTask(viewModel.taskId) |
| 2 | Task Details | App shell and navigation | Edit Task title and taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:107 | navigateToAddEditTask(R.string.edit_task, taskId) |
| 3 | App shell and navigation | New / Edit Task | navigation to addEditTask with taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:94 | AddEditTaskScreen( |
| 4 | New / Edit Task | Task repository | load existing task by taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt:130 | taskRepository.getTask(taskId) |
| 5 | Task | Local tasks database | existing task row | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:61 | SELECT * FROM task WHERE id = :taskId |
| 6 | Local tasks database | Task repository | LocalTask record | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:112 | localDataSource.getById(taskId) |
| 7 | Task repository | New / Edit Task | initial title and description | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt:134 | title = task.title |
| 8 | User | New / Edit Task | updated title, description, and tap on Save button | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:74 | onClick = viewModel::saveTask |
| 9 | New / Edit Task | Task repository | taskId, updated title, and updated description | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt:114 | taskRepository.updateTask( |
| 10 | Task repository | Local tasks database | updated LocalTask | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:73 | localDataSource.upsert(task.toLocal()) |
| 11 | Local tasks database | Task | upserted row in task table | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:69 | @Upsert |
| 12 | Task repository | Simulated network data source | asynchronous backup of all tasks | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:74 | saveTasksToNetwork() |
| 13 | New / Edit Task | App shell and navigation | completion callback with EDIT_RESULT_OK | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:98 | EDIT_RESULT_OK |
| 14 | App shell and navigation | Task List | navigation back to tasks with edit confirmation | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:97 | navActions.navigateToTasks( |
| 15 | Task List | User | Task saved confirmation snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:126 | successfully_saved_task_message |

### Task completion toggling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Task List, Task Details, Task repository, Local tasks database, Task, Simulated network data source |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Task List | Task row Checkbox in TasksScreen |
| controllo dell'interfaccia | Task Details | Task Checkbox in TaskDetailScreen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | isCompleted column updated in Tasks.db/task |
| state change | Simulated network data source | In-memory network task list updated asynchronously |
| shown value | Task List | Updated checkbox and completion snackbar in list |
| shown value | Task Details | Updated checkbox and completion snackbar in detail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Task List | toggle of a task checkbox in the list | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:191 | Checkbox( |
| 2 | Task List | Task repository | task id and new completion status | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:116 | taskRepository.completeTask(task.id) |
| 3 | User | Task Details | toggle of the task checkbox on the detail screen | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:137 | Checkbox(task.isCompleted, onTaskCheck) |
| 4 | Task Details | Task repository | task id and new completion status | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt:103 | taskRepository.completeTask(task.id) |
| 5 | Task repository | Local tasks database | completion flag update for taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:116 | localDataSource.updateCompleted( |
| 6 | Local tasks database | Task | updated isCompleted column | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:86 | UPDATE task SET isCompleted = :completed WHERE id = :taskId |
| 7 | Task repository | Simulated network data source | asynchronous backup of all tasks | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:117 | saveTasksToNetwork() |
| 8 | Task List | User | Task marked complete or active snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:117 | task_marked_complete |
| 9 | Task Details | User | Task marked complete or active snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt:104 | task_marked_complete |

### Task deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, App shell and navigation, Task Details, Task repository, Local tasks database, Task, Simulated network data source, Task List |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Delete task button in TaskDetailTopAppBar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | Task row deleted from Tasks.db/task |
| state change | Simulated network data source | In-memory network task list updated asynchronously |
| shown value | Task List | Task was deleted snackbar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App shell and navigation | tap on Delete task icon in TaskDetailTopAppBar | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:170 | IconButton(onClick = onDelete) |
| 2 | App shell and navigation | Task Details | delete callback | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:65 | onDelete = viewModel::deleteTask |
| 3 | Task Details | Task repository | taskId to delete | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt:96 | taskRepository.deleteTask(taskId) |
| 4 | Task repository | Local tasks database | delete query for taskId | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:136 | localDataSource.deleteById(taskId) |
| 5 | Local tasks database | Task | deleted row in task table | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:94 | DELETE FROM task WHERE id = :taskId |
| 6 | Task repository | Simulated network data source | asynchronous backup of remaining tasks | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:137 | saveTasksToNetwork() |
| 7 | Task Details | App shell and navigation | deletion callback with DELETE_RESULT_OK | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:110 | DELETE_RESULT_OK |
| 8 | App shell and navigation | Task List | navigation back to tasks with delete result code | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:110 | navigateToTasks(DELETE_RESULT_OK) |
| 9 | Task List | User | Task was deleted confirmation snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:128 | successfully_deleted_task_message |

### Completed tasks clearing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, App shell and navigation, Task List, Task repository, Local tasks database, Task, Simulated network data source |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Clear completed menu item in MoreTasksMenu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | All completed rows removed from Tasks.db/task |
| state change | Simulated network data source | Remaining tasks backed up asynchronously |
| shown value | Task List | Completed tasks cleared snackbar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App shell and navigation | tap on Clear completed in More menu | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:115 | onClearCompletedTasks() |
| 2 | App shell and navigation | Task List | clear completed callback | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:87 | viewModel.clearCompletedTasks() |
| 3 | Task List | Task repository | request to delete completed tasks | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:108 | taskRepository.clearCompletedTasks() |
| 4 | Task repository | Local tasks database | delete completed rows query | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:126 | localDataSource.deleteCompleted() |
| 5 | Local tasks database | Task | removal of completed rows from task table | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:108 | DELETE FROM task WHERE isCompleted = 1 |
| 6 | Task repository | Simulated network data source | asynchronous backup of remaining tasks | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:127 | saveTasksToNetwork() |
| 7 | Task List | Task repository | follow-up refresh call | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:110 | refresh() |
| 8 | Task List | User | Completed tasks cleared snackbar | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:109 | completed_tasks_cleared |

### Task statistics viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, App shell and navigation, Statistics, Task repository, Local tasks database, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Statistics button in AppDrawer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Statistics | Active and completed task percentages or You have no tasks message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App shell and navigation | selection of Statistics in modal navigation drawer | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt:102 | navigateToStatistics() |
| 2 | App shell and navigation | Statistics | navigation to statistics destination | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:83 | StatisticsScreen( |
| 3 | Statistics | Task repository | subscription to tasks stream | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModel.kt:53 | taskRepository.getTasksStream() |
| 4 | Task repository | Local tasks database | observation of all task rows | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:87 | localDataSource.observeAll() |
| 5 | Task | Local tasks database | all rows from task table | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:35 | SELECT * FROM task |
| 6 | Local tasks database | Task repository | stream of LocalTask records | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:87 | observeAll().map |
| 7 | Task repository | Statistics | mapped task list for percentage computation | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModel.kt:79 | getActiveAndCompletedStats( |
| 8 | Statistics | User | active and completed task percentages or empty message | trasferisce | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt:99 | statistics_active_tasks |

### Task refresh from simulated network

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, tecnico |
| nodes | User, App shell and navigation, Task List, Task Details, Statistics, Task repository, Simulated network data source, Local tasks database, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell and navigation | Refresh item in MoreTasksMenu |
| controllo dell'interfaccia | Task List | SwipeRefresh gesture in TasksScreen |
| controllo dell'interfaccia | Task Details | SwipeRefresh gesture in TaskDetailScreen |
| controllo dell'interfaccia | Statistics | SwipeRefresh gesture in StatisticsScreen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Task | Local task table cleared and repopulated from Simulated network data source |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App shell and navigation | tap on Refresh in More menu | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:119 | onRefresh() |
| 2 | App shell and navigation | Task List | refresh callback | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:88 | viewModel.refresh() |
| 3 | User | Task List | pull-to-refresh gesture on task list | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:105 | onRefresh = viewModel::refresh |
| 4 | User | Task Details | pull-to-refresh gesture on task detail | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:78 | onRefresh = viewModel::refresh |
| 5 | User | Statistics | pull-to-refresh gesture on statistics | attiva | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt:62 | viewModel.refresh() |
| 6 | Task List | Task repository | refresh request | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:143 | taskRepository.refresh() |
| 7 | Task Details | Task repository | refreshTask request | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt:114 | taskRepository.refreshTask(taskId) |
| 8 | Statistics | Task repository | refresh request | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModel.kt:65 | taskRepository.refresh() |
| 9 | Task repository | Simulated network data source | request to load remote tasks | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:159 | networkDataSource.loadTasks() |
| 10 | Simulated network data source | Task repository | in-memory NetworkTask list after 2-second delay | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt:41 | override suspend fun loadTasks() |
| 11 | Task repository | Local tasks database | deleteAll followed by upsertAll of converted LocalTask rows | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:161 | localDataSource.upsertAll(remoteTasks.toLocal()) |
| 12 | Local tasks database | Task | replaced task rows in task table | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:77 | @Upsert |

### Task backup to simulated network

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico, dati |
| nodes | Task repository, Local tasks database, Task, Simulated network data source |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Task repository | saveTasksToNetwork() launched after any local task write |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Simulated network data source | In-memory tasks list overwritten with full snapshot of local tasks; exceptions swallowed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Task repository | Local tasks database | read of full local task table on ApplicationScope | chiama | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:176 | localDataSource.getAll() |
| 2 | Task | Local tasks database | all local task rows | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt:52 | SELECT * FROM task |
| 3 | Local tasks database | Task repository | list of LocalTask records | legge | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:176 | val localTasks = localDataSource.getAll() |
| 4 | Task repository | Simulated network data source | mapped NetworkTask snapshot written under mutex after 2-second delay | scrive | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt:180 | networkDataSource.saveTasks(networkTasks) |
| 5 | Task | Simulated network data source | mirrored copy of tasks kept as LocalTask in Room and NetworkTask in memory | stessa informazione | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/ModelMappingExt.kt:73 | fun LocalTask.toNetwork() |

### CI instrumentation test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI test workflow, Google Maven, Maven Central, Gradle Plugin Portal, Instrumentation tests, Shared test harness, Android app, Local tasks database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI test workflow | push or pull_request targeting main, or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI test workflow | Pass/fail status and uploaded androidTests reports artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main, pull request to main, or manual workflow_dispatch | attiva | .github/workflows/build_test.yaml:5 | push: |
| 2 | Github Actions | CI test workflow | build job on ubuntu-latest with Android API 29 emulator | attiva | .github/workflows/build_test.yaml:47 | reactivecircus/android-emulator-runner@v2 |
| 3 | CI test workflow | Google Maven | Android Gradle Plugin and AndroidX dependencies | usa | settings.gradle.kts:27 | google() |
| 4 | CI test workflow | Maven Central | Kotlin, Hilt, Room, Coroutines, and JUnit dependencies | usa | settings.gradle.kts:28 | mavenCentral() |
| 5 | CI test workflow | Gradle Plugin Portal | Gradle plugins resolved during build | usa | settings.gradle.kts:21 | gradlePluginPortal() |
| 6 | CI test workflow | Instrumentation tests | ./gradlew :app:connectedCheck --stacktrace | attiva | .github/workflows/build_test.yaml:52 | ./gradlew :app:connectedCheck --stacktrace |
| 7 | Instrumentation tests | Shared test harness | CustomTestRunner, FakeTaskRepository, and Hilt test modules | usa | app/build.gradle.kts:36 | CustomTestRunner |
| 8 | Instrumentation tests | Android app | Compose UI and navigation assertions on HiltTestActivity | attiva | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:67 | createAndroidComposeRule<HiltTestActivity>() |
| 9 | Instrumentation tests | Local tasks database | TaskDao CRUD verification on in-memory Room database | chiama | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:43 | inMemoryDatabaseBuilder |

### Branch mirroring to master

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Branch mirror workflow, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Branch mirror workflow | push to main or workflow_dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Legacy master branch updated to match main |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to main or manual workflow_dispatch | attiva | .github/workflows/copy-branch.yml:9 | push: |
| 2 | Github Actions | Branch mirror workflow | copy-branch job checking out master | attiva | .github/workflows/copy-branch.yml:26 | ref: master |
| 3 | Branch mirror workflow | GitHub | merge of origin/main into master and git push | scrive | .github/workflows/copy-branch.yml:31 | git merge origin/main |

### Daily dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency update settings, Build and repository automation, Renovate, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | daily (schedule:daily in renovate.json) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | Dependency update pull requests opened against main |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Renovate | daily schedule, base branch main, and Kotlin/KSP package grouping rules | legge | renovate.json:7 | "schedule:daily" |
| 2 | Build and repository automation | Renovate | Gradle version catalog and wrapper versions | legge | gradle/libs.versions.toml:1 | [versions] |
| 3 | Renovate | GitHub | dependency dashboard and grouped update pull requests targeting main | scrive | renovate.json:10 | "main" |

### Spotless code formatting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Code formatting script, Maven Central, Android app, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Code formatting script | Gradle spotlessCheck / spotlessApply with --init-script gradle/init.gradle.kts --no-configuration-cache |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Android app | Kotlin, Gradle script, and XML files checked or formatted with copyright headers |
| state change | Test suite | Test Kotlin and XML files checked or formatted with copyright headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code formatting script | Gradle invocation with init script gradle/init.gradle.kts | attiva | gradle/init.gradle.kts:17 | The init script is used to run Spotless |
| 2 | Code formatting script | Maven Central | spotless-plugin-gradle 6.25.0 and ktlint 0.44.0 | usa | gradle/init.gradle.kts:27 | mavenCentral() |
| 3 | Code formatting script | Android app | ktlint formatting and Apache-2.0 license headers on .kt, .kts, and .xml files | scrive | gradle/init.gradle.kts:40 | target("**/*.kt") |
| 4 | Code formatting script | Test suite | ktlint formatting and Apache-2.0 license headers on test .kt and .xml files | scrive | gradle/init.gradle.kts:43 | spotless/copyright.kt |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| gradle-project | . | build.gradle.kts |
| gradle-project | app | app/build.gradle.kts |
| gradle-project | shared-test | shared-test/build.gradle.kts |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| : | . | gradle | build.gradle.kts |  | kotlin, shell, batchfile | `[{"tool": "gradle", "version": "8.11.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/build_test.yaml:37"}]` | gradle, kotlin, android-gradle-plugin, ksp, hilt, compose-compiler, spotless, ktlint, github-actions, renovate |
| :app | app | gradle | app/build.gradle.kts |  | kotlin, xml | `[{"tool": "java", "version": "17", "declared_in": "app/build.gradle.kts:86"}, {"tool": "android-sdk", "version": "35", "declared_in": "gradle/libs.versions.toml:34"}]` | kotlin, android, jetpack-compose, material3, navigation-compose, room, sqlite, hilt, ksp, kotlinx-coroutines, androidx-lifecycle, androidx-activity-compose, accompanist, timber, junit4, androidx-test, espresso, google-truth, proguard |
| :shared-test | shared-test | gradle | shared-test/build.gradle.kts |  | kotlin, xml | `[{"tool": "java", "version": "17", "declared_in": "shared-test/build.gradle.kts:31"}, {"tool": "android-sdk", "version": "35", "declared_in": "gradle/libs.versions.toml:34"}]` | kotlin, android, room, sqlite, hilt, ksp, kotlinx-coroutines, junit4, androidx-test |

## 7. Edges between modules

| kind | from | to | at | scope | symbol |
| --- | --- | --- | --- | --- | --- |
| gradle-workspace-member | : | :app | settings.gradle.kts:32 |  |  |
| gradle-workspace-member | : | :shared-test | settings.gradle.kts:33 |  |  |
| test-dependency | :app | :shared-test | app/build.gradle.kts:179 | testImplementation |  |
| android-test-dependency | :app | :shared-test | app/build.gradle.kts:193 | androidTestImplementation |  |
| instrumentation-runner | :app | :shared-test | app/build.gradle.kts:36 |  | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/CustomTestRunner.kt::CustomTestRunner |
| compile-dependency | :shared-test | :app | shared-test/build.gradle.kts:41 | implementation |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | app/build.gradle.kts:120, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/ToDoDatabase.kt:27 | sqlite | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/ToDoDatabase.kt::ToDoDatabase, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao, shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DatabaseTestModule.kt::DatabaseTestModule |
|  | servizio o API | .github/workflows/build_test.yaml:1, .github/workflows/copy-branch.yml:3 | github.actions | .github/workflows/build_test.yaml, .github/workflows/copy-branch.yml |
|  | servizio o API | .github/workflows/copy-branch.yml:31, .github/workflows/copy-branch.yml:32 | github | .github/workflows/copy-branch.yml |
|  | servizio o API | renovate.json:2 | renovate | renovate.json |
| Google Maven | servizio o API | settings.gradle.kts:19, settings.gradle.kts:27 |  | settings.gradle.kts |
| Maven Central | servizio o API | settings.gradle.kts:20, settings.gradle.kts:28, gradle/init.gradle.kts:27 |  | settings.gradle.kts, gradle/init.gradle.kts |
| Gradle Plugin Portal | servizio o API | settings.gradle.kts:21 |  | settings.gradle.kts |

## 9. Entry points

### route

None.

### main

| module | declared_in | symbol | at | how |
| --- | --- | --- | --- | --- |
| :app | app/src/main/AndroidManifest.xml:21 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoApplication.kt::TodoApplication | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoApplication.kt:29 | Android Application subclass (@HiltAndroidApp) planting Timber.DebugTree in debug builds |
| :app | app/src/main/AndroidManifest.xml:27 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoActivity.kt::TodoActivity | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoActivity.kt:29 | Single MAIN/LAUNCHER Activity (@AndroidEntryPoint) hosting TodoTheme and TodoNavGraph |
| :app | app/src/debug/AndroidManifest.xml:22 | app/src/debug/java/com/example/android/architecture/blueprints/todoapp/HiltTestActivity.kt::HiltTestActivity | app/src/debug/java/com/example/android/architecture/blueprints/todoapp/HiltTestActivity.kt:23 | Debug-only empty @AndroidEntryPoint ComponentActivity hosting Compose UI instrumentation tests |
| :shared-test | app/build.gradle.kts:36 | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/CustomTestRunner.kt::CustomTestRunner | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/CustomTestRunner.kt:24 | AndroidJUnitRunner subclass booting HiltTestApplication for instrumentation tests |

### page

| module | title | navigation_route | rendered_by | at | view_model |
| --- | --- | --- | --- | --- | --- |
| :app | Task List | tasks?userMessage={userMessage} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt::TasksScreen | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:65 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel |
| :app | Statistics | statistics | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt::StatisticsScreen | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:81 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModel.kt::StatisticsViewModel |
| :app | New Task / Edit Task | addEditTask/{title}?taskId={taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt::AddEditTaskScreen | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:86 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt::AddEditTaskViewModel |
| :app | Task Details | task/{taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt::TaskDetailScreen | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:104 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt::TaskDetailViewModel |

### navigation

| module | declared_in | destination | at | used_by |
| --- | --- | --- | --- | --- |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:52 | tasks?userMessage={userMessage} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:65 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:52, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:97, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:110, app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt:67 |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:53 | statistics | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:81 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt:68 |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:54 | task/{taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:104 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:76 |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt:55 | addEditTask/{title}?taskId={taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:86 | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:75, app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:107 |

### action

| module | label | in | at | does | handler |
| --- | --- | --- | --- | --- | --- |
| :app | Open Drawer (Task List) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:65 | opens AppModalDrawer | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:77 |
| :app | Filter: All | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:91 | sets filter to ALL_TASKS | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.setFiltering |
| :app | Filter: Active | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:94 | sets filter to ACTIVE_TASKS | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.setFiltering |
| :app | Filter: Completed | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:97 | sets filter to COMPLETED_TASKS | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.setFiltering |
| :app | Clear completed | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:115 | deletes completed tasks and triggers refresh | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.clearCompletedTasks |
| :app | Refresh (More menu) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:119 | refreshes tasks from TaskNetworkDataSource | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.refresh |
| :app | New Task FAB | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:92 | navigates to addEditTask/{title} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt::TodoNavigationActions.navigateToAddEditTask |
| :app | Pull-to-refresh (Task List) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:105 | refreshes tasks from TaskNetworkDataSource | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.refresh |
| :app | Task row click | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:189 | navigates to task/{taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt::TodoNavigationActions.navigateToTaskDetail |
| :app | Task Checkbox (Task List) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreen.kt:193 | toggles task completed state | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.completeTask |
| :app | Drawer: Task List | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt:92 | navigates to tasks and closes drawer | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt::TodoNavigationActions.navigateToTasks |
| :app | Drawer: Statistics | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TodoDrawer.kt:101 | navigates to statistics and closes drawer | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt::TodoNavigationActions.navigateToStatistics |
| :app | Back (Task Details) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:165 | pops navigation back stack | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:109 |
| :app | Delete task | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:170 | deletes current task and navigates to tasks with DELETE_RESULT_OK | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt::TaskDetailViewModel.deleteTask |
| :app | Edit Task FAB | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:67 | navigates to addEditTask/{title}?taskId={taskId} | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavigation.kt::TodoNavigationActions.navigateToAddEditTask |
| :app | Task Checkbox (Task Details) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:137 | toggles current task completed state | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt::TaskDetailViewModel.setCompleted |
| :app | Pull-to-refresh (Task Details) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreen.kt:78 | refreshes task from TaskNetworkDataSource | app/src/main/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModel.kt::TaskDetailViewModel.refresh |
| :app | Back (New / Edit Task) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:183 | pops navigation back stack | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:101 |
| :app | Title input | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:141 | updates editable task title state | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt::AddEditTaskViewModel.updateTitle |
| :app | Description input | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:155 | updates editable task description state | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt::AddEditTaskViewModel.updateDescription |
| :app | Save task FAB | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreen.kt:74 | validates fields and creates or updates task, then returns to tasks | app/src/main/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModel.kt::AddEditTaskViewModel.saveTask |
| :app | Open Drawer (Statistics) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/util/TopAppBars.kt:150 | opens AppModalDrawer | app/src/main/java/com/example/android/architecture/blueprints/todoapp/TodoNavGraph.kt:83 |
| :app | Pull-to-refresh (Statistics) | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreen.kt:62 | refreshes tasks from TaskNetworkDataSource | app/src/main/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModel.kt::StatisticsViewModel.refresh |

### di_module

| module | symbol | at | binds | provides | replaces |
| --- | --- | --- | --- | --- | --- |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt::RepositoryModule | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:37 | DefaultTaskRepository -> TaskRepository |  |  |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt::DataSourceModule | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:46 | TaskNetworkDataSource -> NetworkDataSource |  |  |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt::DatabaseModule | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:55 |  | ToDoDatabase (Tasks.db) and TaskDao |  |
| :app | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/CoroutinesModule.kt::CoroutinesModule | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/CoroutinesModule.kt:44 |  | @IoDispatcher, @DefaultDispatcher, @ApplicationScope |  |
| :shared-test | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DatabaseTestModule.kt::DatabaseTestModule | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DatabaseTestModule.kt:34 |  |  | DatabaseModule with Room.inMemoryDatabaseBuilder |
| :shared-test | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/RepositoryTestModule.kt::RepositoryTestModule | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/RepositoryTestModule.kt:32 |  |  | RepositoryModule with FakeTaskRepository |

### workflow

| name | module | at | triggers |
| --- | --- | --- | --- |
| build_test | : | .github/workflows/build_test.yaml:1 | workflow_dispatch, push (main), pull_request (main) |
| Duplicates main to old master branch | : | .github/workflows/copy-branch.yml:3 | workflow_dispatch, push (main) |

### scheduled

| module | what | at | every |
| --- | --- | --- | --- |
| : | Renovate daily dependency update check against main | renovate.json:7 | daily |

### test

| module | at | symbol | runner | scope |
| --- | --- | --- | --- | --- |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:63 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.saveNewTaskToRepository_showsSuccessMessageUi | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:85 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.loadTasks_loading | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:105 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.loadTasks_taskShown | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:122 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.saveNewTaskToRepository_emptyTitle_error | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:132 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.saveNewTaskToRepository_emptyDescription_error | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt:142 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskViewModelTest.kt::AddEditTaskViewModelTest.saveNewTaskToRepository_emptyDescriptionEmptyTitle_error | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:74 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_emptyRepositoryAndUninitializedCache | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:82 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_repositoryCachesAfterFirstApiCall | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:98 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_requestsAllTasksFromRemoteDataSource | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:107 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.saveTask_savesToLocalAndRemote | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:117 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_WithDirtyCache_tasksAreRetrievedFromRemote | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:136 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_WithDirtyCache_remoteUnavailable_throwsException | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:147 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_WithRemoteDataSourceUnavailable_tasksAreRetrievedFromLocal | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:157 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_WithBothDataSourcesUnavailable_throwsError | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:167 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTasks_refreshesLocalDataSource | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:178 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.completeTask_completesTaskToServiceAPIUpdatesCache | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:193 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.completeTask_activeTaskToServiceAPIUpdatesCache | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:209 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTask_repositoryCachesAfterFirstApiCall | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:225 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.getTask_forceRefresh | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:244 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.clearCompletedTasks | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:257 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.deleteAllTasks | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:272 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt::DefaultTaskRepositoryTest.deleteSingleTask | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt:30 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt::StatisticsUtilsTest.getActiveAndCompletedStats_noCompleted | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt:48 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt::StatisticsUtilsTest.getActiveAndCompletedStats_noActive | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt:66 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt::StatisticsUtilsTest.getActiveAndCompletedStats_both | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt:84 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsUtilsTest.kt::StatisticsUtilsTest.getActiveAndCompletedStats_empty | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt:59 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt::StatisticsViewModelTest.loadEmptyTasksFromRepository_EmptyResults | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt:68 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt::StatisticsViewModelTest.loadNonEmptyTasksFromRepository_NonEmptyResults | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt:85 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsViewModelTest.kt::StatisticsViewModelTest.loadTasks_loading | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:69 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.getActiveTaskFromRepositoryAndLoadIntoView | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:77 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.completeTask | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:92 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.activateTask | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:111 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.taskDetailViewModel_repositoryError | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:122 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.taskDetailViewModel_taskNotFound | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:136 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.deleteTask | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt:146 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailViewModelTest.kt::TaskDetailViewModelTest.loadTask_loading | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:69 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.loadAllTasksFromRepository_loadingTogglesAndDataLoaded | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:94 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.loadActiveTasksFromRepositoryAndLoadIntoView | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:110 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.loadCompletedTasksFromRepositoryAndLoadIntoView | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:126 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.loadTasks_error | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:143 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.clearCompletedTasks_clearsTasks | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:166 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.showEditResultMessages_editOk_snackbarUpdated | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:176 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.showEditResultMessages_addOk_snackbarUpdated | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:186 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.showEditResultMessages_deleteOk_snackbarUpdated | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:196 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.completeTask_dataAndSnackbarUpdated | junit4 | unit |
| :app | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:213 | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt::TasksViewModelTest.activateTask_dataAndSnackbarUpdated | junit4 | unit |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreenTest.kt:87 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreenTest.kt::AddEditTaskScreenTest.emptyTask_isNotSaved | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreenTest.kt:101 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/addedittask/AddEditTaskScreenTest.kt::AddEditTaskScreenTest.validTask_isSaved | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:49 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.insertTaskAndGetById | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:71 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.insertTaskReplacesOnConflict | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:99 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.insertTaskAndGetTasks | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:121 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.updateTaskAndGetById | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:150 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.updateCompletedAndGetById | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:172 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.deleteTaskByIdAndGettingTasks | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:191 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.deleteTasksAndGettingTasks | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:211 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt::TaskDaoTest.deleteCompletedTasksAndGettingTasks | AndroidJUnitRunner | integration |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreenTest.kt:64 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/statistics/StatisticsScreenTest.kt::StatisticsScreenTest.tasks_showsNonEmptyMessage | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreenTest.kt:66 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreenTest.kt::TaskDetailScreenTest.activeTaskDetails_DisplayedInUi | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreenTest.kt:85 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/taskdetail/TaskDetailScreenTest.kt::TaskDetailScreenTest.completedTaskDetails_DisplayedInUi | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt:73 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt::AppNavigationTest.drawerNavigationFromTasksToStatistics | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt:92 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt::AppNavigationTest.tasksScreen_clickOnAndroidHomeIcon_OpensNavigation | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt:110 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt::AppNavigationTest.statsScreen_clickOnAndroidHomeIcon_OpensNavigation | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt:131 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt::AppNavigationTest.taskDetailScreen_doubleUIBackButton | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt:160 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/AppNavigationTest.kt::AppNavigationTest.taskDetailScreen_doubleBackButton | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:72 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.displayTask_whenRepositoryHasData | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:84 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.displayActiveTask | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:100 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.displayCompletedTask | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:117 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.markTaskAsComplete | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:135 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.markTaskAsActive | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:155 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.showAllTasks | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:171 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.showActiveTasks | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:189 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.showCompletedTasks | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:207 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.clearCompletedTasks | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:229 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.noTasks_AllTasksFilter_AddTaskViewVisible | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:239 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.noTasks_CompletedTasksFilter_AddTaskViewNotVisible | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt:248 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksScreenTest.kt::TasksScreenTest.noTasks_ActiveTasksFilter_AddTaskViewNotVisible | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:79 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.editTask | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:114 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.createOneTask_deleteTask | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:144 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.createTwoTasks_deleteOneTask | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:169 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.markTaskAsCompleteOnDetailScreen_taskIsCompleteInList | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:194 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.markTaskAsActiveOnDetailScreen_taskIsActiveInList | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:221 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.markTaskAsCompleteAndActiveOnDetailScreen_taskIsActiveInList | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:248 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.markTaskAsActiveAndCompleteOnDetailScreen_taskIsCompleteInList | AndroidJUnitRunner | ui |
| :app | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt:276 | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksTest.kt::TasksTest.createTask | AndroidJUnitRunner | ui |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | opens or creates on-device Room SQLite database Tasks.db | app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60 |
| sqlite | creates in-memory Room SQLite database for Hilt instrumentation tests | shared-test/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DatabaseTestModule.kt:40 |
| sqlite | creates in-memory Room SQLite database for TaskDaoTest | app/src/androidTest/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDaoTest.kt:43 |
| github | merges origin/main into master and pushes to remote | .github/workflows/copy-branch.yml:31 |
| Google Maven | resolves Android Gradle Plugin at build time | settings.gradle.kts:19 |
| Google Maven | resolves AndroidX, Compose, Room, and Navigation libraries at build time | settings.gradle.kts:27 |
| Maven Central | resolves Gradle plugins at build time | settings.gradle.kts:20 |
| Maven Central | resolves Kotlin, Coroutines, Hilt, JUnit, Truth, and Timber libraries at build time | settings.gradle.kts:28 |
| Maven Central | resolves Spotless Gradle plugin and ktlint | gradle/init.gradle.kts:27 |
| Gradle Plugin Portal | resolves Gradle plugins at build time | settings.gradle.kts:21 |
| renovate | configures Renovate daily dependency update checks against main | renovate.json:2 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| Tasks.db/task | Room SQLite table | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/LocalTask.kt:29, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/ToDoDatabase.kt:27, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:63 | entità | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.upsert, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.upsertAll, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.updateCompleted, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.deleteById, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.deleteAll, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.deleteCompleted | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.observeAll, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.observeById, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.getAll, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/local/TaskDao.kt::TaskDao.getById | `{"writes": ["app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.createTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.updateTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.completeTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.activateTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.clearCompletedTasks", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.deleteAllTasks", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.deleteTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.refresh"], "reads": ["app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.getTasks", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.getTasksStream", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.getTaskStream", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.getTask", "app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.saveTasksToNetwork"]}` |
| in-memory/TaskNetworkDataSource.tasks | in-memory mutex-guarded list simulating a remote task service | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt:28 | funzionalità | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt::TaskNetworkDataSource.saveTasks | app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt::TaskNetworkDataSource.loadTasks | `{"writes": ["app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.saveTasksToNetwork"], "reads": ["app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepository.kt::DefaultTaskRepository.refresh"]}` |
| SavedStateHandle/TASKS_FILTER_SAVED_STATE_KEY | Android ViewModel SavedStateHandle key | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt:189 | entità | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel.setFiltering | app/src/main/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModel.kt::TasksViewModel |  |

## 13. Configuration

| what | at |
| --- | --- |
| Gradle pluginManagement, dependencyResolutionManagement, and included subprojects (:app, :shared-test) | settings.gradle.kts:17 |
| Gradle version catalog for plugin, SDK, and library versions | gradle/libs.versions.toml:1 |
| Gradle JVM heap (-Xmx2048m), AndroidX/Jetifier flags, KSP incremental APT, and configuration cache | gradle.properties:13 |
| CI overrides disabling Gradle daemon and Kotlin incremental compilation and capping workers at 2 | .github/ci-gradle.properties:17 |
| Gradle wrapper distribution pinned to 8.11.1 | gradle/wrapper/gradle-wrapper.properties:3 |
| Standalone Gradle init script applying Spotless 6.25.0 and ktlint 0.44.0 across subprojects | gradle/init.gradle.kts:35 |
| Android application declaration (allowBackup=false, TodoApplication, launcher TodoActivity) | app/src/main/AndroidManifest.xml:19 |
| Debug-only registration of HiltTestActivity | app/src/debug/AndroidManifest.xml:20 |
| ProGuard/R8 keep rules for release builds | app/proguard-rules.pro:1 |
| ProGuard/R8 keep rules for instrumentation test APKs | app/proguardTest-rules.pro:1 |
| Renovate Bot daily schedule and Kotlin/KSP grouping rules | renovate.json:1 |
| Google sample catalog metadata (status PUBLISHED) | .google/packaging.yaml:20 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | surface | before | needs | note | in_daodan | evidence | targets | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | :app | Android app | . | ./gradlew, :app:connectedCheck, --stacktrace | ci | dichiarato | .github/workflows/build_test.yaml:52 | ./gradlew :app:connectedCheck --stacktrace | Runs all Android instrumentation and Jetpack Compose UI tests of :app on an API 29 x86 emulator in CI. | AndroidJUnitRunner | ui | android | `[{"root": ".", "argv": ["mkdir", "-p", "~/.gradle", ";", "cp", ".github/ci-gradle.properties", "~/.gradle/gradle.properties"], "declared_in": ".github/workflows/build_test.yaml:31"}]` | `{"tools": [{"name": "java 17 (zulu)", "at": ".github/workflows/build_test.yaml:37"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk", "at": ".github/workflows/build_test.yaml:44"}, {"name": "android emulator (api-level 29, x86)", "at": ".github/workflows/build_test.yaml:47"}]}` | Runs 38 tests under app/src/androidTest (TaskDaoTest and Compose screen/navigation tests) using CustomTestRunner (app/build.gradle.kts:36). Does not execute the 46 local JVM unit tests under app/src/test. | not measured |  |  |  |
| tests | :app |  | . | ./gradlew, :app:testDebugUnitTest | convention | dichiarato | app/build.gradle.kts:62 | testOptions.unitTests | Runs the 46 local JVM JUnit 4 unit tests of :app (ViewModels, DefaultTaskRepository, and StatisticsUtils) without an emulator. | junit4 | unit |  |  | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk 35", "at": "gradle/libs.versions.toml:34"}]}` |  | not measured | app/src/test/java/com/example/android/architecture/blueprints/todoapp/tasks/TasksViewModelTest.kt:43, app/src/test/java/com/example/android/architecture/blueprints/todoapp/data/DefaultTaskRepositoryTest.kt:34 |  |  |
| prepares | : |  | . | mkdir, -p, ~/.gradle, ;, cp, .github/ci-gradle.properties, ~/.gradle/gradle.properties | ci | dichiarato | .github/workflows/build_test.yaml:31 | cp .github/ci-gradle.properties ~/.gradle/gradle.properties | Copies CI Gradle settings (disabling daemon and Kotlin incremental compilation, capping workers at 2) into ~/.gradle/gradle.properties. |  |  |  |  | `{"files": [{"name": ".github/ci-gradle.properties", "at": ".github/workflows/build_test.yaml:31"}]}` |  | not measured |  | :, :app, :shared-test | yes |
| builds | :app |  | . | ./gradlew, :app:assembleDebug | convention | dichiarato | app/build.gradle.kts:46 | getByName("debug") | Builds the debug APK of :app with KSP Room and Hilt code generation and HiltTestActivity. |  |  |  |  | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk 35", "at": "gradle/libs.versions.toml:34"}]}` |  | not measured |  |  |  |
| builds | :app |  | . | ./gradlew, :app:assembleRelease | convention | dichiarato | app/build.gradle.kts:53 | getByName("release") | Builds the minified and resource-shrunk release APK of :app using app/proguard-rules.pro. |  |  |  |  | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk 35", "at": "gradle/libs.versions.toml:34"}]}` |  | not measured |  |  |  |
| builds | :shared-test |  | . | ./gradlew, :shared-test:assembleDebug | convention | dichiarato | shared-test/build.gradle.kts:17 | alias(libs.plugins.android.library) | Compiles the :shared-test Android library containing shared test fakes, CustomTestRunner, and Hilt test replacement modules. |  |  |  |  | `{"tools": [{"name": "java 17", "at": "shared-test/build.gradle.kts:31"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk 35", "at": "gradle/libs.versions.toml:34"}]}` |  | not measured |  |  |  |
| builds | : |  | . | ./gradlew, assemble | convention | dichiarato | settings.gradle.kts:32 | include(":app") | Builds all Gradle variants across both :app and :shared-test from the workspace root. |  |  |  |  | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "gradle 8.11.1", "at": "gradle/wrapper/gradle-wrapper.properties:3"}, {"name": "android-sdk 35", "at": "gradle/libs.versions.toml:34"}]}` |  | not measured |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | :app | Android app | . | adb, shell, am, start, -n, com.example.android.architecture.blueprints.main/com.example.android.architecture.blueprints.todoapp.TodoActivity | proposal | proposto | Installs the debug APK and launches TodoActivity on a connected Android emulator or device. | No script launches the app from the command line (README.md:43 instructs opening the root in Android Studio); installing the debug APK with Gradle and starting the MAIN/LAUNCHER TodoActivity under applicationId com.example.android.architecture.blueprints.main via adb is the standard Android CLI start. |  | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDebug"], "declared_in": "app/build.gradle.kts:30"}]` | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "android-sdk (adb)", "at": "gradle/libs.versions.toml:34"}, {"name": "android emulator or device", "at": ".github/workflows/build_test.yaml:47"}]}` | app/build.gradle.kts:30, app/src/main/AndroidManifest.xml:27, app/src/main/AndroidManifest.xml:31 | Native Android app: listens on no network port. | not measured |  |
| starts |  | Android app | . | adb, shell, am, start, -n, com.example.android.architecture.blueprints.main/com.example.android.architecture.blueprints.todoapp.TodoActivity | proposal | proposto | Installs and launches the complete self-contained Android Todo application on an emulator or device. | The entire system runs inside the single :app Android process with an embedded Room SQLite database and an in-memory simulated network data source; no external backend server needs to be started. |  | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDebug"], "declared_in": "app/build.gradle.kts:30"}]` | `{"tools": [{"name": "java 17", "at": "app/build.gradle.kts:86"}, {"name": "android-sdk (adb)", "at": "gradle/libs.versions.toml:34"}, {"name": "android emulator or device", "at": ".github/workflows/build_test.yaml:47"}]}` | app/build.gradle.kts:30, app/src/main/AndroidManifest.xml:27, app/src/main/java/com/example/android/architecture/blueprints/todoapp/data/source/network/TaskNetworkDataSource.kt:24, app/src/main/java/com/example/android/architecture/blueprints/todoapp/di/DataModules.kt:60 |  | not measured | yes |
| debug | :app | Android app | . | adb, shell, am, start, -D, -n, com.example.android.architecture.blueprints.main/com.example.android.architecture.blueprints.todoapp.TodoActivity | proposal | proposto | Launches TodoActivity paused for a JDWP debugger to attach over adb. | No debug launch configuration is committed; Android debug builds support launching TodoActivity with am start -D and attaching a JDWP debugger over adb. |  | android | `[{"root": ".", "argv": ["./gradlew", ":app:installDebug"], "declared_in": "app/build.gradle.kts:46"}]` | `{"tools": [{"name": "android-sdk (adb)", "at": "gradle/libs.versions.toml:34"}, {"name": "jdwp debugger", "at": "app/build.gradle.kts:46"}]}` | app/build.gradle.kts:30, app/build.gradle.kts:46, app/src/main/AndroidManifest.xml:27 |  | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GRADLE_USER_HOME | Directory used by the Gradle wrapper to store downloaded Gradle distributions and caches; defaults to ~/.gradle when unset. | no | :, :app, :shared-test | tests, builds, starts, debug | gradle/wrapper/gradle-wrapper.properties:1, gradle/wrapper/gradle-wrapper.properties:4 | no |  |  |
| JAVA_HOME | JDK directory used by gradlew and gradlew.bat; falls back to java on PATH when unset. | no | :, :app, :shared-test | tests, builds, starts, debug | gradlew:121, gradlew.bat:40 | no |  |  |
| JAVA_OPTS | Optional JVM flags passed to the Gradle wrapper launcher process by gradlew and gradlew.bat. | no | :, :app, :shared-test | tests, builds, starts, debug | gradlew:238, gradlew.bat:75 | no |  |  |
| GRADLE_OPTS | Optional Gradle-specific JVM flags passed to the Gradle wrapper launcher process by gradlew and gradlew.bat. | no | :, :app, :shared-test | tests, builds, starts, debug | gradlew:238, gradlew.bat:75 | no |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| screenshots/ folder (screenshots.png, todoapp.gif) | Documentation images referenced by README.md, not runtime code or assets. |
| Root documentation and repository metadata files (README.md, CONTRIBUTING.md, LICENSE, CODEOWNERS, .gitignore, app/.gitignore, shared-test/.gitignore) | Documentation, licensing, code ownership, and Git ignore files, not runtime components. |
| No remote HTTP backend or real network integration | TaskNetworkDataSource is an in-memory fake with a 2-second coroutine delay and two hardcoded tasks; AndroidManifest.xml does not declare android.permission.INTERNET. |
| SimpleCountingIdlingResource.kt has no callers | Compiled inside app/src/main/java/.../util/SimpleCountingIdlingResource.kt, but no production class or test references it at this commit. |
| Local JVM unit tests (app/src/test) are not run by CI | .github/workflows/build_test.yaml only executes ./gradlew :app:connectedCheck on an emulator and has no step for :app:testDebugUnitTest. |
| Product flavors mock and prod described in README.md | README.md:11 mentions mock and prod product flavors, but app/build.gradle.kts defines only debug and release buildTypes and no productFlavors. |
| Unused entries in gradle/libs.versions.toml and leftover Mockito configuration | gradle/libs.versions.toml defines 37 unused libraries, 4 unused plugins (Coil, WorkManager, DataStore, Protobuf plugin, Kotlinx Serialization, etc.), and 31 unused [versions] entries (including retrofit, okhttp, and turbine) not referenced by any build.gradle.kts, and app/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker is present without any Mockito dependency. |
| External consumer of .google/packaging.yaml | .google/packaging.yaml is Google sample catalog packaging metadata consumed outside this repository. |

### Of the graph

| what | why |
| --- | --- |
| No HTTP server routes | Native offline-first Android app; in-app navigation destinations are modeled under entry_points.page and entry_points.navigation rather than HTTP routes. |
| No real remote HTTP calls | TaskNetworkDataSource is an in-memory fake with a 2-second coroutine delay; no HTTP client is used and AndroidManifest.xml declares no INTERNET permission. |
| Unused entries in gradle/libs.versions.toml | 37 [libraries], 4 [plugins] (Coil, WorkManager, DataStore, Protobuf plugin, Kotlinx Serialization, Hamcrest, etc.), and 31 [versions] entries (including retrofit, okhttp, and turbine) in gradle/libs.versions.toml are unused by both :app and :shared-test. |
| Unused SimpleCountingIdlingResource and Mockito MockMaker | SimpleCountingIdlingResource.kt has no callers anywhere in the repository, and app/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker has no Mockito dependency. |
| ToDoDatabase schema export disabled | ToDoDatabase.kt:27 sets exportSchema = false, so no Room schema JSON files exist in the repository. |
| Outdated README.md mention of product flavors | README.md:11 describes mock and prod product flavors, which do not exist in app/build.gradle.kts. |
| CI skips JVM unit tests | .github/workflows/build_test.yaml:52 executes only :app:connectedCheck (38 instrumentation tests) and does not execute the 46 local JVM unit tests under app/src/test. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| : | Root Gradle project (:) is not started | build.gradle.kts is a virtual workspace root that only declares plugin versions with apply false. | not_started |
| :shared-test | :shared-test module is not started | shared-test/build.gradle.kts defines an Android library of test doubles, CustomTestRunner, and Hilt test replacement modules rather than a runnable application. | not_started |
| : | Root Gradle project (:) has no tests of its own | All unit and instrumentation tests live under app/src/test and app/src/androidTest. | no_tests |
| :shared-test | :shared-test has no test classes of its own | shared-test/src/main/java provides shared fakes and Hilt test modules consumed by :app tests; there is no shared-test/src/test or shared-test/src/androidTest. | no_tests |
| : | No debug command for root project (:) | Virtual Gradle root is not started. | no_debug |
| :shared-test | No debug command for :shared-test | Test helper Android library is not started on its own. | no_debug |
| :app | The Android app has no login or authentication | All four screens are accessible directly on launch without accounts or credentials (confirmed by source and README.md:26). | no_login |
| : | Spotless code formatting and license checks (gradle/init.gradle.kts:37, run with --init-script gradle/init.gradle.kts --no-configuration-cache) and main-to-master branch mirroring (.github/workflows/copy-branch.yml:28) | Code formatting and Git branch mirroring are outside the five command kinds. | other_kind |
| :app | Location of the local Android SDK (compileSdk 35) | Android Gradle Plugin requires ANDROID_HOME or an untracked local.properties (sdk.dir, excluded by .gitignore:3), neither of which is committed to the repository. | not_established |
| :app | CI execution of local JVM unit tests under app/src/test | .github/workflows/build_test.yaml:52 only runs ./gradlew :app:connectedCheck; running :app:testDebugUnitTest is established by Gradle/AGP convention rather than a CI step. | not_established |
