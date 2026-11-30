# Gin-Vue-Admin (`stack-gin-vue-admin`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-gin-vue-admin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/flipped-aurora/gin-vue-admin |
| commit | 0592a692884bc0ed78f5172ab2f597abb5aa7cb6 |
| licence | Apache-2.0 |
| why | Gin and GORM server and a Vue 3 admin front end in two folders, with seven databases and six object stores chosen by one config file |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 147 |
| flows | 67 |
| flow steps | 296 |
| modules | 2 |
| entry points | 309 |
| routes joined to callers | 228 |
| external calls | 40 |
| stores | 46 |
| declared commands | 56 |
| proposed commands | 2 |
| environment variables | 35 |
| of which secret | 13 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gin-Vue-Admin | altro |  |  |  | A full-stack platform for building admin back offices: users, roles, menus and API permissions, a code generator, plugins and an MCP server for AI assistants. | . | `[{"at": "web/src/core/config.js:9", "has": "Gin-Vue-Admin"}]` |  |  |  |  |  |  |
| Admin web app | applicazione |  | Gin-Vue-Admin | Browser | The Vue 3 single-page back office whose menu comes from the server. | web | `[{"at": "web/src/main.js:21", "has": "createApp(App)"}]` |  |  |  |  |  |  |
| API server | servizio o API |  | Gin-Vue-Admin | Kubernetes | The Gin server that holds every route, the permissions, the code generator and the plugins. | server/main.go, server/api, server/router, server/service, server/middleware, server/initialize, server/core, server/config, server/global, server/model, server/source, server/task, server/utils, server/plugin, server/resource, server/docs | `[{"at": "server/main.go:34", "has": "core.RunServer()"}, {"at": "server/initialize/router.go:37", "has": "gin.New()"}]` |  |  |  |  |  |  |
| MCP server | servizio o API |  | Gin-Vue-Admin |  | A separate process that offers the back office as Model Context Protocol tools and forwards every tool call to the API server. | server/cmd/mcp, server/mcp | `[{"at": "server/cmd/mcp/main.go:23", "has": "NewStreamableHTTPServer()"}, {"at": "server/mcp/server.go:45", "has": "mux.Handle(path, handler)"}]` | ANY /mcp, GET /health |  |  |  |  |  |
| Web proxy | gateway |  | Gin-Vue-Admin | Kubernetes | The nginx that serves the built web app and forwards /api to the API server. | web/.docker-compose/nginx/conf.d/my.conf, web/.docker-compose/nginx/conf.d/nginx.conf, deploy/kubernetes/web | `[{"at": "web/.docker-compose/nginx/conf.d/my.conf:20", "has": "proxy_pass http://177.7.0.12:8888"}]` |  |  |  |  |  |  |
| System database | database |  | Gin-Vue-Admin | Mysql, Postgres, Oracle Database, Microsoft SQL Server, SQLite | The one relational database of the system, on the engine that system.db-type of the configuration chooses. | server/initialize/gorm.go, server/initialize/gorm_biz.go, server/initialize/ensure_tables.go, server/model | `[{"at": "server/initialize/gorm.go:15", "has": "GVA_CONFIG.System.DbType"}, {"at": "server/initialize/gorm.go:44", "has": "db.AutoMigrate("}]` |  |  |  |  |  |  |
| Build and release pipeline | altro |  | Gin-Vue-Admin |  | The CI workflow, the Makefile, the images and the manifests that build, release and deploy the system. | .github/workflows/ci.yaml, Makefile, deploy/docker, deploy/docker-compose, deploy/kubernetes, server/Dockerfile, web/Dockerfile | `[{"at": ".github/workflows/ci.yaml:1", "has": "name: CI"}, {"at": "Makefile:59", "has": "image: build"}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Admin web app | Browser | The sign-in page with user name, password and captcha, and the button that leads to the first-run setup. | web/src/view/login/index.vue, web/src/api/user.js | `[{"at": "web/src/router/index.js:14", "has": "'/login'"}]` |  |  |  |  |  |  |
| First-run setup | schermata |  | Admin web app | Browser | The page where a person chooses the database and the administrator's password before the first use. | web/src/view/init/index.vue, web/src/api/initdb.js | `[{"at": "web/src/router/index.js:9", "has": "'/init'"}]` |  |  |  |  |  |  |
| Main layout | schermata |  | Admin web app | Browser | The frame of every page: menu, header with role switch and sign-out, tabs, search and interface settings. | web/src/view/layout, web/src/components/commandMenu, web/src/view/routerHolder.vue | `[{"at": "web/src/pinia/modules/router.js:164", "has": "view/layout/index.vue"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Admin web app | Browser | The home page with charts, the latest plugins of the market, the latest commits, quick links and notices. | web/src/view/dashboard, web/src/api/plugin/api.js | `[{"at": "server/source/system/menu.go:56", "has": "view/dashboard/index.vue"}]` |  |  |  |  |  |  |
| About us | schermata |  | Admin web app | Browser | The page about the project with its commits and members read from GitHub. | web/src/view/about/index.vue, web/src/api/github.js | `[{"at": "server/source/system/menu.go:57", "has": "view/about/index.vue"}]` |  |  |  |  |  |  |
| Personal information | schermata |  | Admin web app | Browser | The page where a signed-in person edits their own data and changes their password. | web/src/view/person/person.vue | `[{"at": "server/source/system/menu.go:59", "has": "view/person/person.vue"}]` |  |  |  |  |  |  |
| Server status | schermata |  | Admin web app | Browser | The page that shows the processor, the memory and the disks of the server. | web/src/view/system/state.vue | `[{"at": "server/source/system/menu.go:63", "has": "view/system/state.vue"}]` |  |  |  |  |  |  |
| Error page | schermata |  | Admin web app | Browser | The page for an unknown address and the blank page used to reload a tab. | web/src/view/error | `[{"at": "web/src/router/index.js:28", "has": "catchAll"}]` |  |  |  |  |  |  |
| Mobile scan upload | schermata |  | Admin web app | Phone | The page opened from a QR code on a phone to crop and upload a picture into the media library. | web/src/view/example/upload/scanUpload.vue | `[{"at": "web/src/router/index.js:19", "has": "'/scanUpload'"}]` |  |  |  |  |  |  |
| Super administrator | schermata |  | Admin web app | Browser | The menu group of administration: roles, menus, APIs, users, dictionaries, logs, parameters, configuration, tokens and versions. | web/src/view/superAdmin | `[{"at": "server/source/system/menu.go:58", "has": "view/superAdmin/index.vue"}]` |  |  |  |  |  |  |
| Role management | schermata |  | Super administrator | Browser | The page that creates and copies roles and gives each its menus, buttons, APIs, data scope and users. | web/src/view/superAdmin/authority, web/src/api/authority.js, web/src/api/authorityBtn.js, web/src/api/casbin.js | `[{"at": "server/source/system/menu.go:81", "has": "view/superAdmin/authority/authority.vue"}]` |  |  |  |  |  |  |
| Menu management | schermata |  | Super administrator | Browser | The page that edits the tree of menus, their pages, parameters and buttons. | web/src/view/superAdmin/menu, web/src/api/menu.js | `[{"at": "server/source/system/menu.go:82", "has": "view/superAdmin/menu/menu.vue"}]` |  |  |  |  |  |  |
| API management | schermata |  | Super administrator | Browser | The page that keeps the catalogue of APIs aligned with the server's routes. | web/src/view/superAdmin/api/api.vue, web/src/api/api.js | `[{"at": "server/source/system/menu.go:83", "has": "view/superAdmin/api/api.vue"}]` |  |  |  |  |  |  |
| User management | schermata |  | Super administrator | Browser | The page that creates, edits, disables and deletes users and resets their passwords. | web/src/view/superAdmin/user/user.vue, web/src/api/user.js | `[{"at": "server/source/system/menu.go:84", "has": "view/superAdmin/user/user.vue"}]` |  |  |  |  |  |  |
| Dictionary management | schermata |  | Super administrator | Browser | The page that edits, imports and exports dictionaries and their tree of values. | web/src/view/superAdmin/dictionary, web/src/api/sysDictionary.js, web/src/api/sysDictionaryDetail.js | `[{"at": "server/source/system/menu.go:85", "has": "view/superAdmin/dictionary/sysDictionary.vue"}]` |  |  |  |  |  |  |
| Operation history | schermata |  | Super administrator | Browser | The page that lists and deletes the recorded requests. | web/src/view/superAdmin/operation/sysOperationRecord.vue, web/src/api/sysOperationRecord.js | `[{"at": "server/source/system/menu.go:86", "has": "view/superAdmin/operation/sysOperationRecord.vue"}]` |  |  |  |  |  |  |
| Parameter management | schermata |  | Super administrator | Browser | The page that edits the key and value parameters of the system. | web/src/view/superAdmin/params/sysParams.vue, web/src/api/sysParams.js | `[{"at": "server/source/system/menu.go:87", "has": "view/superAdmin/params/sysParams.vue"}]` |  |  |  |  |  |  |
| System configuration | schermata |  | Super administrator | Browser | The page that shows and saves the server's configuration, reloads it and sends a test e-mail. | web/src/view/systemTools/system/system.vue, web/src/api/system.js, web/src/api/email.js | `[{"at": "server/source/system/menu.go:88", "has": "view/systemTools/system/system.vue"}]` |  |  |  |  |  |  |
| API tokens | schermata |  | Super administrator | Browser | The page that issues and revokes long-lived tokens for a user and a role. | web/src/view/systemTools/apiToken/index.vue, web/src/api/sysApiToken.js | `[{"at": "server/source/system/menu.go:89", "has": "view/systemTools/apiToken/index.vue"}]` |  |  |  |  |  |  |
| Login log | schermata |  | Super administrator | Browser | The page that lists and deletes the sign-in attempts. | web/src/view/systemTools/loginLog/index.vue, web/src/api/sysLoginLog.js | `[{"at": "server/source/system/menu.go:90", "has": "view/systemTools/loginLog/index.vue"}]` |  |  |  |  |  |  |
| Version management | schermata |  | Super administrator | Browser | The page that packs menus, APIs and dictionaries into a version and imports one from another installation. | web/src/view/systemTools/version/version.vue, web/src/api/version.js | `[{"at": "server/source/system/menu.go:91", "has": "view/systemTools/version/version.vue"}]` |  |  |  |  |  |  |
| Error log | schermata |  | Super administrator | Browser | The page that lists the errors of the server and of the web app and asks for an AI solution. | web/src/view/systemTools/sysError/sysError.vue, web/src/api/system/sysError.js | `[{"at": "server/source/system/menu.go:92", "has": "view/systemTools/sysError/sysError.vue"}]` |  |  |  |  |  |  |
| Example files | schermata |  | Admin web app | Browser | The menu group of the examples: media library, resumable upload and customers. | web/src/view/example | `[{"at": "server/source/system/menu.go:60", "has": "view/example/index.vue"}]` |  |  |  |  |  |  |
| Media library | schermata |  | Example files | Browser | The page and the pickers that upload, list, rename, import by address and delete files in categories. | web/src/view/example/upload/upload.vue, web/src/components/upload, web/src/components/selectImage, web/src/components/selectFile, web/src/components/richtext, web/src/api/fileUploadAndDownload.js, web/src/api/attachmentCategory.js | `[{"at": "server/source/system/menu.go:95", "has": "view/example/upload/upload.vue"}]` |  |  |  |  |  |  |
| Resumable upload | schermata |  | Example files | Browser | The page that uploads a file in chunks and resumes it. | web/src/view/example/breakpoint/breakpoint.vue, web/src/api/breakpoint.js | `[{"at": "server/source/system/menu.go:96", "has": "view/example/breakpoint/breakpoint.vue"}]` |  |  |  |  |  |  |
| Customer list | schermata |  | Example files | Browser | The page of customers, the example of a resource limited by the role's data scope. | web/src/view/example/customer/customer.vue, web/src/api/customer.js | `[{"at": "server/source/system/menu.go:97", "has": "view/example/customer/customer.vue"}]` |  |  |  |  |  |  |
| Programming assistant | schermata |  | Admin web app | Browser | The menu group of the development tools: code generator, templates, AI workflow, MCP tools and skills. | web/src/view/systemTools, web/src/plugin/auto | `[{"at": "server/source/system/menu.go:61", "has": "view/systemTools/index.vue"}, {"at": "server/plugin/auto/initialize/menu.go:16", "has": "AutoRoot"}]` |  |  |  |  |  |  |
| Template configuration | schermata |  | Programming assistant | Browser | The page that creates and deletes the packages and plugins that generated code goes into. | web/src/view/systemTools/autoPkg/autoPkg.vue, web/src/plugin/auto/view/autoPkg/autoPkg.vue | `[{"at": "server/source/system/menu.go:100", "has": "view/systemTools/autoPkg/autoPkg.vue"}]` |  |  |  |  |  |  |
| Code generator | schermata |  | Programming assistant | Browser | The page that describes a structure, previews its code and writes it into the project. | web/src/view/systemTools/autoCode/index.vue, web/src/view/systemTools/autoCode/component, web/src/plugin/auto/view/autoCode/index.vue, web/src/api/autoCode.js | `[{"at": "server/source/system/menu.go:101", "has": "view/systemTools/autoCode/index.vue"}]` |  |  |  |  |  |  |
| Automated code management | schermata |  | Programming assistant | Browser | The page that lists generated code, adds a method to it, rolls it back or forgets it. | web/src/view/systemTools/autoCodeAdmin/index.vue, web/src/plugin/auto/view/autoCodeAdmin/index.vue | `[{"at": "server/source/system/menu.go:102", "has": "view/systemTools/autoCodeAdmin/index.vue"}]` |  |  |  |  |  |  |
| Form builder | schermata |  | Programming assistant | Browser | The page that draws a form with the form-create designer. | web/src/view/systemTools/formCreate/index.vue | `[{"at": "server/source/system/menu.go:103", "has": "view/systemTools/formCreate/index.vue"}]` |  |  |  |  |  |  |
| AI requirement workflow | schermata |  | Programming assistant | Browser | The page that talks with an AI service to analyse a requirement and write the prompts of its development, and keeps the sessions. | web/src/view/systemTools/aiWrokflow/index.vue, web/src/plugin/auto/view/aiWorkflow/index.vue | `[{"at": "server/source/system/menu.go:104", "has": "view/systemTools/aiWrokflow/index.vue"}]` |  |  |  |  |  |  |
| Export templates | schermata |  | Programming assistant | Browser | The page that defines Excel templates, and the buttons of other pages that export and import through them. | web/src/view/systemTools/exportTemplate, web/src/components/exportExcel, web/src/api/exportTemplate.js | `[{"at": "server/source/system/menu.go:106", "has": "view/systemTools/exportTemplate/exportTemplate.vue"}]` |  |  |  |  |  |  |
| MCP tools management | schermata |  | Programming assistant | Browser | The page that starts and stops the MCP server, lists its tools and tries one. | web/src/view/systemTools/autoCode/mcpTest.vue, web/src/plugin/auto/view/autoCode/mcpTest.vue | `[{"at": "server/source/system/menu.go:107", "has": "view/systemTools/autoCode/mcpTest.vue"}]` |  |  |  |  |  |  |
| MCP tool template | schermata |  | Programming assistant | Browser | The page that generates the Go file of a new MCP tool. | web/src/view/systemTools/autoCode/mcp.vue, web/src/plugin/auto/view/autoCode/mcp.vue | `[{"at": "server/source/system/menu.go:108", "has": "view/systemTools/autoCode/mcp.vue"}]` |  |  |  |  |  |  |
| Skills management | schermata |  | Programming assistant | Browser | The page that edits the skills and the global rules of AI coding tools in the project's own folders, and downloads skills of the plugin market. | web/src/view/systemTools/skills/index.vue, web/src/plugin/auto/view/skills/index.vue, web/src/api/skills.js | `[{"at": "server/source/system/menu.go:109", "has": "view/systemTools/skills/index.vue"}]` |  |  |  |  |  |  |
| AI page drawing | schermata |  | Programming assistant | Browser | The page that asks the AI service for a Vue page and shows it. | web/src/view/systemTools/autoCode/picture.vue | `[{"at": "server/source/system/menu.go:110", "has": "view/systemTools/autoCode/picture.vue"}]` |  |  |  |  |  |  |
| Plugin system | schermata |  | Admin web app | Browser | The menu group of plugins: install, pack, e-mail and announcements. | web/src/plugin, web/src/view/systemTools/installPlugin, web/src/view/systemTools/pubPlug | `[{"at": "server/source/system/menu.go:64", "has": "view/routerHolder.vue"}]` |  |  |  |  |  |  |
| Plugin installation | schermata |  | Plugin system | Browser | The page that uploads a plugin archive, lists the installed plugins and removes one. | web/src/view/systemTools/installPlugin/index.vue, web/src/plugin/auto/view/installPlugin/index.vue | `[{"at": "server/source/system/menu.go:113", "has": "view/systemTools/installPlugin/index.vue"}]` |  |  |  |  |  |  |
| Plugin packaging | schermata |  | Plugin system | Browser | The page that writes a plugin's menus, APIs and dictionaries into its source and packs it. | web/src/view/systemTools/pubPlug/pubPlug.vue, web/src/plugin/auto/view/pubPlug/pubPlug.vue | `[{"at": "server/source/system/menu.go:114", "has": "view/systemTools/pubPlug/pubPlug.vue"}]` |  |  |  |  |  |  |
| E-mail plugin | schermata |  | Plugin system | Browser | The page that sends a test e-mail. | web/src/plugin/email | `[{"at": "server/source/system/menu.go:115", "has": "plugin/email/view/index.vue"}]` |  |  |  |  |  |  |
| Announcement management | schermata |  | Plugin system | Browser | The page that writes and deletes announcements with attachments. | web/src/plugin/announcement | `[{"at": "server/source/system/menu.go:116", "has": "plugin/announcement/view/info.vue"}]` |  |  |  |  |  |  |
| Request client and session state | funzionalità |  | Admin web app |  | The shared HTTP client, the stored session and the navigation guard that loads the menu and registers its pages. | web/src/utils/request.js, web/src/pinia, web/src/permission.js, web/src/utils/asyncRouter.js, web/src/router/index.js | `[{"at": "web/src/utils/request.js:134", "has": "x-token"}, {"at": "web/src/permission.js:120", "has": "SetAsyncRouter()"}]` |  |  |  |  |  |  |
| Web error reporter | funzionalità |  | Admin web app |  | The listener that sends an unhandled rejection of the page to the server. | web/src/core/error-handel.js | `[{"at": "web/src/core/error-handel.js:18", "has": "unhandledrejection"}]` |  |  |  |  |  |  |
| Sign-in API | servizio o API |  | API server |  | Sign-in, captcha and sign-out. | server/router/system/sys_base.go, server/router/system/sys_jwt.go, server/api/v1/system/sys_captcha.go, server/api/v1/system/sys_jwt_blacklist.go, server/api/v1/system/sys_user.go::Login, server/api/v1/system/sys_user.go::TokenNext, server/service/system/jwt_black_list.go | `[{"at": "server/router/system/sys_base.go:12", "has": "\"login\""}]` | POST /base/login, POST /base/captcha, POST /jwt/jsonInBlacklist |  |  |  |  |  |
| Initialisation API | servizio o API |  | API server |  | The check of the database and the one-time creation of database, tables and first data. | server/router/system/sys_initdb.go, server/api/v1/system/sys_initdb.go, server/service/system/sys_initdb.go, server/service/system/sys_initdb_mysql.go, server/service/system/sys_initdb_pgsql.go, server/service/system/sys_initdb_sqlite.go, server/service/system/sys_initdb_mssql.go, server/source, server/initialize/ensure_tables.go, server/initialize/register_init.go | `[{"at": "server/router/system/sys_initdb.go:12", "has": "\"initdb\""}]` | POST /init/initdb, POST /init/checkdb |  |  |  |  |  |
| User API | servizio o API |  | API server |  | Users, their roles, their own data and the role they act with. | server/router/system/sys_user.go, server/api/v1/system/sys_user.go, server/service/system/sys_user.go | `[{"at": "server/router/system/sys_user.go:14", "has": "\"admin_register\""}]` | POST /user/admin_register, POST /user/changePassword, POST /user/setUserAuthority, DELETE /user/deleteUser, PUT /user/setUserInfo, PUT /user/setSelfInfo, POST /user/setUserAuthorities, POST /user/resetPassword, PUT /user/setSelfSetting, POST /user/getUserList, GET /user/getUserInfo |  |  |  |  |  |
| Role API | servizio o API |  | API server |  | Roles, their data scope, their users and their buttons. | server/router/system/sys_authority.go, server/router/system/sys_authority_btn.go, server/api/v1/system/sys_authority.go, server/api/v1/system/sys_authority_btn.go, server/service/system/sys_authority.go, server/service/system/sys_authority_btn.go | `[{"at": "server/router/system/sys_authority.go:14", "has": "\"createAuthority\""}]` | POST /authority/createAuthority, POST /authority/deleteAuthority, PUT /authority/updateAuthority, POST /authority/copyAuthority, POST /authority/setDataAuthority, POST /authority/setRoleUsers, POST /authority/getAuthorityList, GET /authority/getUsersByAuthority, POST /authorityBtn/getAuthorityBtn, POST /authorityBtn/setAuthorityBtn, POST /authorityBtn/canRemoveAuthorityBtn |  |  |  |  |  |
| Permission policy API | servizio o API |  | API server |  | The APIs each role may call. | server/router/system/sys_casbin.go, server/api/v1/system/sys_casbin.go, server/service/system/sys_casbin.go | `[{"at": "server/router/system/sys_casbin.go:14", "has": "\"updateCasbin\""}]` | POST /casbin/updateCasbin, POST /casbin/getPolicyPathByAuthorityId |  |  |  |  |  |
| Menu API | servizio o API |  | API server |  | The tree of menus and the menus of each role. | server/router/system/sys_menu.go, server/api/v1/system/sys_menu.go, server/service/system/sys_menu.go, server/service/system/sys_base_menu.go | `[{"at": "server/router/system/sys_menu.go:14", "has": "\"addBaseMenu\""}]` | POST /menu/addBaseMenu, POST /menu/addMenuAuthority, POST /menu/deleteBaseMenu, POST /menu/updateBaseMenu, POST /menu/setMenuRoles, POST /menu/getMenu, POST /menu/getMenuList, POST /menu/getBaseMenuTree, POST /menu/getMenuAuthority, POST /menu/getBaseMenuById, GET /menu/getMenuRoles |  |  |  |  |  |
| API catalogue API | servizio o API |  | API server |  | The catalogue of the APIs a role can be given, aligned with the registered routes. | server/router/system/sys_api.go, server/api/v1/system/sys_api.go, server/service/system/sys_api.go | `[{"at": "server/router/system/sys_api.go:20", "has": "\"createApi\""}]` | GET /api/getApiGroups, GET /api/syncApi, POST /api/ignoreApi, POST /api/enterSyncApi, POST /api/createApi, POST /api/deleteApi, POST /api/getApiById, POST /api/updateApi, DELETE /api/deleteApisByIds, POST /api/setApiRoles, POST /api/getAllApis, POST /api/getApiList, GET /api/getApiRoles, GET /api/freshCasbin |  |  |  |  |  |
| Dictionary API | servizio o API |  | API server |  | Dictionaries and their tree of values, with import and export. | server/router/system/sys_dictionary.go, server/router/system/sys_dictionary_detail.go, server/api/v1/system/sys_dictionary.go, server/api/v1/system/sys_dictionary_detail.go, server/service/system/sys_dictionary.go, server/service/system/sys_dictionary_detail.go | `[{"at": "server/router/system/sys_dictionary.go:14", "has": "\"createSysDictionary\""}]` | POST /sysDictionary/createSysDictionary, DELETE /sysDictionary/deleteSysDictionary, PUT /sysDictionary/updateSysDictionary, POST /sysDictionary/importSysDictionary, GET /sysDictionary/exportSysDictionary, GET /sysDictionary/findSysDictionary, GET /sysDictionary/getSysDictionaryList, POST /sysDictionaryDetail/createSysDictionaryDetail, DELETE /sysDictionaryDetail/deleteSysDictionaryDetail, PUT /sysDictionaryDetail/updateSysDictionaryDetail, GET /sysDictionaryDetail/findSysDictionaryDetail, GET /sysDictionaryDetail/getSysDictionaryDetailList, GET /sysDictionaryDetail/getDictionaryTreeList, GET /sysDictionaryDetail/getDictionaryTreeListByType, GET /sysDictionaryDetail/getDictionaryDetailsByParent, GET /sysDictionaryDetail/getDictionaryPath |  |  |  |  |  |
| Operation record API | servizio o API |  | API server |  | The list of the recorded requests and their deletion. | server/router/system/sys_operation_record.go, server/api/v1/system/sys_operation_record.go, server/service/system/sys_operation_record.go | `[{"at": "server/router/system/sys_operation_record.go:15", "has": "\"getSysOperationRecordList\""}]` | DELETE /sysOperationRecord/deleteSysOperationRecord, DELETE /sysOperationRecord/deleteSysOperationRecordByIds, GET /sysOperationRecord/findSysOperationRecord, GET /sysOperationRecord/getSysOperationRecordList |  |  |  |  |  |
| Login log API | servizio o API |  | API server |  | The list of the sign-in attempts and their deletion. | server/router/system/sys_login_log.go, server/api/v1/system/sys_login_log.go, server/service/system/sys_login_log.go | `[{"at": "server/router/system/sys_login_log.go:21", "has": "\"getLoginLogList\""}]` | DELETE /sysLoginLog/deleteLoginLog, DELETE /sysLoginLog/deleteLoginLogByIds, GET /sysLoginLog/findLoginLog, GET /sysLoginLog/getLoginLogList |  |  |  |  |  |
| Parameter API | servizio o API |  | API server |  | The key and value parameters of the system. | server/router/system/sys_params.go, server/api/v1/system/sys_params.go, server/service/system/sys_params.go | `[{"at": "server/router/system/sys_params.go:15", "has": "\"createSysParams\""}]` | POST /sysParams/createSysParams, DELETE /sysParams/deleteSysParams, DELETE /sysParams/deleteSysParamsByIds, PUT /sysParams/updateSysParams, GET /sysParams/findSysParams, GET /sysParams/getSysParamsList, GET /sysParams/getSysParam |  |  |  |  |  |
| System API | servizio o API |  | API server |  | The configuration of the server, its reload and the state of the machine. | server/router/system/sys_system.go, server/api/v1/system/sys_system.go, server/service/system/sys_system.go, server/initialize/reload.go, server/utils/system_events.go, server/utils/server.go | `[{"at": "server/router/system/sys_system.go:15", "has": "\"setSystemConfig\""}]` | POST /system/setSystemConfig, POST /system/reloadSystem, POST /system/getSystemConfig, POST /system/getServerInfo |  |  |  |  |  |
| Version API | servizio o API |  | API server |  | Versions: menus, APIs and dictionaries packed together, downloaded and imported. | server/router/system/sys_version.go, server/api/v1/system/sys_version.go, server/service/system/sys_version.go | `[{"at": "server/router/system/sys_version.go:17", "has": "\"exportVersion\""}]` | DELETE /sysVersion/deleteSysVersion, DELETE /sysVersion/deleteSysVersionByIds, POST /sysVersion/exportVersion, POST /sysVersion/importVersion, GET /sysVersion/findSysVersion, GET /sysVersion/getSysVersionList, GET /sysVersion/downloadVersionJson |  |  |  |  |  |
| Error log API | servizio o API |  | API server |  | The errors of server and web app, and the request of an AI solution for one. | server/router/system/sys_error.go, server/api/v1/system/sys_error.go, server/service/system/sys_error.go | `[{"at": "server/router/system/sys_error.go:26", "has": "\"createSysError\""}]` | DELETE /sysError/deleteSysError, DELETE /sysError/deleteSysErrorByIds, PUT /sysError/updateSysError, GET /sysError/getSysErrorSolution, GET /sysError/findSysError, GET /sysError/getSysErrorList, POST /sysError/createSysError |  |  |  |  |  |
| Export template API | servizio o API |  | API server |  | Excel templates, export through a one-time link and import. | server/router/system/sys_export_template.go, server/api/v1/system/sys_export_template.go, server/service/system/sys_export_template.go | `[{"at": "server/router/system/sys_export_template.go:27", "has": "\"exportExcel\""}]` | POST /sysExportTemplate/createSysExportTemplate, DELETE /sysExportTemplate/deleteSysExportTemplate, DELETE /sysExportTemplate/deleteSysExportTemplateByIds, PUT /sysExportTemplate/updateSysExportTemplate, POST /sysExportTemplate/importExcel, GET /sysExportTemplate/findSysExportTemplate, GET /sysExportTemplate/getSysExportTemplateList, GET /sysExportTemplate/exportExcel, GET /sysExportTemplate/exportTemplate, GET /sysExportTemplate/previewSQL, GET /sysExportTemplate/exportExcelByToken, GET /sysExportTemplate/exportTemplateByToken |  |  |  |  |  |
| API token API | servizio o API |  | API server |  | Long-lived tokens: issue, list and revocation. | server/router/system/sys_api_token.go, server/api/v1/system/sys_api_token.go, server/service/system/sys_api_token.go | `[{"at": "server/router/system/sys_api_token.go:15", "has": "\"createApiToken\""}]` | POST /sysApiToken/createApiToken, POST /sysApiToken/getApiTokenList, POST /sysApiToken/deleteApiToken |  |  |  |  |  |
| Customer API | servizio o API |  | API server |  | Customers, read through the role's data scope. | server/router/example/exa_customer.go, server/api/v1/example/exa_customer.go, server/service/example/exa_customer.go | `[{"at": "server/router/example/exa_customer.go:14", "has": "\"customer\""}]` | POST /customer/customer, PUT /customer/customer, DELETE /customer/customer, GET /customer/customer, GET /customer/customerList |  |  |  |  |  |
| File API | servizio o API |  | API server |  | Upload, list, rename, import by address and deletion of files, their categories, and the upload in chunks. | server/router/example/exa_file_upload_and_download.go, server/router/example/exa_attachment_category.go, server/api/v1/example/exa_file_upload_download.go, server/api/v1/example/exa_breakpoint_continue.go, server/api/v1/example/exa_attachment_category.go, server/service/example/exa_file_upload_download.go, server/service/example/exa_breakpoint_continue.go, server/service/example/exa_attachment_category.go, server/utils/breakpoint_continue.go | `[{"at": "server/router/example/exa_file_upload_and_download.go:12", "has": "\"upload\""}]` | POST /fileUploadAndDownload/upload, POST /fileUploadAndDownload/getFileList, POST /fileUploadAndDownload/deleteFile, POST /fileUploadAndDownload/editFileName, POST /fileUploadAndDownload/breakpointContinue, GET /fileUploadAndDownload/findFile, POST /fileUploadAndDownload/breakpointContinueFinish, POST /fileUploadAndDownload/removeChunk, POST /fileUploadAndDownload/importURL, GET /attachmentCategory/getCategoryList, POST /attachmentCategory/addCategory, POST /attachmentCategory/deleteCategory |  |  |  |  |  |
| Announcement API | servizio o API |  | API server |  | The announcement plugin: announcements for the back office and their public list. | server/plugin/announcement | `[{"at": "server/plugin/announcement/router/info.go:16", "has": "\"createInfo\""}]` | POST /info/createInfo, DELETE /info/deleteInfo, DELETE /info/deleteInfoByIds, PUT /info/updateInfo, GET /info/findInfo, GET /info/getInfoList, GET /info/getInfoDataSource, GET /info/getInfoPublic |  |  |  |  |  |
| E-mail API | servizio o API |  | API server |  | The e-mail plugin: a test message and a message to a given address. | server/plugin/email | `[{"at": "server/plugin/email/router/sys_email.go:16", "has": "\"emailTest\""}, {"at": "server/plugin/email/main.go:28", "has": "return \"email\""}]` | POST /email/emailTest, POST /email/sendEmail |  |  |  |  |  |
| Code generation API | servizio o API |  | API server |  | The code generator: tables and columns of a database, packages, preview, generation, added methods, history and rollback. | server/plugin/auto, server/api/v1/system/sys_auto_code.go, server/api/v1/system/auto_code_template.go, server/api/v1/system/auto_code_package.go, server/api/v1/system/auto_code_history.go, server/service/system/auto_code_template.go, server/service/system/auto_code_package.go, server/service/system/auto_code_history.go, server/service/system/sys_auto_code_interface.go, server/utils/ast, server/utils/autocode, server/resource | `[{"at": "server/plugin/auto/router/sys_auto_code.go:17", "has": "\"createTemp\""}]` | GET /autoCode/getDB, GET /autoCode/getTables, GET /autoCode/getColumn, POST /autoCode/preview, POST /autoCode/createTemp, POST /autoCode/addFunc, POST /autoCode/getPackage, POST /autoCode/delPackage, POST /autoCode/createPackage, GET /autoCode/getTemplates, POST /autoCode/getMeta, POST /autoCode/rollback, POST /autoCode/delSysHistory, POST /autoCode/getSysHistory |  |  |  |  |  |
| AI workflow API | servizio o API |  | API server |  | The calls to the AI service, plain or streamed, and the saved conversations. | server/api/v1/system/ai_workflow_session.go, server/api/v1/system/sys_auto_code_sse.go, server/service/system/ai_workflow_session.go, server/service/system/ai_workflow_markdown.go, server/service/system/auto_code_llm.go | `[{"at": "server/plugin/auto/router/sys_auto_code.go:50", "has": "\"llmAutoSSE\""}]` | POST /autoCode/llmAuto, POST /autoCode/llmAutoSSE, POST /autoCode/saveAIWorkflowSession, POST /autoCode/getAIWorkflowSessionList, POST /autoCode/getAIWorkflowSessionDetail, POST /autoCode/deleteAIWorkflowSession, POST /autoCode/dumpAIWorkflowMarkdown |  |  |  |  |  |
| MCP management API | servizio o API |  | API server |  | The start, the stop, the state and the try-out of the MCP server, and the generation of a tool. | server/api/v1/system/auto_code_mcp.go, server/service/system/auto_code_mcp.go, server/mcp/standalone_manager.go, server/mcp/client | `[{"at": "server/plugin/auto/router/sys_auto_code.go:23", "has": "\"mcpStart\""}]` | POST /autoCode/mcp, POST /autoCode/mcpStatus, POST /autoCode/mcpStart, POST /autoCode/mcpStop, POST /autoCode/mcpList, POST /autoCode/mcpRoutes, POST /autoCode/mcpTest |  |  |  |  |  |
| Plugin API | servizio o API |  | API server |  | Install, list, removal and packaging of plugins. | server/api/v1/system/auto_code_plugin.go, server/service/system/auto_code_plugin.go, server/plugin/plugin-tool | `[{"at": "server/plugin/auto/router/sys_auto_code.go:44", "has": "\"installPlugin\""}]` | POST /autoCode/pubPlug, POST /autoCode/installPlugin, POST /autoCode/removePlugin, GET /autoCode/getPluginList, POST /autoCode/initMenu, POST /autoCode/initAPI, POST /autoCode/initDictionary |  |  |  |  |  |
| Skills API | servizio o API |  | API server |  | The skills, their files and the global rules of each AI coding tool, kept as files of the project. | server/plugin/auto/router/sys_skills.go, server/api/v1/system/sys_skills.go, server/service/system/sys_skills.go | `[{"at": "server/plugin/auto/router/sys_skills.go:14", "has": "\"saveSkill\""}]` | GET /skills/getTools, POST /skills/getSkillList, POST /skills/getSkillDetail, POST /skills/saveSkill, POST /skills/deleteSkill, POST /skills/createScript, POST /skills/getScript, POST /skills/saveScript, POST /skills/createResource, POST /skills/getResource, POST /skills/saveResource, POST /skills/createReference, POST /skills/getReference, POST /skills/saveReference, POST /skills/createTemplate, POST /skills/getTemplate, POST /skills/saveTemplate, POST /skills/getGlobalConstraint, POST /skills/saveGlobalConstraint, POST /skills/packageSkill, POST /skills/downloadOnlineSkill |  |  |  |  |  |
| Documentation and health API | servizio o API |  | API server |  | The Swagger pages, the health answer and the uploaded files served as they are. | server/docs, server/initialize/router.go | `[{"at": "server/initialize/router.go:72", "has": "/health"}, {"at": "server/initialize/router.go:61", "has": "/swagger/*any"}]` | GET /swagger/*any, GET /health |  |  |  |  |  |
| Session check | autenticazione |  | API server |  | The middleware that reads the token of a request, refuses a revoked or expired one and renews one close to its end. | server/middleware/jwt.go, server/utils/jwt.go, server/utils/claims.go | `[{"at": "server/middleware/jwt.go:16", "has": "func JWTAuth()"}]` |  |  |  |  |  |  |
| Permission check | autenticazione |  | API server |  | The Casbin middleware that lets a role call only the paths and methods it was given. | server/middleware/casbin_rbac.go, server/utils/casbin_util.go | `[{"at": "server/middleware/casbin_rbac.go:24", "has": "e.Enforce("}]` |  |  |  |  |  |  |
| Operation recorder | funzionalità |  | API server |  | The middleware that stores the request and the answer of the routes that change data. | server/middleware/operation.go | `[{"at": "server/middleware/operation.go:31", "has": "func OperationRecord()"}]` |  |  |  |  |  |  |
| Panic recovery and logger | funzionalità |  | API server |  | The middleware that survives a panic and the logger that writes the log files and stores the errors. | server/middleware/error.go, server/core/zap.go, server/core/internal/zap_core.go, server/core/internal/cutter.go | `[{"at": "server/middleware/error.go:21", "has": "func GinRecovery"}, {"at": "server/core/internal/zap_core.go:74", "has": "zapcore.ErrorLevel"}]` |  |  |  |  |  |  |
| Start-up | funzionalità |  | API server |  | The start of the server: configuration, connections, tables, revoked sessions, plugins and routes. | server/main.go, server/core/server.go, server/core/server_run.go, server/core/viper.go, server/initialize/redis.go, server/initialize/mongo.go, server/initialize/db_list.go, server/initialize/other.go, server/initialize/plugin.go, server/initialize/plugin_notifier.go | `[{"at": "server/main.go:40", "has": "core.Viper()"}]` |  |  |  |  |  |  |
| File store selector | funzionalità |  | API server |  | The interface that writes and deletes an uploaded file on the disk or on the object store that system.oss-type chooses. | server/utils/upload | `[{"at": "server/utils/upload/upload.go:20", "has": "func NewOss()"}]` |  |  |  |  |  |  |
| Log clean-up | lavoro a orario |  | API server |  | The daily job that deletes operation records older than 2160 hours and revoked sessions older than 168 hours. | server/initialize/timer.go, server/task/clearTable.go, server/utils/timer | `[{"at": "server/initialize/timer.go:17", "has": "\"ClearDB\", \"@daily\""}]` |  |  |  |  |  |  |
| Export link clean-up | lavoro a orario |  | API server |  | The loop that every five minutes forgets the expired one-time export links. | server/api/v1/system/sys_export_template.go::cleanupExpiredTokens | `[{"at": "server/api/v1/system/sys_export_template.go:31", "has": "5 * time.Minute"}]` |  |  |  |  |  |  |
| Revoked session cache | altro |  | API server |  | The in-memory copy of the revoked tokens, also used to count the captcha attempts of an address. | server/global/global.go::BlackCache | `[{"at": "server/global/global.go:40", "has": "BlackCache"}]` |  |  |  |  |  |  |
| Export link memory | altro |  | API server |  | The in-memory one-time links of the Excel exports, valid for thirty minutes. | server/api/v1/system/sys_export_template.go::exportTokenCache | `[{"at": "server/api/v1/system/sys_export_template.go:23", "has": "exportTokenCache"}]` |  |  |  |  |  |  |
| Configuration file | filesystem |  | API server |  | The YAML file that chooses database, cache, object store and every other setting, rewritten by the first-run setup and by the configuration page. | server/config.yaml, server/config.docker.yaml, server/core/viper.go | `[{"at": "server/core/internal/constant.go:5", "has": "config.yaml"}]` |  |  |  |  |  |  |
| Uploaded files folder | filesystem |  | API server |  | The folder of the uploaded files when the store is local, served back by the API server. | server/utils/upload/local.go | `[{"at": "server/config.yaml:187", "has": "store-path: uploads/file"}, {"at": "server/utils/upload/local.go:40", "has": "Local.StorePath"}]` |  |  |  |  |  |  |
| Upload chunks folders | filesystem |  | API server |  | The folder of the chunks of a resumable upload and the folder of the files put together. | server/utils/breakpoint_continue.go | `[{"at": "server/utils/breakpoint_continue.go:16", "has": "./breakpointDir/"}]` |  |  |  |  |  |  |
| Log files | filesystem |  | API server |  | The daily log folders, one file per level. | server/core/internal/cutter.go | `[{"at": "server/core/internal/cutter.go:90", "has": "os.OpenFile(filename"}]` |  |  |  |  |  |  |
| Project source tree | filesystem |  | API server |  | The Go and Vue source of the project itself, which the running server reads and rewrites when it generates, rolls back, installs or packs code. | server/plugin/register.go, server/resource, server/service/system/auto_code_template.go | `[{"at": "server/service/system/auto_code_template.go:83", "has": "os.WriteFile(key"}]` |  |  |  |  |  |  |
| AI tool folders | filesystem |  | API server |  | The folders of the AI coding tools at the root of the project, where skills and global rules live. | .claude, .cursor, .codex, .trae, .aone_copilot | `[{"at": "server/service/system/sys_skills.go:33", "has": ".claude"}]` |  |  |  |  |  |  |
| AI workflow documents folder | filesystem |  | API server |  | The ai-workflow-docs folder of the project with the saved requirement analyses and prompts. | server/service/system/ai_workflow_markdown.go | `[{"at": "server/service/system/ai_workflow_markdown.go:20", "has": "ai-workflow-docs"}]` |  |  |  |  |  |  |
| MCP process files | filesystem |  | API server |  | The .tmp/mcp folder with the built program, the log and the record of the MCP process started from the page. | server/mcp/standalone_manager.go | `[{"at": "server/mcp/standalone_manager.go:21", "has": ".tmp"}]` |  |  |  |  |  |  |
| MCP tools | funzionalità |  | MCP server |  | The eleven tools: list and create APIs and menus, dictionaries, role permissions, requirement analysis and code generation. | server/mcp/api_creator.go, server/mcp/api_lister.go, server/mcp/dictionary_generator.go, server/mcp/dictionary_query.go, server/mcp/gva_analyze.go, server/mcp/gva_execute.go, server/mcp/gva_review.go, server/mcp/menu_creator.go, server/mcp/menu_lister.go, server/mcp/requirement_analyzer.go, server/mcp/role_api_assigner.go, server/mcp/autocode_http.go, server/mcp/dictionary_http.go | `[{"at": "server/mcp/gva_execute.go:57", "has": "gva_execute"}, {"at": "server/mcp/enter.go:27", "has": "RegisterAllTools"}]` |  |  |  |  |  |  |
| Upstream client | funzionalità |  | MCP server |  | The HTTP client that carries the caller's token to the API server. | server/mcp/http_client.go, server/mcp/context.go | `[{"at": "server/mcp/http_client.go:75", "has": "func doUpstream"}]` |  |  |  |  |  |  |
| User | entità |  | System database | System database | A person who signs in, with a password hash, interface settings and one or more roles. | server/model/system/sys_user.go, server/model/system/sys_user_authority.go, store:system/sys_users, store:system/sys_user_authority | `[{"at": "server/model/system/sys_user.go:20", "has": "type SysUser struct"}]` |  |  |  |  |  |  |
| Role | entità |  | System database | System database | A role with a parent, a start page, menus and a data scope. | server/model/system/sys_authority.go, server/model/system/sys_authority_menu.go, store:system/sys_authorities, store:system/sys_authority_menus | `[{"at": "server/model/system/sys_authority.go:7", "has": "type SysAuthority struct"}]` |  |  |  |  |  |  |
| Button permission | entità |  | System database | System database | The buttons of a menu that a role may use. | server/model/system/sys_authority_btn.go, server/model/system/sys_menu_btn.go, store:system/sys_authority_btns, store:system/sys_base_menu_btns | `[{"at": "server/model/system/sys_authority_btn.go:3", "has": "type SysAuthorityBtn struct"}]` |  |  |  |  |  |  |
| Permission policy | entità |  | System database | System database | One path and method that a role may call. | server/utils/casbin_util.go, server/source/system/casbin.go, store:system/casbin_rule | `[{"at": "server/service/system/sys_casbin.go:181", "has": "db.Create(&casbinRules)"}]` |  |  |  |  |  |  |
| Menu | entità |  | System database | System database | A menu with the page it opens. | server/model/system/sys_base_menu.go, store:system/sys_base_menus, store:system/sys_base_menu_parameters | `[{"at": "server/model/system/sys_base_menu.go:7", "has": "type SysBaseMenu struct"}]` |  |  |  |  |  |  |
| API entry | entità |  | System database | System database | A route of the catalogue, or one that the synchronisation ignores. | server/model/system/sys_api.go, store:system/sys_apis, store:system/sys_ignore_apis | `[{"at": "server/model/system/sys_api.go:7", "has": "type SysApi struct"}]` |  |  |  |  |  |  |
| Dictionary | entità |  | System database | System database | A named list of values, with its tree of values. | server/model/system/sys_dictionary.go, server/model/system/sys_dictionary_detail.go, store:system/sys_dictionaries, store:system/sys_dictionary_details | `[{"at": "server/model/system/sys_dictionary.go:9", "has": "type SysDictionary struct"}]` |  |  |  |  |  |  |
| Operation record | entità |  | System database | System database | One recorded request with its answer. | server/model/system/sys_operation_record.go, store:system/sys_operation_records | `[{"at": "server/model/system/sys_operation_record.go:11", "has": "type SysOperationRecord struct"}]` |  |  |  |  |  |  |
| Login record | entità |  | System database | System database | One sign-in attempt, successful or not. | server/model/system/sys_login_log.go, store:system/sys_login_logs | `[{"at": "server/model/system/sys_login_log.go:7", "has": "type SysLoginLog struct"}]` |  |  |  |  |  |  |
| Error record | entità |  | System database | System database | One error of the server or of the web app, with its solution. | server/model/system/sys_error.go, store:system/sys_error | `[{"at": "server/model/system/sys_error.go:9", "has": "type SysError struct"}]` |  |  |  |  |  |  |
| Parameter | entità |  | System database | System database | A key with its value. | server/model/system/sys_params.go, store:system/sys_params | `[{"at": "server/model/system/sys_params.go:9", "has": "type SysParams struct"}]` |  |  |  |  |  |  |
| API token | entità |  | System database | System database | A long-lived token of a user with a role. | server/model/system/sys_api_token.go, store:system/sys_api_tokens | `[{"at": "server/model/system/sys_api_token.go:8", "has": "type SysApiToken struct"}]` |  |  |  |  |  |  |
| Revoked session | entità |  | System database | System database | A token that is no longer accepted. | server/model/system/sys_jwt_blacklist.go, store:system/jwt_blacklists | `[{"at": "server/model/system/sys_jwt_blacklist.go:7", "has": "type JwtBlacklist struct"}]` |  |  |  |  |  |  |
| Export template | entità |  | System database | System database | The table, columns, joins and conditions of an Excel export. | server/model/system/sys_export_template.go, store:system/sys_export_templates, store:system/sys_export_template_join, store:system/sys_export_template_condition | `[{"at": "server/model/system/sys_export_template.go:9", "has": "type SysExportTemplate struct"}]` |  |  |  |  |  |  |
| Version | entità |  | System database | System database | A pack of menus, APIs and dictionaries. | server/model/system/sys_version.go, store:system/sys_versions | `[{"at": "server/model/system/sys_version.go:9", "has": "type SysVersion struct"}]` |  |  |  |  |  |  |
| Generated code record | entità |  | System database | System database | One generation with what it wrote, so that it can be rolled back. | server/model/system/sys_auto_code_history.go, server/plugin/auto/model/sys_auto_code_history.go, store:system/sys_auto_code_histories | `[{"at": "server/model/system/sys_auto_code_history.go:13", "has": "type SysAutoCodeHistory struct"}]` |  |  |  |  |  |  |
| Code package | entità |  | System database | System database | A package or plugin that generated code goes into. | server/model/system/sys_auto_code_package.go, server/plugin/auto/model/sys_auto_code_package.go, store:system/sys_auto_code_packages | `[{"at": "server/model/system/sys_auto_code_package.go:7", "has": "type SysAutoCodePackage struct"}]` |  |  |  |  |  |  |
| AI workflow session | entità |  | System database | System database | A saved conversation with the AI service. | server/model/system/sys_ai_workflow_session.go, server/plugin/auto/model/sys_ai_workflow_session.go, store:system/sys_ai_workflow_sessions | `[{"at": "server/model/system/sys_ai_workflow_session.go:20", "has": "type SysAIWorkflowSession struct"}]` |  |  |  |  |  |  |
| Customer | entità |  | System database | System database | A customer of the example, owned by a user and a role. | server/model/example/exa_customer.go, store:system/exa_customers | `[{"at": "server/model/example/exa_customer.go:8", "has": "type ExaCustomer struct"}]` |  |  |  |  |  |  |
| Uploaded file | entità |  | System database | System database | The record of a file of the media library, with its address, key and category. | server/model/example/exa_file_upload_download.go, server/model/example/exa_attachment_category.go, store:system/exa_file_upload_and_downloads, store:system/exa_attachment_category | `[{"at": "server/model/example/exa_file_upload_download.go:7", "has": "type ExaFileUploadAndDownload struct"}]` |  |  |  |  |  |  |
| Resumable file | entità |  | System database | System database | A file uploaded in chunks, with the chunks received. | server/model/example/exa_breakpoint_continue.go, store:system/exa_files, store:system/exa_file_chunks | `[{"at": "server/model/example/exa_breakpoint_continue.go:8", "has": "type ExaFile struct"}]` |  |  |  |  |  |  |
| Announcement | entità |  | System database | System database | An announcement with author and attachments. | server/plugin/announcement/model/info.go, store:system/gva_announcements_info | `[{"at": "server/plugin/announcement/model/info.go:9", "has": "type Info struct"}]` |  |  |  |  |  |  |
| Administrator | attore | external |  |  | A person who signs in to the back office and runs it. |  | `[{"at": "server/source/system/user.go:60", "has": "\"admin\""}]` |  | web/src/view/login/index.vue:78, server/source/system/user.go:60 |  |  |  |  |
| Developer | attore | external |  |  | A person who builds on the platform with the code generator, the plugins and the AI tools. |  | `[{"at": "server/source/system/menu.go:101", "has": "view/systemTools/autoCode/index.vue"}]` |  | server/source/system/menu.go:61, web/src/view/systemTools/autoCode/index.vue:1380 |  |  |  |  |
| Maintainer | attore | external |  |  | A person who pushes to the repository and releases a version of the project. |  | `[{"at": ".github/workflows/ci.yaml:9", "has": "workflow_dispatch"}]` |  | .github/workflows/ci.yaml:9 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that runs the web app. |  | `[{"at": "web/vite.config.js:46", "has": "open: true"}]` |  | web/index.html, web/vite.config.js:46 |  |  |  |  |
| Phone | dispositivo | external |  |  | The phone that reads the QR code and opens the upload page. |  | `[{"at": "web/src/components/upload/QR-code.vue:55", "has": "/#/scanUpload?id="}]` |  | web/src/components/upload/QR-code.vue:55 |  |  |  |  |
| AI coding assistant | servizio o API | external |  |  | The assistant in a developer's editor that calls the MCP tools. |  | `[{"at": "server/mcp/context.go:15", "has": "WithHTTPRequestContext"}]` |  | server/mcp/server.go:40, server/mcp/context.go:15 | piattaforma di integrazione | client of the MCP tools | Model Context Protocol over streamable HTTP with a token header |  |
| AI service | servizio o API | external |  |  | The service of others whose address the configuration holds and that answers the AI requests. |  | `[{"at": "server/service/system/auto_code_llm.go:101", "has": "AutoCode.AiPath"}]` |  | server/service/system/auto_code_llm.go:91, server/config.yaml:195 | provider | language model answers | HTTP POST to the address of autocode.ai-path, plain or streamed |  |
| Plugin market | servizio o API | external |  |  | The project's own market at plugin.gin-vue-admin.com. |  | `[{"at": "web/vite.config.js:60", "has": "plugin.gin-vue-admin.com/api/"}]` |  | web/vite.config.js:60, server/service/system/sys_skills.go:402 | piattaforma di integrazione | catalogue of plugins and skills | API calls from the dev server's proxy and from the API server |  |
| GitHub | servizio o API | external |  |  | The host of the repository, read by two pages and written by the release jobs. |  | `[{"at": "web/src/api/github.js:8", "has": "api.github.com/repos"}]` |  | web/src/api/github.js:8, web/src/view/dashboard/components/table.vue:24, .github/workflows/ci.yaml:177 | piattaforma di integrazione | commits and members of the project, and its releases | API calls from the browser and release steps of the CI | github |
| Github Actions | servizio o API | external |  |  | The service that runs the CI workflow. |  | `[{"at": ".github/workflows/ci.yaml:3", "has": "on:"}]` |  | .github/workflows/ci.yaml | provider | continuous integration and deployment | workflow started by pushes, releases and by hand | github.actions |
| Alibaba Cloud Container Registry (ACR) | servizio o API | external |  |  | The registry that keeps the images of the project. |  | `[{"at": "Makefile:15", "has": "registry.cn-hangzhou.aliyuncs.com"}]` |  | Makefile:15, deploy/kubernetes/server/gva-server-deployment.yaml:26 | provider | registry of the images | docker push from the CI and pull by the cluster | alibaba-cloud-container-registry-acr |
| Deployment host | dispositivo | external |  |  | The machine the CI copies the built files to and restarts over SSH, one for tests and one for production. |  | `[{"at": ".github/workflows/ci.yaml:128", "has": "scp -P ${PROT}"}]` |  | .github/workflows/ci.yaml:128, .github/workflows/ci.yaml:237 |  |  |  |  |
| Kubernetes | servizio o API | external |  |  | The cluster of the Kubernetes deployment. |  | `[{"at": "deploy/kubernetes/server/gva-server-deployment.yaml:2", "has": "kind: Deployment"}]` |  | deploy/kubernetes/server, deploy/kubernetes/web | provider | cluster that runs the two images | manifests of deployments, services, configuration and ingress | kubernetes |
| Mysql | database | external |  |  | The default engine of the system database, also in the compose file. |  | `[{"at": "server/initialize/gorm_mysql.go:41", "has": "mysql.New(mysqlConfig)"}]` |  | server/initialize/gorm_mysql.go, deploy/docker-compose/docker-compose.yaml:53, server/go.mod:55 | provider | database engine, the default | SQL through GORM | mysql |
| Postgres | database | external |  |  | One of the engines the configuration can choose. |  | `[{"at": "server/initialize/gorm_pgsql.go:37", "has": "postgres.New(pgsqlConfig)"}]` |  | server/initialize/gorm_pgsql.go, server/config.yaml:120, server/go.mod:56 | provider | database engine, optional | SQL through GORM | postgresql |
| Oracle Database | database | external |  |  | One of the engines the configuration can choose. |  | `[{"at": "server/initialize/gorm_oracle.go:31", "has": "oracle.Open(m.Dsn())"}]` |  | server/initialize/gorm_oracle.go, server/config.yaml:132, server/go.mod:14 | provider | database engine, optional | SQL through GORM | oracledatabase |
| Microsoft SQL Server | database | external |  |  | One of the engines the configuration can choose. |  | `[{"at": "server/initialize/gorm_mssql.go:36", "has": "sqlserver.New(mssqlConfig)"}]` |  | server/initialize/gorm_mssql.go, server/config.yaml:144, server/go.mod:57 | provider | database engine, optional | SQL through GORM | microsoft-sql-server |
| SQLite | database | external |  |  | One of the engines the configuration can choose. |  | `[{"at": "server/initialize/gorm_sqlite.go:32", "has": "sqlite.Open(s.Dsn())"}]` |  | server/initialize/gorm_sqlite.go, server/config.yaml:156, server/go.mod:18 | provider | database engine, optional | a file opened through GORM | sqlite |
| MongoDB | database | external |  |  | A document database the server can connect to; no code of the project reads or writes a collection. |  | `[{"at": "server/initialize/mongo.go:64", "has": "qmgo.Open(ctx, config"}]` |  | server/initialize/mongo.go, server/config.yaml:49, server/go.mod:33 | provider | document database, optional and off by default | Qmgo client opened at start | mongodb |
| Redis | database | external |  |  | The cache that holds the one active token of each user when several sign-ins at once are forbidden. |  | `[{"at": "server/initialize/redis.go:24", "has": "redis.NewClient("}]` |  | server/initialize/redis.go, deploy/docker-compose/docker-compose.yaml:76, server/go.mod:34 | provider | active session of each user, optional and off by default | go-redis client | redis |
| Qiniu Kodo | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/qiniu.go:44", "has": "formUploader.Put("}]` |  | server/utils/upload/qiniu.go, server/config.yaml:198, server/go.mod:32 | provider | object store, optional | API calls through its SDK |  |
| MinIO | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/minio_oss.go:91", "has": "m.Client.PutObject("}]` |  | server/utils/upload/minio_oss.go, server/config.yaml:208, server/go.mod:28 | provider | object store, optional | API calls through its SDK | minio |
| Aliyun OSS | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/aliyun_oss.go:34", "has": "bucket.PutObject("}]` |  | server/utils/upload/aliyun_oss.go, server/config.yaml:218, server/go.mod:6 | provider | object store, optional | API calls through its SDK | aliyun-oss |
| Tencent COS | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/tencent_cos.go:31", "has": "client.Object.Put("}]` |  | server/utils/upload/tencent_cos.go, server/config.yaml:227, server/go.mod:43 | provider | object store, optional | API calls through its SDK | tencent-cos |
| AWS S3 | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/aws_s3.go:42", "has": "uploader.Upload("}]` |  | server/utils/upload/aws_s3.go, server/config.yaml:236, server/go.mod:11 | provider | object store, optional | API calls through its SDK | aws.s3 |
| Cloudflare R2 | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/cloudflare_r2.go:71", "has": "r2.cloudflarestorage.com"}]` |  | server/utils/upload/cloudflare_r2.go, server/config.yaml:248 | provider | object store, optional | API calls through the AWS S3 SDK | cloudflare.r2 |
| Huawei Cloud OBS | servizio o API | external |  |  | One of the stores of the uploaded files. |  | `[{"at": "server/utils/upload/obs.go:46", "has": "client.PutObject("}]` |  | server/utils/upload/obs.go, server/config.yaml:257, server/go.mod:24 | provider | object store, optional | API calls through its SDK | huawei-obs |
| SMTP server | servizio o API | external |  |  | The mail server of the configuration. |  | `[{"at": "server/plugin/email/utils/email.go:83", "has": "SendWithTLS("}]` |  | server/plugin/email/utils/email.go:83, server/config.yaml:66 | provider | outgoing e-mail | mail protocol |  |

## 4. Flows

### First-run initialisation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Sign in, First-run setup, Initialisation API, Mysql, User, Role, Menu, API entry, Permission policy, Configuration file, Start-up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the initialise button of the sign-in page |

**Effects**

| node | what |
| --- | --- |
| User | the administrator exists |
| Configuration file | the server starts on that database from now on |
| Start-up | the plugins are registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Sign in | the request to initialise | attiva | web/src/view/login/index.vue:87 | checkInit |
| 2 | Sign in | Initialisation API | the question whether a database is configured | chiama | web/src/view/login/index.vue:238 | checkDB() |
| 3 | Sign in | First-run setup | the move to the setup page | attiva | web/src/view/login/index.vue:242 | name: 'Init' |
| 4 | Administrator | First-run setup | the database settings and the administrator's password | attiva | web/src/view/init/index.vue:122 | onSubmit |
| 5 | First-run setup | Initialisation API | the database settings and the administrator's password | chiama | web/src/view/init/index.vue:270 | initDB(form) |
| 6 | Initialisation API | Mysql | the new database | scrive | server/service/system/sys_initdb_mysql.go:58 | createDatabase(dsn |
| 7 | Initialisation API | Role | the first roles | scrive | server/source/system/authority.go:52 | db.Create(&entities) |
| 8 | Initialisation API | User | the administrator and a second user | scrive | server/source/system/user.go:78 | db.Create(&entities) |
| 9 | Initialisation API | Menu | the menus | scrive | server/source/system/menu.go:68 | db.Create(&allMenus) |
| 10 | Initialisation API | API entry | the catalogue of APIs | scrive | server/source/system/api.go:264 | db.Create(&entities) |
| 11 | Initialisation API | Permission policy | the APIs of each first role | scrive | server/source/system/casbin.go:369 | db.Create(&entities) |
| 12 | Initialisation API | Configuration file | the database settings and a new signing key | scrive | server/service/system/sys_initdb_mysql.go:41 | WriteConfig() |
| 13 | Initialisation API | Start-up | the notice that the database is ready | attiva | server/service/system/sys_initdb.go:149 | dbReadyCallback() |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Sign in, Request client and session state, Sign-in API, User, Login record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the sign-in button |

**Effects**

| node | what |
| --- | --- |
| Request client and session state | the token is kept in the browser |
| Login record | the attempt is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign-in API | the request of a captcha | chiama | web/src/view/login/index.vue:182 | captcha() |
| 2 | Administrator | Sign in | user name, password and captcha | attiva | web/src/view/login/index.vue:78 | submitForm |
| 3 | Sign in | Request client and session state | the credentials | chiama | web/src/view/login/index.vue:208 | LoginIn(loginFormData) |
| 4 | Request client and session state | Sign-in API | the credentials and the captcha answer | chiama | web/src/pinia/modules/user.js:70 | login(loginInfo) |
| 5 | User | Sign-in API | the user with roles and password hash | legge | server/service/system/sys_user.go:53 | Preload("Authorities") |
| 6 | Sign-in API | Login record | the outcome of the attempt | scrive | server/api/v1/system/sys_user.go:110 | CreateLoginLog |
| 7 | Sign-in API | Request client and session state | the token and the user | trasferisce | server/api/v1/system/sys_user.go:120 | LoginResponse |

### Single active session

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Sign in, Sign-in API, Redis, Revoked session, Revoked session cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | a sign-in while system.use-multipoint is on |

**Effects**

| node | what |
| --- | --- |
| Redis | only the new token is active |
| Revoked session | the earlier token is refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign-in API | the credentials | chiama | web/src/view/login/index.vue:208 | LoginIn |
| 2 | Redis | Sign-in API | the active token of the user | legge | server/service/system/jwt_black_list.go:38 | GVA_REDIS.Get( |
| 3 | Sign-in API | Revoked session | the token of the earlier sign-in | scrive | server/service/system/jwt_black_list.go:23 | Create(&jwtList) |
| 4 | Sign-in API | Revoked session cache | the token of the earlier sign-in | scrive | server/service/system/jwt_black_list.go:27 | BlackCache.SetDefault |
| 5 | Sign-in API | Redis | the new active token | scrive | server/api/v1/system/sys_user.go:150 | SetRedisJWT |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Main layout, Request client and session state, Sign-in API, Revoked session, Revoked session cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the sign-out entry of the header |

**Effects**

| node | what |
| --- | --- |
| Revoked session | the token is refused from now on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Main layout | the request to sign out | attiva | web/src/view/layout/header/index.vue:98 | userStore.LoginOut |
| 2 | Main layout | Request client and session state | the request to sign out | chiama | web/src/view/layout/header/index.vue:98 | userStore.LoginOut |
| 3 | Request client and session state | Sign-in API | the token to revoke | chiama | web/src/pinia/modules/user.js:114 | jsonInBlacklist() |
| 4 | Sign-in API | Revoked session | the token | scrive | server/service/system/jwt_black_list.go:23 | Create(&jwtList) |
| 5 | Sign-in API | Revoked session cache | the token | scrive | server/service/system/jwt_black_list.go:27 | BlackCache.SetDefault |

### Session and permission check of a request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Request client and session state, Session check, Revoked session cache, Permission check, Permission policy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request client and session state | any request to a private route |

**Effects**

| node | what |
| --- | --- |
| Permission check | the request goes on or is refused |
| Request client and session state | a token close to its end is replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request client and session state | Session check | the token header | trasferisce | web/src/utils/request.js:134 | x-token |
| 2 | Revoked session cache | Session check | the token | legge | server/middleware/jwt.go:87 | BlackCache.Get(jwt) |
| 3 | Session check | Request client and session state | a renewed token | trasferisce | server/middleware/jwt.go:61 | new-token |
| 4 | Session check | Permission check | the request with its claims | trasferisce | server/initialize/router.go:68 | CasbinHandler() |
| 5 | Permission policy | Permission check | role, path and method | legge | server/utils/casbin_util.go:22 | NewAdapterByDB |

### Menu loading

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Request client and session state, Menu API, Role, Menu, Button permission, Main layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Request client and session state | a navigation with a token and no menu yet |

**Effects**

| node | what |
| --- | --- |
| Main layout | the person sees only the pages of their role |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request client and session state | Menu API | the request of the menus | chiama | web/src/pinia/modules/router.js:171 | asyncMenu() |
| 2 | Role | Menu API | the menus of the role | legge | server/service/system/sys_menu.go:29 | SysAuthorityMenus |
| 3 | Menu | Menu API | the menus and their pages | legge | server/service/system/sys_menu.go:40 | Find(&baseMenu) |
| 4 | Button permission | Menu API | the buttons of the role | legge | server/service/system/sys_menu.go:54 | SysBaseMenuBtn |
| 5 | Request client and session state | Main layout | the pages of the role | trasferisce | web/src/permission.js:127 | router.addRoute(bareLayout) |

### Role switch

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Main layout, User API, User, Role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | a role in the header's menu |

**Effects**

| node | what |
| --- | --- |
| User | the person acts with the new role |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Main layout | the chosen role | attiva | web/src/view/layout/header/index.vue:90 | changeUserAuth |
| 2 | Main layout | User API | the chosen role | chiama | web/src/view/layout/header/index.vue:140 | setUserAuthority( |
| 3 | Role | User API | the role and its start page | legge | server/service/system/sys_user.go:148 | First(&authority) |
| 4 | User API | User | the active role | scrive | server/service/system/sys_user.go:179 | Update("authority_id" |

### User creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User management, User API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the user form |

**Effects**

| node | what |
| --- | --- |
| User | a user exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User management | the data of the user | attiva | web/src/view/superAdmin/user/user.vue:188 | enterAddUserDialog |
| 2 | User management | User API | the data of the user | chiama | web/src/view/superAdmin/user/user.vue:534 | register(req) |
| 3 | User API | User | the user with a password hash | scrive | server/service/system/sys_user.go:36 | Create(&u) |

### Password reset

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User management, User API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the reset dialog |

**Effects**

| node | what |
| --- | --- |
| User | the password is replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User management | the new password | attiva | web/src/view/superAdmin/user/user.vue:173 | confirmResetPassword |
| 2 | User management | User API | the new password | chiama | web/src/view/superAdmin/user/user.vue:437 | resetPassword( |
| 3 | User API | User | the new password hash | scrive | server/service/system/sys_user.go:334 | Update("password" |

### Personal data and password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Personal information, User API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the password dialog |

**Effects**

| node | what |
| --- | --- |
| User | the own data and password are changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Personal information | the old and the new password | attiva | web/src/view/person/person.vue:264 | savePassword |
| 2 | Personal information | User API | the old and the new password | chiama | web/src/view/person/person.vue:404 | changePassword({ |
| 3 | Personal information | User API | the own data | chiama | web/src/view/person/person.vue:437 | setSelfInfo({ |
| 4 | User API | User | the new password hash | scrive | server/service/system/sys_user.go:79 | Update("password" |

### Interface settings saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Main layout, User API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main layout | a change in the settings drawer |

**Effects**

| node | what |
| --- | --- |
| User | the settings follow the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main layout | User API | the interface settings | chiama | web/src/view/layout/setting/index.vue:93 | setSelfSetting( |
| 2 | User API | User | the interface settings | scrive | server/service/system/sys_user.go:281 | origin_setting |

### Role permission assignment

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Role management, Permission policy API, Menu API, Role API, Permission policy, Role, Button permission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the permissions button of a role |

**Effects**

| node | what |
| --- | --- |
| Permission policy | the role calls only those APIs |
| Role | the role sees only those menus |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Role management | the role to set | attiva | web/src/view/superAdmin/authority/authority.vue:29 | openDrawer(scope.row) |
| 2 | Role management | Permission policy API | the APIs of the role | chiama | web/src/view/superAdmin/authority/components/apis.vue:141 | UpdateCasbin({ |
| 3 | Permission policy API | Permission policy | the APIs of the role | scrive | server/service/system/sys_casbin.go:72 | e.AddPolicies(rules) |
| 4 | Role management | Menu API | the menus of the role | chiama | web/src/view/superAdmin/authority/components/menus.vue:232 | addMenuAuthority({ |
| 5 | Menu API | Role | the menus of the role | scrive | server/service/system/sys_authority.go:306 | Replace(&auth.SysBaseMenus) |
| 6 | Role management | Role API | the buttons and the data scope of the role | chiama | web/src/view/superAdmin/authority/components/menus.vue:289 | setAuthorityBtnApi({ |
| 7 | Role API | Button permission | the buttons of the role | scrive | server/service/system/sys_authority_btn.go:45 | Create(&authorityBtn) |
| 8 | Role API | Role | the data scope of the role | scrive | server/service/system/sys_authority.go:293 | Replace(&auth.DataAuthorityId) |

### Role creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Role management, Role API, Role, Permission policy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the role form |

**Effects**

| node | what |
| --- | --- |
| Role | a role exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Role management | the data of the role | attiva | web/src/view/superAdmin/authority/authority.vue:78 | submitAuthorityForm |
| 2 | Role management | Role API | the data of the role | chiama | web/src/view/superAdmin/authority/authority.vue:365 | createAuthority(form.value) |
| 3 | Role API | Role | the role with its default menus | scrive | server/service/system/sys_authority.go:36 | tx.Create(&auth) |
| 4 | Role API | Permission policy | the default APIs of the role | scrive | server/service/system/sys_authority.go:50 | AddPolicies(tx, rules) |

### Menu editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Menu management, Menu API, Menu |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the menu form |

**Effects**

| node | what |
| --- | --- |
| Menu | the menu is added or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Menu management | the data of the menu | attiva | web/src/view/superAdmin/menu/menu.vue:124 | enterDialog |
| 2 | Menu management | Menu API | the data of the menu | chiama | web/src/view/superAdmin/menu/menu.vue:738 | addBaseMenu(form.value) |
| 3 | Menu API | Menu | the menu | scrive | server/service/system/sys_menu.go:181 | tx.Create(&menu) |

### API catalogue synchronisation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, API management, API catalogue API, API entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the synchronise button |

**Effects**

| node | what |
| --- | --- |
| API entry | the catalogue matches the registered routes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API management | the request to synchronise | attiva | web/src/view/superAdmin/api/api.vue:52 | onSync |
| 2 | API management | API catalogue API | the request of the differences | chiama | web/src/view/superAdmin/api/api.vue:718 | syncApi() |
| 3 | API entry | API catalogue API | the known APIs | legge | server/service/system/sys_api.go:60 | Find(&apis) |
| 4 | API management | API catalogue API | the confirmed additions and removals | chiama | web/src/view/superAdmin/api/api.vue:605 | enterSyncApi( |
| 5 | API catalogue API | API entry | the new APIs | scrive | server/service/system/sys_api.go:140 | Create(&syncApis.NewApis) |

### Dictionary editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Dictionary management, Dictionary API, Dictionary |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the dictionary form |

**Effects**

| node | what |
| --- | --- |
| Dictionary | the dictionary and its values are saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Dictionary management | the data of the dictionary | attiva | web/src/view/superAdmin/dictionary/sysDictionary.vue:134 | enterDrawer |
| 2 | Dictionary management | Dictionary API | the dictionary | chiama | web/src/view/superAdmin/dictionary/sysDictionary.vue:595 | createSysDictionary(formData.value) |
| 3 | Dictionary API | Dictionary | the dictionary | scrive | server/service/system/sys_dictionary.go:29 | Create(&sysDictionary) |
| 4 | Dictionary management | Dictionary API | a value of the dictionary | chiama | web/src/view/superAdmin/dictionary/sysDictionaryDetail.vue:378 | createSysDictionaryDetail( |
| 5 | Dictionary API | Dictionary | a value of the dictionary | scrive | server/service/system/sys_dictionary_detail.go:41 | Create(&sysDictionaryDetail) |

### Dictionary import

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Dictionary management, Dictionary API, Dictionary |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the import button of the dictionary drawer |

**Effects**

| node | what |
| --- | --- |
| Dictionary | the dictionary is created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Dictionary management | the JSON of a dictionary | attiva | web/src/view/superAdmin/dictionary/sysDictionary.vue:206 | handleImport |
| 2 | Dictionary management | Dictionary API | the JSON of a dictionary | chiama | web/src/view/superAdmin/dictionary/sysDictionary.vue:758 | importSysDictionary( |
| 3 | Dictionary API | Dictionary | the dictionary and its values | scrive | server/service/system/sys_dictionary.go:237 | tx.Create(&dictionary) |

### Parameter editing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Parameter management, Parameter API, Parameter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the parameter form |

**Effects**

| node | what |
| --- | --- |
| Parameter | the parameter is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Parameter management | the parameter | attiva | web/src/view/superAdmin/params/sysParams.vue:183 | enterDialog |
| 2 | Parameter management | Parameter API | the parameter | chiama | web/src/view/superAdmin/params/sysParams.vue:557 | createSysParams( |
| 3 | Parameter API | Parameter | the parameter | scrive | server/service/system/sys_params.go:14 | Create(sysParams) |

### System configuration change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System configuration, System API, Configuration file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the update button |

**Effects**

| node | what |
| --- | --- |
| Configuration file | the configuration is rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System configuration | the changed settings | attiva | web/src/view/systemTools/system/system.vue:989 | update |
| 2 | System configuration | System API | the whole configuration | chiama | web/src/view/systemTools/system/system.vue:1086 | setSystemConfig( |
| 3 | System API | Configuration file | the whole configuration | scrive | server/service/system/sys_system.go:36 | WriteConfig() |

### Server reload

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, System configuration, System API, Configuration file, System database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the reload button |

**Effects**

| node | what |
| --- | --- |
| System database | the server works on the database of the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System configuration | the request to reload | attiva | web/src/view/systemTools/system/system.vue:990 | reload |
| 2 | System configuration | System API | the request to reload | chiama | web/src/view/systemTools/system/system.vue:1069 | reloadSystem() |
| 3 | Configuration file | System API | the configuration | legge | server/initialize/reload.go:13 | ReadInConfig() |
| 4 | System API | System database | a new connection and the tables | usa | server/initialize/reload.go:29 | Gorm() |

### Server status reading

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Server status, System API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Server status | the page opens |

**Effects**

| node | what |
| --- | --- |
| Server status | the state of the machine is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server status | System API | the request of the machine's state | chiama | web/src/view/system/state.vue:173 | getSystemState() |
| 2 | System API | Server status | processor, memory and disks | trasferisce | server/api/v1/system/sys_system.go:88 | "server": server |

### Operation recording

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User API, Operation recorder, Operation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User API | a request to a recorded route |

**Effects**

| node | what |
| --- | --- |
| Operation record | the request is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User API | Operation recorder | the request and the answer | usa | server/router/system/sys_user.go:11 | middleware.OperationRecord() |
| 2 | Operation recorder | Operation record | path, body, answer, status and user | scrive | server/middleware/operation.go:115 | Create(&record) |

### Operation history reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operation history, Operation record API, Operation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Operation history | the page opens |

**Effects**

| node | what |
| --- | --- |
| Operation history | the records are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operation history | Operation record API | the filter and the page | chiama | web/src/view/superAdmin/operation/sysOperationRecord.vue:182 | getSysOperationRecordList( |
| 2 | Operation record | Operation record API | the records | legge | server/service/system/sys_operation_record.go:81 | Find(&sysOperationRecords) |
| 3 | Operation record API | Operation history | the records | trasferisce | server/router/system/sys_operation_record.go:15 | getSysOperationRecordList |

### Login log reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Login log, Login log API, Login record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login log | the page opens |

**Effects**

| node | what |
| --- | --- |
| Login log | the attempts are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login log | Login log API | the filter and the page | chiama | web/src/view/systemTools/loginLog/index.vue:109 | getLoginLogList( |
| 2 | Login record | Login log API | the attempts | legge | server/service/system/sys_login_log.go:51 | Find(&loginLogs) |
| 3 | Login log API | Login log | the attempts | trasferisce | server/router/system/sys_login_log.go:21 | getLoginLogList |

### Error collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web error reporter, Error log API, Panic recovery and logger, Error record, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Web error reporter | an unhandled rejection in the page |
| messaggio | Panic recovery and logger | a panic or a log line of level error |

**Effects**

| node | what |
| --- | --- |
| Error record | the error is kept |
| Log files | the line is written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web error reporter | Error log API | the message and the stack of a rejection | chiama | web/src/core/error-handel.js:12 | createSysError(errorData) |
| 2 | Error log API | Error record | the error | scrive | server/service/system/sys_error.go:20 | Create(sysError) |
| 3 | Panic recovery and logger | Error log API | a panic or a logged error with its stack | chiama | server/core/internal/zap_core.go:122 | CreateSysError |
| 4 | Panic recovery and logger | Log files | the log line | scrive | server/core/internal/cutter.go:94 | c.file.Write(bytes) |

### AI solution of an error

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Error log, Error log API, Error record, AI workflow API, AI service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the solution button of an error |

**Effects**

| node | what |
| --- | --- |
| Error record | the error has a solution or is marked as failed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Error log | the error to solve | attiva | web/src/view/systemTools/sysError/sysError.vue:168 | getSolution(scope.row.ID) |
| 2 | Error log | Error log API | the error to solve | chiama | web/src/view/systemTools/sysError/sysError.vue:290 | getSysErrorSolution( |
| 3 | Error record | Error log API | the error being handled | legge | server/service/system/sys_error.go:97 | First(&se) |
| 4 | Error log API | AI workflow API | the text of the error | chiama | server/service/system/sys_error.go:116 | LLMAuto( |
| 5 | AI workflow API | AI service | the text of the error | chiama | server/service/system/auto_code_llm.go:24 | HttpRequestWithContextAndTimeout |
| 6 | Error log API | Error record | the solution | scrive | server/service/system/sys_error.go:118 | Updates( |

### API token issue

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, API tokens, API token API, User, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the issue button |

**Effects**

| node | what |
| --- | --- |
| API token | a token exists and is shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API tokens | user, role and days | attiva | web/src/view/systemTools/apiToken/index.vue:121 | submitIssuer |
| 2 | API tokens | API token API | user, role and days | chiama | web/src/view/systemTools/apiToken/index.vue:228 | createApiToken( |
| 3 | User | API token API | the roles of the user | legge | server/service/system/sys_api_token.go:17 | First(&user) |
| 4 | API token API | API token | the signed token | scrive | server/service/system/sys_api_token.go:66 | Create(&apiToken) |

### API token revocation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, API tokens, API token API, API token, Revoked session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the revocation |

**Effects**

| node | what |
| --- | --- |
| Revoked session | the token is refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API tokens | the token to revoke | attiva | web/src/view/systemTools/apiToken/index.vue:55 | invalidateToken |
| 2 | API tokens | API token API | the token to revoke | chiama | web/src/view/systemTools/apiToken/index.vue:239 | deleteApiToken( |
| 3 | API token API | Revoked session | the token | scrive | server/service/system/sys_api_token.go:100 | JsonInBlacklist( |
| 4 | API token API | API token | the status off | scrive | server/service/system/sys_api_token.go:105 | Update("status", false) |

### Version export

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Version management, Version API, Menu, API entry, Dictionary, Version |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the create button of the export dialog |

**Effects**

| node | what |
| --- | --- |
| Version | a version can be downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Version management | the chosen menus, APIs and dictionaries | attiva | web/src/view/systemTools/version/version.vue:106 | handleExport |
| 2 | Version management | Version API | the chosen menus, APIs and dictionaries | chiama | web/src/view/systemTools/version/version.vue:733 | exportVersion( |
| 3 | Menu | Version API | the chosen menus | legge | server/service/system/sys_version.go:79 | Find(&menus) |
| 4 | API entry | Version API | the chosen APIs | legge | server/service/system/sys_version.go:85 | Find(&apis) |
| 5 | Dictionary | Version API | the chosen dictionaries | legge | server/service/system/sys_version.go:91 | Find(&dictionaries) |
| 6 | Version API | Version | the pack | scrive | server/api/v1/system/sys_version.go:353 | CreateSysVersion( |

### Version import

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Version management, Version API, Menu, API entry, Dictionary, Version |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the import button |

**Effects**

| node | what |
| --- | --- |
| Menu | the missing menus exist |
| API entry | the missing APIs exist |
| Dictionary | the missing dictionaries exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Version management | the JSON of a version | attiva | web/src/view/systemTools/version/version.vue:210 | handleImport |
| 2 | Version management | Version API | the JSON of a version | chiama | web/src/view/systemTools/version/version.vue:901 | importVersion(data) |
| 3 | Version API | Menu | the menus of the version | scrive | server/service/system/sys_version.go:134 | Create(&newMenu) |
| 4 | Version API | API entry | the APIs of the version | scrive | server/service/system/sys_version.go:196 | Create(&newApi) |
| 5 | Version API | Dictionary | the dictionaries of the version | scrive | server/service/system/sys_version.go:224 | Create(&newDict) |
| 6 | Version API | Version | the record of the import | scrive | server/api/v1/system/sys_version.go:479 | CreateSysVersion( |

### File upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Media library, File API, File store selector, Uploaded files folder, Qiniu Kodo, MinIO, Aliyun OSS, Tencent COS, AWS S3, Cloudflare R2, Huawei Cloud OBS, Uploaded file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | a file chosen in the upload button |

**Effects**

| node | what |
| --- | --- |
| Uploaded file | the file is in the library |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Media library | the file | attiva | web/src/components/upload/common.vue:3 | <el-upload |
| 2 | Media library | File API | the file and its category | chiama | web/src/components/upload/common.vue:4 | /fileUploadAndDownload/upload |
| 3 | File API | File store selector | the file | chiama | server/service/example/exa_file_upload_download.go:97 | upload.NewOss() |
| 4 | File store selector | Uploaded files folder | the file, when the store is local | scrive | server/utils/upload/local.go:56 | os.Create(p) |
| 5 | File store selector | Qiniu Kodo | the file, when the store is Qiniu | scrive | server/utils/upload/qiniu.go:44 | formUploader.Put( |
| 6 | File store selector | MinIO | the file, when the store is MinIO | scrive | server/utils/upload/minio_oss.go:91 | PutObject( |
| 7 | File store selector | Aliyun OSS | the file, when the store is Aliyun | scrive | server/utils/upload/aliyun_oss.go:34 | PutObject( |
| 8 | File store selector | Tencent COS | the file, when the store is Tencent | scrive | server/utils/upload/tencent_cos.go:31 | Object.Put( |
| 9 | File store selector | AWS S3 | the file, when the store is S3 | scrive | server/utils/upload/aws_s3.go:42 | uploader.Upload( |
| 10 | File store selector | Cloudflare R2 | the file, when the store is R2 | scrive | server/utils/upload/cloudflare_r2.go:34 | uploader.Upload( |
| 11 | File store selector | Huawei Cloud OBS | the file, when the store is Huawei | scrive | server/utils/upload/obs.go:46 | client.PutObject( |
| 12 | File API | Uploaded file | name, address, key and category | scrive | server/service/example/exa_file_upload_download.go:22 | Create(&file) |

### Phone upload by QR code

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Administrator, Media library, Phone, Mobile scan upload, File API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the scan-upload button |

**Effects**

| node | what |
| --- | --- |
| File API | the picture is uploaded from the phone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Media library | the request of a QR code | attiva | web/src/components/upload/QR-code.vue:3 | createQrCode |
| 2 | Media library | Phone | the address with category and token | trasferisce | web/src/components/upload/QR-code.vue:55 | /#/scanUpload?id= |
| 3 | Phone | Mobile scan upload | the address with category and token | attiva | web/src/router/index.js:19 | /scanUpload |
| 4 | Mobile scan upload | File API | the picture with the token of the desktop session | chiama | web/src/view/example/upload/scanUpload.vue:6 | /fileUploadAndDownload/upload |

### File deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Media library, File API, File store selector, Uploaded files folder, Uploaded file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the delete button of a file |

**Effects**

| node | what |
| --- | --- |
| Uploaded file | the file is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Media library | the file to delete | attiva | web/src/view/example/upload/upload.vue:147 | deleteFileFunc |
| 2 | Media library | File API | the file to delete | chiama | web/src/view/example/upload/upload.vue:291 | deleteFile(row) |
| 3 | File API | File store selector | the key of the file | chiama | server/service/example/exa_file_upload_download.go:50 | oss.DeleteFile( |
| 4 | File store selector | Uploaded files folder | the removal of the file, when the store is local | scrive | server/utils/upload/local.go:103 | os.Remove(p) |
| 5 | File API | Uploaded file | the removal of the record | scrive | server/service/example/exa_file_upload_download.go:53 | Delete(&file) |

### Resumable file upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Resumable upload, File API, Resumable file, Upload chunks folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the upload button of the resumable page |

**Effects**

| node | what |
| --- | --- |
| Upload chunks folders | the file is whole on disk |
| Resumable file | the file is marked as finished |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Resumable upload | the file | attiva | web/src/view/example/breakpoint/breakpoint.vue:23 | getFile |
| 2 | Resumable upload | File API | the name, the MD5 and the number of chunks | chiama | web/src/view/example/breakpoint/breakpoint.vue:118 | findFile(params) |
| 3 | Resumable file | File API | the chunks already received | legge | server/service/example/exa_breakpoint_continue.go:28 | Preload("ExaFileChunk") |
| 4 | Resumable upload | File API | a chunk with its MD5 | chiama | web/src/view/example/breakpoint/breakpoint.vue:188 | breakpointContinue(item.formData) |
| 5 | File API | Upload chunks folders | the chunk | scrive | server/utils/breakpoint_continue.go:65 | os.Create(path) |
| 6 | File API | Resumable file | the number of the chunk | scrive | server/service/example/exa_breakpoint_continue.go:48 | Create(&chunk) |
| 7 | Resumable upload | File API | the request to join the chunks | chiama | web/src/view/example/breakpoint/breakpoint.vue:199 | breakpointContinueFinish(params) |
| 8 | File API | Upload chunks folders | the joined file | scrive | server/utils/breakpoint_continue.go:100 | fd.Write(content) |

### Customer editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Customer list, Customer API, Customer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the customer form |

**Effects**

| node | what |
| --- | --- |
| Customer | the customer is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Customer list | the data of the customer | attiva | web/src/view/example/customer/customer.vue:84 | enterDrawer |
| 2 | Customer list | Customer API | the data of the customer | chiama | web/src/view/example/customer/customer.vue:194 | createExaCustomer( |
| 3 | Customer API | Customer | the customer with its owner | scrive | server/service/example/exa_customer.go:22 | Create(&e) |
| 4 | Customer | Customer API | the customers of the role's data scope | legge | server/service/example/exa_customer.go:84 | sys_user_authority_id in ? |

### Announcement publishing

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, Announcement management, Announcement API, Announcement |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the confirm button of the announcement form |

**Effects**

| node | what |
| --- | --- |
| Announcement | the announcement is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Announcement management | the announcement | attiva | web/src/plugin/announcement/view/info.vue:179 | enterDialog |
| 2 | Announcement management | Announcement API | the announcement | chiama | web/src/plugin/announcement/view/info.vue:471 | createInfo( |
| 3 | Announcement API | Announcement | the announcement | scrive | server/plugin/announcement/service/info.go:16 | Create(info) |

### Test e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, E-mail plugin, System configuration, E-mail API, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the test button of the e-mail page |
| controllo dell'interfaccia | System configuration | the test button of the configuration page |

**Effects**

| node | what |
| --- | --- |
| SMTP server | a message is sent to the configured address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | E-mail plugin | the request of a test message | attiva | web/src/plugin/email/view/index.vue:23 | sendTestEmail |
| 2 | E-mail plugin | E-mail API | the request of a test message | chiama | web/src/plugin/email/view/index.vue:48 | emailTest() |
| 3 | System configuration | E-mail API | the request of a test message | chiama | web/src/view/systemTools/system/system.vue:1097 | emailTest() |
| 4 | E-mail API | SMTP server | the test message | trasferisce | server/plugin/email/utils/email.go:83 | SendWithTLS( |

### Excel export through a one-time link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, API management, Export templates, Export template API, Export link memory, Export template, API entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | the export button of a page |

**Effects**

| node | what |
| --- | --- |
| Export link memory | the link works once |
| Export template API | an Excel file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API management | the request to export | attiva | web/src/view/superAdmin/api/api.vue:54 | <ExportExcel |
| 2 | API management | Export templates | the template named api | usa | web/src/view/superAdmin/api/api.vue:54 | template-id="api" |
| 3 | Export templates | Export template API | the template and the filter | chiama | web/src/components/exportExcel/exportExcel.vue:71 | exportExcel({ |
| 4 | Export template API | Export link memory | the one-time link with the filter | scrive | server/api/v1/system/sys_export_template.go:271 | exportTokenCache[token] |
| 5 | Export templates | Export template API | the one-time link | chiama | web/src/components/exportExcel/exportExcel.vue:79 | window.open(url |
| 6 | Export link memory | Export template API | the filter of the link, then forgotten | legge | server/api/v1/system/sys_export_template.go:296 | exportTokenCache[token] |
| 7 | Export template | Export template API | the template | legge | server/service/system/sys_export_template.go:137 | First(&template |
| 8 | API entry | Export template API | the rows of the template's table | legge | server/service/system/sys_export_template.go:198 | Table(template.TableName) |

### Excel import

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, API management, Export templates, Export template API, Export template, API entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | a file chosen in the import button |

**Effects**

| node | what |
| --- | --- |
| API entry | the rows are inserted in the table of the template |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API management | the Excel file | attiva | web/src/view/superAdmin/api/api.vue:55 | <ImportExcel |
| 2 | API management | Export templates | the template named api | usa | web/src/view/superAdmin/api/api.vue:55 | template-id="api" |
| 3 | Export templates | Export template API | the Excel file | chiama | web/src/components/exportExcel/importExcel.vue:35 | /sysExportTemplate/importExcel |
| 4 | Export template | Export template API | the template | legge | server/service/system/sys_export_template.go:615 | First(&template |
| 5 | Export template API | API entry | the rows of the file, into the template's table | scrive | server/service/system/sys_export_template.go:713 | CreateInBatches(&items |

### Code generation

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Code generator, Code generation API, Code package, Project source tree, API entry, Menu, Generated code record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the generate button |

**Effects**

| node | what |
| --- | --- |
| Project source tree | the new module is in the source |
| Generated code record | the generation can be rolled back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generator | the structure and its fields | attiva | web/src/view/systemTools/autoCode/index.vue:758 | enterForm(false) |
| 2 | Code generator | Code generation API | the structure and its fields | chiama | web/src/view/systemTools/autoCode/index.vue:1380 | createTemp(form.value) |
| 3 | Code package | Code generation API | the package of the structure | legge | server/service/system/auto_code_template.go:61 | First(&autoPkg) |
| 4 | Project source tree | Code generation API | the templates | legge | server/service/system/auto_code_package.go:308 | "resource" |
| 5 | Code generation API | Project source tree | the Go and Vue files | scrive | server/service/system/auto_code_template.go:83 | os.WriteFile(key |
| 6 | Code generation API | API entry | the new APIs | scrive | server/service/system/auto_code_template.go:98 | tx.Create(&v) |
| 7 | Code generation API | Menu | the new menu | scrive | server/service/system/auto_code_template.go:140 | Create(&entity) |
| 8 | Code generation API | Generated code record | what was written | scrive | server/service/system/auto_code_history.go:33 | Create(&create) |

### Generated code rollback

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Automated code management, Code generation API, Generated code record, Export template, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the rollback button of a generation |

**Effects**

| node | what |
| --- | --- |
| Project source tree | the generated files are out of the source |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Automated code management | the generation to undo | attiva | web/src/view/systemTools/autoCodeAdmin/index.vue:66 | openDialog(scope.row) |
| 2 | Automated code management | Code generation API | the generation and what to delete | chiama | web/src/view/systemTools/autoCodeAdmin/index.vue:536 | rollback(formData.value) |
| 3 | Generated code record | Code generation API | what was written | legge | server/service/system/auto_code_history.go:66 | First(&history) |
| 4 | Code generation API | Export template | the removal of the template | scrive | server/service/system/auto_code_history.go:71 | SysExportTemplate{} |
| 5 | Code generation API | Project source tree | the files moved to rm_file | scrive | server/service/system/auto_code_history.go:172 | FileMove(value |
| 6 | Code generation API | Generated code record | the mark of the rollback | scrive | server/service/system/auto_code_history.go:177 | Update("flag", 1) |

### Code package creation

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Template configuration, Code generation API, Code package, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the confirm button of the package form |

**Effects**

| node | what |
| --- | --- |
| Code package | code can be generated into the package |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Template configuration | name and template of the package | attiva | web/src/view/systemTools/autoPkg/autoPkg.vue:81 | enterDialog |
| 2 | Template configuration | Code generation API | name and template of the package | chiama | web/src/view/systemTools/autoPkg/autoPkg.vue:163 | createPackageApi( |
| 3 | Code generation API | Code package | the package | scrive | server/service/system/auto_code_package.go:52 | tx.Create(&create) |
| 4 | Code generation API | Project source tree | the files of the package | scrive | server/service/system/auto_code_package.go:72 | os.Create(value) |

### AI structure suggestion

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Code generator, AI workflow API, AI service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the AI button of the code generator |

**Effects**

| node | what |
| --- | --- |
| Code generator | the form is filled from the answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generator | the description of the structure | attiva | web/src/view/systemTools/autoCode/index.vue:68 | llmAutoFunc() |
| 2 | Code generator | AI workflow API | the description of the structure | chiama | web/src/view/systemTools/autoCode/index.vue:935 | llmAuto({ |
| 3 | AI workflow API | AI service | the description and the mode | chiama | server/service/system/auto_code_llm.go:24 | HttpRequestWithContextAndTimeout |
| 4 | AI workflow API | Code generator | the answer of the AI service | trasferisce | server/service/system/auto_code_llm.go:57 | resStruct.Data |

### AI requirement analysis

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, AI requirement workflow, AI workflow API, AI service, AI workflow session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the analyse button |

**Effects**

| node | what |
| --- | --- |
| AI requirement workflow | the analysis is shown while it arrives |
| AI workflow session | the conversation is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AI requirement workflow | the requirement | attiva | web/src/view/systemTools/aiWrokflow/index.vue:298 | runAnalysis |
| 2 | AI requirement workflow | AI workflow API | the requirement and the conversation | chiama | web/src/view/systemTools/aiWrokflow/index.vue:2092 | analyzeRequirementByAISSEStream |
| 3 | AI workflow API | AI service | the requirement and the conversation | chiama | server/service/system/auto_code_llm.go:72 | HttpRequestWithContextAndTimeout |
| 4 | AI workflow API | AI requirement workflow | the answer, as server-sent events | trasferisce | server/api/v1/system/sys_auto_code_sse.go:84 | renderSSE( |
| 5 | AI requirement workflow | AI workflow API | the conversation to keep | chiama | web/src/view/systemTools/aiWrokflow/index.vue:1984 | saveAIWorkflowSession( |
| 6 | AI workflow API | AI workflow session | the conversation | scrive | server/service/system/ai_workflow_session.go:51 | Create(&session) |

### AI workflow document saving

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, AI requirement workflow, AI workflow API, AI workflow documents folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the save-document button |

**Effects**

| node | what |
| --- | --- |
| AI workflow documents folder | a document of the analysis exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | AI requirement workflow | the request to save a document | attiva | web/src/view/systemTools/aiWrokflow/index.vue:437 | dumpCurrentMarkdown |
| 2 | AI requirement workflow | AI workflow API | the conversation | chiama | web/src/view/systemTools/aiWrokflow/index.vue:1896 | dumpAIWorkflowMarkdown( |
| 3 | AI workflow API | AI workflow documents folder | the Markdown document | scrive | server/service/system/ai_workflow_markdown.go:77 | os.WriteFile(filePath |

### MCP server start

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, MCP tools management, MCP management API, MCP process files, MCP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the start button of the MCP page |

**Effects**

| node | what |
| --- | --- |
| MCP server | the MCP server answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | MCP tools management | the request to start | attiva | web/src/view/systemTools/autoCode/mcpTest.vue:13 | handleStartMcp |
| 2 | MCP tools management | MCP management API | the request to start | chiama | web/src/view/systemTools/autoCode/mcpTest.vue:478 | mcpStart() |
| 3 | MCP management API | MCP process files | the built program, the log and the process record | scrive | server/mcp/standalone_manager.go:335 | ./cmd/mcp |
| 4 | MCP management API | MCP server | the started process with its configuration | attiva | server/mcp/standalone_manager.go:170 | exec.Command(commandPath |
| 5 | MCP management API | MCP server | the health question | chiama | server/mcp/standalone_manager.go:253 | ResolveMCPHealthURL() |

### MCP tool call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | AI coding assistant, MCP server, MCP tools, Upstream client, Code generation API, API catalogue API, Menu API, Dictionary API, Permission policy API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | AI coding assistant | a call of a tool |

**Effects**

| node | what |
| --- | --- |
| Code generation API | code is generated |
| Menu API | a menu is created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI coding assistant | MCP server | the tool call and the token header | chiama | server/mcp/server.go:42 | WithHTTPContextFunc |
| 2 | MCP server | MCP tools | the arguments of the call | chiama | server/mcp/enter.go:29 | tool.Handle |
| 3 | MCP tools | Upstream client | the API path and the body | chiama | server/mcp/autocode_http.go:36 | postUpstream |
| 4 | Upstream client | Code generation API | packages and structures to generate | chiama | server/mcp/autocode_http.go:36 | /autoCode/createTemp |
| 5 | Upstream client | API catalogue API | APIs to list or create | chiama | server/mcp/api_creator.go:108 | /api/createApi |
| 6 | Upstream client | Menu API | menus to list or create | chiama | server/mcp/menu_creator.go:200 | /menu/addBaseMenu |
| 7 | Upstream client | Dictionary API | dictionaries to list or create | chiama | server/mcp/dictionary_http.go:62 | /sysDictionary/createSysDictionary |
| 8 | Upstream client | Permission policy API | the APIs of a role | chiama | server/mcp/role_api_assigner.go:86 | /casbin/updateCasbin |

### MCP tool try-out

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, MCP tools management, MCP management API, MCP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the try button of a tool |

**Effects**

| node | what |
| --- | --- |
| MCP tools management | the result is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | MCP tools management | the arguments of a tool | attiva | web/src/view/systemTools/autoCode/mcpTest.vue:279 | handleDialogTestTool |
| 2 | MCP tools management | MCP management API | the tool and its arguments | chiama | web/src/view/systemTools/autoCode/mcpTest.vue:592 | mcpTest({ |
| 3 | MCP management API | MCP server | the tool call | chiama | server/api/v1/system/auto_code_mcp.go:126 | CallTool( |
| 4 | MCP management API | MCP tools management | the content of the result | trasferisce | server/api/v1/system/auto_code_mcp.go:136 | result.Content |

### MCP tool generation

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, MCP tool template, MCP management API, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the generate button of the tool form |

**Effects**

| node | what |
| --- | --- |
| Project source tree | a new tool is in the source |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | MCP tool template | name, parameters and answers of a tool | attiva | web/src/view/systemTools/autoCode/mcp.vue:75 | submit |
| 2 | MCP tool template | MCP management API | name, parameters and answers of a tool | chiama | web/src/view/systemTools/autoCode/mcp.vue:145 | mcp(form) |
| 3 | MCP management API | Project source tree | the Go file of the tool | scrive | server/service/system/auto_code_mcp.go:31 | os.Create(toolFilePath) |

### Skill editing

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Skills management, Skills API, AI tool folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the save button of a skill |

**Effects**

| node | what |
| --- | --- |
| AI tool folders | the AI tool reads the new skill |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Skills management | the text of a skill | attiva | web/src/view/systemTools/skills/index.vue:93 | saveCurrentSkill |
| 2 | Skills management | Skills API | the text of a skill | chiama | web/src/view/systemTools/skills/index.vue:832 | saveSkill(payload) |
| 3 | Skills API | AI tool folders | the SKILL.md file | scrive | server/service/system/sys_skills.go:145 | os.WriteFile( |

### Online skill download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Skills management, Skills API, Plugin market, AI tool folders |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the start-download button |

**Effects**

| node | what |
| --- | --- |
| AI tool folders | the skill is in the tool's folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Skills management | Plugin market | the search of skills | chiama | web/src/view/systemTools/skills/index.vue:1341 | getShopPluginList({ |
| 2 | Developer | Skills management | the chosen skill and tools | attiva | web/src/view/systemTools/skills/index.vue:414 | confirmDownloadSkill |
| 3 | Skills management | Skills API | the chosen skill and tool | chiama | web/src/view/systemTools/skills/index.vue:1413 | downloadOnlineSkill( |
| 4 | Skills API | Plugin market | the id and the version of the skill | chiama | server/service/system/sys_skills.go:402 | shopPlugin/downloadSkill |
| 5 | Skills API | AI tool folders | the files of the skill | scrive | server/service/system/sys_skills.go:460 | extractZipToDir( |

### Plugin install

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Plugin installation, Plugin API, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | an archive chosen in the upload area |

**Effects**

| node | what |
| --- | --- |
| Project source tree | the plugin is in the source |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Plugin installation | the archive of a plugin | attiva | web/src/view/systemTools/installPlugin/index.vue:3 | <el-upload |
| 2 | Plugin installation | Plugin API | the archive of a plugin | chiama | web/src/view/systemTools/installPlugin/index.vue:5 | /autoCode/installPlugin |
| 3 | Plugin API | Project source tree | the server and web files of the plugin | scrive | server/service/system/auto_code_plugin.go:111 | installation(serverPlugin |
| 4 | Plugin API | Project source tree | the import that registers the plugin | scrive | server/service/system/auto_code_plugin.go:204 | os.WriteFile(registerPath |

### Plugin removal

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Plugin installation, Plugin API, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the delete button of a plugin |

**Effects**

| node | what |
| --- | --- |
| Project source tree | the plugin is out of the source |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Plugin installation | the plugin to remove | attiva | web/src/view/systemTools/installPlugin/index.vue:55 | deletePlugin(scope.row) |
| 2 | Plugin installation | Plugin API | name and type of the plugin | chiama | web/src/view/systemTools/installPlugin/index.vue:99 | removePlugin( |
| 3 | Plugin API | Project source tree | the removal of its folders | scrive | server/service/system/auto_code_plugin.go:383 | os.RemoveAll(serverDir) |

### Plugin packing

| field | value |
| --- | --- |
| area | code generation |
| types | funzionale |
| nodes | Developer, Plugin packaging, Plugin API, Menu, Project source tree |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | the pack button |

**Effects**

| node | what |
| --- | --- |
| Project source tree | an archive of the plugin exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Plugin packaging | the plugin to pack | attiva | web/src/view/systemTools/pubPlug/pubPlug.vue:90 | pubPlugin |
| 2 | Plugin packaging | Plugin API | the menus the plugin must register | chiama | web/src/view/systemTools/pubPlug/pubPlug.vue:214 | initMenu(req) |
| 3 | Menu | Plugin API | the chosen menus | legge | server/service/system/auto_code_plugin.go:304 | Find(&menus |
| 4 | Plugin API | Project source tree | the menus written in the plugin's source | scrive | server/service/system/auto_code_plugin.go:316 | os.WriteFile(menuPath |
| 5 | Plugin packaging | Plugin API | the name of the plugin | chiama | web/src/view/systemTools/pubPlug/pubPlug.vue:173 | pubPlug({ |
| 6 | Plugin API | Project source tree | the archive of the plugin | scrive | server/service/system/auto_code_plugin.go:255 | os.Create(fileName) |

### Dashboard news

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Dashboard, Plugin market, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | the page opens |

**Effects**

| node | what |
| --- | --- |
| Dashboard | the latest plugins and commits are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard | Plugin market | the request of the latest plugins | chiama | web/src/view/dashboard/components/pluginTable.vue:55 | getShopPluginList({ |
| 2 | Dashboard | GitHub | the request of the latest commits | chiama | web/src/view/dashboard/components/table.vue:24 | api.github.com/repos |

### Project page reading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | About us, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | About us | the page opens |

**Effects**

| node | what |
| --- | --- |
| About us | the commits and the members are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | About us | GitHub | the request of the commits | chiama | web/src/view/about/index.vue:120 | Commits(page.value) |
| 2 | About us | GitHub | the request of the members | chiama | web/src/view/about/index.vue:136 | Members() |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Start-up, Configuration file, System database, Redis, MongoDB, Revoked session, Revoked session cache, API entry, Menu |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Start-up | the server process starts |

**Effects**

| node | what |
| --- | --- |
| System database | the tables exist |
| Revoked session cache | the revoked tokens are refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration file | Start-up | the configuration | legge | server/core/viper.go:23 | ReadInConfig() |
| 2 | Start-up | System database | the connection | usa | server/main.go:44 | initialize.Gorm() |
| 3 | Start-up | System database | the tables | scrive | server/main.go:49 | RegisterTables() |
| 4 | Start-up | Redis | the connection, when use-redis is on | usa | server/core/server.go:16 | initialize.Redis() |
| 5 | Start-up | MongoDB | the connection, when use-mongo is on | usa | server/core/server.go:23 | Mongo.Initialization() |
| 6 | Revoked session | Start-up | the revoked tokens | legge | server/core/server.go:29 | system.LoadAll() |
| 7 | Start-up | Revoked session cache | the revoked tokens | scrive | server/core/server.go:29 | system.LoadAll() |
| 8 | Start-up | API entry | the APIs of the plugins | scrive | server/plugin/plugin-tool/utils/check.go:50 | FirstOrCreate(&api) |
| 9 | Start-up | Menu | the menus of the plugins | scrive | server/plugin/plugin-tool/utils/check.go:74 | FirstOrCreate(&parentMenu) |

### Configuration file watch

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Configuration file, Start-up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Configuration file | the file changes on disk |

**Effects**

| node | what |
| --- | --- |
| Start-up | the settings in memory are replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration file | Start-up | the changed configuration | trasferisce | server/core/viper.go:29 | OnConfigChange |

### Database log clean-up

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Log clean-up, Operation record, Revoked session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Log clean-up | every day |

**Effects**

| node | what |
| --- | --- |
| Operation record | old records are gone |
| Revoked session | old tokens are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Log clean-up | Operation record | the removal of old records | scrive | server/task/clearTable.go:22 | sys_operation_records |
| 2 | Log clean-up | Revoked session | the removal of old tokens | scrive | server/task/clearTable.go:28 | jwt_blacklists |

### Expired export link removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Export link clean-up, Export link memory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Export link clean-up | every five minutes |

**Effects**

| node | what |
| --- | --- |
| Export link memory | expired links are forgotten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Export link clean-up | Export link memory | the removal of expired links | scrive | server/api/v1/system/sys_export_template.go:36 | delete(exportTokenCache |

### Revoked token in memory and database

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Revoked session, Revoked session cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Revoked session | the server starts |

**Effects**

| node | what |
| --- | --- |
| Revoked session cache | the cache holds the tokens of the table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Revoked session | Revoked session cache | the revoked tokens | stessa informazione | server/service/system/jwt_black_list.go:50 | BlackCache.SetDefault(data[i] |

### Web request through the proxy

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Admin web app, Web proxy, API server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin web app | a request of the built web app |

**Effects**

| node | what |
| --- | --- |
| API server | the request reaches its route |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin web app | Web proxy | a request under /api | chiama | web/src/utils/request.js:129 | VITE_BASE_API |
| 2 | Web proxy | API server | the request without its prefix | trasferisce | web/.docker-compose/nginx/conf.d/my.conf:20 | proxy_pass http://177.7.0.12:8888 |

### Continuous integration build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release pipeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| Build and release pipeline | both parts build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | a push or a pull request | attiva | .github/workflows/ci.yaml:4 | push: |
| 2 | Github Actions | Build and release pipeline | the build of the web app | attiva | .github/workflows/ci.yaml:45 | npm run build |
| 3 | Github Actions | Build and release pipeline | the build of the server | attiva | .github/workflows/ci.yaml:76 | go build -v -race |

### Test deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release pipeline, Deployment host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a push to the test branch |

**Effects**

| node | what |
| --- | --- |
| Deployment host | the test site runs the new build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | a push to the test branch | attiva | .github/workflows/ci.yaml:80 | refs/heads/test |
| 2 | Github Actions | Build and release pipeline | the build of both parts | attiva | .github/workflows/ci.yaml:110 | yarn run build |
| 3 | Build and release pipeline | Deployment host | the built files and the restart | trasferisce | .github/workflows/ci.yaml:128 | scp -P ${PROT} |

### Version pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release pipeline, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | the workflow started by hand with a version |

**Effects**

| node | what |
| --- | --- |
| GitHub | a release pull request exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | the new version number | attiva | .github/workflows/ci.yaml:9 | workflow_dispatch |
| 2 | Github Actions | Build and release pipeline | the version written in the sources | attiva | .github/workflows/ci.yaml:148 | web/package.json |
| 3 | Build and release pipeline | GitHub | the commit and the release pull request | trasferisce | .github/workflows/ci.yaml:159 | release-pr |

### Release and production deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release pipeline, GitHub, Deployment host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a push to main or a release |

**Effects**

| node | what |
| --- | --- |
| GitHub | a release exists |
| Deployment host | the production site runs the new build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | a push to the main branch or a release | attiva | .github/workflows/ci.yaml:167 | refs/heads/main |
| 2 | Github Actions | Build and release pipeline | the release job | attiva | .github/workflows/ci.yaml:177 | release-please-action |
| 3 | Build and release pipeline | GitHub | the release | trasferisce | .github/workflows/ci.yaml:181 | github-release |
| 4 | Build and release pipeline | Deployment host | the built files and the restart | trasferisce | .github/workflows/ci.yaml:237 | scp -P ${PROT} |

### Image publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Build and release pipeline, Alibaba Cloud Container Registry (ACR), Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a push to the branch stop-stop-stop |

**Effects**

| node | what |
| --- | --- |
| Alibaba Cloud Container Registry (ACR) | the images are published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | a push to the branch stop-stop-stop | attiva | .github/workflows/ci.yaml:245 | stop-stop-stop |
| 2 | Github Actions | Build and release pipeline | the build of the images | attiva | .github/workflows/ci.yaml:263 | make image |
| 3 | Build and release pipeline | Alibaba Cloud Container Registry (ACR) | the images | trasferisce | .github/workflows/ci.yaml:269 | docker push |
| 4 | Alibaba Cloud Container Registry (ACR) | Kubernetes | the server image | trasferisce | deploy/kubernetes/server/gva-server-deployment.yaml:26 | gva/server:latest |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |
| code generation | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | server | server/go.mod |
| npm-package | web | web/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | server | go | server/go.mod | server/go.sum | go | `[{"tool": "go", "version": "1.26.10", "declared_in": "server/go.mod"}, {"tool": "go", "version": "1.26.10", "declared_in": ".github/workflows/ci.yaml"}, {"tool": "go", "version": "golang:1.26.10-alpine", "declared_in": "server/Dockerfile"}, {"tool": "go", "version": "golang:1.26.10", "declared_in": "Makefile"}]` | gin, gorm, qmgo, casbin, viper, zap, cron, jwt, mcp-go, swaggo, excelize, testify, docker | `{"command": "go run main.go", "declared_in": "deploy/docker/entrypoint.sh", "port": 8888}` | `{"command": "go test ./...", "declared_in": "server/go.mod"}` | `{"command": "go build -v -race", "declared_in": ".github/workflows/ci.yaml"}` |
| gin-vue-admin | web | pnpm | web/package.json |  | javascript, vue, scss, markup, css | `[{"tool": "pnpm", "version": "10.34.8", "declared_in": "web/package.json"}, {"tool": "node", "version": "20.19.0", "declared_in": ".github/workflows/ci.yaml"}, {"tool": "npm", "version": "11.19.1", "declared_in": ".github/workflows/ci.yaml"}, {"tool": "node", "version": "node:20-slim", "declared_in": "web/Dockerfile"}, {"tool": "node", "version": "node:20", "declared_in": "Makefile"}]` | vue, vite, element-plus, pinia, vue-router, unocss, sass, axios, echarts, eslint, nginx, docker | `{"command": "node openDocument.js && vite --host --mode development", "declared_in": "web/package.json", "port": 8080}` |  | `{"command": "vite build --mode production", "declared_in": "web/package.json"}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | gin-vue-admin | github.com/flipped-aurora/gin-vue-admin/server | web/vite.config.js:51, web/.docker-compose/nginx/conf.d/my.conf:20, web/.docker-compose/nginx/conf.d/nginx.conf:20, deploy/kubernetes/web/gva-web-configmap.yaml:26 | web/src/utils/request.js:129 | axios with the base address of VITE_BASE_API, whose prefix the dev server or nginx strips |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | server/go.mod:55, server/config.yaml:105, deploy/docker-compose/docker-compose.yaml:53 | mysql | server/initialize/gorm_mysql.go:41, server/service/system/sys_initdb_mysql.go:63, server/service/system/sys_auto_code_mysql.go |
|  | database | server/go.mod:56, server/config.yaml:120 | postgresql | server/initialize/gorm_pgsql.go:37, server/service/system/sys_initdb_pgsql.go:68, server/service/system/sys_auto_code_pgsql.go |
|  | database | server/go.mod:14, server/config.yaml:132 | oracledatabase | server/initialize/gorm_oracle.go:31, server/service/system/sys_auto_code_oracle.go |
|  | database | server/go.mod:57, server/config.yaml:144 | microsoft-sql-server | server/initialize/gorm_mssql.go:36, server/service/system/sys_initdb_mssql.go:61, server/service/system/sys_auto_code_mssql.go |
|  | database | server/go.mod:18, server/config.yaml:156 | sqlite | server/initialize/gorm_sqlite.go:32, server/service/system/sys_initdb_sqlite.go:56, server/service/system/sys_auto_code_sqlite.go |
|  | database | server/go.mod:33, server/go.mod:46, server/config.yaml:49 | mongodb | server/initialize/mongo.go:64 |
|  | database | server/go.mod:34, server/config.yaml:22, deploy/docker-compose/docker-compose.yaml:76 | redis | server/initialize/redis.go:24, server/utils/jwt.go::SetRedisJWT, server/service/system/jwt_black_list.go::GetRedisJWT |
| Qiniu Kodo | servizio o API | server/go.mod:32, server/config.yaml:198 |  | server/utils/upload/qiniu.go:44 |
|  | servizio o API | server/go.mod:28, server/config.yaml:208 | minio | server/utils/upload/minio_oss.go:91 |
|  | servizio o API | server/go.mod:6, server/config.yaml:218 | aliyun-oss | server/utils/upload/aliyun_oss.go:34 |
|  | servizio o API | server/go.mod:43, server/config.yaml:227 | tencent-cos | server/utils/upload/tencent_cos.go:31 |
|  | servizio o API | server/go.mod:11, server/config.yaml:236 | aws.s3 | server/utils/upload/aws_s3.go:42 |
|  | servizio o API | server/config.yaml:248 | cloudflare.r2 | server/utils/upload/cloudflare_r2.go:34 |
|  | servizio o API | server/go.mod:24, server/config.yaml:257 | huawei-obs | server/utils/upload/obs.go:46 |
| SMTP server | servizio o API | server/config.yaml:66, server/go.mod:25 |  | server/plugin/email/utils/email.go:83 |
| AI service | servizio o API | server/config.yaml:195 |  | server/service/system/auto_code_llm.go:24, server/service/system/auto_code_llm.go:72 |
| Plugin market | servizio o API | web/vite.config.js:60, server/service/system/sys_skills.go:402 |  | web/src/api/plugin/api.js:6, server/service/system/sys_skills.go::DownloadOnlineSkill |
|  | servizio o API | web/src/api/github.js:8, .github/workflows/ci.yaml:177 | github | web/src/api/github.js:8, web/src/api/github.js:16, web/src/view/dashboard/components/table.vue:24 |
|  | servizio o API | .github/workflows/ci.yaml | github.actions |  |
|  | servizio o API | Makefile:15, deploy/kubernetes/server/gva-server-deployment.yaml:26, deploy/kubernetes/web/gva-web-deploymemt.yaml:26 | alibaba-cloud-container-registry-acr | .github/workflows/ci.yaml:269 |
|  | servizio o API | deploy/kubernetes | kubernetes |  |
| Shields.io | servizio o API | web/src/view/about/index.vue:23 |  | web/src/view/about/index.vue:23 |

## 9. Entry points

### route

| module | method | path | handler | at | public | literal | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /health | server/initialize/router.go::Routers | server/initialize/router.go:72 | yes |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /swagger/*any | server/initialize/router.go::Routers | server/initialize/router.go:61 | yes |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /uploads/file/*filepath | server/initialize/router.go::justFilesFilesystem.Open | server/initialize/router.go:54 | yes | Local.StorePath | the path is local.store-path of the configuration |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /base/login | server/api/v1/system/sys_user.go::BaseApi.Login | server/router/system/sys_base.go:12 | yes | login |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /base/captcha | server/api/v1/system/sys_captcha.go::BaseApi.Captcha | server/router/system/sys_base.go:13 | yes | captcha |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /init/initdb | server/api/v1/system/sys_initdb.go::DBApi.InitDB | server/router/system/sys_initdb.go:12 | yes | initdb |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /init/checkdb | server/api/v1/system/sys_initdb.go::DBApi.CheckDB | server/router/system/sys_initdb.go:13 | yes | checkdb |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/getApiGroups | server/api/v1/system/sys_api.go::SystemApiApi.GetApiGroups | server/router/system/sys_api.go:16 |  | getApiGroups |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/syncApi | server/api/v1/system/sys_api.go::SystemApiApi.SyncApi | server/router/system/sys_api.go:17 |  | syncApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/ignoreApi | server/api/v1/system/sys_api.go::SystemApiApi.IgnoreApi | server/router/system/sys_api.go:18 |  | ignoreApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/enterSyncApi | server/api/v1/system/sys_api.go::SystemApiApi.EnterSyncApi | server/router/system/sys_api.go:19 |  | enterSyncApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/createApi | server/api/v1/system/sys_api.go::SystemApiApi.CreateApi | server/router/system/sys_api.go:20 |  | createApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/deleteApi | server/api/v1/system/sys_api.go::SystemApiApi.DeleteApi | server/router/system/sys_api.go:21 |  | deleteApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getApiById | server/api/v1/system/sys_api.go::SystemApiApi.GetApiById | server/router/system/sys_api.go:22 |  | getApiById |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/updateApi | server/api/v1/system/sys_api.go::SystemApiApi.UpdateApi | server/router/system/sys_api.go:23 |  | updateApi |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /api/deleteApisByIds | server/api/v1/system/sys_api.go::SystemApiApi.DeleteApisByIds | server/router/system/sys_api.go:24 |  | deleteApisByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/setApiRoles | server/api/v1/system/sys_api.go::SystemApiApi.SetApiRoles | server/router/system/sys_api.go:25 |  | setApiRoles |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getAllApis | server/api/v1/system/sys_api.go::SystemApiApi.GetAllApis | server/router/system/sys_api.go:28 |  | getAllApis |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getApiList | server/api/v1/system/sys_api.go::SystemApiApi.GetApiList | server/router/system/sys_api.go:29 |  | getApiList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/getApiRoles | server/api/v1/system/sys_api.go::SystemApiApi.GetApiRoles | server/router/system/sys_api.go:30 |  | getApiRoles |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/freshCasbin | server/api/v1/system/sys_api.go::SystemApiApi.FreshCasbin | server/router/system/sys_api.go:33 | yes | freshCasbin |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /jwt/jsonInBlacklist | server/api/v1/system/sys_jwt_blacklist.go::JwtApi.JsonInBlacklist | server/router/system/sys_jwt.go:12 |  | jsonInBlacklist |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/admin_register | server/api/v1/system/sys_user.go::BaseApi.Register | server/router/system/sys_user.go:14 |  | admin_register |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/changePassword | server/api/v1/system/sys_user.go::BaseApi.ChangePassword | server/router/system/sys_user.go:15 |  | changePassword |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/setUserAuthority | server/api/v1/system/sys_user.go::BaseApi.SetUserAuthority | server/router/system/sys_user.go:16 |  | setUserAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /user/deleteUser | server/api/v1/system/sys_user.go::BaseApi.DeleteUser | server/router/system/sys_user.go:17 |  | deleteUser |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setUserInfo | server/api/v1/system/sys_user.go::BaseApi.SetUserInfo | server/router/system/sys_user.go:18 |  | setUserInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setSelfInfo | server/api/v1/system/sys_user.go::BaseApi.SetSelfInfo | server/router/system/sys_user.go:19 |  | setSelfInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/setUserAuthorities | server/api/v1/system/sys_user.go::BaseApi.SetUserAuthorities | server/router/system/sys_user.go:20 |  | setUserAuthorities |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/resetPassword | server/api/v1/system/sys_user.go::BaseApi.ResetPassword | server/router/system/sys_user.go:21 |  | resetPassword |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setSelfSetting | server/api/v1/system/sys_user.go::BaseApi.SetSelfSetting | server/router/system/sys_user.go:22 |  | setSelfSetting |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/getUserList | server/api/v1/system/sys_user.go::BaseApi.GetUserList | server/router/system/sys_user.go:25 |  | getUserList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /user/getUserInfo | server/api/v1/system/sys_user.go::BaseApi.GetUserInfo | server/router/system/sys_user.go:26 |  | getUserInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/addBaseMenu | server/api/v1/system/sys_menu.go::AuthorityMenuApi.AddBaseMenu | server/router/system/sys_menu.go:14 |  | addBaseMenu |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/addMenuAuthority | server/api/v1/system/sys_menu.go::AuthorityMenuApi.AddMenuAuthority | server/router/system/sys_menu.go:15 |  | addMenuAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/deleteBaseMenu | server/api/v1/system/sys_menu.go::AuthorityMenuApi.DeleteBaseMenu | server/router/system/sys_menu.go:16 |  | deleteBaseMenu |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/updateBaseMenu | server/api/v1/system/sys_menu.go::AuthorityMenuApi.UpdateBaseMenu | server/router/system/sys_menu.go:17 |  | updateBaseMenu |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/setMenuRoles | server/api/v1/system/sys_menu.go::AuthorityMenuApi.SetMenuRoles | server/router/system/sys_menu.go:18 |  | setMenuRoles |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenu | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenu | server/router/system/sys_menu.go:21 |  | "getMenu" |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuList | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuList | server/router/system/sys_menu.go:22 |  | getMenuList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getBaseMenuTree | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetBaseMenuTree | server/router/system/sys_menu.go:23 |  | getBaseMenuTree |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuAuthority | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuAuthority | server/router/system/sys_menu.go:24 |  | getMenuAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getBaseMenuById | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetBaseMenuById | server/router/system/sys_menu.go:25 |  | getBaseMenuById |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /menu/getMenuRoles | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuRoles | server/router/system/sys_menu.go:26 |  | getMenuRoles |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/setSystemConfig | server/api/v1/system/sys_system.go::SystemApi.SetSystemConfig | server/router/system/sys_system.go:15 |  | setSystemConfig |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/reloadSystem | server/api/v1/system/sys_system.go::SystemApi.ReloadSystem | server/router/system/sys_system.go:16 |  | reloadSystem |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/getSystemConfig | server/api/v1/system/sys_system.go::SystemApi.GetSystemConfig | server/router/system/sys_system.go:19 |  | getSystemConfig |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/getServerInfo | server/api/v1/system/sys_system.go::SystemApi.GetServerInfo | server/router/system/sys_system.go:20 |  | getServerInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysVersion/deleteSysVersion | server/api/v1/system/sys_version.go::SysVersionApi.DeleteSysVersion | server/router/system/sys_version.go:15 |  | deleteSysVersion |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysVersion/deleteSysVersionByIds | server/api/v1/system/sys_version.go::SysVersionApi.DeleteSysVersionByIds | server/router/system/sys_version.go:16 |  | deleteSysVersionByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysVersion/exportVersion | server/api/v1/system/sys_version.go::SysVersionApi.ExportVersion | server/router/system/sys_version.go:17 |  | exportVersion |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysVersion/importVersion | server/api/v1/system/sys_version.go::SysVersionApi.ImportVersion | server/router/system/sys_version.go:18 |  | importVersion |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/findSysVersion | server/api/v1/system/sys_version.go::SysVersionApi.FindSysVersion | server/router/system/sys_version.go:21 |  | findSysVersion |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/getSysVersionList | server/api/v1/system/sys_version.go::SysVersionApi.GetSysVersionList | server/router/system/sys_version.go:22 |  | getSysVersionList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/downloadVersionJson | server/api/v1/system/sys_version.go::SysVersionApi.DownloadVersionJson | server/router/system/sys_version.go:23 |  | downloadVersionJson |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/updateCasbin | server/api/v1/system/sys_casbin.go::CasbinApi.UpdateCasbin | server/router/system/sys_casbin.go:14 |  | updateCasbin |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/getPolicyPathByAuthorityId | server/api/v1/system/sys_casbin.go::CasbinApi.GetPolicyPathByAuthorityId | server/router/system/sys_casbin.go:17 |  | getPolicyPathByAuthorityId |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/createAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.CreateAuthority | server/router/system/sys_authority.go:14 |  | createAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/deleteAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.DeleteAuthority | server/router/system/sys_authority.go:15 |  | deleteAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /authority/updateAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.UpdateAuthority | server/router/system/sys_authority.go:16 |  | updateAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/copyAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.CopyAuthority | server/router/system/sys_authority.go:17 |  | copyAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/setDataAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.SetDataAuthority | server/router/system/sys_authority.go:18 |  | setDataAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/setRoleUsers | server/api/v1/system/sys_authority.go::AuthorityApi.SetRoleUsers | server/router/system/sys_authority.go:19 |  | setRoleUsers |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/getAuthorityList | server/api/v1/system/sys_authority.go::AuthorityApi.GetAuthorityList | server/router/system/sys_authority.go:22 |  | getAuthorityList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /authority/getUsersByAuthority | server/api/v1/system/sys_authority.go::AuthorityApi.GetUsersByAuthority | server/router/system/sys_authority.go:23 |  | getUsersByAuthority |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/getAuthorityBtn | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.GetAuthorityBtn | server/router/system/sys_authority_btn.go:15 |  | getAuthorityBtn |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/setAuthorityBtn | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.SetAuthorityBtn | server/router/system/sys_authority_btn.go:16 |  | setAuthorityBtn |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/canRemoveAuthorityBtn | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.CanRemoveAuthorityBtn | server/router/system/sys_authority_btn.go:17 |  | canRemoveAuthorityBtn |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionary/createSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.CreateSysDictionary | server/router/system/sys_dictionary.go:14 |  | createSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysDictionary/deleteSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.DeleteSysDictionary | server/router/system/sys_dictionary.go:15 |  | deleteSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysDictionary/updateSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.UpdateSysDictionary | server/router/system/sys_dictionary.go:16 |  | updateSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionary/importSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.ImportSysDictionary | server/router/system/sys_dictionary.go:17 |  | importSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/exportSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.ExportSysDictionary | server/router/system/sys_dictionary.go:18 |  | exportSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/findSysDictionary | server/api/v1/system/sys_dictionary.go::DictionaryApi.FindSysDictionary | server/router/system/sys_dictionary.go:21 |  | findSysDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/getSysDictionaryList | server/api/v1/system/sys_dictionary.go::DictionaryApi.GetSysDictionaryList | server/router/system/sys_dictionary.go:22 |  | getSysDictionaryList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionaryDetail/createSysDictionaryDetail | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.CreateSysDictionaryDetail | server/router/system/sys_dictionary_detail.go:14 |  | createSysDictionaryDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysDictionaryDetail/deleteSysDictionaryDetail | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.DeleteSysDictionaryDetail | server/router/system/sys_dictionary_detail.go:15 |  | deleteSysDictionaryDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysDictionaryDetail/updateSysDictionaryDetail | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.UpdateSysDictionaryDetail | server/router/system/sys_dictionary_detail.go:16 |  | updateSysDictionaryDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/findSysDictionaryDetail | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.FindSysDictionaryDetail | server/router/system/sys_dictionary_detail.go:19 |  | findSysDictionaryDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getSysDictionaryDetailList | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetSysDictionaryDetailList | server/router/system/sys_dictionary_detail.go:20 |  | getSysDictionaryDetailList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryTreeList | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryTreeList | server/router/system/sys_dictionary_detail.go:21 |  | "getDictionaryTreeList" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryTreeListByType | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryTreeListByType | server/router/system/sys_dictionary_detail.go:22 |  | getDictionaryTreeListByType |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryDetailsByParent | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryDetailsByParent | server/router/system/sys_dictionary_detail.go:23 |  | getDictionaryDetailsByParent |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryPath | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryPath | server/router/system/sys_dictionary_detail.go:24 |  | getDictionaryPath |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysOperationRecord/deleteSysOperationRecord | server/api/v1/system/sys_operation_record.go::OperationRecordApi.DeleteSysOperationRecord | server/router/system/sys_operation_record.go:12 |  | deleteSysOperationRecord |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysOperationRecord/deleteSysOperationRecordByIds | server/api/v1/system/sys_operation_record.go::OperationRecordApi.DeleteSysOperationRecordByIds | server/router/system/sys_operation_record.go:13 |  | deleteSysOperationRecordByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysOperationRecord/findSysOperationRecord | server/api/v1/system/sys_operation_record.go::OperationRecordApi.FindSysOperationRecord | server/router/system/sys_operation_record.go:14 |  | findSysOperationRecord |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysOperationRecord/getSysOperationRecordList | server/api/v1/system/sys_operation_record.go::OperationRecordApi.GetSysOperationRecordList | server/router/system/sys_operation_record.go:15 |  | getSysOperationRecordList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysExportTemplate/createSysExportTemplate | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.CreateSysExportTemplate | server/router/system/sys_export_template.go:18 |  | createSysExportTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysExportTemplate/deleteSysExportTemplate | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.DeleteSysExportTemplate | server/router/system/sys_export_template.go:19 |  | deleteSysExportTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysExportTemplate/deleteSysExportTemplateByIds | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.DeleteSysExportTemplateByIds | server/router/system/sys_export_template.go:20 |  | deleteSysExportTemplateByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysExportTemplate/updateSysExportTemplate | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.UpdateSysExportTemplate | server/router/system/sys_export_template.go:21 |  | updateSysExportTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysExportTemplate/importExcel | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ImportExcel | server/router/system/sys_export_template.go:22 |  | importExcel |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/findSysExportTemplate | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.FindSysExportTemplate | server/router/system/sys_export_template.go:25 |  | findSysExportTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/getSysExportTemplateList | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.GetSysExportTemplateList | server/router/system/sys_export_template.go:26 |  | getSysExportTemplateList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportExcel | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcel | server/router/system/sys_export_template.go:27 |  | "exportExcel" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportTemplate | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplate | server/router/system/sys_export_template.go:28 |  | "exportTemplate" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/previewSQL | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.PreviewSQL | server/router/system/sys_export_template.go:29 |  | previewSQL |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportExcelByToken | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcelByToken | server/router/system/sys_export_template.go:32 | yes | exportExcelByToken |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportTemplateByToken | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplateByToken | server/router/system/sys_export_template.go:33 | yes | exportTemplateByToken |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysParams/createSysParams | server/api/v1/system/sys_params.go::SysParamsApi.CreateSysParams | server/router/system/sys_params.go:15 |  | createSysParams |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysParams/deleteSysParams | server/api/v1/system/sys_params.go::SysParamsApi.DeleteSysParams | server/router/system/sys_params.go:16 |  | "deleteSysParams" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysParams/deleteSysParamsByIds | server/api/v1/system/sys_params.go::SysParamsApi.DeleteSysParamsByIds | server/router/system/sys_params.go:17 |  | deleteSysParamsByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysParams/updateSysParams | server/api/v1/system/sys_params.go::SysParamsApi.UpdateSysParams | server/router/system/sys_params.go:18 |  | updateSysParams |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/findSysParams | server/api/v1/system/sys_params.go::SysParamsApi.FindSysParams | server/router/system/sys_params.go:21 |  | findSysParams |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/getSysParamsList | server/api/v1/system/sys_params.go::SysParamsApi.GetSysParamsList | server/router/system/sys_params.go:22 |  | getSysParamsList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/getSysParam | server/api/v1/system/sys_params.go::SysParamsApi.GetSysParam | server/router/system/sys_params.go:23 |  | "getSysParam" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysError/deleteSysError | server/api/v1/system/sys_error.go::SysErrorApi.DeleteSysError | server/router/system/sys_error.go:16 |  | "deleteSysError" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysError/deleteSysErrorByIds | server/api/v1/system/sys_error.go::SysErrorApi.DeleteSysErrorByIds | server/router/system/sys_error.go:17 |  | deleteSysErrorByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysError/updateSysError | server/api/v1/system/sys_error.go::SysErrorApi.UpdateSysError | server/router/system/sys_error.go:18 |  | updateSysError |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/getSysErrorSolution | server/api/v1/system/sys_error.go::SysErrorApi.GetSysErrorSolution | server/router/system/sys_error.go:19 |  | getSysErrorSolution |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/findSysError | server/api/v1/system/sys_error.go::SysErrorApi.FindSysError | server/router/system/sys_error.go:22 |  | findSysError |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/getSysErrorList | server/api/v1/system/sys_error.go::SysErrorApi.GetSysErrorList | server/router/system/sys_error.go:23 |  | getSysErrorList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysError/createSysError | server/api/v1/system/sys_error.go::SysErrorApi.CreateSysError | server/router/system/sys_error.go:26 | yes | createSysError |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysLoginLog/deleteLoginLog | server/api/v1/system/sys_login_log.go::LoginLogApi.DeleteLoginLog | server/router/system/sys_login_log.go:16 |  | "deleteLoginLog" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysLoginLog/deleteLoginLogByIds | server/api/v1/system/sys_login_log.go::LoginLogApi.DeleteLoginLogByIds | server/router/system/sys_login_log.go:17 |  | deleteLoginLogByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysLoginLog/findLoginLog | server/api/v1/system/sys_login_log.go::LoginLogApi.FindLoginLog | server/router/system/sys_login_log.go:20 |  | findLoginLog |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysLoginLog/getLoginLogList | server/api/v1/system/sys_login_log.go::LoginLogApi.GetLoginLogList | server/router/system/sys_login_log.go:21 |  | getLoginLogList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/createApiToken | server/api/v1/system/sys_api_token.go::ApiTokenApi.CreateApiToken | server/router/system/sys_api_token.go:15 |  | createApiToken |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/getApiTokenList | server/api/v1/system/sys_api_token.go::ApiTokenApi.GetApiTokenList | server/router/system/sys_api_token.go:16 |  | getApiTokenList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/deleteApiToken | server/api/v1/system/sys_api_token.go::ApiTokenApi.DeleteApiToken | server/router/system/sys_api_token.go:17 |  | deleteApiToken |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /customer/customer | server/api/v1/example/exa_customer.go::CustomerApi.CreateExaCustomer | server/router/example/exa_customer.go:14 |  | POST("customer" |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /customer/customer | server/api/v1/example/exa_customer.go::CustomerApi.UpdateExaCustomer | server/router/example/exa_customer.go:15 |  | PUT("customer" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /customer/customer | server/api/v1/example/exa_customer.go::CustomerApi.DeleteExaCustomer | server/router/example/exa_customer.go:16 |  | DELETE("customer" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /customer/customer | server/api/v1/example/exa_customer.go::CustomerApi.GetExaCustomer | server/router/example/exa_customer.go:19 |  | GET("customer" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /customer/customerList | server/api/v1/example/exa_customer.go::CustomerApi.GetExaCustomerList | server/router/example/exa_customer.go:20 |  | customerList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile | server/router/example/exa_file_upload_and_download.go:12 |  | "upload" |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/getFileList | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.GetFileList | server/router/example/exa_file_upload_and_download.go:13 |  | getFileList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/deleteFile | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.DeleteFile | server/router/example/exa_file_upload_and_download.go:14 |  | deleteFile |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/editFileName | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.EditFileName | server/router/example/exa_file_upload_and_download.go:15 |  | editFileName |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/breakpointContinue | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.BreakpointContinue | server/router/example/exa_file_upload_and_download.go:16 |  | "breakpointContinue" |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /fileUploadAndDownload/findFile | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.FindFile | server/router/example/exa_file_upload_and_download.go:17 |  | findFile |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/breakpointContinueFinish | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.BreakpointContinueFinish | server/router/example/exa_file_upload_and_download.go:18 |  | breakpointContinueFinish |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/removeChunk | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.RemoveChunk | server/router/example/exa_file_upload_and_download.go:19 |  | removeChunk |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/importURL | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.ImportURL | server/router/example/exa_file_upload_and_download.go:20 |  | importURL |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /attachmentCategory/getCategoryList | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.GetCategoryList | server/router/example/exa_attachment_category.go:12 |  | getCategoryList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /attachmentCategory/addCategory | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.AddCategory | server/router/example/exa_attachment_category.go:13 |  | addCategory |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /attachmentCategory/deleteCategory | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.DeleteCategory | server/router/example/exa_attachment_category.go:14 |  | deleteCategory |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /email/emailTest | server/plugin/email/api/sys_email.go::EmailApi.EmailTest | server/plugin/email/router/sys_email.go:16 |  | emailTest |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /email/sendEmail | server/plugin/email/api/sys_email.go::EmailApi.SendEmail | server/plugin/email/router/sys_email.go:17 |  | sendEmail |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /info/createInfo | server/plugin/announcement/api/info.go::info.CreateInfo | server/plugin/announcement/router/info.go:16 |  | createInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /info/deleteInfo | server/plugin/announcement/api/info.go::info.DeleteInfo | server/plugin/announcement/router/info.go:17 |  | "deleteInfo" |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /info/deleteInfoByIds | server/plugin/announcement/api/info.go::info.DeleteInfoByIds | server/plugin/announcement/router/info.go:18 |  | deleteInfoByIds |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /info/updateInfo | server/plugin/announcement/api/info.go::info.UpdateInfo | server/plugin/announcement/router/info.go:19 |  | updateInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/findInfo | server/plugin/announcement/api/info.go::info.FindInfo | server/plugin/announcement/router/info.go:23 |  | findInfo |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/getInfoList | server/plugin/announcement/api/info.go::info.GetInfoList | server/plugin/announcement/router/info.go:24 |  | getInfoList |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/getInfoDataSource | server/plugin/announcement/api/info.go::info.GetInfoDataSource | server/plugin/announcement/router/info.go:28 | yes | getInfoDataSource |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/getInfoPublic | server/plugin/announcement/api/info.go::info.GetInfoPublic | server/plugin/announcement/router/info.go:29 | yes | getInfoPublic |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getDB | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetDB | server/plugin/auto/router/sys_auto_code.go:11 |  | getDB |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getTables | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetTables | server/plugin/auto/router/sys_auto_code.go:12 |  | getTables |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getColumn | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetColumn | server/plugin/auto/router/sys_auto_code.go:13 |  | getColumn |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/preview | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.Preview | server/plugin/auto/router/sys_auto_code.go:16 |  | preview |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createTemp | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.Create | server/plugin/auto/router/sys_auto_code.go:17 |  | createTemp |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/addFunc | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.AddFunc | server/plugin/auto/router/sys_auto_code.go:18 |  | addFunc |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcp | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCP | server/plugin/auto/router/sys_auto_code.go:21 |  | "mcp" |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStatus | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStatus | server/plugin/auto/router/sys_auto_code.go:22 |  | mcpStatus |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStart | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStart | server/plugin/auto/router/sys_auto_code.go:23 |  | mcpStart |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStop | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStop | server/plugin/auto/router/sys_auto_code.go:24 |  | mcpStop |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpList | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPList | server/plugin/auto/router/sys_auto_code.go:25 |  | mcpList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpRoutes | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPRoutes | server/plugin/auto/router/sys_auto_code.go:26 |  | mcpRoutes |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpTest | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPTest | server/plugin/auto/router/sys_auto_code.go:27 |  | mcpTest |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getPackage | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.All | server/plugin/auto/router/sys_auto_code.go:30 |  | getPackage |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delPackage | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Delete | server/plugin/auto/router/sys_auto_code.go:31 |  | delPackage |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createPackage | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Create | server/plugin/auto/router/sys_auto_code.go:32 |  | createPackage |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/saveAIWorkflowSession | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.Save | server/plugin/auto/router/sys_auto_code.go:33 |  | saveAIWorkflowSession |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getAIWorkflowSessionList | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.GetList | server/plugin/auto/router/sys_auto_code.go:34 |  | getAIWorkflowSessionList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getAIWorkflowSessionDetail | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.GetDetail | server/plugin/auto/router/sys_auto_code.go:35 |  | getAIWorkflowSessionDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/deleteAIWorkflowSession | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.Delete | server/plugin/auto/router/sys_auto_code.go:36 |  | deleteAIWorkflowSession |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/dumpAIWorkflowMarkdown | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.DumpMarkdown | server/plugin/auto/router/sys_auto_code.go:37 |  | dumpAIWorkflowMarkdown |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getTemplates | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Templates | server/plugin/auto/router/sys_auto_code.go:40 |  | getTemplates |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/pubPlug | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Packaged | server/plugin/auto/router/sys_auto_code.go:43 |  | pubPlug |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/installPlugin | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Install | server/plugin/auto/router/sys_auto_code.go:44 |  | installPlugin |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/removePlugin | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Remove | server/plugin/auto/router/sys_auto_code.go:45 |  | removePlugin |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getPluginList | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.GetPluginList | server/plugin/auto/router/sys_auto_code.go:46 |  | getPluginList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/llmAuto | server/api/v1/system/sys_auto_code.go::AutoCodeApi.LLMAuto | server/plugin/auto/router/sys_auto_code.go:49 | yes | "llmAuto" |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/llmAutoSSE | server/api/v1/system/sys_auto_code_sse.go::AutoCodeApi.LLMAutoSSE | server/plugin/auto/router/sys_auto_code.go:50 | yes | llmAutoSSE |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initMenu | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitMenu | server/plugin/auto/router/sys_auto_code.go:51 | yes | initMenu |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initAPI | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitAPI | server/plugin/auto/router/sys_auto_code.go:52 | yes | initAPI |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initDictionary | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitDictionary | server/plugin/auto/router/sys_auto_code.go:53 | yes | initDictionary |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getMeta | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.First | server/plugin/auto/router/sys_auto_code_history.go:12 |  | getMeta |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/rollback | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.RollBack | server/plugin/auto/router/sys_auto_code_history.go:13 |  | rollback |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delSysHistory | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.Delete | server/plugin/auto/router/sys_auto_code_history.go:14 |  | delSysHistory |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getSysHistory | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.GetList | server/plugin/auto/router/sys_auto_code_history.go:15 |  | getSysHistory |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /skills/getTools | server/api/v1/system/sys_skills.go::SkillsApi.GetTools | server/plugin/auto/router/sys_skills.go:11 |  | getTools |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getSkillList | server/api/v1/system/sys_skills.go::SkillsApi.GetSkillList | server/plugin/auto/router/sys_skills.go:12 |  | getSkillList |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getSkillDetail | server/api/v1/system/sys_skills.go::SkillsApi.GetSkillDetail | server/plugin/auto/router/sys_skills.go:13 |  | getSkillDetail |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveSkill | server/api/v1/system/sys_skills.go::SkillsApi.SaveSkill | server/plugin/auto/router/sys_skills.go:14 |  | saveSkill |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/deleteSkill | server/api/v1/system/sys_skills.go::SkillsApi.DeleteSkill | server/plugin/auto/router/sys_skills.go:15 |  | deleteSkill |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createScript | server/api/v1/system/sys_skills.go::SkillsApi.CreateScript | server/plugin/auto/router/sys_skills.go:16 |  | createScript |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getScript | server/api/v1/system/sys_skills.go::SkillsApi.GetScript | server/plugin/auto/router/sys_skills.go:17 |  | getScript |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveScript | server/api/v1/system/sys_skills.go::SkillsApi.SaveScript | server/plugin/auto/router/sys_skills.go:18 |  | saveScript |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createResource | server/api/v1/system/sys_skills.go::SkillsApi.CreateResource | server/plugin/auto/router/sys_skills.go:19 |  | createResource |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getResource | server/api/v1/system/sys_skills.go::SkillsApi.GetResource | server/plugin/auto/router/sys_skills.go:20 |  | getResource |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveResource | server/api/v1/system/sys_skills.go::SkillsApi.SaveResource | server/plugin/auto/router/sys_skills.go:21 |  | saveResource |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createReference | server/api/v1/system/sys_skills.go::SkillsApi.CreateReference | server/plugin/auto/router/sys_skills.go:22 |  | createReference |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getReference | server/api/v1/system/sys_skills.go::SkillsApi.GetReference | server/plugin/auto/router/sys_skills.go:23 |  | getReference |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveReference | server/api/v1/system/sys_skills.go::SkillsApi.SaveReference | server/plugin/auto/router/sys_skills.go:24 |  | saveReference |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createTemplate | server/api/v1/system/sys_skills.go::SkillsApi.CreateTemplate | server/plugin/auto/router/sys_skills.go:25 |  | createTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getTemplate | server/api/v1/system/sys_skills.go::SkillsApi.GetTemplate | server/plugin/auto/router/sys_skills.go:26 |  | getTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveTemplate | server/api/v1/system/sys_skills.go::SkillsApi.SaveTemplate | server/plugin/auto/router/sys_skills.go:27 |  | saveTemplate |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getGlobalConstraint | server/api/v1/system/sys_skills.go::SkillsApi.GetGlobalConstraint | server/plugin/auto/router/sys_skills.go:28 |  | getGlobalConstraint |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveGlobalConstraint | server/api/v1/system/sys_skills.go::SkillsApi.SaveGlobalConstraint | server/plugin/auto/router/sys_skills.go:29 |  | saveGlobalConstraint |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/packageSkill | server/api/v1/system/sys_skills.go::SkillsApi.PackageSkill | server/plugin/auto/router/sys_skills.go:30 |  | packageSkill |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/downloadOnlineSkill | server/api/v1/system/sys_skills.go::SkillsApi.DownloadOnlineSkill | server/plugin/auto/router/sys_skills.go:33 | yes | downloadOnlineSkill |  |
| github.com/flipped-aurora/gin-vue-admin/server | ANY | /mcp | server/mcp/server.go::NewStreamableHTTPServer | server/mcp/server.go:45 | yes | mux.Handle(path | the MCP process; the path is mcp.path of its configuration; the token is checked by the API server on each forwarded call |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /health | server/mcp/server.go::NewStreamableHTTPServer | server/mcp/server.go:46 | yes |  | the MCP process |

### page

| module | route | template | at | title | registered_by |
| --- | --- | --- | --- | --- | --- |
| gin-vue-admin | /init | web/src/view/init/index.vue | web/src/router/index.js:9 | First-run setup |  |
| gin-vue-admin | /login | web/src/view/login/index.vue | web/src/router/index.js:14 | Sign in |  |
| gin-vue-admin | /scanUpload | web/src/view/example/upload/scanUpload.vue | web/src/router/index.js:19 | Mobile scan upload |  |
| gin-vue-admin | /:catchAll(.*) | web/src/view/error/index.vue | web/src/router/index.js:28 | Error page |  |
| gin-vue-admin | /layout | web/src/view/layout/index.vue | web/src/pinia/modules/router.js:164 | Main layout |  |
| gin-vue-admin | /layout/reload | web/src/view/error/reload.vue | web/src/pinia/modules/router.js:182 | Reload |  |
| gin-vue-admin | /layout/dashboard | web/src/view/dashboard/index.vue | server/source/system/menu.go:56 | Dashboard |  |
| gin-vue-admin | /layout/about | web/src/view/about/index.vue | server/source/system/menu.go:57 | About us |  |
| gin-vue-admin | /layout/person | web/src/view/person/person.vue | server/source/system/menu.go:59 | Personal information |  |
| gin-vue-admin | /layout/state | web/src/view/system/state.vue | server/source/system/menu.go:63 | Server status |  |
| gin-vue-admin | /layout/admin/authority | web/src/view/superAdmin/authority/authority.vue | server/source/system/menu.go:81 | Role management |  |
| gin-vue-admin | /layout/admin/menu | web/src/view/superAdmin/menu/menu.vue | server/source/system/menu.go:82 | Menu management |  |
| gin-vue-admin | /layout/admin/api | web/src/view/superAdmin/api/api.vue | server/source/system/menu.go:83 | API management |  |
| gin-vue-admin | /layout/admin/user | web/src/view/superAdmin/user/user.vue | server/source/system/menu.go:84 | User management |  |
| gin-vue-admin | /layout/admin/dictionary | web/src/view/superAdmin/dictionary/sysDictionary.vue | server/source/system/menu.go:85 | Dictionary management |  |
| gin-vue-admin | /layout/admin/operation | web/src/view/superAdmin/operation/sysOperationRecord.vue | server/source/system/menu.go:86 | Operation history |  |
| gin-vue-admin | /layout/admin/sysParams | web/src/view/superAdmin/params/sysParams.vue | server/source/system/menu.go:87 | Parameter management |  |
| gin-vue-admin | /layout/admin/system | web/src/view/systemTools/system/system.vue | server/source/system/menu.go:88 | System configuration |  |
| gin-vue-admin | /layout/admin/apiToken | web/src/view/systemTools/apiToken/index.vue | server/source/system/menu.go:89 | API tokens |  |
| gin-vue-admin | /layout/admin/loginLog | web/src/view/systemTools/loginLog/index.vue | server/source/system/menu.go:90 | Login log |  |
| gin-vue-admin | /layout/admin/sysVersion | web/src/view/systemTools/version/version.vue | server/source/system/menu.go:91 | Version management |  |
| gin-vue-admin | /layout/admin/sysError | web/src/view/systemTools/sysError/sysError.vue | server/source/system/menu.go:92 | Error log |  |
| gin-vue-admin | /layout/example/upload | web/src/view/example/upload/upload.vue | server/source/system/menu.go:95 | Media library |  |
| gin-vue-admin | /layout/example/breakpoint | web/src/view/example/breakpoint/breakpoint.vue | server/source/system/menu.go:96 | Resumable upload |  |
| gin-vue-admin | /layout/example/customer | web/src/view/example/customer/customer.vue | server/source/system/menu.go:97 | Customer list |  |
| gin-vue-admin | /layout/systemTools/autoPkg | web/src/view/systemTools/autoPkg/autoPkg.vue | server/source/system/menu.go:100 | Template configuration |  |
| gin-vue-admin | /layout/systemTools/autoCode | web/src/view/systemTools/autoCode/index.vue | server/source/system/menu.go:101 | Code generator |  |
| gin-vue-admin | /layout/systemTools/autoCodeAdmin | web/src/view/systemTools/autoCodeAdmin/index.vue | server/source/system/menu.go:102 | Automated code management |  |
| gin-vue-admin | /layout/systemTools/formCreate | web/src/view/systemTools/formCreate/index.vue | server/source/system/menu.go:103 | Form builder |  |
| gin-vue-admin | /layout/systemTools/aiWorkflow | web/src/view/systemTools/aiWrokflow/index.vue | server/source/system/menu.go:104 | AI requirement workflow |  |
| gin-vue-admin | /layout/systemTools/autoCodeEdit/:id | web/src/view/systemTools/autoCode/index.vue | server/source/system/menu.go:105 | Code generator, on one generation |  |
| gin-vue-admin | /layout/systemTools/exportTemplate | web/src/view/systemTools/exportTemplate/exportTemplate.vue | server/source/system/menu.go:106 | Export templates |  |
| gin-vue-admin | /layout/systemTools/mcpTest | web/src/view/systemTools/autoCode/mcpTest.vue | server/source/system/menu.go:107 | MCP tools management |  |
| gin-vue-admin | /layout/systemTools/mcpTool | web/src/view/systemTools/autoCode/mcp.vue | server/source/system/menu.go:108 | MCP tool template |  |
| gin-vue-admin | /layout/systemTools/skills | web/src/view/systemTools/skills/index.vue | server/source/system/menu.go:109 | Skills management |  |
| gin-vue-admin | /layout/systemTools/picture | web/src/view/systemTools/autoCode/picture.vue | server/source/system/menu.go:110 | AI page drawing |  |
| gin-vue-admin | /layout/plugin/installPlugin | web/src/view/systemTools/installPlugin/index.vue | server/source/system/menu.go:113 | Plugin installation |  |
| gin-vue-admin | /layout/plugin/pubPlug | web/src/view/systemTools/pubPlug/pubPlug.vue | server/source/system/menu.go:114 | Plugin packaging |  |
| gin-vue-admin | /layout/plugin/plugin-email | web/src/plugin/email/view/index.vue | server/source/system/menu.go:115 | E-mail plugin |  |
| gin-vue-admin | /layout/plugin/anInfo | web/src/plugin/announcement/view/info.vue | server/source/system/menu.go:116 | Announcement management |  |
| gin-vue-admin | /layout/programmingAssistant/autoCode | web/src/plugin/auto/view/autoCode/index.vue | server/plugin/auto/initialize/menu.go:23 | Code generator | plugin |
| gin-vue-admin | /layout/programmingAssistant/autoPkg | web/src/plugin/auto/view/autoPkg/autoPkg.vue | server/plugin/auto/initialize/menu.go:31 | Template configuration | plugin |
| gin-vue-admin | /layout/programmingAssistant/aiWorkflow | web/src/plugin/auto/view/aiWorkflow/index.vue | server/plugin/auto/initialize/menu.go:47 | AI requirement workflow | plugin |
| gin-vue-admin | /layout/programmingAssistant/mcp | web/src/plugin/auto/view/autoCode/mcp.vue | server/plugin/auto/initialize/menu.go:71 | MCP tool template | plugin |
| gin-vue-admin | /layout/programmingAssistant/mcpTest | web/src/plugin/auto/view/autoCode/mcpTest.vue | server/plugin/auto/initialize/menu.go:79 | MCP tools management | plugin |
| gin-vue-admin | /layout/programmingAssistant/installPlugin | web/src/plugin/auto/view/installPlugin/index.vue | server/plugin/auto/initialize/menu.go:87 | Plugin installation | plugin |
| gin-vue-admin | /layout/programmingAssistant/pubPlug | web/src/plugin/auto/view/pubPlug/pubPlug.vue | server/plugin/auto/initialize/menu.go:95 | Plugin packaging | plugin |
| gin-vue-admin | /layout/programmingAssistant/skills | web/src/plugin/auto/view/skills/index.vue | server/plugin/auto/initialize/menu.go:103 | Skills management | plugin |
| gin-vue-admin | /layout/programmingAssistant/autoCodeAdmin | web/src/plugin/auto/view/autoCodeAdmin/index.vue | server/plugin/auto/initialize/menu.go:119 | Automated code management | plugin |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | server/main.go::main | the API server |
| github.com/flipped-aurora/gin-vue-admin/server | server/cmd/mcp/main.go::main | the MCP server, a second program of the same module |
| github.com/flipped-aurora/gin-vue-admin/server | server/plugin/announcement/gen/gen.go::main | the generator of the announcement plugin's queries, started by go generate in its folder |
| gin-vue-admin | web/src/main.js::createApp | the page script of web/index.html |

### scheduled

| module | what | symbol | at | schedule |
| --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | ClearDB, every day: old operation records and revoked tokens are deleted | server/initialize/timer.go::Timer | server/initialize/timer.go:17 | @daily |
| github.com/flipped-aurora/gin-vue-admin/server | every five minutes expired one-time export links are forgotten | server/api/v1/system/sys_export_template.go::cleanupExpiredTokens | server/api/v1/system/sys_export_template.go:45 | every 5 minutes |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | the configuration file changes on disk | server/core/viper.go::Viper | server/core/viper.go:29 |  |
| github.com/flipped-aurora/gin-vue-admin/server | the database becomes ready after the first-run initialisation: the plugins are registered | server/initialize/plugin_notifier.go::NotifyDBReady | server/initialize/plugin_notifier.go:12 |  |
| github.com/flipped-aurora/gin-vue-admin/server | the reload event: configuration, database and timers are set up again | server/initialize/reload.go::Reload | server/initialize/init.go:12 |  |
| github.com/flipped-aurora/gin-vue-admin/server | SIGINT or SIGTERM: the server closes within five seconds | server/core/server_run.go::initServer | server/core/server_run.go:46 |  |
| github.com/flipped-aurora/gin-vue-admin/server | a log line of level error or above is stored as an error record | server/core/internal/zap_core.go::ZapCore.Write | server/core/internal/zap_core.go:74 |  |
| gin-vue-admin | an unhandled rejection of the page is sent to the server | web/src/core/error-handel.js::sendErrorTip | web/src/core/error-handel.js:18 |  |
|  | CI, on a push, a pull request, a release or by hand with a version |  | .github/workflows/ci.yaml:3 | Github Actions |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| gin-vue-admin | web/src/permission.js::beforeEach | web/src/permission.js:156 | before every navigation: sign-in redirect and menu loading |
| gin-vue-admin | web/src/utils/request.js::interceptors | web/src/utils/request.js:119 | before every request: base address and token header |
| gin-vue-admin | web/src/utils/request.js::interceptors | web/src/utils/request.js:159 | after every answer: new token, message and 401 |
| github.com/flipped-aurora/gin-vue-admin/server | server/middleware/error.go::GinRecovery | server/initialize/router.go:39 | on every request: panics |
| github.com/flipped-aurora/gin-vue-admin/server | server/middleware/jwt.go::JWTAuth | server/initialize/router.go:68 | on every private route: token |
| github.com/flipped-aurora/gin-vue-admin/server | server/middleware/casbin_rbac.go::CasbinHandler | server/initialize/router.go:68 | on every private route: permission |
| github.com/flipped-aurora/gin-vue-admin/server | server/middleware/operation.go::OperationRecord | server/router/system/sys_user.go:11 | on the groups of routes that change data |

### mcp_tool

| name | module | handler | at |
| --- | --- | --- | --- |
| create_api | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/api_creator.go::ApiCreator.Handle | server/mcp/api_creator.go:37 |
| list_all_apis | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/api_lister.go::ApiLister.Handle | server/mcp/api_lister.go:39 |
| generate_dictionary_options | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/dictionary_generator.go::DictionaryOptionsGenerator.Handle | server/mcp/dictionary_generator.go:41 |
| query_dictionaries | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/dictionary_query.go::DictionaryQuery.Handle | server/mcp/dictionary_query.go:47 |
| gva_analyze | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/gva_analyze.go::GVAAnalyzer.Handle | server/mcp/gva_analyze.go:76 |
| gva_execute | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/gva_execute.go::GVAExecutor.Handle | server/mcp/gva_execute.go:57 |
| gva_review | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/gva_review.go::GVAReviewer.Handle | server/mcp/gva_review.go:37 |
| create_menu | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/menu_creator.go::MenuCreator.Handle | server/mcp/menu_creator.go:56 |
| list_all_menus | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/menu_lister.go::MenuLister.Handle | server/mcp/menu_lister.go:25 |
| requirement_analyzer | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/requirement_analyzer.go::RequirementAnalyzer.Handle | server/mcp/requirement_analyzer.go:30 |
| assign_api_to_role | github.com/flipped-aurora/gin-vue-admin/server | server/mcp/role_api_assigner.go::RoleAPIAssigner.Handle | server/mcp/role_api_assigner.go:32 |

### test

| module | at | runner |
| --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | server/mcp/client/client_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/mcp/path_normalization_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/plugin/auto/initialize/router_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/plugin/auto/service/enter_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/service/system/auto_code_package_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/service/system/auto_code_plugin_gorm_template_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/service/system/auto_code_template_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/ast_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/package_enter_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/package_initialize_gorm_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/package_initialize_router_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/package_module_enter_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_enter_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_gen_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_initialize_gorm_business_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_initialize_gorm_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_initialize_router_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/ast/plugin_initialize_v2_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/human_duration_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/json_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/timer/timed_task_test.go | go test |
| github.com/flipped-aurora/gin-vue-admin/server | server/utils/validator_test.go | go test |
| gin-vue-admin | web/src/utils/doc.test.js:6 | node:test |

## 10. Routes and their callers

| module | method | path | from | caller | handler | built_at | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getApiList | gin-vue-admin | web/src/api/api.js:17 | server/api/v1/system/sys_api.go::SystemApiApi.GetApiList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/createApi | gin-vue-admin | web/src/api/api.js:33 | server/api/v1/system/sys_api.go::SystemApiApi.CreateApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getApiById | gin-vue-admin | web/src/api/api.js:49 | server/api/v1/system/sys_api.go::SystemApiApi.GetApiById |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/updateApi | gin-vue-admin | web/src/api/api.js:65 | server/api/v1/system/sys_api.go::SystemApiApi.UpdateApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getAllApis | gin-vue-admin | web/src/api/api.js:96 | server/api/v1/system/sys_api.go::SystemApiApi.GetAllApis |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/deleteApi | gin-vue-admin | web/src/api/api.js:112 | server/api/v1/system/sys_api.go::SystemApiApi.DeleteApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /api/deleteApisByIds | gin-vue-admin | web/src/api/api.js:128 | server/api/v1/system/sys_api.go::SystemApiApi.DeleteApisByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/freshCasbin | gin-vue-admin | web/src/api/api.js:143 | server/api/v1/system/sys_api.go::SystemApiApi.FreshCasbin |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/syncApi | gin-vue-admin | web/src/api/api.js:150 | server/api/v1/system/sys_api.go::SystemApiApi.SyncApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/getApiGroups | gin-vue-admin | web/src/api/api.js:157 | server/api/v1/system/sys_api.go::SystemApiApi.GetApiGroups |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/ignoreApi | gin-vue-admin | web/src/api/api.js:164 | server/api/v1/system/sys_api.go::SystemApiApi.IgnoreApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/enterSyncApi | gin-vue-admin | web/src/api/api.js:172 | server/api/v1/system/sys_api.go::SystemApiApi.EnterSyncApi |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /api/getApiRoles | gin-vue-admin | web/src/api/api.js:186 | server/api/v1/system/sys_api.go::SystemApiApi.GetApiRoles |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/setApiRoles | gin-vue-admin | web/src/api/api.js:202 | server/api/v1/system/sys_api.go::SystemApiApi.SetApiRoles |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /attachmentCategory/getCategoryList | gin-vue-admin | web/src/api/attachmentCategory.js:5 | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.GetCategoryList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /attachmentCategory/addCategory | gin-vue-admin | web/src/api/attachmentCategory.js:13 | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.AddCategory |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /attachmentCategory/deleteCategory | gin-vue-admin | web/src/api/attachmentCategory.js:22 | server/api/v1/example/exa_attachment_category.go::AttachmentCategoryApi.DeleteCategory |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/getAuthorityList | gin-vue-admin | web/src/api/authority.js:5 | server/api/v1/system/sys_authority.go::AuthorityApi.GetAuthorityList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/deleteAuthority | gin-vue-admin | web/src/api/authority.js:20 | server/api/v1/system/sys_authority.go::AuthorityApi.DeleteAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/createAuthority | gin-vue-admin | web/src/api/authority.js:35 | server/api/v1/system/sys_authority.go::AuthorityApi.CreateAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/copyAuthority | gin-vue-admin | web/src/api/authority.js:51 | server/api/v1/system/sys_authority.go::AuthorityApi.CopyAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/setDataAuthority | gin-vue-admin | web/src/api/authority.js:66 | server/api/v1/system/sys_authority.go::AuthorityApi.SetDataAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /authority/updateAuthority | gin-vue-admin | web/src/api/authority.js:81 | server/api/v1/system/sys_authority.go::AuthorityApi.UpdateAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /authority/getUsersByAuthority | gin-vue-admin | web/src/api/authority.js:94 | server/api/v1/system/sys_authority.go::AuthorityApi.GetUsersByAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authority/setRoleUsers | gin-vue-admin | web/src/api/authority.js:109 | server/api/v1/system/sys_authority.go::AuthorityApi.SetRoleUsers |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/getAuthorityBtn | gin-vue-admin | web/src/api/authorityBtn.js:5 | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.GetAuthorityBtn |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/setAuthorityBtn | gin-vue-admin | web/src/api/authorityBtn.js:13 | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.SetAuthorityBtn |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /authorityBtn/canRemoveAuthorityBtn | gin-vue-admin | web/src/api/authorityBtn.js:21 | server/api/v1/system/sys_authority_btn.go::AuthorityBtnApi.CanRemoveAuthorityBtn |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/preview | gin-vue-admin | web/src/api/autoCode.js:88 | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.Preview |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createTemp | gin-vue-admin | web/src/api/autoCode.js:96 | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.Create |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getDB | gin-vue-admin | web/src/api/autoCode.js:104 | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetDB |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getTables | gin-vue-admin | web/src/api/autoCode.js:112 | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetTables |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getColumn | gin-vue-admin | web/src/api/autoCode.js:120 | server/api/v1/system/sys_auto_code.go::AutoCodeApi.GetColumn |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getSysHistory | gin-vue-admin | web/src/api/autoCode.js:128 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.GetList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/rollback | gin-vue-admin | web/src/api/autoCode.js:136 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.RollBack |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getMeta | gin-vue-admin | web/src/api/autoCode.js:144 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.First |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delSysHistory | gin-vue-admin | web/src/api/autoCode.js:152 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.Delete |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createPackage | gin-vue-admin | web/src/api/autoCode.js:160 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Create |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/saveAIWorkflowSession | gin-vue-admin | web/src/api/autoCode.js:168 | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.Save |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getAIWorkflowSessionList | gin-vue-admin | web/src/api/autoCode.js:177 | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.GetList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getAIWorkflowSessionDetail | gin-vue-admin | web/src/api/autoCode.js:186 | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.GetDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/deleteAIWorkflowSession | gin-vue-admin | web/src/api/autoCode.js:195 | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.Delete |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/dumpAIWorkflowMarkdown | gin-vue-admin | web/src/api/autoCode.js:204 | server/api/v1/system/ai_workflow_session.go::AIWorkflowSessionApi.DumpMarkdown |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getPackage | gin-vue-admin | web/src/api/autoCode.js:212 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.All |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delPackage | gin-vue-admin | web/src/api/autoCode.js:219 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Delete |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getTemplates | gin-vue-admin | web/src/api/autoCode.js:227 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Templates |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/pubPlug | gin-vue-admin | web/src/api/autoCode.js:242 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Packaged |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/llmAuto | gin-vue-admin | web/src/api/autoCode.js:250 | server/api/v1/system/sys_auto_code.go::AutoCodeApi.LLMAuto | web/src/api/autoCode.js:6 |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/llmAuto | gin-vue-admin | web/src/api/autoCode.js:420 | server/api/v1/system/sys_auto_code.go::AutoCodeApi.LLMAuto | web/src/api/autoCode.js:6 | web/src/api/autoCode.js:325 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/llmAutoSSE | gin-vue-admin | web/src/api/autoCode.js:423 | server/api/v1/system/sys_auto_code_sse.go::AutoCodeApi.LLMAutoSSE | web/src/api/autoCode.js:7 | web/src/api/autoCode.js:325 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/addFunc | gin-vue-admin | web/src/api/autoCode.js:493 | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.AddFunc |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initMenu | gin-vue-admin | web/src/api/autoCode.js:501 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitMenu |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initAPI | gin-vue-admin | web/src/api/autoCode.js:509 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitAPI |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/initDictionary | gin-vue-admin | web/src/api/autoCode.js:517 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.InitDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcp | gin-vue-admin | web/src/api/autoCode.js:525 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCP |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStatus | gin-vue-admin | web/src/api/autoCode.js:533 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStatus |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStart | gin-vue-admin | web/src/api/autoCode.js:540 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStart |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpStop | gin-vue-admin | web/src/api/autoCode.js:547 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPStop |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpList | gin-vue-admin | web/src/api/autoCode.js:554 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpTest | gin-vue-admin | web/src/api/autoCode.js:562 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPTest |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /autoCode/getPluginList | gin-vue-admin | web/src/api/autoCode.js:570 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.GetPluginList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/removePlugin | gin-vue-admin | web/src/api/autoCode.js:578 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Remove |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/installPlugin | gin-vue-admin | web/src/view/systemTools/installPlugin/index.vue:5 | server/api/v1/system/auto_code_plugin.go::AutoCodePluginApi.Install |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /fileUploadAndDownload/findFile | gin-vue-admin | web/src/api/breakpoint.js:12 | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.FindFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/breakpointContinue | gin-vue-admin | web/src/api/breakpoint.js:20 | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.BreakpointContinue |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/breakpointContinueFinish | gin-vue-admin | web/src/api/breakpoint.js:30 | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.BreakpointContinueFinish |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/removeChunk | gin-vue-admin | web/src/api/breakpoint.js:38 | server/api/v1/example/exa_breakpoint_continue.go::FileUploadAndDownloadApi.RemoveChunk |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/updateCasbin | gin-vue-admin | web/src/api/casbin.js:12 | server/api/v1/system/sys_casbin.go::CasbinApi.UpdateCasbin |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/getPolicyPathByAuthorityId | gin-vue-admin | web/src/api/casbin.js:28 | server/api/v1/system/sys_casbin.go::CasbinApi.GetPolicyPathByAuthorityId |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /customer/customer | gin-vue-admin | web/src/api/customer.js:12 | server/api/v1/example/exa_customer.go::CustomerApi.CreateExaCustomer |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /customer/customer | gin-vue-admin | web/src/api/customer.js:28 | server/api/v1/example/exa_customer.go::CustomerApi.UpdateExaCustomer |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /customer/customer | gin-vue-admin | web/src/api/customer.js:44 | server/api/v1/example/exa_customer.go::CustomerApi.DeleteExaCustomer |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /customer/customer | gin-vue-admin | web/src/api/customer.js:60 | server/api/v1/example/exa_customer.go::CustomerApi.GetExaCustomer |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /customer/customerList | gin-vue-admin | web/src/api/customer.js:76 | server/api/v1/example/exa_customer.go::CustomerApi.GetExaCustomerList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /email/emailTest | gin-vue-admin | web/src/api/email.js:10 | server/plugin/email/api/sys_email.go::EmailApi.EmailTest |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /email/emailTest | gin-vue-admin | web/src/plugin/email/api/email.js:10 | server/plugin/email/api/sys_email.go::EmailApi.EmailTest |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /email/sendEmail | gin-vue-admin | web/src/plugin/email/api/email.js:25 | server/plugin/email/api/sys_email.go::EmailApi.SendEmail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysExportTemplate/createSysExportTemplate | gin-vue-admin | web/src/api/exportTemplate.js:13 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.CreateSysExportTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysExportTemplate/deleteSysExportTemplate | gin-vue-admin | web/src/api/exportTemplate.js:29 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.DeleteSysExportTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysExportTemplate/deleteSysExportTemplateByIds | gin-vue-admin | web/src/api/exportTemplate.js:45 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.DeleteSysExportTemplateByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysExportTemplate/updateSysExportTemplate | gin-vue-admin | web/src/api/exportTemplate.js:61 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.UpdateSysExportTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/findSysExportTemplate | gin-vue-admin | web/src/api/exportTemplate.js:77 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.FindSysExportTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/getSysExportTemplateList | gin-vue-admin | web/src/api/exportTemplate.js:93 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.GetSysExportTemplateList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportExcel | gin-vue-admin | web/src/api/exportTemplate.js:109 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcel |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportTemplate | gin-vue-admin | web/src/api/exportTemplate.js:124 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/previewSQL | gin-vue-admin | web/src/api/exportTemplate.js:141 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.PreviewSQL |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysExportTemplate/importExcel | gin-vue-admin | web/src/components/exportExcel/importExcel.vue:35 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ImportExcel |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportExcelByToken | gin-vue-admin | web/src/components/exportExcel/exportExcel.vue:79 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcelByToken | server/api/v1/system/sys_export_template.go:276 |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysExportTemplate/exportTemplateByToken | gin-vue-admin | web/src/components/exportExcel/exportTemplate.vue:36 | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplateByToken | server/api/v1/system/sys_export_template.go:365 |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/getFileList | gin-vue-admin | web/src/api/fileUploadAndDownload.js:12 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.GetFileList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/deleteFile | gin-vue-admin | web/src/api/fileUploadAndDownload.js:27 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.DeleteFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/editFileName | gin-vue-admin | web/src/api/fileUploadAndDownload.js:40 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.EditFileName |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/importURL | gin-vue-admin | web/src/api/fileUploadAndDownload.js:53 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.ImportURL |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/api/fileUploadAndDownload.js:63 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/api/fileUploadAndDownload.js:76 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/components/upload/common.vue:4 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/components/upload/cropper.vue:4 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/components/upload/image.vue:4 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/components/selectFile/selectFile.vue:6 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/components/richtext/rich-edit.vue:57 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /fileUploadAndDownload/upload | gin-vue-admin | web/src/view/example/upload/scanUpload.vue:6 | server/api/v1/example/exa_file_upload_download.go::FileUploadAndDownloadApi.UploadFile |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /init/initdb | gin-vue-admin | web/src/api/initdb.js:10 | server/api/v1/system/sys_initdb.go::DBApi.InitDB |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /init/checkdb | gin-vue-admin | web/src/api/initdb.js:24 | server/api/v1/system/sys_initdb.go::DBApi.CheckDB |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /jwt/jsonInBlacklist | gin-vue-admin | web/src/api/jwt.js:11 | server/api/v1/system/sys_jwt_blacklist.go::JwtApi.JsonInBlacklist |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenu | gin-vue-admin | web/src/api/menu.js:8 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenu |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuList | gin-vue-admin | web/src/api/menu.js:22 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/addBaseMenu | gin-vue-admin | web/src/api/menu.js:34 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.AddBaseMenu |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getBaseMenuTree | gin-vue-admin | web/src/api/menu.js:46 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetBaseMenuTree |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/addMenuAuthority | gin-vue-admin | web/src/api/menu.js:57 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.AddMenuAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuAuthority | gin-vue-admin | web/src/api/menu.js:69 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/deleteBaseMenu | gin-vue-admin | web/src/api/menu.js:81 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.DeleteBaseMenu |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/updateBaseMenu | gin-vue-admin | web/src/api/menu.js:93 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.UpdateBaseMenu |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getBaseMenuById | gin-vue-admin | web/src/api/menu.js:109 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetBaseMenuById |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /menu/getMenuRoles | gin-vue-admin | web/src/api/menu.js:122 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuRoles |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/setMenuRoles | gin-vue-admin | web/src/api/menu.js:137 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.SetMenuRoles |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /skills/getTools | gin-vue-admin | web/src/api/skills.js:5 | server/api/v1/system/sys_skills.go::SkillsApi.GetTools |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getSkillList | gin-vue-admin | web/src/api/skills.js:12 | server/api/v1/system/sys_skills.go::SkillsApi.GetSkillList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getSkillDetail | gin-vue-admin | web/src/api/skills.js:20 | server/api/v1/system/sys_skills.go::SkillsApi.GetSkillDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveSkill | gin-vue-admin | web/src/api/skills.js:28 | server/api/v1/system/sys_skills.go::SkillsApi.SaveSkill |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/deleteSkill | gin-vue-admin | web/src/api/skills.js:36 | server/api/v1/system/sys_skills.go::SkillsApi.DeleteSkill |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createScript | gin-vue-admin | web/src/api/skills.js:44 | server/api/v1/system/sys_skills.go::SkillsApi.CreateScript |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getScript | gin-vue-admin | web/src/api/skills.js:52 | server/api/v1/system/sys_skills.go::SkillsApi.GetScript |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveScript | gin-vue-admin | web/src/api/skills.js:60 | server/api/v1/system/sys_skills.go::SkillsApi.SaveScript |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createResource | gin-vue-admin | web/src/api/skills.js:68 | server/api/v1/system/sys_skills.go::SkillsApi.CreateResource |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getResource | gin-vue-admin | web/src/api/skills.js:76 | server/api/v1/system/sys_skills.go::SkillsApi.GetResource |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveResource | gin-vue-admin | web/src/api/skills.js:84 | server/api/v1/system/sys_skills.go::SkillsApi.SaveResource |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createReference | gin-vue-admin | web/src/api/skills.js:92 | server/api/v1/system/sys_skills.go::SkillsApi.CreateReference |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getReference | gin-vue-admin | web/src/api/skills.js:100 | server/api/v1/system/sys_skills.go::SkillsApi.GetReference |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveReference | gin-vue-admin | web/src/api/skills.js:108 | server/api/v1/system/sys_skills.go::SkillsApi.SaveReference |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/createTemplate | gin-vue-admin | web/src/api/skills.js:116 | server/api/v1/system/sys_skills.go::SkillsApi.CreateTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getTemplate | gin-vue-admin | web/src/api/skills.js:124 | server/api/v1/system/sys_skills.go::SkillsApi.GetTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveTemplate | gin-vue-admin | web/src/api/skills.js:132 | server/api/v1/system/sys_skills.go::SkillsApi.SaveTemplate |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/getGlobalConstraint | gin-vue-admin | web/src/api/skills.js:140 | server/api/v1/system/sys_skills.go::SkillsApi.GetGlobalConstraint |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/saveGlobalConstraint | gin-vue-admin | web/src/api/skills.js:148 | server/api/v1/system/sys_skills.go::SkillsApi.SaveGlobalConstraint |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/packageSkill | gin-vue-admin | web/src/api/skills.js:156 | server/api/v1/system/sys_skills.go::SkillsApi.PackageSkill |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /skills/downloadOnlineSkill | gin-vue-admin | web/src/api/skills.js:165 | server/api/v1/system/sys_skills.go::SkillsApi.DownloadOnlineSkill |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/createApiToken | gin-vue-admin | web/src/api/sysApiToken.js:5 | server/api/v1/system/sys_api_token.go::ApiTokenApi.CreateApiToken |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/getApiTokenList | gin-vue-admin | web/src/api/sysApiToken.js:13 | server/api/v1/system/sys_api_token.go::ApiTokenApi.GetApiTokenList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysApiToken/deleteApiToken | gin-vue-admin | web/src/api/sysApiToken.js:21 | server/api/v1/system/sys_api_token.go::ApiTokenApi.DeleteApiToken |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionary/createSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:12 | server/api/v1/system/sys_dictionary.go::DictionaryApi.CreateSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysDictionary/deleteSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:28 | server/api/v1/system/sys_dictionary.go::DictionaryApi.DeleteSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysDictionary/updateSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:44 | server/api/v1/system/sys_dictionary.go::DictionaryApi.UpdateSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/findSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:60 | server/api/v1/system/sys_dictionary.go::DictionaryApi.FindSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/getSysDictionaryList | gin-vue-admin | web/src/api/sysDictionary.js:76 | server/api/v1/system/sys_dictionary.go::DictionaryApi.GetSysDictionaryList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/exportSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:92 | server/api/v1/system/sys_dictionary.go::DictionaryApi.ExportSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionary/importSysDictionary | gin-vue-admin | web/src/api/sysDictionary.js:108 | server/api/v1/system/sys_dictionary.go::DictionaryApi.ImportSysDictionary |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionaryDetail/createSysDictionaryDetail | gin-vue-admin | web/src/api/sysDictionaryDetail.js:12 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.CreateSysDictionaryDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysDictionaryDetail/deleteSysDictionaryDetail | gin-vue-admin | web/src/api/sysDictionaryDetail.js:28 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.DeleteSysDictionaryDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysDictionaryDetail/updateSysDictionaryDetail | gin-vue-admin | web/src/api/sysDictionaryDetail.js:44 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.UpdateSysDictionaryDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/findSysDictionaryDetail | gin-vue-admin | web/src/api/sysDictionaryDetail.js:60 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.FindSysDictionaryDetail |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getSysDictionaryDetailList | gin-vue-admin | web/src/api/sysDictionaryDetail.js:76 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetSysDictionaryDetailList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryTreeList | gin-vue-admin | web/src/api/sysDictionaryDetail.js:92 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryTreeList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryTreeListByType | gin-vue-admin | web/src/api/sysDictionaryDetail.js:108 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryTreeListByType |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryDetailsByParent | gin-vue-admin | web/src/api/sysDictionaryDetail.js:125 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryDetailsByParent |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionaryDetail/getDictionaryPath | gin-vue-admin | web/src/api/sysDictionaryDetail.js:141 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.GetDictionaryPath |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysLoginLog/deleteLoginLog | gin-vue-admin | web/src/api/sysLoginLog.js:5 | server/api/v1/system/sys_login_log.go::LoginLogApi.DeleteLoginLog |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysLoginLog/deleteLoginLogByIds | gin-vue-admin | web/src/api/sysLoginLog.js:13 | server/api/v1/system/sys_login_log.go::LoginLogApi.DeleteLoginLogByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysLoginLog/getLoginLogList | gin-vue-admin | web/src/api/sysLoginLog.js:21 | server/api/v1/system/sys_login_log.go::LoginLogApi.GetLoginLogList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysLoginLog/findLoginLog | gin-vue-admin | web/src/api/sysLoginLog.js:29 | server/api/v1/system/sys_login_log.go::LoginLogApi.FindLoginLog |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysOperationRecord/deleteSysOperationRecord | gin-vue-admin | web/src/api/sysOperationRecord.js:12 | server/api/v1/system/sys_operation_record.go::OperationRecordApi.DeleteSysOperationRecord |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysOperationRecord/deleteSysOperationRecordByIds | gin-vue-admin | web/src/api/sysOperationRecord.js:28 | server/api/v1/system/sys_operation_record.go::OperationRecordApi.DeleteSysOperationRecordByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysOperationRecord/getSysOperationRecordList | gin-vue-admin | web/src/api/sysOperationRecord.js:44 | server/api/v1/system/sys_operation_record.go::OperationRecordApi.GetSysOperationRecordList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysParams/createSysParams | gin-vue-admin | web/src/api/sysParams.js:12 | server/api/v1/system/sys_params.go::SysParamsApi.CreateSysParams |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysParams/deleteSysParams | gin-vue-admin | web/src/api/sysParams.js:28 | server/api/v1/system/sys_params.go::SysParamsApi.DeleteSysParams |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysParams/deleteSysParamsByIds | gin-vue-admin | web/src/api/sysParams.js:44 | server/api/v1/system/sys_params.go::SysParamsApi.DeleteSysParamsByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysParams/updateSysParams | gin-vue-admin | web/src/api/sysParams.js:60 | server/api/v1/system/sys_params.go::SysParamsApi.UpdateSysParams |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/findSysParams | gin-vue-admin | web/src/api/sysParams.js:76 | server/api/v1/system/sys_params.go::SysParamsApi.FindSysParams |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/getSysParamsList | gin-vue-admin | web/src/api/sysParams.js:92 | server/api/v1/system/sys_params.go::SysParamsApi.GetSysParamsList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysParams/getSysParam | gin-vue-admin | web/src/api/sysParams.js:107 | server/api/v1/system/sys_params.go::SysParamsApi.GetSysParam |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysError/createSysError | gin-vue-admin | web/src/api/system/sysError.js:12 | server/api/v1/system/sys_error.go::SysErrorApi.CreateSysError |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysError/deleteSysError | gin-vue-admin | web/src/api/system/sysError.js:28 | server/api/v1/system/sys_error.go::SysErrorApi.DeleteSysError |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysError/deleteSysErrorByIds | gin-vue-admin | web/src/api/system/sysError.js:44 | server/api/v1/system/sys_error.go::SysErrorApi.DeleteSysErrorByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /sysError/updateSysError | gin-vue-admin | web/src/api/system/sysError.js:60 | server/api/v1/system/sys_error.go::SysErrorApi.UpdateSysError |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/findSysError | gin-vue-admin | web/src/api/system/sysError.js:76 | server/api/v1/system/sys_error.go::SysErrorApi.FindSysError |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/getSysErrorList | gin-vue-admin | web/src/api/system/sysError.js:92 | server/api/v1/system/sys_error.go::SysErrorApi.GetSysErrorList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysError/getSysErrorSolution | gin-vue-admin | web/src/api/system/sysError.js:122 | server/api/v1/system/sys_error.go::SysErrorApi.GetSysErrorSolution |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/getSystemConfig | gin-vue-admin | web/src/api/system.js:10 | server/api/v1/system/sys_system.go::SystemApi.GetSystemConfig |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/setSystemConfig | gin-vue-admin | web/src/api/system.js:24 | server/api/v1/system/sys_system.go::SystemApi.SetSystemConfig |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/getServerInfo | gin-vue-admin | web/src/api/system.js:38 | server/api/v1/system/sys_system.go::SystemApi.GetServerInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /system/reloadSystem | gin-vue-admin | web/src/api/system.js:51 | server/api/v1/system/sys_system.go::SystemApi.ReloadSystem |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /base/login | gin-vue-admin | web/src/api/user.js:8 | server/api/v1/system/sys_user.go::BaseApi.Login |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /base/captcha | gin-vue-admin | web/src/api/user.js:20 | server/api/v1/system/sys_captcha.go::BaseApi.Captcha |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/admin_register | gin-vue-admin | web/src/api/user.js:31 | server/api/v1/system/sys_user.go::BaseApi.Register |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/changePassword | gin-vue-admin | web/src/api/user.js:43 | server/api/v1/system/sys_user.go::BaseApi.ChangePassword |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/getUserList | gin-vue-admin | web/src/api/user.js:59 | server/api/v1/system/sys_user.go::BaseApi.GetUserList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/setUserAuthority | gin-vue-admin | web/src/api/user.js:75 | server/api/v1/system/sys_user.go::BaseApi.SetUserAuthority |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /user/deleteUser | gin-vue-admin | web/src/api/user.js:91 | server/api/v1/system/sys_user.go::BaseApi.DeleteUser |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setUserInfo | gin-vue-admin | web/src/api/user.js:107 | server/api/v1/system/sys_user.go::BaseApi.SetUserInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setSelfInfo | gin-vue-admin | web/src/api/user.js:123 | server/api/v1/system/sys_user.go::BaseApi.SetSelfInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /user/setSelfSetting | gin-vue-admin | web/src/api/user.js:139 | server/api/v1/system/sys_user.go::BaseApi.SetSelfSetting |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/setUserAuthorities | gin-vue-admin | web/src/api/user.js:155 | server/api/v1/system/sys_user.go::BaseApi.SetUserAuthorities |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /user/getUserInfo | gin-vue-admin | web/src/api/user.js:170 | server/api/v1/system/sys_user.go::BaseApi.GetUserInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /user/resetPassword | gin-vue-admin | web/src/api/user.js:177 | server/api/v1/system/sys_user.go::BaseApi.ResetPassword |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysVersion/deleteSysVersion | gin-vue-admin | web/src/api/version.js:13 | server/api/v1/system/sys_version.go::SysVersionApi.DeleteSysVersion |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /sysVersion/deleteSysVersionByIds | gin-vue-admin | web/src/api/version.js:29 | server/api/v1/system/sys_version.go::SysVersionApi.DeleteSysVersionByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/findSysVersion | gin-vue-admin | web/src/api/version.js:45 | server/api/v1/system/sys_version.go::SysVersionApi.FindSysVersion |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/getSysVersionList | gin-vue-admin | web/src/api/version.js:61 | server/api/v1/system/sys_version.go::SysVersionApi.GetSysVersionList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysVersion/exportVersion | gin-vue-admin | web/src/api/version.js:77 | server/api/v1/system/sys_version.go::SysVersionApi.ExportVersion |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysVersion/downloadVersionJson | gin-vue-admin | web/src/api/version.js:93 | server/api/v1/system/sys_version.go::SysVersionApi.DownloadVersionJson |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysVersion/importVersion | gin-vue-admin | web/src/api/version.js:110 | server/api/v1/system/sys_version.go::SysVersionApi.ImportVersion |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /info/createInfo | gin-vue-admin | web/src/plugin/announcement/api/info.js:13 | server/plugin/announcement/api/info.go::info.CreateInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /info/deleteInfo | gin-vue-admin | web/src/plugin/announcement/api/info.js:29 | server/plugin/announcement/api/info.go::info.DeleteInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | DELETE | /info/deleteInfoByIds | gin-vue-admin | web/src/plugin/announcement/api/info.js:45 | server/plugin/announcement/api/info.go::info.DeleteInfoByIds |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | PUT | /info/updateInfo | gin-vue-admin | web/src/plugin/announcement/api/info.js:61 | server/plugin/announcement/api/info.go::info.UpdateInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/findInfo | gin-vue-admin | web/src/plugin/announcement/api/info.js:77 | server/plugin/announcement/api/info.go::info.FindInfo |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/getInfoList | gin-vue-admin | web/src/plugin/announcement/api/info.js:93 | server/plugin/announcement/api/info.go::info.GetInfoList |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /info/getInfoDataSource | gin-vue-admin | web/src/plugin/announcement/api/info.js:107 | server/plugin/announcement/api/info.go::info.GetInfoDataSource |  |  |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/createApi | MCP process | server/mcp/api_creator.go:108 | server/api/v1/system/sys_api.go::SystemApiApi.CreateApi |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getApiList | MCP process | server/mcp/api_creator.go:124 | server/api/v1/system/sys_api.go::SystemApiApi.GetApiList |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /api/getAllApis | MCP process | server/mcp/api_lister.go:57 | server/api/v1/system/sys_api.go::SystemApiApi.GetAllApis |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/mcpRoutes | MCP process | server/mcp/api_lister.go:62 | server/api/v1/system/auto_code_mcp.go::AutoCodeTemplateApi.MCPRoutes |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getPackage | MCP process | server/mcp/autocode_http.go:12 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.All |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/getSysHistory | MCP process | server/mcp/autocode_http.go:20 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.GetList |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createPackage | MCP process | server/mcp/autocode_http.go:31 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Create |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/createTemp | MCP process | server/mcp/autocode_http.go:36 | server/api/v1/system/auto_code_template.go::AutoCodeTemplateApi.Create |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delPackage | MCP process | server/mcp/autocode_http.go:41 | server/api/v1/system/auto_code_package.go::AutoCodePackageApi.Delete |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /autoCode/delSysHistory | MCP process | server/mcp/autocode_http.go:46 | server/api/v1/system/auto_code_history.go::AutoCodeHistoryApi.Delete |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/getSysDictionaryList | MCP process | server/mcp/dictionary_http.go:26 | server/api/v1/system/sys_dictionary.go::DictionaryApi.GetSysDictionaryList |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /sysDictionary/exportSysDictionary | MCP process | server/mcp/dictionary_http.go:53 | server/api/v1/system/sys_dictionary.go::DictionaryApi.ExportSysDictionary |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionary/createSysDictionary | MCP process | server/mcp/dictionary_http.go:62 | server/api/v1/system/sys_dictionary.go::DictionaryApi.CreateSysDictionary |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /sysDictionaryDetail/createSysDictionaryDetail | MCP process | server/mcp/dictionary_http.go:67 | server/api/v1/system/sys_dictionary_detail.go::DictionaryDetailApi.CreateSysDictionaryDetail |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/addBaseMenu | MCP process | server/mcp/menu_creator.go:200 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.AddBaseMenu |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuList | MCP process | server/mcp/menu_creator.go:205 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuList |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /menu/getMenuList | MCP process | server/mcp/menu_lister.go:47 | server/api/v1/system/sys_menu.go::AuthorityMenuApi.GetMenuList |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/getPolicyPathByAuthorityId | MCP process | server/mcp/role_api_assigner.go:76 | server/api/v1/system/sys_casbin.go::CasbinApi.GetPolicyPathByAuthorityId |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | POST | /casbin/updateCasbin | MCP process | server/mcp/role_api_assigner.go:86 | server/api/v1/system/sys_casbin.go::CasbinApi.UpdateCasbin |  | server/mcp/http_client.go:120 |
| github.com/flipped-aurora/gin-vue-admin/server | ANY | /mcp | API server process | server/mcp/client/client.go:18 | server/mcp/server.go::NewStreamableHTTPServer | server/mcp/http_client.go:43 |  |
| github.com/flipped-aurora/gin-vue-admin/server | GET | /health | API server process | server/mcp/standalone_manager.go:253 | server/mcp/server.go::NewStreamableHTTPServer | server/mcp/standalone_manager.go:82 |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| mysql | connection of the system database, when system.db-type is mysql or unknown | server/initialize/gorm_mysql.go:41 |
| mysql | CREATE DATABASE at the first-run initialisation | server/service/system/sys_initdb_mysql.go:58 |
| postgresql | connection of the system database, when system.db-type is pgsql | server/initialize/gorm_pgsql.go:37 |
| postgresql | creation of the database at the first-run initialisation | server/service/system/sys_initdb_pgsql.go:63 |
| oracledatabase | connection of the system database, when system.db-type is oracle | server/initialize/gorm_oracle.go:31 |
| microsoft-sql-server | connection of the system database, when system.db-type is mssql | server/initialize/gorm_mssql.go:36 |
| microsoft-sql-server | connection at the first-run initialisation | server/service/system/sys_initdb_mssql.go:61 |
| sqlite | the database file, when system.db-type is sqlite | server/initialize/gorm_sqlite.go:32 |
| sqlite | the database file at the first-run initialisation | server/service/system/sys_initdb_sqlite.go:56 |
| mongodb | connection, when system.use-mongo is true | server/initialize/mongo.go:64 |
| redis | ping at start, when system.use-redis is true | server/initialize/redis.go:31 |
| redis | SET of the active token of a user, when system.use-multipoint is true | server/utils/jwt.go:103 |
| redis | GET of the active token of a user, when system.use-multipoint is true | server/service/system/jwt_black_list.go:38 |
| Qiniu Kodo | upload of a file, when system.oss-type is qiniu | server/utils/upload/qiniu.go:44 |
| Qiniu Kodo | deletion of a file | server/utils/upload/qiniu.go:65 |
| minio | creation of the bucket, when system.oss-type is minio | server/utils/upload/minio_oss.go:41 |
| minio | upload of a file | server/utils/upload/minio_oss.go:91 |
| minio | deletion of a file | server/utils/upload/minio_oss.go:104 |
| aliyun-oss | upload of a file, when system.oss-type is aliyun-oss | server/utils/upload/aliyun_oss.go:34 |
| aliyun-oss | deletion of a file | server/utils/upload/aliyun_oss.go:52 |
| tencent-cos | upload of a file, when system.oss-type is tencent-cos | server/utils/upload/tencent_cos.go:31 |
| tencent-cos | deletion of a file | server/utils/upload/tencent_cos.go:42 |
| aws.s3 | upload of a file, when system.oss-type is aws-s3 | server/utils/upload/aws_s3.go:42 |
| aws.s3 | deletion of a file | server/utils/upload/aws_s3.go:68 |
| cloudflare.r2 | upload of a file through the S3 SDK, when system.oss-type is cloudflare-r2 | server/utils/upload/cloudflare_r2.go:34 |
| cloudflare.r2 | deletion of a file | server/utils/upload/cloudflare_r2.go:52 |
| huawei-obs | upload of a file, when system.oss-type is huawei-obs | server/utils/upload/obs.go:46 |
| huawei-obs | deletion of a file | server/utils/upload/obs.go:64 |
| SMTP server | a message over TLS | server/plugin/email/utils/email.go:83 |
| SMTP server | a message without TLS | server/plugin/email/utils/email.go:85 |
| AI service | POST of a request with a mode to autocode.ai-path, with one answer | server/service/system/auto_code_llm.go:24 |
| AI service | POST of a request with a mode to autocode.ai-path, with a stream of events | server/service/system/auto_code_llm.go:72 |
| Plugin market | POST /api/shopPlugin/downloadSkill | server/service/system/sys_skills.go:402 |
| Plugin market | GET of the archive at the address the market answers | server/service/system/sys_skills.go:437 |
| Plugin market | GET plugin/shopPlugin/getShopPluginList, through the dev server's proxy | web/src/api/plugin/api.js:6 |
| github | GET the commits of the repository, from the browser | web/src/api/github.js:8 |
| github | GET the members of the organisation, from the browser | web/src/api/github.js:16 |
| github | GET the commits of the repository, from the browser | web/src/view/dashboard/components/table.vue:24 |
| Shields.io | the badges of the repository, as images | web/src/view/about/index.vue:23 |
| alibaba-cloud-container-registry-acr | push of the images | .github/workflows/ci.yaml:269 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| system/sys_users | table | server/model/system/sys_user.go:20 | entità | server/service/system/sys_user.go::UserService.Register, server/service/system/sys_user.go::UserService.ChangePassword, server/service/system/sys_user.go::UserService.SetUserAuthority, server/service/system/sys_user.go::UserService.SetUserAuthorities, server/service/system/sys_user.go::UserService.DeleteUser, server/service/system/sys_user.go::UserService.SetUserInfo, server/service/system/sys_user.go::UserService.SetSelfInfo, server/service/system/sys_user.go::UserService.SetSelfSetting, server/service/system/sys_user.go::UserService.ResetPassword, server/service/system/sys_authority.go::AuthorityService.SetRoleUsers, server/source/system/user.go::initUser.InitializeData | server/service/system/sys_user.go::UserService.Login, server/service/system/sys_user.go::UserService.GetUserInfoList, server/service/system/sys_user.go::UserService.GetUserInfo, server/service/system/sys_api_token.go::ApiTokenService.CreateApiToken, server/service/system/sys_authority.go::AuthorityService.DeleteAuthority, server/plugin/announcement/service/info.go::info.GetInfoDataSource |
| system/sys_user_authority | join table of users and roles | server/model/system/sys_user_authority.go:4 | entità | server/service/system/sys_user.go::UserService.SetUserAuthorities, server/service/system/sys_user.go::UserService.DeleteUser, server/service/system/sys_authority.go::AuthorityService.SetRoleUsers, server/service/system/sys_authority.go::AuthorityService.DeleteAuthority | server/service/system/sys_user.go::UserService.SetUserAuthority, server/service/system/sys_authority.go::AuthorityService.GetUserIdsByAuthorityId |
| system/sys_authorities | table | server/model/system/sys_authority.go:7 | entità | server/service/system/sys_authority.go::AuthorityService.CreateAuthority, server/service/system/sys_authority.go::AuthorityService.CopyAuthority, server/service/system/sys_authority.go::AuthorityService.UpdateAuthority, server/service/system/sys_authority.go::AuthorityService.DeleteAuthority, server/service/system/sys_authority.go::AuthorityService.SetDataAuthority, server/source/system/authority.go::initAuthority.InitializeData | server/service/system/sys_authority.go::AuthorityService.GetAuthorityInfoList, server/service/system/sys_authority.go::AuthorityService.GetAuthorityInfo, server/service/system/sys_user.go::UserService.SetUserAuthority, server/service/system/sys_menu.go::MenuService.AddBaseMenu |
| system/sys_authority_menus | join table of roles and menus | server/model/system/sys_authority_menu.go:12 | entità | server/service/system/sys_authority.go::AuthorityService.SetMenuAuthority, server/service/system/sys_menu.go::MenuService.SetMenuAuthorities, server/service/system/sys_base_menu.go::BaseMenuService.DeleteBaseMenu | server/service/system/sys_menu.go::MenuService.getMenuTreeMap, server/service/system/sys_menu.go::MenuService.GetMenuAuthority, server/service/system/sys_menu.go::MenuService.GetAuthoritiesByMenuId, server/service/system/sys_user.go::UserService.SetUserAuthority |
| system/sys_authority_btns | table | server/model/system/sys_authority_btn.go:3 | entità | server/service/system/sys_authority_btn.go::AuthorityBtnService.SetAuthorityBtn, server/service/system/sys_authority.go::AuthorityService.CopyAuthority, server/service/system/sys_base_menu.go::BaseMenuService.DeleteBaseMenu | server/service/system/sys_authority_btn.go::AuthorityBtnService.GetAuthorityBtn, server/service/system/sys_authority_btn.go::AuthorityBtnService.CanRemoveAuthorityBtn, server/service/system/sys_menu.go::MenuService.getMenuTreeMap |
| system/casbin_rule | table of the Casbin adapter | server/initialize/ensure_tables.go:61 | entità | server/service/system/sys_casbin.go::CasbinService.UpdateCasbin, server/service/system/sys_casbin.go::CasbinService.UpdateCasbinApi, server/service/system/sys_casbin.go::CasbinService.AddPolicies, server/service/system/sys_casbin.go::CasbinService.RemoveFilteredPolicy, server/service/system/sys_casbin.go::CasbinService.SetApiAuthorities, server/source/system/casbin.go::initCasbin.InitializeData | server/utils/casbin_util.go::GetCasbin, server/service/system/sys_casbin.go::CasbinService.GetPolicyPathByAuthorityId, server/service/system/sys_casbin.go::CasbinService.GetAuthoritiesByApi |
| system/sys_base_menus | table | server/model/system/sys_base_menu.go:7 | entità | server/service/system/sys_menu.go::MenuService.AddBaseMenu, server/service/system/sys_base_menu.go::BaseMenuService.UpdateBaseMenu, server/service/system/sys_base_menu.go::BaseMenuService.DeleteBaseMenu, server/service/system/sys_version.go::SysVersionService.createMenusRecursively, server/service/system/auto_code_template.go::autoCodeTemplate.Create, server/plugin/plugin-tool/utils/check.go::RegisterMenus, server/source/system/menu.go::initMenu.InitializeData | server/service/system/sys_menu.go::MenuService.getMenuTreeMap, server/service/system/sys_menu.go::MenuService.GetMenuAuthority, server/service/system/sys_base_menu.go::BaseMenuService.GetBaseMenuById, server/service/system/sys_version.go::SysVersionService.GetMenusByIds, server/service/system/auto_code_plugin.go::autoCodePlugin.InitMenu |
| system/sys_base_menu_parameters | table | server/model/system/sys_base_menu.go:33 | entità | server/service/system/sys_base_menu.go::BaseMenuService.UpdateBaseMenu, server/service/system/sys_base_menu.go::BaseMenuService.DeleteBaseMenu, server/service/system/sys_version.go::SysVersionService.createMenusRecursively | server/service/system/sys_base_menu.go::BaseMenuService.GetBaseMenuById, server/service/system/sys_menu.go::MenuService.getMenuTreeMap |
| system/sys_base_menu_btns | table | server/model/system/sys_menu_btn.go:5 | entità | server/service/system/sys_base_menu.go::BaseMenuService.UpdateBaseMenu, server/service/system/sys_base_menu.go::BaseMenuService.DeleteBaseMenu, server/service/system/sys_version.go::SysVersionService.createMenusRecursively | server/service/system/sys_base_menu.go::BaseMenuService.GetBaseMenuById |
| system/sys_apis | table | server/model/system/sys_api.go:7 | entità | server/service/system/sys_api.go::ApiService.CreateApi, server/service/system/sys_api.go::ApiService.EnterSyncApi, server/service/system/sys_api.go::ApiService.DeleteApi, server/service/system/sys_api.go::ApiService.UpdateApi, server/service/system/sys_api.go::ApiService.DeleteApisByIds, server/service/system/sys_version.go::SysVersionService.ImportApis, server/service/system/auto_code_template.go::autoCodeTemplate.Create, server/plugin/plugin-tool/utils/check.go::RegisterApis, server/source/system/api.go::initApi.InitializeData | server/service/system/sys_api.go::ApiService.GetApiGroups, server/service/system/sys_api.go::ApiService.SyncApi, server/service/system/sys_api.go::ApiService.GetAPIInfoList, server/service/system/sys_api.go::ApiService.GetAllApis, server/service/system/sys_api.go::ApiService.GetApiById, server/service/system/sys_version.go::SysVersionService.GetApisByIds, server/service/system/auto_code_plugin.go::autoCodePlugin.InitAPI |
| system/sys_ignore_apis | table | server/model/system/sys_api.go:19 | entità | server/service/system/sys_api.go::ApiService.IgnoreApi | server/service/system/sys_api.go::ApiService.SyncApi |
| system/sys_dictionaries | table | server/model/system/sys_dictionary.go:9 | entità | server/service/system/sys_dictionary.go::DictionaryService.CreateSysDictionary, server/service/system/sys_dictionary.go::DictionaryService.DeleteSysDictionary, server/service/system/sys_dictionary.go::DictionaryService.UpdateSysDictionary, server/service/system/sys_dictionary.go::DictionaryService.ImportSysDictionary, server/service/system/sys_version.go::SysVersionService.ImportDictionaries, server/plugin/plugin-tool/utils/check.go::RegisterDictionaries, server/source/system/dictionary.go::initDict.InitializeData | server/service/system/sys_dictionary.go::DictionaryService.GetSysDictionary, server/service/system/sys_dictionary.go::DictionaryService.GetSysDictionaryInfoList, server/service/system/sys_dictionary.go::DictionaryService.ExportSysDictionary, server/service/system/sys_version.go::SysVersionService.GetDictionariesByIds, server/service/system/auto_code_plugin.go::autoCodePlugin.InitDictionary |
| system/sys_dictionary_details | table | server/model/system/sys_dictionary_detail.go:9 | entità | server/service/system/sys_dictionary_detail.go::DictionaryDetailService.CreateSysDictionaryDetail, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.DeleteSysDictionaryDetail, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.UpdateSysDictionaryDetail, server/service/system/sys_dictionary.go::DictionaryService.ImportSysDictionary, server/service/system/sys_dictionary.go::DictionaryService.DeleteSysDictionary, server/plugin/plugin-tool/utils/check.go::RegisterDictionaries | server/service/system/sys_dictionary_detail.go::DictionaryDetailService.GetSysDictionaryDetail, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.GetSysDictionaryDetailInfoList, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.GetDictionaryTreeList, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.GetDictionaryDetailsByParent, server/service/system/sys_dictionary_detail.go::DictionaryDetailService.GetDictionaryPath |
| system/sys_operation_records | table | server/model/system/sys_operation_record.go:11 | entità | server/middleware/operation.go::OperationRecord, server/service/system/sys_operation_record.go::OperationRecordService.DeleteSysOperationRecord, server/service/system/sys_operation_record.go::OperationRecordService.DeleteSysOperationRecordByIds, server/task/clearTable.go::ClearTable | server/service/system/sys_operation_record.go::OperationRecordService.GetSysOperationRecord, server/service/system/sys_operation_record.go::OperationRecordService.GetSysOperationRecordInfoList |
| system/sys_login_logs | table | server/model/system/sys_login_log.go:7 | entità | server/service/system/sys_login_log.go::LoginLogService.CreateLoginLog, server/service/system/sys_login_log.go::LoginLogService.DeleteLoginLog, server/service/system/sys_login_log.go::LoginLogService.DeleteLoginLogByIds | server/service/system/sys_login_log.go::LoginLogService.GetLoginLog, server/service/system/sys_login_log.go::LoginLogService.GetLoginLogInfoList |
| system/sys_error | table | server/model/system/sys_error.go:9 | entità | server/service/system/sys_error.go::SysErrorService.CreateSysError, server/service/system/sys_error.go::SysErrorService.DeleteSysError, server/service/system/sys_error.go::SysErrorService.DeleteSysErrorByIds, server/service/system/sys_error.go::SysErrorService.UpdateSysError, server/service/system/sys_error.go::SysErrorService.GetSysErrorSolution | server/service/system/sys_error.go::SysErrorService.GetSysError, server/service/system/sys_error.go::SysErrorService.GetSysErrorInfoList, server/service/system/sys_error.go::SysErrorService.GetSysErrorSolution |
| system/sys_params | table | server/model/system/sys_params.go:9 | entità | server/service/system/sys_params.go::SysParamsService.CreateSysParams, server/service/system/sys_params.go::SysParamsService.DeleteSysParams, server/service/system/sys_params.go::SysParamsService.DeleteSysParamsByIds, server/service/system/sys_params.go::SysParamsService.UpdateSysParams | server/service/system/sys_params.go::SysParamsService.GetSysParams, server/service/system/sys_params.go::SysParamsService.GetSysParamsInfoList, server/service/system/sys_params.go::SysParamsService.GetSysParam |
| system/sys_api_tokens | table | server/model/system/sys_api_token.go:8 | entità | server/service/system/sys_api_token.go::ApiTokenService.CreateApiToken, server/service/system/sys_api_token.go::ApiTokenService.DeleteApiToken | server/service/system/sys_api_token.go::ApiTokenService.GetApiTokenList, server/service/system/sys_api_token.go::ApiTokenService.DeleteApiToken |
| system/jwt_blacklists | table | server/model/system/sys_jwt_blacklist.go:7 | entità | server/service/system/jwt_black_list.go::JwtService.JsonInBlacklist, server/task/clearTable.go::ClearTable | server/service/system/jwt_black_list.go::LoadAll |
| system/sys_export_templates | table, with sys_export_template_join and sys_export_template_condition | server/model/system/sys_export_template.go:9, server/model/system/sys_export_template.go:24, server/model/system/sys_export_template.go:36 | entità | server/service/system/sys_export_template.go::SysExportTemplateService.CreateSysExportTemplate, server/service/system/sys_export_template.go::SysExportTemplateService.DeleteSysExportTemplate, server/service/system/sys_export_template.go::SysExportTemplateService.DeleteSysExportTemplateByIds, server/service/system/sys_export_template.go::SysExportTemplateService.UpdateSysExportTemplate, server/service/system/auto_code_history.go::autoCodeHistory.RollBack, server/source/system/excel_template.go::initExcelTemplate.InitializeData | server/service/system/sys_export_template.go::SysExportTemplateService.GetSysExportTemplate, server/service/system/sys_export_template.go::SysExportTemplateService.GetSysExportTemplateInfoList, server/service/system/sys_export_template.go::SysExportTemplateService.ExportExcel, server/service/system/sys_export_template.go::SysExportTemplateService.ExportTemplate, server/service/system/sys_export_template.go::SysExportTemplateService.ImportExcel, server/service/system/sys_export_template.go::SysExportTemplateService.PreviewSQL |
| system/sys_versions | table | server/model/system/sys_version.go:9 | entità | server/service/system/sys_version.go::SysVersionService.CreateSysVersion, server/service/system/sys_version.go::SysVersionService.DeleteSysVersion, server/service/system/sys_version.go::SysVersionService.DeleteSysVersionByIds | server/service/system/sys_version.go::SysVersionService.GetSysVersion, server/service/system/sys_version.go::SysVersionService.GetSysVersionInfoList |
| system/sys_auto_code_histories | table | server/model/system/sys_auto_code_history.go:13, server/plugin/auto/model/sys_auto_code_history.go:14 | entità | server/service/system/auto_code_history.go::autoCodeHistory.Create, server/service/system/auto_code_history.go::autoCodeHistory.RollBack, server/service/system/auto_code_history.go::autoCodeHistory.Delete | server/service/system/auto_code_history.go::autoCodeHistory.First, server/service/system/auto_code_history.go::autoCodeHistory.Repeat, server/service/system/auto_code_history.go::autoCodeHistory.GetList, server/service/system/auto_code_history.go::autoCodeHistory.RollBack |
| system/sys_auto_code_packages | table | server/model/system/sys_auto_code_package.go:7, server/plugin/auto/model/sys_auto_code_package.go:5 | entità | server/service/system/auto_code_package.go::autoCodePackage.Create, server/service/system/auto_code_package.go::autoCodePackage.Delete, server/service/system/auto_code_package.go::autoCodePackage.DeleteByNames, server/service/system/auto_code_package.go::autoCodePackage.All | server/service/system/auto_code_package.go::autoCodePackage.All, server/service/system/auto_code_template.go::autoCodeTemplate.Create, server/service/system/auto_code_template.go::autoCodeTemplate.Preview, server/service/system/auto_code_template.go::autoCodeTemplate.AddFunc |
| system/sys_ai_workflow_sessions | table | server/model/system/sys_ai_workflow_session.go:20, server/plugin/auto/model/sys_ai_workflow_session.go:20 | entità | server/service/system/ai_workflow_session.go::aiWorkflowSession.Save, server/service/system/ai_workflow_session.go::aiWorkflowSession.Delete | server/service/system/ai_workflow_session.go::aiWorkflowSession.GetList, server/service/system/ai_workflow_session.go::aiWorkflowSession.GetDetail |
| system/exa_customers | table | server/model/example/exa_customer.go:8 | entità | server/service/example/exa_customer.go::CustomerService.CreateExaCustomer, server/service/example/exa_customer.go::CustomerService.UpdateExaCustomer, server/service/example/exa_customer.go::CustomerService.DeleteExaCustomer | server/service/example/exa_customer.go::CustomerService.GetExaCustomer, server/service/example/exa_customer.go::CustomerService.GetCustomerInfoList |
| system/exa_file_upload_and_downloads | table | server/model/example/exa_file_upload_download.go:7 | entità | server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.Upload, server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.DeleteFile, server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.EditFileName, server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.ImportURL | server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.FindFile, server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.GetFileRecordInfoList, server/service/example/exa_file_upload_download.go::FileUploadAndDownloadService.UploadFile |
| system/exa_attachment_category | table | server/model/example/exa_attachment_category.go:7 | entità | server/service/example/exa_attachment_category.go::AttachmentCategoryService.AddCategory, server/service/example/exa_attachment_category.go::AttachmentCategoryService.DeleteCategory | server/service/example/exa_attachment_category.go::AttachmentCategoryService.GetCategoryList |
| system/exa_files | table | server/model/example/exa_breakpoint_continue.go:8 | entità | server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.FindOrCreateFile, server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.DeleteFileChunk | server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.FindOrCreateFile, server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.DeleteFileChunk |
| system/exa_file_chunks | table | server/model/example/exa_breakpoint_continue.go:19 | entità | server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.CreateFileChunk, server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.DeleteFileChunk | server/service/example/exa_breakpoint_continue.go::FileUploadAndDownloadService.FindOrCreateFile |
| system/gva_announcements_info | table | server/plugin/announcement/model/info.go:9 | entità | server/plugin/announcement/service/info.go::info.CreateInfo, server/plugin/announcement/service/info.go::info.UpdateInfo, server/plugin/announcement/service/info.go::info.DeleteInfo, server/plugin/announcement/service/info.go::info.DeleteInfoByIds | server/plugin/announcement/service/info.go::info.GetInfo, server/plugin/announcement/service/info.go::info.GetInfoInfoList |
| redis/active token by user name | redis key, the user name | server/utils/jwt.go:96 | entità | server/utils/jwt.go::SetRedisJWT | server/service/system/jwt_black_list.go::JwtService.GetRedisJWT |
| memory/revoked tokens | local cache of the process | server/global/global.go:40 | altro | server/service/system/jwt_black_list.go::JwtService.JsonInBlacklist, server/service/system/jwt_black_list.go::LoadAll | server/middleware/jwt.go::isBlacklist |
| memory/captcha attempts by address | local cache of the process | server/global/global.go:40 | altro | server/api/v1/system/sys_user.go::BaseApi.Login, server/api/v1/system/sys_captcha.go::BaseApi.Captcha | server/api/v1/system/sys_user.go::BaseApi.Login, server/api/v1/system/sys_captcha.go::BaseApi.Captcha |
| memory/export links | maps of the process | server/api/v1/system/sys_export_template.go:23 | altro | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcel, server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplate, server/api/v1/system/sys_export_template.go::cleanupExpiredTokens | server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportExcelByToken, server/api/v1/system/sys_export_template.go::SysExportTemplateApi.ExportTemplateByToken |
| disk/configuration file | YAML file | server/config.yaml, server/config.docker.yaml | filesystem | server/service/system/sys_system.go::SystemConfigService.SetSystemConfig, server/service/system/sys_initdb_mysql.go::MysqlInitHandler.WriteConfig, server/service/system/sys_initdb_pgsql.go::PgsqlInitHandler.WriteConfig, server/service/system/sys_initdb_sqlite.go::SqliteInitHandler.WriteConfig, server/service/system/sys_initdb_mssql.go::MssqlInitHandler.WriteConfig | server/core/viper.go::Viper, server/initialize/reload.go::Reload |
| disk/uploads/file | folder of uploaded files | server/config.yaml:187 | filesystem | server/utils/upload/local.go::Local.UploadFile, server/utils/upload/local.go::Local.DeleteFile | server/initialize/router.go:54 |
| disk/breakpointDir and fileDir | folders of chunks and of joined files | server/utils/breakpoint_continue.go:16, server/utils/breakpoint_continue.go:17 | filesystem | server/utils/breakpoint_continue.go::BreakPointContinue, server/utils/breakpoint_continue.go::MakeFile, server/utils/breakpoint_continue.go::RemoveChunk | server/utils/breakpoint_continue.go::MakeFile |
| disk/log | folder of log files | server/config.yaml:14 | filesystem | server/core/internal/cutter.go::Cutter.Write |  |
| disk/project source | the Go and Vue source of the project | server/config/auto_code.go:8 | filesystem | server/service/system/auto_code_template.go::autoCodeTemplate.Create, server/service/system/auto_code_template.go::autoCodeTemplate.AddFunc, server/service/system/auto_code_package.go::autoCodePackage.Create, server/service/system/auto_code_history.go::autoCodeHistory.RollBack, server/service/system/auto_code_plugin.go::autoCodePlugin.Install, server/service/system/auto_code_plugin.go::autoCodePlugin.Remove, server/service/system/auto_code_plugin.go::autoCodePlugin.InitMenu, server/service/system/auto_code_plugin.go::autoCodePlugin.InitAPI, server/service/system/auto_code_plugin.go::autoCodePlugin.InitDictionary, server/service/system/auto_code_plugin.go::autoCodePlugin.PubPlug, server/service/system/auto_code_mcp.go::autoCodeTemplate.CreateMcp | server/service/system/auto_code_package.go::autoCodePackage.All, server/service/system/auto_code_template.go::autoCodeTemplate.generate |
| disk/AI tool folders | skills and rules of the AI coding tools | server/service/system/sys_skills.go:31 | filesystem | server/service/system/sys_skills.go::SkillsService.Save, server/service/system/sys_skills.go::SkillsService.Delete, server/service/system/sys_skills.go::SkillsService.SaveGlobalConstraint, server/service/system/sys_skills.go::SkillsService.DownloadOnlineSkill | server/service/system/sys_skills.go::SkillsService.List, server/service/system/sys_skills.go::SkillsService.Detail, server/service/system/sys_skills.go::SkillsService.Package |
| disk/ai-workflow-docs | folder of Markdown documents | server/service/system/ai_workflow_markdown.go:20 | filesystem | server/service/system/ai_workflow_markdown.go::aiWorkflowSession.DumpMarkdown |  |
| disk/.tmp/mcp | program, log and record of the MCP process | server/mcp/standalone_manager.go:21 | filesystem | server/mcp/standalone_manager.go::StartManagedStandalone, server/mcp/standalone_manager.go::ensureManagedBinary, server/mcp/standalone_manager.go::writeManagedProcessMeta | server/mcp/standalone_manager.go::readManagedProcessMeta |
| browser/token | local storage key token, and the cookie x-token set by the server | web/src/pinia/modules/user.js:23, server/utils/claims.go:28 | entità | web/src/pinia/modules/user.js::setToken, web/src/pinia/modules/user.js::ClearStorage, server/utils/claims.go::SetToken, server/utils/claims.go::ClearToken | web/src/permission.js:159, web/src/utils/request.js:134, server/utils/claims.go::GetToken |
| browser/AI workflow settings | local storage keys gva_ai_workflow_settings and gva_ai_workflow_active_session_ids | web/src/view/systemTools/aiWrokflow/index.vue:1012, web/src/view/systemTools/aiWrokflow/index.vue:1013 | altro | web/src/view/systemTools/aiWrokflow/index.vue:1198, web/src/view/systemTools/aiWrokflow/index.vue:1203 | web/src/view/systemTools/aiWrokflow/index.vue:1101 |
| browser/code generator draft | session storage key autoCode | web/src/view/systemTools/autoCode/index.vue:1561 | altro | web/src/view/systemTools/autoCode/index.vue:1561, web/src/view/systemTools/autoCode/index.vue:1595 | web/src/view/systemTools/autoCode/index.vue:1566 |
| browser/open tabs | session storage keys historys and activeValue | web/src/view/layout/tabs/index.vue:119 | altro | web/src/view/layout/tabs/index.vue:119, web/src/view/layout/tabs/index.vue:198 | web/src/view/layout/tabs/index.vue:342, web/src/view/layout/tabs/index.vue:346 |

## 13. Configuration

| declared_in | key | reads | secret |
| --- | --- | --- | --- |
| server/core/internal/constant.go:4 | GVA_CONFIG | server/core/viper.go:53 |  |
| server/mcp/standalone_manager.go:174 | GVA_MCP_CONFIG | server/cmd/mcp/config.go:56 |  |
|  | GVA_MCP_BIN | server/mcp/standalone_manager.go:306 |  |
| web/.env.development | VITE_CLI_PORT | web/vite.config.js:47, web/src/core/config.js:37, web/src/core/gin-vue-admin.js:21 |  |
| web/.env.development | VITE_SERVER_PORT | web/vite.config.js:53, web/src/core/config.js:33, web/src/core/gin-vue-admin.js:20 |  |
| web/.env.development, web/.env.production | VITE_BASE_API | web/vite.config.js:51, web/src/utils/request.js:129, web/src/utils/format.js:159, web/src/api/autoCode.js:322, web/src/components/exportExcel/importExcel.vue:17 |  |
| web/.env.development, web/.env.production | VITE_BASE_PATH | web/vite.config.js:53 |  |
| web/.env.development, web/.env.production | VITE_FILE_API | web/src/utils/image.js:94 |  |
| web/.env.development | VITE_POSITION | web/vite.config.js:81 |  |
| web/.env.development | VITE_EDITOR | web/vite.config.js:82 |  |
| server/config.yaml:78, server/config.docker.yaml:76, deploy/kubernetes/server/gva-server-configmap.yaml:57 | system.addr | server/core/server.go:33 |  |
| server/config.yaml:79, server/config.docker.yaml:77, deploy/kubernetes/server/gva-server-configmap.yaml:58 | system.db-type | server/initialize/gorm.go:15, server/service/system/sys_auto_code_interface.go:19 |  |
| server/config.yaml:80, deploy/kubernetes/server/gva-server-configmap.yaml:59 | system.oss-type | server/utils/upload/upload.go:21 |  |
| server/config.yaml:81 | system.use-redis | server/core/server.go:15 |  |
| server/config.yaml:82 | system.use-mongo | server/core/server.go:22 |  |
| server/config.yaml:83 | system.use-multipoint | server/core/server.go:17, server/api/v1/system/sys_user.go:118, server/middleware/jwt.go:64 |  |
| server/config.yaml:89 | system.router-prefix | server/initialize/router.go:65, server/middleware/casbin_rbac.go:18, server/plugin/auto/initialize/router.go:15, server/plugin/announcement/initialize/router.go:11 |  |
| server/config.yaml:91 | system.use-strict-auth | server/service/system/sys_casbin.go:33, server/service/system/sys_api.go:243, server/service/system/sys_menu.go:201 |  |
| server/config.yaml:93 | system.disable-auto-migrate | server/initialize/gorm.go:38 |  |
| server/config.yaml:100 | captcha.open-captcha | server/api/v1/system/sys_user.go:42, server/api/v1/system/sys_captcha.go:30 |  |
| server/config.yaml:5, server/config.docker.yaml:5, deploy/kubernetes/server/gva-server-configmap.yaml:18 | jwt.signing-key | server/utils/jwt.go:28, server/service/system/sys_api_token.go:32 | yes |
| server/config.yaml:111 | mysql.password | server/config/gorm_mysql.go:8 | yes |
| server/config.yaml:126 | pgsql.password | server/config/gorm_pgsql.go:10 | yes |
| server/config.yaml:138 | oracle.password | server/config/gorm_oracle.go:14 | yes |
| server/config.yaml:150 | mssql.password | server/config/gorm_mssql.go:9 | yes |
| server/config.yaml:29 | redis.password | server/initialize/redis.go:27 | yes |
| server/config.yaml:54 | mongo.password | server/initialize/mongo.go:60 | yes |
| server/config.yaml:72 | email.secret | server/initialize/plugin_biz_v1.go:29 | yes |
| server/config.yaml:195 | autocode.ai-path | server/service/system/auto_code_llm.go:92, server/service/system/auto_code_llm.go:101 | yes |
| server/config.yaml:204 | qiniu.secret-key | server/utils/upload/qiniu.go:29 | yes |
| server/config.yaml:211 | minio.access-key-secret | server/utils/upload/upload.go:37 | yes |
| server/config.yaml:221 | aliyun-oss.access-key-secret | server/utils/upload/aliyun_oss.go:63 | yes |
| server/config.yaml:231 | tencent-cos.secret-key | server/utils/upload/tencent_cos.go:57 | yes |
| server/config.yaml:243 | aws-s3.secret-key | server/utils/upload/aws_s3.go::newS3Client | yes |
| server/config.yaml:254 | cloudflare-r2.secret-access-key | server/utils/upload/cloudflare_r2.go::CloudflareR2.newR2Client | yes |
| server/config.yaml:262 | hua-wei-obs.secret-key | server/utils/upload/obs.go:16 | yes |
| server/config.yaml:187 | local.store-path | server/initialize/router.go:54, server/utils/upload/local.go:40 |  |
| server/config.yaml:14 | zap.director | server/core/zap.go:16, server/core/internal/zap_core.go:35 |  |
| server/cmd/mcp/config.yaml:5, server/config.yaml:290 | mcp.addr | server/cmd/mcp/main.go:22, server/mcp/http_client.go:30 |  |
| server/cmd/mcp/config.yaml:7 | mcp.upstream_base_url | server/mcp/http_client.go:47 |  |
| server/cmd/mcp/config.yaml:6 | mcp.base_url | server/mcp/http_client.go:25 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | also_in | env | note | whole_system | port | port_in | from_docs | configured_in | shell | runner | scope | evidence | launcher | surface | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, get, -v, -t, -d, ./... | ci | dichiarato | .github/workflows/ci.yaml:67 | go get -v -t -d ./... | Downloads the Go dependencies, tests included. | `{"tools": [{"name": "go 1.26.10", "at": ".github/workflows/ci.yaml:57"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, build, -v, -race | ci | dichiarato | .github/workflows/ci.yaml:76 | go build -v -race | Builds the API server with the race detector; the step is named «Test and Build» and runs no test. | `{"tools": [{"name": "go 1.26.10", "at": ".github/workflows/ci.yaml:57"}]}` | not measured | `[{"root": "server", "argv": ["go", "get", "-v", "-t", "-d", "./..."], "declared_in": ".github/workflows/ci.yaml:67"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, mod, tidy | ci | dichiarato | .github/workflows/ci.yaml:117 | go mod tidy | Aligns and downloads the Go dependencies before a deployment build. | `{"tools": [{"name": "go 1.26.10", "at": ".github/workflows/ci.yaml:112"}]}` | not measured |  | .github/workflows/ci.yaml:226 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, build | ci | dichiarato | .github/workflows/ci.yaml:117 | CGO_ENABLED=0 go build | Builds the static API server that the deployment jobs copy to their host. | `{"env": [{"name": "CGO_ENABLED", "at": ".github/workflows/ci.yaml:117"}], "tools": [{"name": "go 1.26.10", "at": ".github/workflows/ci.yaml:112"}]}` | not measured | `[{"root": "server", "argv": ["go", "mod", "tidy"], "declared_in": ".github/workflows/ci.yaml:117"}]` | .github/workflows/ci.yaml:226 | `{"CGO_ENABLED": "0"}` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gin-vue-admin |  |  | . | npm, install, --global, npm@11.19.1 | ci | dichiarato | .github/workflows/ci.yaml:40 | npm install --global npm@11.19.1 | Installs the npm version the CI builds with. | `{"tools": [{"name": "node 20.19.0", "at": ".github/workflows/ci.yaml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gin-vue-admin |  |  | web | npm, install | ci | dichiarato | .github/workflows/ci.yaml:44 | npm install | Installs the dependencies of the web app. | `{"tools": [{"name": "node 20.19.0", "at": ".github/workflows/ci.yaml:35"}]}` | not measured | `[{"root": ".", "argv": ["npm", "install", "--global", "npm@11.19.1"], "declared_in": ".github/workflows/ci.yaml:40"}]` |  |  | packageManager of web/package.json is pnpm 10.34.8 and no lock file is tracked. |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | web | npm, run, build | ci | dichiarato | .github/workflows/ci.yaml:45 | npm run build | Builds the web app. | `{"tools": [{"name": "node 20.19.0", "at": ".github/workflows/ci.yaml:35"}]}` | not measured | `[{"root": ".", "argv": ["npm", "install", "--global", "npm@11.19.1"], "declared_in": ".github/workflows/ci.yaml:40"}, {"root": "web", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yaml:44"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gin-vue-admin |  |  | web | yarn, install | ci | dichiarato | .github/workflows/ci.yaml:110 | yarn install | Installs the dependencies of the web app before a deployment build. | `{"tools": [{"name": "node 20.19.0", "at": ".github/workflows/ci.yaml:105"}]}` | not measured |  | .github/workflows/ci.yaml:219 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | web | yarn, run, build | ci | dichiarato | .github/workflows/ci.yaml:110 | yarn run build | Builds the web app that the deployment jobs copy to their host. | `{"tools": [{"name": "node 20.19.0", "at": ".github/workflows/ci.yaml:105"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": ".github/workflows/ci.yaml:110"}]` | .github/workflows/ci.yaml:219 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, image, TAGS_OPT="latest" | ci | dichiarato | .github/workflows/ci.yaml:263 | make image TAGS_OPT | Builds the all-in-one image, in a job of the branch stop-stop-stop. | `{"tools": [{"name": "docker", "at": "Makefile:60"}]}` | not measured |  |  |  | The step edits the Makefile with sed just before. | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, images, TAGS_OPT="latest" | ci | dichiarato | .github/workflows/ci.yaml:268 | make images TAGS_OPT | Builds the web, server and source images, in a job of the branch stop-stop-stop. | `{"tools": [{"name": "docker", "at": "Makefile:64"}]}` | not measured | `[{"root": ".", "argv": ["make", "image", "TAGS_OPT=\"latest\""], "declared_in": ".github/workflows/ci.yaml:263"}]` |  |  | The step edits the Dockerfile and the Vite configuration with sed just before. | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  | server/Dockerfile | server | go, mod, tidy | project | dichiarato | server/Dockerfile:10 | go mod tidy | Aligns and downloads the Go dependencies in the image. |  | not measured |  | server/main.go:13 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  | server/Dockerfile | server | go, build, -o, server, . | project | dichiarato | server/Dockerfile:11 | go build -o server . | Builds the API server in the image. |  | not measured | `[{"root": "server", "argv": ["go", "env", "-w", "CGO_ENABLED=0"], "declared_in": "server/Dockerfile:8"}, {"root": "server", "argv": ["go", "mod", "tidy"], "declared_in": "server/Dockerfile:10"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | ./server, -c, config.docker.yaml | project | dichiarato | server/Dockerfile:31 | ./server -c config.docker.yaml | Starts the API server in its image with the configuration of the compose network. | `{"files": [{"name": "server/config.docker.yaml", "at": "server/Dockerfile:25"}, {"name": "server/resource", "at": "server/Dockerfile:24"}], "commands": [{"name": "go build -o server .", "at": "server/Dockerfile:11"}]}` | not measured |  |  |  |  |  | 8888 | server/Dockerfile:30 |  |  |  |  |  |  |  |  |  |
| starts | github.com/flipped-aurora/gin-vue-admin/server |  | deploy/docker/entrypoint.sh | server | go, run, main.go | project | dichiarato | deploy/docker/entrypoint.sh:12 | go run main.go | Starts the API server from its source. | `{"files": [{"name": "server/config.yaml", "at": "server/core/internal/constant.go:5"}]}` | not measured |  |  |  | Without a database in the configuration it starts all the same, and waits for the first-run initialisation; the config path comes from -c, then GVA_CONFIG, then the Gin mode. |  | 8888 | server/config.yaml:78 |  |  |  |  |  |  |  |  |  |
| starts | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, run, . | project | dichiarato | README.md:121 | go run . | Starts the API server from its source, as the README says. | `{"files": [{"name": "server/config.yaml", "at": "server/core/internal/constant.go:5"}]}` | not measured | `[{"root": "server", "argv": ["go", "generate"], "declared_in": "README.md:118"}]` |  |  |  |  | 8888 | server/config.yaml:78 | yes | server/config.yaml:78 |  |  |  |  |  |  |  |
| starts | github.com/flipped-aurora/gin-vue-admin/server |  | deploy/docker/entrypoint.sh | . | ./server | project | dichiarato | deploy/docker/entrypoint.sh:16 | ./server & | Starts the built API server inside the all-in-one image. | `{"commands": [{"name": "make build-server-local", "at": "Makefile:44"}]}` | not measured |  |  |  | It runs in /usr/share/nginx/html of the image, where the build folder was copied. |  | 8888 | server/config.yaml:78 |  |  |  |  |  |  |  |  |  |
| starts | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, run, ./cmd/mcp, -config, ./cmd/mcp/config.yaml | project | dichiarato | server/core/server.go:43 | go run ./cmd/mcp -config ./cmd/mcp/config.yaml | Starts the MCP server, a second program of the module. | `{"files": [{"name": "server/cmd/mcp/config.yaml", "at": "server/cmd/mcp/config.go:67"}], "services": [{"name": "the API server on port 8888", "at": "server/cmd/mcp/config.yaml:7"}]}` | not measured |  |  |  | The words are in the banner the API server prints at start; the MCP page starts the same program by building ./cmd/mcp itself. |  | 8889 | server/cmd/mcp/config.yaml:5 | yes | server/cmd/mcp/config.yaml:5 |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, generate | project | dichiarato | README.md:118 | go generate | Runs the four go:generate lines of main.go, which set the Go proxy and download the dependencies. |  | not measured |  |  |  |  |  |  |  | yes | server/main.go:11 |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  | server/main.go | server | go, mod, download | project | dichiarato | server/main.go:14 | go mod download | Downloads the Go dependencies, as a go:generate line. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  |  | server/plugin/announcement/gen | go, run, gen.go | project | dichiarato | server/plugin/announcement/gen/gen.go:5 | go run gen.go | Generates the typed queries of the announcement plugin, as a go:generate line. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  |  | . | make, doc | project | dichiarato | Makefile:67 | doc: | Generates the Swagger documentation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  | Makefile | server | swag, init | project | dichiarato | Makefile:68 | swag init | Writes docs.go, swagger.json and swagger.yaml from the comments of the handlers. | `{"tools": [{"name": "swag", "at": "README.md:142"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  |  | . | make, build-server-local | project | dichiarato | Makefile:52 | build-server-local: | Builds the API server on this machine. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/flipped-aurora/gin-vue-admin/server |  | Makefile | server | go, mod, tidy | project | dichiarato | Makefile:55 | go mod tidy | Aligns and downloads the Go dependencies, in build-server-local. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  | Makefile | server | go, build, -ldflags, "-B 0x$(shell head -c20 /dev/urandom\|od -An -tx1\|tr -d ' \n') -X main.Version=${TAGS_OPT}", -v | project | dichiarato | Makefile:56 | -X main.Version=${TAGS_OPT} | Builds the API server with a random build id and the version, in build-server-local. | `{"env": [{"name": "TAGS_OPT", "at": "Makefile:17"}]}` | not measured | `[{"root": "server", "argv": ["go", "mod", "tidy"], "declared_in": "Makefile:55"}]` |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  |  | . | make, build-server | project | dichiarato | Makefile:29 | build-server: | Builds the API server in a Go container. | `{"tools": [{"name": "docker", "at": "Makefile:30"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/flipped-aurora/gin-vue-admin/server |  |  | . | make, build-image-server | project | dichiarato | Makefile:37 | build-image-server: | Builds the image of the API server. | `{"tools": [{"name": "docker", "at": "Makefile:38"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/flipped-aurora/gin-vue-admin/server |  |  | server | go, test, ./... | convention | dichiarato | server/go.mod:1 | module github.com/flipped-aurora/gin-vue-admin/server | Runs the Go tests of the module. |  | not measured |  |  |  | server/mcp/client/client_test.go connects to http://localhost:8888/sse, an address the server no longer offers. |  |  |  |  |  |  | go test | unit | server/utils/validator_test.go, server/plugin/auto/initialize/router_test.go |  |  |  |
| debug | github.com/flipped-aurora/gin-vue-admin/server |  |  | server |  | project | dichiarato | gin-vue-admin.code-workspace:28 | "Backend" | Starts the API server under the Go debugger of VS Code. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "go", "request": "launch", "name": "Backend", "program": "${workspaceFolder:backend}/"}` |  |  |
| starts | gin-vue-admin | Admin web app |  | web | node, openDocument.js, &&, vite, --host, --mode, development | project | dichiarato | web/package.json:7 | vite --host --mode development | Starts the dev server of the web app, which serves every screen. | `{"services": [{"name": "the API server", "at": "web/vite.config.js:53"}], "env": [{"name": "VITE_CLI_PORT", "at": "web/vite.config.js:47"}, {"name": "VITE_BASE_API", "at": "web/vite.config.js:51"}, {"name": "VITE_BASE_PATH", "at": "web/vite.config.js:53"}, {"name": "VITE_SERVER_PORT", "at": "web/vite.config.js:53"}], "files": [{"name": "web/.env.development", "at": "web/vite.config.js:16"}], "tools": [{"name": "pnpm 10.34.8", "at": "web/package.json:5"}]}` | not measured | `[{"root": "web", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yaml:44"}]` | web/package.json:8 |  | The scripts dev and serve have the same words. openDocument.js opens the project's site in a browser on Windows and macOS, and Vite opens the app. The port is VITE_CLI_PORT of a file that was not read; the API server's banner says 8080. |  | 8080 | server/core/server.go:45 |  |  | yes |  |  |  |  | web |  |
| starts | gin-vue-admin | Admin web app |  | web | npm, run, serve | project | dichiarato | README.md:134 | npm run serve | Starts the dev server of the web app, as the README says. |  | not measured | `[{"root": "web", "argv": ["npm", "install"], "declared_in": "README.md:131"}]` | web/README.md:12 |  |  |  | 8080 | server/core/server.go:45 | yes | web/package.json:8 |  |  |  |  |  | web |  |
| starts | gin-vue-admin | Admin web app |  | web | vite, preview, --host, --mode, development | project | dichiarato | web/package.json:11 | vite preview --host --mode development | Serves the built web app for a look at it. | `{"commands": [{"name": "vite build --mode production", "at": "web/package.json:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  | web |  |
| starts | gin-vue-admin | Admin web app |  | web | nginx-debug, -g, daemon off; | project | dichiarato | deploy/docker-compose/docker-compose.yaml:27 | 'nginx-debug', '-g', 'daemon off;' | Serves the built web app and the API under /api in the compose container. | `{"services": [{"name": "the API server at 177.7.0.12:8888", "at": "web/.docker-compose/nginx/conf.d/my.conf:20"}]}` | not measured |  |  |  |  |  | 8080 | web/.docker-compose/nginx/conf.d/my.conf:2 |  |  |  |  |  |  |  | web |  |
| starts | gin-vue-admin | Admin web app | deploy/docker/entrypoint.sh | web | yarn, serve | project | dichiarato | deploy/docker/entrypoint.sh:13 | yarn serve | Starts the dev server inside the source image. |  | not measured |  |  |  |  |  | 8080 | server/core/server.go:45 |  |  |  |  |  |  |  | web |  |
| starts | gin-vue-admin | Admin web app | deploy/docker/entrypoint.sh | . | /usr/sbin/nginx | project | dichiarato | deploy/docker/entrypoint.sh:15 | /usr/sbin/nginx | Serves the built web app and the API under /api inside the all-in-one image. |  | not measured |  |  |  |  |  | 80 | web/.docker-compose/nginx/conf.d/nginx.conf:2 |  |  |  |  |  |  |  | web |  |
| builds | gin-vue-admin |  |  | web | vite, build, --mode, production | project | dichiarato | web/package.json:9 | vite build --mode production | Builds the web app into web/dist. | `{"env": [{"name": "VITE_BASE_API", "at": "web/src/utils/request.js:129"}], "files": [{"name": "web/.env.production", "at": "web/vite.config.js:16"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | web | npm, install, increase-memory-limit-fixbug, cross-env, -g, &&, npm, run, fix-memory-limit, &&, node, ./limit, &&, npm, run, build | project | dichiarato | web/package.json:10 | increase-memory-limit-fixbug cross-env -g | Builds the web app after raising Node's memory limit in the installed tools. |  | not measured |  |  |  | limit.js uses __dirname in a package of type module. |  |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | gin-vue-admin |  | web/Dockerfile | web | pnpm, install, --prod | project | dichiarato | web/Dockerfile:15 | pnpm install --prod | Installs the run-time dependencies in the image. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gin-vue-admin |  | web/Dockerfile | web | pnpm, install | project | dichiarato | web/Dockerfile:19 | pnpm install && pnpm run build | Installs the dependencies in the image. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  | web/Dockerfile | web | pnpm, run, build | project | dichiarato | web/Dockerfile:19 | pnpm run build | Builds the web app in the image. |  | not measured | `[{"root": "web", "argv": ["pnpm", "install"], "declared_in": "web/Dockerfile:19"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | . | make, build-web-local | project | dichiarato | Makefile:47 | build-web-local: | Builds the web app on this machine. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | gin-vue-admin |  | Makefile | web | yarn, install | project | dichiarato | Makefile:49 | yarn install | Installs the dependencies of the web app, in build-web-local. |  | not measured | `[{"root": "web", "argv": ["yarn", "config", "set", "registry", "http://mirrors.cloud.tencent.com/npm/"], "declared_in": "Makefile:49"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  | Makefile | web | yarn, build | project | dichiarato | Makefile:49 | yarn build | Builds the web app, in build-web-local. |  | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "Makefile:49"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | . | make, build-web | project | dichiarato | Makefile:25 | build-web: | Builds the web app in a Node container. | `{"tools": [{"name": "docker", "at": "Makefile:26"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | gin-vue-admin |  |  | . | make, build-image-web | project | dichiarato | Makefile:33 | build-image-web: | Builds the image of the web app. | `{"tools": [{"name": "docker", "at": "Makefile:34"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| debug | gin-vue-admin | Admin web app |  | web |  | project | dichiarato | gin-vue-admin.code-workspace:36 | "Frontend" | Starts the dev server under the Node debugger of VS Code. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "name": "Frontend", "runtimeExecutable": "npm", "runtimeArgs": ["run-script", "serve"]}` | web |  |
| starts |  |  |  | deploy/docker-compose | docker, compose, up | convention | dichiarato | deploy/docker-compose/docker-compose.yaml:16 | services: | Starts the web app, the API server, MySQL and Redis together. |  | not measured |  |  |  | The database still has to be initialised through the first-run setup page; the host there is 177.7.0.13. | yes |  |  |  |  |  |  |  |  |  |  | `[{"service": "web", "port": 8080, "port_in": "deploy/docker-compose/docker-compose.yaml:24"}, {"service": "server", "port": 8888, "port_in": "deploy/docker-compose/docker-compose.yaml:39"}, {"service": "mysql", "port": 13306, "port_in": "deploy/docker-compose/docker-compose.yaml:58"}, {"service": "redis", "port": 16379, "port_in": "deploy/docker-compose/docker-compose.yaml:80"}]` |
| starts |  |  |  | . | ./entrypoint.sh | project | dichiarato | deploy/docker/Dockerfile:18 | ./entrypoint.sh | Starts MySQL, Redis, nginx and the API server in the all-in-one image; with the word actions, the sources instead. | `{"commands": [{"name": "make build", "at": "Makefile:59"}]}` | not measured |  |  |  |  | yes | 80 | deploy/docker/Dockerfile:17 |  |  |  |  |  |  |  |  |  |
| prepares |  |  | deploy/docker/entrypoint.sh | . | mysqld, --initialize-insecure, --user=mysql, --datadir=/var/lib/mysql | project | dichiarato | deploy/docker/entrypoint.sh:3 | mysqld --initialize-insecure | Creates the MySQL data folder of the all-in-one image at its first start. |  | not measured |  |  |  | The next lines start MySQL and create the database gva with a password written in the script. | yes |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  | deploy/docker/entrypoint.sh | . | redis-server | project | dichiarato | deploy/docker/entrypoint.sh:10 | redis-server & | Starts Redis in the all-in-one image. |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, build | project | dichiarato | Makefile:21 | build: build-web build-server | Builds both parts in containers and gathers them in the build folder. | `{"tools": [{"name": "docker", "at": "Makefile:22"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, build-local | project | dichiarato | Makefile:41 | build-local: | Builds both parts on this machine and gathers them in the build folder. |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, image | project | dichiarato | Makefile:59 | image: build | Builds the all-in-one image. | `{"tools": [{"name": "docker", "at": "Makefile:60"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  |  | . | make, images | project | dichiarato | Makefile:63 | images: build build-image-web build-image-server | Builds the web, server and all-in-one images. | `{"tools": [{"name": "docker", "at": "Makefile:64"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |
| debug |  |  |  | . |  | project | dichiarato | gin-vue-admin.code-workspace:43 | Both (Backend & Frontend) | Starts the API server and the dev server together under VS Code. |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "compound", "request": "launch", "name": "Both (Backend & Frontend)", "configurations": ["Backend", "Frontend"]}` |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | shell | before | needs | rests_on | note | in_daodan | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/flipped-aurora/gin-vue-admin/server | server | curl, -X, POST, -H, 'Content-Type: application/json', -d, "{\"adminPassword\":\"$ADMIN_PASSWORD\",\"dbType\":\"sqlite\",\"dbName\":\"gva\",\"dbPath\":\".\"}", http://127.0.0.1:8888/init/initdb | proposal | proposto | Creates the database and the administrator, and writes the database into the configuration file. | The database, its tables, the first data and the administrator are created only by this request, which the first-run setup page sends; SQLite needs no other service. | yes | `[{"root": "server", "argv": ["go", "run", "main.go"], "declared_in": "deploy/docker/entrypoint.sh:12"}]` | `{"services": [{"name": "the API server on port 8888, with no database in its configuration", "at": "server/api/v1/system/sys_initdb.go:22"}]}` | server/router/system/sys_initdb.go:12, server/model/system/request/sys_init.go:9, server/service/system/sys_initdb.go:116, server/service/system/sys_initdb_sqlite.go:56, server/config.yaml:78, web/src/api/initdb.js:10 | $ADMIN_PASSWORD is a placeholder of this command, chosen by the person (at least six characters on the page), not a variable the project reads. The same request with dbType mysql, pgsql or mssql and host, port, userName and password prepares those engines. The page http://127.0.0.1:8080/#/init does the same by hand. | not measured |  |  |
| tests | gin-vue-admin | web | node, --test, src/utils/doc.test.js | proposal | proposto | Runs the one test of the web app. | The only test file imports node:test and the package is of type module, so Node's own runner starts it; no script and no CI step does. |  |  |  | web/src/utils/doc.test.js:2, web/package.json:14 |  | not measured | node:test | unit |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GVA_CONFIG | The path of the API server's configuration file, after the -c flag. | no | github.com/flipped-aurora/gin-vue-admin/server | starts | server/core/viper.go:53 | no | server/core/internal/constant.go:5 |  |  |
| GIN_MODE | The mode of Gin, read by the framework: it chooses config.debug.yaml, config.release.yaml or config.test.yaml where one exists. | no | github.com/flipped-aurora/gin-vue-admin/server | starts | server/core/viper.go:59 | no |  |  |  |
| GVA_MCP_CONFIG | The path of the MCP server's configuration file, after the -config flag and before the usual places. | no | github.com/flipped-aurora/gin-vue-admin/server | starts | server/cmd/mcp/config.go:56 | no |  | `[{"where": "script", "at": "server/mcp/standalone_manager.go:174", "how": "reference"}]` |  |
| GVA_MCP_BIN | The MCP program that the page starts instead of building it. | no | github.com/flipped-aurora/gin-vue-admin/server | starts | server/mcp/standalone_manager.go:306 | no |  |  | a ready MCP program started from the page |
| GO111MODULE | Go's module mode, set with go env -w. | no | github.com/flipped-aurora/gin-vue-admin/server | prepares, builds | server/main.go:11 | no |  | `[{"where": "dockerfile", "at": "server/Dockerfile:6", "how": "literal"}, {"where": "script", "at": "Makefile:54", "how": "literal"}, {"where": "script", "at": "server/main.go:11", "how": "literal"}]` |  |
| GOPROXY | The proxy Go downloads modules from, set with go env -w. | no | github.com/flipped-aurora/gin-vue-admin/server | prepares, builds | server/main.go:12 | no |  | `[{"where": "dockerfile", "at": "server/Dockerfile:7", "how": "literal"}, {"where": "script", "at": "Makefile:54", "how": "literal"}, {"where": "script", "at": "server/main.go:12", "how": "literal"}]` |  |
| CGO_ENABLED | Whether Go links C code. | no | github.com/flipped-aurora/gin-vue-admin/server | builds | .github/workflows/ci.yaml:117 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:117", "how": "literal"}, {"where": "dockerfile", "at": "server/Dockerfile:8", "how": "literal"}, {"where": "script", "at": "Makefile:55", "how": "literal"}]` |  |
| TZ | The time zone of the server's image. | no | github.com/flipped-aurora/gin-vue-admin/server | starts | server/Dockerfile:19 | no | server/Dockerfile:17 | `[{"where": "dockerfile", "at": "server/Dockerfile:17", "how": "literal"}]` |  |
| LANG | The language of the all-in-one image. | no |  | starts | deploy/docker/Dockerfile:3 | no | deploy/docker/Dockerfile:3 | `[{"where": "dockerfile", "at": "deploy/docker/Dockerfile:3", "how": "literal"}]` |  |
| VITE_CLI_PORT | The port of the dev server. | no | gin-vue-admin | starts | web/vite.config.js:47 | yes |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` |  |
| VITE_SERVER_PORT | The port of the API server that the dev server forwards to. | no | gin-vue-admin | starts | web/vite.config.js:53 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` | calls to the API server through the dev server |
| VITE_BASE_API | The prefix of the API's addresses in the web app, which the dev server strips. | no | gin-vue-admin | starts, builds | web/src/utils/request.js:129 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}, {"where": "env file", "at": "web/.env.production", "how": "literal"}]` | calls to the API server |
| VITE_BASE_PATH | The scheme and host of the API server that the dev server forwards to. | no | gin-vue-admin | starts | web/vite.config.js:53 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}, {"where": "env file", "at": "web/.env.production", "how": "literal"}]` | calls to the API server through the dev server |
| VITE_FILE_API | The prefix of the addresses of uploaded files. | no | gin-vue-admin | starts, builds | web/src/utils/image.js:94 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}, {"where": "env file", "at": "web/.env.production", "how": "literal"}]` | addresses of uploaded files |
| VITE_POSITION | With the word open, the dev server loads the Vue developer tools. | no | gin-vue-admin | starts | web/vite.config.js:81 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` | Vue developer tools |
| VITE_EDITOR | The editor the Vue developer tools open. | no | gin-vue-admin | starts | web/vite.config.js:82 | no |  | `[{"where": "env file", "at": "web/.env.development", "how": "literal"}]` | opening a component in an editor |
| PNPM_HOME | The folder of pnpm in the image. | no | gin-vue-admin | prepares, builds | web/Dockerfile:7 | no | web/Dockerfile:6 | `[{"where": "dockerfile", "at": "web/Dockerfile:6", "how": "literal"}]` |  |
| TAGS_OPT | The tag of the images and the version written in the program. | no | github.com/flipped-aurora/gin-vue-admin/server | builds, release | Makefile:56 | no | Makefile:17 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:263", "how": "literal"}]` |  |
| PLUGIN | The plugin that make plugin packs. | no |  | release | Makefile:72 | no | Makefile:18 |  |  |
| MYSQL_DATABASE | The database the MySQL container creates. | no |  | starts | deploy/docker-compose/docker-compose.yaml:61 | no | deploy/docker-compose/docker-compose.yaml:61 | `[{"where": "compose", "at": "deploy/docker-compose/docker-compose.yaml:61", "how": "literal"}]` |  |
| MYSQL_USER | The user the MySQL container creates. | no |  | starts | deploy/docker-compose/docker-compose.yaml:62 | no | deploy/docker-compose/docker-compose.yaml:62 | `[{"where": "compose", "at": "deploy/docker-compose/docker-compose.yaml:62", "how": "literal"}]` |  |
| MYSQL_PASSWORD | The password of that user. | yes |  | starts | deploy/docker-compose/docker-compose.yaml:63 | yes | deploy/docker-compose/docker-compose.yaml:63 | `[{"where": "compose", "at": "deploy/docker-compose/docker-compose.yaml:63", "how": "literal"}]` |  |
| GVA_VERSION | The version that the release job writes in the sources. | no |  | release | .github/workflows/ci.yaml:145 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:142", "how": "variable"}]` |  |
| PROD | The text the test deployment replaces in the production variables of the web app. | yes |  | release | .github/workflows/ci.yaml:102 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:96", "how": "secret"}]` |  |
| TESTING | The text the test deployment puts in its place. | yes |  | release | .github/workflows/ci.yaml:102 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:97", "how": "secret"}]` |  |
| KEY | The SSH key of the deployment host. | yes |  | release | .github/workflows/ci.yaml:126 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:120", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:229", "how": "secret"}]` |  |
| HOST | The deployment host. | yes |  | release | .github/workflows/ci.yaml:128 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:121", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:230", "how": "secret"}]` |  |
| USER | The user of the deployment host. | yes |  | release | .github/workflows/ci.yaml:128 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:122", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:231", "how": "secret"}]` |  |
| PROT | The SSH port of the deployment host. | yes |  | release | .github/workflows/ci.yaml:128 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:123", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:232", "how": "secret"}]` |  |
| MKDIRTEST | The folder of the test site on the deployment host. | yes |  | release | .github/workflows/ci.yaml:128 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:124", "how": "secret"}]` |  |
| MKDIR | The folder of the production site on the deployment host. | yes |  | release | .github/workflows/ci.yaml:237 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:233", "how": "secret"}]` |  |
| GITHUB_TOKEN | The token the release job pushes with. | yes |  | release | .github/workflows/ci.yaml:155 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:155", "how": "secret"}]` |  |
| ALIYUN_REGISTRY | The image registry. | yes |  | release | .github/workflows/ci.yaml:256 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:256", "how": "secret"}]` |  |
| ALIYUN_DOCKERHUB_USER | The user of the image registry. | yes |  | release | .github/workflows/ci.yaml:257 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:257", "how": "secret"}]` |  |
| ALIYUN_DOCKERHUB_PASSWORD | The password of the image registry. | yes |  | release | .github/workflows/ci.yaml:258 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:258", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/flipped-aurora/gin-vue-admin/server | Sign in | form | '/login' | The administrator created by the first-run initialisation, with the password given there. | web/src/router/index.js:14 | server/service/system/sys_user.go:55 | `{"from": "seed", "env": [], "at": "server/source/system/user.go:60", "user": "admin"}` | Sign-in, User creation, Role permission assignment, Menu editing, Code generation, File upload, System configuration change | The captcha is asked at every sign-in while captcha.open-captcha of the configuration is 0, as it is in the tracked files; its answer is a picture of digits kept in the server's memory. With a value above 0 it is asked only after that many failures of one address. |
| github.com/flipped-aurora/gin-vue-admin/server | Sign in | form | '/login' | The second user created by the first-run initialisation, with another role and the same password. | web/src/router/index.js:14 | server/service/system/sys_user.go:55 | `{"from": "seed", "env": [], "at": "server/source/system/user.go:70", "user": "a303176530"}` | Sign-in |  |
| github.com/flipped-aurora/gin-vue-admin/server | Sign in | form | '/login' | A user an administrator creates on the user management page; no person registers alone. | web/src/router/index.js:14 | server/service/system/sys_user.go:55 | `{"from": "registration", "env": [], "at": "server/service/system/sys_user.go:36"}` | Sign-in |  |
| github.com/flipped-aurora/gin-vue-admin/server |  | token | utils.GetToken(c) | The header or cookie x-token of every private route: the token of a sign-in, or a long-lived one an administrator issues on the API tokens page. | server/middleware/jwt.go:19 | server/utils/jwt.go:64 | `{"from": "registration", "env": [], "at": "server/service/system/sys_api_token.go:58"}` | MCP tool call |  |
| github.com/flipped-aurora/gin-vue-admin/server |  | token | WithHTTPRequestContext | The token header of the MCP server, which it does not check itself and forwards to the API server. | server/mcp/context.go:15 | server/middleware/jwt.go:33 | `{"from": "registration", "env": [], "at": "server/service/system/sys_api_token.go:58"}` | MCP tool call, MCP tool try-out |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the AI service has no address of its own in the code | its address is autocode.ai-path of the configuration, empty in both tracked files; the message of the code tells the reader to take it from the personal centre of the plugin market, so whose service it is cannot be told |
| MongoDB has no flow beyond the connection | initialize/mongo.go opens a client and its map of indexes is empty; no other file of the server uses the client |
| Redis is drawn only for the single active session | the captcha store on Redis is commented out (api/v1/system/sys_captcha.go:15) and the request limiter (middleware/limit_ip.go) is mounted on no route |
| the middleware that mails an error, the CORS middlewares, the TLS one and the timeout one have no flow | they are defined in server/middleware and no route or group mounts them |
| the routers server/router/system/sys_auto_code.go, sys_auto_code_history.go and sys_skills.go belong to no node | they declare the same routes as server/plugin/auto/router and nothing calls them: the plugin registers the live ones |
| the first-run setup on Oracle has no flow | the setup page offers Oracle and the server's switch has no case for it: it falls back to the Mysql handler |
| the plugin market is reached by the browser only through the dev server's proxy | the request goes to the relative address plugin, which vite.config.js forwards; no nginx configuration of the project has that location |
| the test and production hosts, their paths and the script restart.sh are not in the repository | the CI takes them from its secrets |
| web/public, web/src/assets, web/src/style, web/src/hooks, web/src/directive, web/src/config, web/vitePlugin and the configuration files of web belong to the node Admin web app only | images, styles, helpers and build tooling, no part a person names |
| web/src/qa-licensed-demo.js belongs to no screen | a second entry for a demo of the licensed edition that no file of the project imports |
| aiDoc, the README files, AGENT.MD, the licence and the issue templates belong only to the node of the whole system | documentation and rules for people and AI tools |

### Of the graph

| what | class |
| --- | --- |
| every route is written as one segment ("login") in a function that receives a group; the group's segment ("base") and the functions' calls in initialize/router.go give the whole path, and system.router-prefix of the configuration comes before all of it (empty in the tracked files) | path_from_groups |
| server/router/system/sys_auto_code.go, sys_auto_code_history.go and sys_skills.go declare the same 56 routes as server/plugin/auto/router and are called by nothing: only the plugin's are listed | dead_router |
| plugins are registered through a list filled by init functions (utils/plugin/v2), imported for their side effect in server/plugin/register.go, and only once a database exists: without one the routes of e-mail, announcements, code generation and skills are not there until the first-run initialisation | conditional_registration |
| the pages below /layout are not in the router: the server's menus (seeded in server/source/system/menu.go and by the plugins) name the component, and utils/asyncRouter.js resolves it with import.meta.glob; a menu written at run time adds a page the source does not show | page_from_data |
| the nine pages of plugin/auto wrap the pages of view/systemTools; their menus are added only where no menu of that name exists, and seven of the names differ from the seeded ones only by case, so whether both are there depends on the collation of the database engine | duplicate_page |
| two seeded menus are links to other sites (server/source/system/menu.go:62 and :112) and the parents are folders: no page is listed for them | menu_without_page |
| calls whose route does not exist in the server: POST /api/setAuthApi (web/src/api/api.js:81), POST /autoCode/installPlug (web/src/api/autoCode.js:234), GET /sysError/getSysErrorPublic (web/src/api/system/sysError.js:107); no page imports them | call_without_route |
| five routes have no caller in the repository: GET /health of the API server, GET /swagger/*any, the uploaded files, GET /info/getInfoPublic, GET /sysOperationRecord/findSysOperationRecord | route_without_caller |
| the caller of a route is the line of the wrapper in web/src/api that writes its address; a page calls the wrapper. Ten callers write the address outside a wrapper (uploads, plugin install, Excel import and the two one-time links); the link's address is built by the server and opened by the page | indirect_call |
| web/src/plugin/auto/api re-exports web/src/api/autoCode.js and skills.js: no address is written there | reexport |
| the MCP process and the API server are two programs of one Go module: the edge between them is inside the module and is in routes with from "MCP process" and "API server process" | two_programs_one_module |
| the event bindings of the 120 Vue files (428 lines hold @click or @keyup) are not enumerated as actions; the calls they make are in routes | not_enumerated |
| the models of three tables are declared twice, in server/model/system and in server/plugin/auto/model, with the same table name | duplicate_model |
| the object store and the database engine are chosen at run time by the configuration: of the seven stores and five engines one of each is used | choice_from_configuration |
| the values of web/.env.development and web/.env.production were not read, so the prefix of the web app's addresses and the server's address are known only as names of variables; the port 8080 of the web module is what the banner at server/core/server.go:45 says, not the value of VITE_CLI_PORT | environment_file |
| web/package.json declares Vue CLI and its plugins, which no script uses | unused_dependency |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| gin-vue-admin | no interface has a test that a browser drives | the repository holds no browser test and no tool for one; the one test of the web app calls a function | no_ui_tests |
| gin-vue-admin | the port of vite preview | vite.config.js sets only the port of the dev server | port_not_declared |
|  | the port of redis-server in the all-in-one image | the script starts it with no port; the configuration of the server names 6379 for a Redis of its own | port_not_declared |
| gin-vue-admin | web/.env.development and web/.env.production are tracked files of values: their names were read, their values were not | the first sets the seven VITE names, the second VITE_BASE_API, VITE_FILE_API and VITE_BASE_PATH; both also set ENV, which no code of the project reads and which is not listed | environment_file |
| gin-vue-admin | the script fix-memory-limit | it edits the installed tools to raise Node's memory limit and is called by limit-build | other_kind |
|  | make plugin (Makefile:71), and the release steps of the CI: the sed edits of the sources, the push, the release pull request, the release, the copies over SSH with the restart, the docker login and the docker push | they pack, release or deploy | other_kind |
|  | the script restart.sh that the deployment jobs run on the host, the hosts and their folders | they live on the host and in the secrets of the CI | outside_repository |
| github.com/flipped-aurora/gin-vue-admin/server | the images, the cluster and the ConfigMap names that the Kubernetes manifests expect, and a config.release.yaml or config.debug.yaml | the manifests of deploy/kubernetes name them and no command of the project applies them | outside_repository |
| gin-vue-admin | web/README.md documents npm run test (line 24) and npm run lint (line 30) | package.json has no script of either name, so the documented commands do not exist; an ESLint configuration is there with no command that runs it | not_established |
| github.com/flipped-aurora/gin-vue-admin/server | the first-run initialisation on Oracle | the page offers it (web/src/view/init/index.vue:82) and the server has no case for it: the request would be handled as MySQL | not_established |
| github.com/flipped-aurora/gin-vue-admin/server | which Go tests pass without a running server | nothing was run; server/mcp/client/client_test.go needs an MCP endpoint at localhost:8888/sse and server/utils/ast/ast_test.go a plugin folder that is not in the repository | not_established |
| github.com/flipped-aurora/gin-vue-admin/server | the AI features, the outgoing e-mail and six of the seven object stores | they need an address of an AI service (autocode.ai-path), a mailbox and the keys of Qiniu, Aliyun, Tencent, AWS, Cloudflare or Huawei in the configuration; MinIO and the local folder need no account of others | external_account_required |
| github.com/flipped-aurora/gin-vue-admin/server | server/config.yaml holds credentials of the configuration as text: signing key line 5, e-mail secret 72, MinIO 210 and 211, Aliyun 220 and 221, Tencent 230 and 231, AWS 242 and 243, Cloudflare 253 and 254, Huawei 261 and 262 | the values were not read, so which are real and which are placeholders is not known; the passwords of the databases, Redis and MongoDB and the Qiniu keys are empty there; the first-run initialisation replaces the signing key | secret_in_source |
| github.com/flipped-aurora/gin-vue-admin/server | server/config.docker.yaml holds the same credentials: signing key line 5, e-mail secret 70, MinIO 200 and 201, Aliyun 210 and 211, Tencent 220 and 221, AWS 232 and 233, Cloudflare 243 and 244, Huawei 251 and 252 | the values were not read | secret_in_source |
|  | deploy/kubernetes/server/gva-server-configmap.yaml holds credentials in a ConfigMap: signing key line 18, e-mail secret 47, Aliyun 116 and 117, Tencent 126 and 127 | the values were not read; the manifest is a ConfigMap, not a Secret | secret_in_source |
|  | deploy/docker-compose/docker-compose.yaml writes the MySQL password at line 63 and again in the health check at line 65 | they are literals of the compose file, for a local MySQL | secret_in_source |
|  | deploy/docker/entrypoint.sh writes the password of the MySQL root user at line 6 | the script creates the database with it inside the image | secret_in_source |
| github.com/flipped-aurora/gin-vue-admin/server | server/source/system/user.go writes at line 51 the password the two seeded users get when the initialisation carries none | a fallback in the code; the request always carries one, because the field is required | secret_in_source |
| gin-vue-admin | web/src/view/init/index.vue writes a default administrator's password in its form, at line 167 and in each branch of changeDB | the form is filled with it before the person types | secret_in_source |
|  | README.md writes the password of the project's public demo site at line 60 | documentation of a site of the project, not of a local run | secret_in_source |
