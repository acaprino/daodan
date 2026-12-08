# Paperless-ngx (`paperless-ngx`)

Written by `python tests/references/case_pages.py` from the references in `examples/paperless-ngx/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/paperless-ngx/paperless-ngx |
| commit | c3fa454ffad47388277823f90ea48e1abd17b7a0 |
| licence | GPL-3.0 |
| why | Django back end, Angular front end and a Tailwind mail-template package in one repository; services spread over eleven compose files, settings and AI client packages |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 181 |
| flows | 91 |
| flow steps | 416 |
| modules | 3 |
| entry points | 428 |
| routes joined to callers | 128 |
| external calls | 32 |
| stores | 50 |
| declared commands | 87 |
| proposed commands | 0 |
| environment variables | 238 |
| of which secret | 21 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Paperless-ngx | altro |  |  |  | A self-hosted document management system: it takes in scanned and digital documents, reads their text, files them and makes them searchable. | . | `[{"at": "pyproject.toml:2", "has": "name = \"paperless-ngx\""}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Paperless-ngx | Browser | The Angular single-page application in which people browse, edit and administer their documents. | src-ui | `[{"at": "src-ui/src/main.ts:125", "has": "bootstrapApplication(AppComponent"}]` |  |  |  |  |  |  |
| App frame | schermata |  | Web app | Browser | The sidebar, the top bar with upload, search and user menu, and the tray of running uploads around every page. | src-ui/src/app/components/app-frame, src-ui/src/app/components/file-drop, src-ui/src/app/components/common/upload-status-tray, src-ui/src/app/services/upload-documents.service.ts, src-ui/src/app/services/websocket-status.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:33", "has": "component: AppFrameComponent"}]` |  |  |  |  |  |  |
| Global search box | schermata |  | App frame | Browser | The search box of the top bar that looks through documents, attributes, users, mail objects and workflows. | src-ui/src/app/components/app-frame/global-search | `[{"at": "src-ui/src/app/components/app-frame/global-search/global-search.component.ts:138", "has": "globalSearch("}]` |  |  |  |  |  |  |
| Chat box | schermata |  | Web app | Browser | The chat in which a person asks a language model about one document or all of them. | src-ui/src/app/components/chat, src-ui/src/app/services/chat.service.ts | `[{"at": "src-ui/src/app/components/chat/chat/chat.component.ts:128", "has": "streamChat("}]` |  |  |  |  |  |  |
| My Profile dialog | schermata |  | Web app | Browser | Own name, password, API token, connected accounts and two-factor authentication. | src-ui/src/app/components/common/profile-edit-dialog, src-ui/src/app/services/profile.service.ts | `[{"at": "src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:203", "has": ".update(profile)"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Web app | Browser | The first page: statistics, upload area and chosen saved views. | src-ui/src/app/components/dashboard | `[{"at": "src-ui/src/app/app-routing.module.ts:38", "has": "component: DashboardComponent"}]` |  |  |  |  |  |  |
| Documents | schermata |  | Web app | Browser | The list of documents, also as a saved view, with filters and bulk editing. | src-ui/src/app/components/document-list, src-ui/src/app/services/document-list-view.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:45", "has": "component: DocumentListComponent"}]` |  |  |  |  |  |  |
| Filter editor | schermata |  | Documents | Browser | The bar of filters and of full-text search above the list. | src-ui/src/app/components/document-list/filter-editor | `[{"at": "src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1441", "has": "autocomplete("}]` |  |  |  |  |  |  |
| Bulk editor | schermata |  | Documents | Browser | The bar that changes, merges, rotates, downloads, shares or deletes the selected documents. | src-ui/src/app/components/document-list/bulk-editor | `[{"at": "src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:352", "has": ".bulkEdit("}]` |  |  |  |  |  |  |
| Document details | schermata |  | Web app | Browser | One document: its fields, preview, notes, versions, barcodes, metadata and history. | src-ui/src/app/components/document-detail, src-ui/src/app/components/document-notes, src-ui/src/app/components/document-asn | `[{"at": "src-ui/src/app/app-routing.module.ts:71", "has": "component: DocumentDetailComponent"}]` |  |  |  |  |  |  |
| Attributes | schermata |  | Web app | Browser | Tags, correspondents, document types, storage paths and custom fields, one section each. | src-ui/src/app/components/manage/document-attributes | `[{"at": "src-ui/src/app/app-routing.module.ts:107", "has": "component: DocumentAttributesComponent"}]` |  |  |  |  |  |  |
| Saved Views | schermata |  | Web app | Browser | The saved views and where they are shown. | src-ui/src/app/components/manage/saved-views | `[{"at": "src-ui/src/app/app-routing.module.ts:304", "has": "component: SavedViewsComponent"}]` |  |  |  |  |  |  |
| Share links | schermata |  | Web app | Browser | The public links to documents and to bundles of documents. | src-ui/src/app/components/manage/share-links, src-ui/src/app/components/common/share-links-dialog, src-ui/src/app/components/common/share-link-bundle-dialog | `[{"at": "src-ui/src/app/app-routing.module.ts:316", "has": "component: ShareLinksComponent"}]` |  |  |  |  |  |  |
| Workflows | schermata |  | Web app | Browser | The workflows with their triggers and actions. | src-ui/src/app/components/manage/workflows, src-ui/src/app/components/common/edit-dialog/workflow-edit-dialog | `[{"at": "src-ui/src/app/app-routing.module.ts:268", "has": "component: WorkflowsComponent"}]` |  |  |  |  |  |  |
| Mail Settings | schermata |  | Web app | Browser | Mail accounts, mail rules and the list of processed mails. | src-ui/src/app/components/manage/mail, src-ui/src/app/components/common/edit-dialog/mail-account-edit-dialog, src-ui/src/app/components/common/edit-dialog/mail-rule-edit-dialog | `[{"at": "src-ui/src/app/app-routing.module.ts:280", "has": "component: MailComponent"}]` |  |  |  |  |  |  |
| Trash | schermata |  | Web app | Browser | The deleted documents, to restore or to delete for good. | src-ui/src/app/components/admin/trash, src-ui/src/app/services/trash.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:189", "has": "component: TrashComponent"}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | A person's own settings of the interface, and the entry to the system status. | src-ui/src/app/components/admin/settings, src-ui/src/app/services/settings.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:213", "has": "component: SettingsComponent"}]` |  |  |  |  |  |  |
| System status dialog | schermata |  | Settings | Browser | The health of database, broker, workers and indexes, with buttons that run a maintenance task. | src-ui/src/app/components/common/system-status-dialog, src-ui/src/app/services/system-status.service.ts | `[{"at": "src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.ts:121", "has": "tasksService.run("}]` |  |  |  |  |  |  |
| Application Configuration | schermata |  | Web app | Browser | The configuration of OCR, barcodes, AI and branding that is kept in the database. | src-ui/src/app/components/admin/config, src-ui/src/app/services/config.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:239", "has": "component: ConfigComponent"}]` |  |  |  |  |  |  |
| Users & Groups | schermata |  | Web app | Browser | The users and groups with their permissions. | src-ui/src/app/components/admin/users-groups, src-ui/src/app/components/common/edit-dialog/user-edit-dialog, src-ui/src/app/components/common/edit-dialog/group-edit-dialog | `[{"at": "src-ui/src/app/app-routing.module.ts:292", "has": "component: UsersAndGroupsComponent"}]` |  |  |  |  |  |  |
| Tasks | schermata |  | Web app | Browser | The background tasks with their state and result. | src-ui/src/app/components/admin/tasks, src-ui/src/app/services/tasks.service.ts | `[{"at": "src-ui/src/app/app-routing.module.ts:251", "has": "component: TasksComponent"}]` |  |  |  |  |  |  |
| Logs | schermata |  | Web app | Browser | The log files of the server. | src-ui/src/app/components/admin/logs | `[{"at": "src-ui/src/app/app-routing.module.ts:179", "has": "component: LogsComponent"}]` |  |  |  |  |  |  |
| Not Found | schermata |  | Web app | Browser | The page of an unknown address. | src-ui/src/app/components/not-found | `[{"at": "src-ui/src/app/app-routing.module.ts:335", "has": "component: NotFoundComponent"}]` |  |  |  |  |  |  |
| Web server | servizio o API |  | Paperless-ngx |  | The Django application served by Granian: the REST API, the sign-in pages, the admin site, the web socket and the page that holds the web app. | src/paperless, src/documents, src/paperless_mail, src/manage.py, docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:17", "has": "paperless.asgi:application"}]` |  |  |  |  |  |  |
| Sign-in pages | schermata |  | Web server | Browser | The pages rendered by the server to sign in, sign up, reset a password and enter a second factor. | src/documents/templates/account, src/documents/templates/mfa, src/documents/templates/socialaccount, src/documents/templates/paperless-ngx | `[{"at": "src/documents/templates/account/login.html:5", "has": "Paperless-ngx sign in"}]` | GET /accounts/login/, GET /accounts/signup/, GET /accounts/password/reset/, GET /accounts/2fa/authenticate/ |  |  |  |  |  |
| Sign in | schermata |  | Sign-in pages | Browser | The form with user name and password, and the buttons of the configured identity providers. | src/documents/templates/account/login.html, src/documents/templates/account/account_inactive.html | `[{"at": "src/paperless/urls.py:346", "has": "allauth_account_views.login"}]` | GET /accounts/login/, POST /accounts/login/, GET /accounts/logout/ |  |  |  |  |  |
| Sign up | schermata |  | Sign-in pages | Browser | The registration of a person, alone or from an identity provider. | src/documents/templates/account/signup.html, src/documents/templates/socialaccount | `[{"at": "src/paperless/urls.py:348", "has": "allauth_account_views.signup"}]` | GET /accounts/signup/, POST /accounts/signup/ |  |  |  |  |  |
| Password reset | schermata |  | Sign-in pages | Browser | The request of a reset link by e-mail and the choice of the new password. | src/documents/templates/account/password_reset.html, src/documents/templates/account/password_reset_done.html, src/documents/templates/account/password_reset_from_key.html, src/documents/templates/account/password_reset_from_key_done.html | `[{"at": "src/paperless/urls.py:361", "has": "password_reset"}]` | GET /accounts/password/reset/, POST /accounts/password/reset/ |  |  |  |  |  |
| Two-Factor Authentication | schermata |  | Sign-in pages | Browser | The code asked after the password of an account with a second factor. | src/documents/templates/mfa/authenticate.html | `[{"at": "src/paperless/urls.py:413", "has": "2fa/authenticate/"}]` | GET /accounts/2fa/authenticate/, POST /accounts/2fa/authenticate/ |  |  |  |  |  |
| Authentication | autenticazione |  | Web server |  | Session, token, basic and remote-user authentication, automatic sign-in and the rules of sign-up. | src/paperless/auth.py, src/paperless/adapter.py, src/paperless/signals.py | `[{"at": "src/paperless/settings/__init__.py:311", "has": "AUTHENTICATION_BACKENDS"}]` |  |  |  |  |  |  |
| Web app page | schermata |  | Web server | Browser | The page that loads the compiled web app, at every address that no other route takes. | src/documents/templates/index.html, src/documents/views.py::IndexView | `[{"at": "src/paperless/urls.py:423", "has": "IndexView.as_view()"}]` | GET /.* |  |  |  |  |  |
| Documents API | servizio o API |  | Web server |  | Lists, searches, reads, changes and deletes documents, with their files, notes, versions, suggestions and history. | src/documents/views.py::UnifiedSearchViewSet, src/documents/views.py::DocumentViewSet | `[{"at": "src/paperless/urls.py:77", "has": "UnifiedSearchViewSet"}]` | GET /api/documents/, GET /api/documents/{id}/, PATCH /api/documents/{id}/, DELETE /api/documents/{id}/ |  |  |  |  |  |
| Document upload API | servizio o API |  | Web server |  | Takes a new document file and queues its consumption. | src/documents/views.py::PostDocumentView | `[{"at": "src/paperless/urls.py:151", "has": "PostDocumentView"}]` | POST /api/documents/post_document/ |  |  |  |  |  |
| Bulk operations API | servizio o API |  | Web server |  | Queues one operation on many documents. | src/documents/views.py::BulkEditView, src/documents/views.py::DocumentOperationPermissionMixin, src/documents/views.py::RotateDocumentsView, src/documents/views.py::MergeDocumentsView, src/documents/views.py::MergeDocumentsAsVersionsView, src/documents/views.py::DeleteDocumentsView, src/documents/views.py::ReprocessDocumentsView, src/documents/views.py::EditPdfDocumentsView, src/documents/views.py::RemovePasswordDocumentsView, src/documents/views.py::SelectionDataView | `[{"at": "src/paperless/urls.py:156", "has": "BulkEditView"}]` | POST /api/documents/bulk_edit/, POST /api/documents/delete/, POST /api/documents/reprocess/, POST /api/documents/rotate/, POST /api/documents/merge/, POST /api/documents/merge_as_versions/, POST /api/documents/edit_pdf/, POST /api/documents/remove_password/, POST /api/documents/selection_data/ |  |  |  |  |  |
| Bulk download API | servizio o API |  | Web server |  | Returns the chosen documents in one ZIP file. | src/documents/views.py::BulkDownloadView, src/documents/bulk_download.py | `[{"at": "src/paperless/urls.py:196", "has": "BulkDownloadView"}]` | POST /api/documents/bulk_download/ |  |  |  |  |  |
| Chat API | servizio o API |  | Web server |  | Streams the answer of the language model to a question about documents. | src/documents/views.py::ChatStreamingView, src/paperless_ai/chat.py | `[{"at": "src/paperless/urls.py:206", "has": "ChatStreamingView"}]` | POST /api/documents/chat/ |  |  |  |  |  |
| Search API | servizio o API |  | Web server |  | The global search and the completion of search terms. | src/documents/views.py::GlobalSearchView, src/documents/views.py::SearchAutoCompleteView, src/documents/search | `[{"at": "src/paperless/urls.py:129", "has": "GlobalSearchView"}]` | GET /api/search/, GET /api/search/autocomplete/ |  |  |  |  |  |
| Statistics API | servizio o API |  | Web server |  | The counts shown on the dashboard. | src/documents/views.py::StatisticsView | `[{"at": "src/paperless/urls.py:142", "has": "StatisticsView"}]` | GET /api/statistics/ |  |  |  |  |  |
| Attributes API | servizio o API |  | Web server |  | Reads and changes tags, correspondents, document types, storage paths and custom fields. | src/documents/views.py::CorrespondentViewSet, src/documents/views.py::TagViewSet, src/documents/views.py::DocumentTypeViewSet, src/documents/views.py::StoragePathViewSet, src/documents/views.py::CustomFieldViewSet, src/documents/views.py::BulkEditObjectsView | `[{"at": "src/paperless/urls.py:79", "has": "TagViewSet"}]` | GET /api/tags/, GET /api/correspondents/, GET /api/document_types/, GET /api/storage_paths/, GET /api/custom_fields/, POST /api/bulk_edit_objects/ |  |  |  |  |  |
| Saved views API | servizio o API |  | Web server |  | Reads and changes saved views. | src/documents/views.py::SavedViewViewSet | `[{"at": "src/paperless/urls.py:80", "has": "SavedViewViewSet"}]` | GET /api/saved_views/, POST /api/saved_views/ |  |  |  |  |  |
| Workflows API | servizio o API |  | Web server |  | Reads and changes workflows, their triggers and actions. | src/documents/views.py::WorkflowViewSet, src/documents/views.py::WorkflowTriggerViewSet, src/documents/views.py::WorkflowActionViewSet | `[{"at": "src/paperless/urls.py:91", "has": "WorkflowViewSet"}]` | GET /api/workflows/, GET /api/workflow_triggers/, GET /api/workflow_actions/ |  |  |  |  |  |
| Mail API | servizio o API |  | Web server |  | Reads and changes mail accounts, mail rules and processed mails, tests an account and connects one through OAuth. | src/paperless_mail/views.py | `[{"at": "src/paperless/urls.py:85", "has": "MailAccountViewSet"}]` | GET /api/mail_accounts/, GET /api/mail_rules/, GET /api/processed_mail/, POST /api/mail_accounts/test/, POST /api/mail_accounts/{id}/process/, GET /api/oauth/callback/ |  |  |  |  |  |
| Share links API | servizio o API |  | Web server |  | Creates, lists and deletes share links and bundles. | src/documents/views.py::ShareLinkViewSet, src/documents/views.py::ShareLinkBundleViewSet | `[{"at": "src/paperless/urls.py:87", "has": "ShareLinkBundleViewSet"}]` | GET /api/share_links/, POST /api/share_links/, GET /api/share_link_bundles/, POST /api/share_link_bundles/ |  |  |  |  |  |
| Shared link page | servizio o API |  | Web server |  | Gives the file of a share link to anybody who has the address. | src/documents/views.py::SharedLinkView | `[{"at": "src/paperless/urls.py:301", "has": "SharedLinkView"}]` | GET /share/{slug} |  |  |  |  |  |
| Trash API | servizio o API |  | Web server |  | Lists, restores and empties the trash. | src/documents/views.py::TrashView | `[{"at": "src/paperless/urls.py:267", "has": "TrashView"}]` | GET /api/trash/, POST /api/trash/ |  |  |  |  |  |
| Tasks API | servizio o API |  | Web server |  | Lists and acknowledges background tasks and starts a maintenance one. | src/documents/views.py::TasksViewSet | `[{"at": "src/paperless/urls.py:82", "has": "TasksViewSet"}]` | GET /api/tasks/, POST /api/tasks/acknowledge/, POST /api/tasks/run/ |  |  |  |  |  |
| Users API | servizio o API |  | Web server |  | Reads and changes users and groups. | src/paperless/views.py::UserViewSet, src/paperless/views.py::GroupViewSet | `[{"at": "src/paperless/urls.py:83", "has": "UserViewSet"}]` | GET /api/users/, GET /api/groups/ |  |  |  |  |  |
| Profile API | servizio o API |  | Web server |  | The signed-in person's own profile, token, second factor and connected accounts. | src/paperless/views.py::ProfileView, src/paperless/views.py::TOTPView, src/paperless/views.py::GenerateAuthTokenView, src/paperless/views.py::DisconnectSocialAccountView, src/paperless/views.py::SocialAccountProvidersView | `[{"at": "src/paperless/urls.py:237", "has": "ProfileView"}]` | GET /api/profile/, PATCH /api/profile/, POST /api/profile/generate_auth_token/, POST /api/profile/totp/ |  |  |  |  |  |
| Token API | servizio o API |  | Web server |  | Exchanges a user name and password for an API token. | src/paperless/views.py::PaperlessObtainAuthTokenView | `[{"at": "src/paperless/urls.py:229", "has": "PaperlessObtainAuthTokenView"}]` | POST /api/token/ |  |  |  |  |  |
| Configuration API | servizio o API |  | Web server |  | The application configuration and each person's interface settings. | src/paperless/views.py::ApplicationConfigurationViewSet, src/documents/views.py::UiSettingsView | `[{"at": "src/paperless/urls.py:93", "has": "ApplicationConfigurationViewSet"}]` | GET /api/config/, PATCH /api/config/{id}/, GET /api/ui_settings/, POST /api/ui_settings/ |  |  |  |  |  |
| System API | servizio o API |  | Web server |  | The system status, the log files and the check for a newer version. | src/documents/views.py::SystemStatusView, src/documents/views.py::LogViewSet, src/documents/views.py::RemoteVersionView | `[{"at": "src/paperless/urls.py:262", "has": "SystemStatusView"}]` | GET /api/status/, GET /api/logs/, GET /api/remote_version/ |  |  |  |  |  |
| Status web socket | servizio o API |  | Web server |  | Pushes progress, changed and deleted documents and bulk results to the open web apps. | src/paperless/consumers.py, src/paperless/asgi.py | `[{"at": "src/paperless/urls.py:430", "has": "StatusConsumer"}]` | WS /ws/status/ |  |  |  |  |  |
| API documentation | schermata |  | Web server | Browser | The OpenAPI schema and its Swagger page. | src/documents/schema.py | `[{"at": "src/paperless/urls.py:286", "has": "SpectacularSwaggerView"}]` | GET /api/schema/, GET /api/schema/view/ |  |  |  |  |  |
| Admin site | schermata |  | Web server | Browser | The Django administration pages over documents, attributes, users and mail objects. | src/documents/admin.py, src/paperless/admin.py, src/paperless_mail/admin.py | `[{"at": "src/paperless/urls.py:303", "has": "admin.site.urls"}]` | GET /admin/ |  |  |  |  |  |
| Log files | filesystem |  | Web server |  | The rotating logs paperless.log, mail.log and celery.log. | src/paperless/settings/__init__.py::LOGGING_DIR | `[{"at": "src/paperless/settings/__init__.py:661", "has": "paperless.log"}]` |  |  |  |  |  |  |
| Compiled web app | filesystem |  | Web server |  | The static files, among them the built web app, that WhiteNoise serves. | src/paperless/settings/__init__.py::STATIC_ROOT | `[{"at": "src/paperless/settings/__init__.py:66", "has": "STATIC_ROOT"}]` |  |  |  |  |  |  |
| Consumer | servizio o API |  | Paperless-ngx |  | The process that watches the consumption folder and queues every new file. | src/documents/management/commands/document_consumer.py, docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer, scripts/paperless-consumer.service | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer/run:16", "has": "document_consumer"}]` |  |  |  |  |  |  |
| Consumption folder | filesystem |  | Consumer |  | The folder in which a person or a scanner drops files to be taken in. | src/paperless/settings/__init__.py::CONSUMPTION_DIR | `[{"at": "src/paperless/settings/__init__.py:119", "has": "CONSUMPTION_DIR"}]` |  |  |  |  |  |  |
| Task worker | servizio o API |  | Paperless-ngx |  | The Celery worker that runs every background task. | src/documents/tasks.py, src/paperless/celery.py, src/documents/bulk_operations.py, src/paperless_mail/tasks.py, docker/rootfs/etc/s6-overlay/s6-rc.d/svc-worker, scripts/paperless-task-queue.service | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-worker/run:8", "has": "--app paperless worker"}]` |  |  |  |  |  |  |
| Document consumption | coda |  | Task worker |  | Takes in one file: checks, barcodes, workflows, parsing, storing and indexing. | src/documents/tasks.py::consume_file, src/documents/consumer.py | `[{"at": "src/documents/tasks.py:185", "has": "def consume_file"}]` |  |  |  |  |  |  |
| Barcode reading | funzionalità |  | Document consumption |  | Reads barcodes: separator pages, archive serial numbers and tags; splits a scan into documents. | src/documents/barcodes.py | `[{"at": "src/documents/tasks.py:211", "has": "BarcodePlugin"}]` |  |  |  |  |  |  |
| Double-sided collation | funzionalità |  | Document consumption |  | Joins the odd and the even pages scanned one after the other. | src/documents/double_sided.py | `[{"at": "src/documents/tasks.py:210", "has": "CollatePlugin"}]` |  |  |  |  |  |  |
| Document parsers | funzionalità |  | Document consumption |  | One parser per kind of file that gives text, thumbnail and archive version. | src/paperless/parsers | `[{"at": "src/paperless/parsers/registry.py:192", "has": "def register_defaults"}]` |  |  |  |  |  |  |
| OCR parser | funzionalità |  | Document parsers |  | Reads PDFs and images with OCRmyPDF and Tesseract. | src/paperless/parsers/tesseract.py | `[{"at": "src/paperless/parsers/tesseract.py:620", "has": "ocrmypdf.ocr"}]` |  |  |  |  |  |  |
| Office parser | funzionalità |  | Document parsers |  | Reads office files with Tika and converts them with Gotenberg. | src/paperless/parsers/tika.py | `[{"at": "src/paperless/parsers/tika.py:248", "has": "as_text.from_file"}]` |  |  |  |  |  |  |
| E-mail parser | funzionalità |  | Document parsers |  | Reads .eml files and renders them to PDF from an HTML template styled with Tailwind. | src/paperless/parsers/mail.py, src/paperless_mail/templates | `[{"at": "src/paperless/parsers/mail.py:720", "has": "chromium.html_to_pdf"}]` |  |  |  |  |  |  |
| Remote OCR parser | funzionalità |  | Document parsers |  | Sends a file to a remote OCR engine. | src/paperless/parsers/remote.py | `[{"at": "src/paperless/parsers/remote.py:467", "has": "DocumentIntelligenceClient"}]` |  |  |  |  |  |  |
| Text parser | funzionalità |  | Document parsers |  | Reads plain text files and draws their thumbnail. | src/paperless/parsers/text.py | `[{"at": "src/paperless/parsers/text.py:227", "has": "def get_thumbnail"}]` |  |  |  |  |  |  |
| Workflow engine | funzionalità |  | Task worker |  | Runs the actions of the workflows that match a document. | src/documents/signals/handlers.py::run_workflows, src/documents/workflows, src/documents/matching.py | `[{"at": "src/documents/signals/handlers.py:860", "has": "def run_workflows"}]` |  |  |  |  |  |  |
| Webhook delivery | coda |  | Task worker |  | Posts the webhook of a workflow. | src/documents/workflows/webhooks.py | `[{"at": "src/documents/workflows/webhooks.py:19", "has": "def send_webhook"}]` |  |  |  |  |  |  |
| Bulk operations | coda |  | Task worker |  | Runs one operation on many documents: metadata, deletion, merge, rotation, PDF editing. | src/documents/bulk_operations.py, src/documents/bulk_edit.py, src/documents/pdf_ops.py | `[{"at": "src/documents/bulk_operations.py:93", "has": "def execute_bulk_operation"}]` |  |  |  |  |  |  |
| Document update | coda |  | Task worker |  | After a change of many documents: signals, file renames and new index entries. | src/documents/tasks.py::bulk_update_documents, src/documents/signals/handlers.py::process_cf_select_update, src/documents/signals/handlers.py::update_filename_and_move_files | `[{"at": "src/documents/tasks.py:314", "has": "def bulk_update_documents"}]` |  |  |  |  |  |  |
| Document reprocessing | coda |  | Task worker |  | Reads the text of a stored document again. | src/documents/tasks.py::update_document_content_maybe_archive_file | `[{"at": "src/documents/tasks.py:373", "has": "def update_document_content_maybe_archive_file"}]` |  |  |  |  |  |  |
| Mail fetching | coda |  | Task worker |  | Reads the mailboxes by the mail rules, queues what they hold and then marks, moves or deletes the mails. | src/paperless_mail/tasks.py, src/paperless_mail/mail.py, src/paperless_mail/preprocessor.py, src/paperless_mail/oauth.py | `[{"at": "src/paperless_mail/tasks.py:23", "has": "def process_mail_accounts"}]` |  |  |  |  |  |  |
| Search index update | coda |  | Task worker |  | Writes one document into the search index, or takes it out, after the index was locked. | src/documents/tasks.py::index_document, src/documents/tasks.py::remove_document_from_index | `[{"at": "src/documents/tasks.py:102", "has": "def index_document"}]` |  |  |  |  |  |  |
| Classifier | coda |  | Task worker |  | Learns from the filed documents which tags, correspondents, types and paths to give. | src/documents/tasks.py::train_classifier, src/documents/classifier.py | `[{"at": "src/documents/tasks.py:149", "has": "def train_classifier"}]` |  |  |  |  |  |  |
| Sanity check | coda |  | Task worker |  | Compares the stored files with the database. | src/documents/tasks.py::sanity_check, src/documents/sanity_checker.py | `[{"at": "src/documents/tasks.py:285", "has": "def sanity_check"}]` |  |  |  |  |  |  |
| Trash emptying | coda |  | Task worker |  | Deletes for good the documents of the trash, with their files. | src/documents/tasks.py::empty_trash, src/documents/signals/handlers.py::cleanup_document_deletion | `[{"at": "src/documents/tasks.py:518", "has": "def empty_trash"}]` |  |  |  |  |  |  |
| Scheduled workflow check | coda |  | Task worker |  | Finds the documents whose date makes a scheduled workflow due. | src/documents/tasks.py::check_scheduled_workflows | `[{"at": "src/documents/tasks.py:555", "has": "def check_scheduled_workflows"}]` |  |  |  |  |  |  |
| LLM index update | coda |  | Task worker |  | Keeps the vector index of document texts for the AI features. | src/documents/tasks.py::llmindex_index, src/documents/tasks.py::update_document_in_llm_index, src/documents/tasks.py::remove_document_from_llm_index, src/paperless_ai/indexing.py, src/paperless_ai/embedding.py, src/paperless_ai/vector_store.py | `[{"at": "src/documents/tasks.py:799", "has": "def llmindex_index"}]` |  |  |  |  |  |  |
| AI suggestions | coda |  | Task worker |  | Asks a language model for title, tags and the other fields of a document and applies them for a workflow. | src/documents/tasks.py::apply_ai_suggestions, src/documents/workflows/ai.py, src/paperless_ai/ai_classifier.py, src/paperless_ai/client.py | `[{"at": "src/documents/tasks.py:825", "has": "def apply_ai_suggestions"}]` |  |  |  |  |  |  |
| Share link bundle build | coda |  | Task worker |  | Builds the ZIP of a share link bundle and deletes the expired ones. | src/documents/tasks.py::build_share_link_bundle, src/documents/tasks.py::cleanup_expired_share_link_bundles | `[{"at": "src/documents/tasks.py:871", "has": "def build_share_link_bundle"}]` |  |  |  |  |  |  |
| Session cleanup | coda |  | Task worker |  | Deletes expired sessions from the database. | src/documents/tasks.py::clear_expired_sessions | `[{"at": "src/documents/tasks.py:985", "has": "def clear_expired_sessions"}]` |  |  |  |  |  |  |
| Task tracking | funzionalità |  | Task worker |  | Keeps a record of every tracked task from its publication to its end. | src/documents/signals/handlers.py::before_task_publish_handler, src/documents/signals/handlers.py::task_prerun_handler, src/documents/signals/handlers.py::task_postrun_handler, src/documents/signals/handlers.py::task_failure_handler, src/documents/signals/handlers.py::task_revoked_handler | `[{"at": "src/documents/signals/handlers.py:1174", "has": "def before_task_publish_handler"}]` |  |  |  |  |  |  |
| Originals | filesystem |  | Task worker |  | The original files of the documents. | src/paperless/settings/__init__.py::ORIGINALS_DIR | `[{"at": "src/paperless/settings/__init__.py:69", "has": "ORIGINALS_DIR"}]` |  |  |  |  |  |  |
| Archive versions | filesystem |  | Task worker |  | The PDF/A versions with a text layer. | src/paperless/settings/__init__.py::ARCHIVE_DIR | `[{"at": "src/paperless/settings/__init__.py:70", "has": "ARCHIVE_DIR"}]` |  |  |  |  |  |  |
| Thumbnails | filesystem |  | Task worker |  | The images of the first page. | src/paperless/settings/__init__.py::THUMBNAIL_DIR | `[{"at": "src/paperless/settings/__init__.py:71", "has": "THUMBNAIL_DIR"}]` |  |  |  |  |  |  |
| Share link bundle files | filesystem |  | Task worker |  | The ZIP files of the share link bundles. | src/paperless/settings/__init__.py::SHARE_LINK_BUNDLE_DIR | `[{"at": "src/paperless/settings/__init__.py:72", "has": "SHARE_LINK_BUNDLE_DIR"}]` |  |  |  |  |  |  |
| Trash folder | filesystem |  | Task worker |  | An optional folder that receives the originals of documents deleted for good. | src/paperless/settings/__init__.py::EMPTY_TRASH_DIR | `[{"at": "src/paperless/settings/__init__.py:77", "has": "EMPTY_TRASH_DIR"}]` |  |  |  |  |  |  |
| Scratch folder | filesystem |  | Task worker |  | Temporary files: uploads, mail attachments and work in progress. | src/paperless/settings/__init__.py::SCRATCH_DIR | `[{"at": "src/paperless/settings/__init__.py:125", "has": "SCRATCH_DIR"}]` |  |  |  |  |  |  |
| Media lock | filesystem |  | Task worker |  | The lock file held while files of the media folder move. | src/paperless/settings/__init__.py::MEDIA_LOCK | `[{"at": "src/paperless/settings/__init__.py:85", "has": "media.lock"}]` |  |  |  |  |  |  |
| Search index | filesystem |  | Task worker |  | The Tantivy full-text index. | src/paperless/settings/__init__.py::INDEX_DIR, src/documents/search | `[{"at": "src/paperless/settings/__init__.py:86", "has": "INDEX_DIR"}]` |  |  |  |  |  |  |
| Classifier model | filesystem |  | Task worker |  | The trained model in a signed file. | src/paperless/settings/__init__.py::MODEL_FILE | `[{"at": "src/paperless/settings/__init__.py:94", "has": "classification_model.pickle"}]` |  |  |  |  |  |  |
| LLM index | filesystem |  | Task worker |  | The vector index of document chunks in an SQLite file. | src/paperless/settings/__init__.py::LLM_INDEX_DIR, src/paperless_ai/vector_store.py, src/paperless_ai/tables.py | `[{"at": "src/paperless/settings/__init__.py:107", "has": "LLM_INDEX_DIR"}]` |  |  |  |  |  |  |
| Model cache | filesystem |  | Task worker |  | The embedding models downloaded from Hugging Face. | src/paperless_ai/embedding.py::get_embedding_model | `[{"at": "src/paperless_ai/embedding.py:69", "has": "hf_cache"}]` |  |  |  |  |  |  |
| Scheduler | servizio o API |  | Paperless-ngx |  | Celery beat, which publishes the nine scheduled tasks. | src/paperless/settings/custom.py::parse_beat_schedule, docker/rootfs/etc/s6-overlay/s6-rc.d/svc-scheduler, scripts/paperless-scheduler.service | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-scheduler/run:8", "has": "--app paperless beat"}]` |  |  |  |  |  |  |
| Check all e-mail accounts | lavoro a orario |  | Scheduler |  | Starts the mail fetching, by default every ten minutes. | src/paperless_mail/tasks.py::process_mail_accounts | `[{"at": "src/paperless/settings/custom.py:81", "has": "Check all e-mail accounts"}]` |  |  |  |  |  |  |
| Train the classifier | lavoro a orario |  | Scheduler |  | Starts the training of the classifier, by default hourly. | src/documents/tasks.py::train_classifier | `[{"at": "src/paperless/settings/custom.py:92", "has": "Train the classifier"}]` |  |  |  |  |  |  |
| Optimize the index | lavoro a orario |  | Scheduler |  | Starts, by default daily, a task that does nothing any more. | src/documents/tasks.py::index_optimize | `[{"at": "src/paperless/settings/custom.py:103", "has": "Optimize the index"}]` |  |  |  |  |  |  |
| Perform sanity check | lavoro a orario |  | Scheduler |  | Starts the sanity check, by default weekly. | src/documents/tasks.py::sanity_check | `[{"at": "src/paperless/settings/custom.py:114", "has": "Perform sanity check"}]` |  |  |  |  |  |  |
| Empty trash | lavoro a orario |  | Scheduler |  | Starts the deletion of documents too long in the trash, by default daily. | src/documents/tasks.py::empty_trash | `[{"at": "src/paperless/settings/custom.py:125", "has": "Empty trash"}]` |  |  |  |  |  |  |
| Check and run scheduled workflows | lavoro a orario |  | Scheduler |  | Starts the check of scheduled workflows, by default hourly. | src/documents/tasks.py::check_scheduled_workflows | `[{"at": "src/paperless/settings/custom.py:136", "has": "Check and run scheduled workflows"}]` |  |  |  |  |  |  |
| Rebuild LLM index | lavoro a orario |  | Scheduler |  | Starts the update of the LLM index, by default daily. | src/documents/tasks.py::llmindex_index | `[{"at": "src/paperless/settings/custom.py:147", "has": "Rebuild LLM index"}]` |  |  |  |  |  |  |
| Cleanup expired share link bundles | lavoro a orario |  | Scheduler |  | Starts the deletion of expired bundles, by default daily. | src/documents/tasks.py::cleanup_expired_share_link_bundles | `[{"at": "src/paperless/settings/custom.py:158", "has": "Cleanup expired share link bundles"}]` |  |  |  |  |  |  |
| Clear expired sessions | lavoro a orario |  | Scheduler |  | Starts the cleanup of sessions, by default daily. | src/documents/tasks.py::clear_expired_sessions | `[{"at": "src/paperless/settings/custom.py:169", "has": "Clear expired sessions"}]` |  |  |  |  |  |  |
| Beat schedule file | filesystem |  | Scheduler |  | When each scheduled task last ran. | src/paperless/settings/__init__.py::CELERY_BEAT_SCHEDULE_FILENAME | `[{"at": "src/paperless/settings/__init__.py:753", "has": "celerybeat-schedule.db"}]` |  |  |  |  |  |  |
| Flower | schermata |  | Paperless-ngx | Browser | The optional monitoring page of the Celery workers. | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower/run:24", "has": "--app paperless flower"}]` |  |  |  |  |  |  |
| Management commands | funzionalità |  | Paperless-ngx |  | The commands that an operator runs on the server. | src/documents/management, src/paperless_mail/management, docker/rootfs/usr/local/bin, docker/management_script.sh, docker/install_management_commands.sh | `[{"at": "docker/management_script.sh:9", "has": "manage.py management_command"}]` |  |  |  |  |  |  |
| Document export | funzionalità |  | Management commands |  | Writes every document and the whole database content into a folder or a ZIP. | src/documents/management/commands/document_exporter.py, src/documents/export | `[{"at": "src/documents/management/commands/document_exporter.py:334", "has": "def dump"}]` |  |  |  |  |  |  |
| Document import | funzionalità |  | Management commands |  | Loads an export into an empty installation. | src/documents/management/commands/document_importer.py | `[{"at": "src/documents/management/commands/document_importer.py:468", "has": "def handle"}]` |  |  |  |  |  |  |
| Maintenance commands | funzionalità |  | Management commands |  | Rebuild indexes, re-apply tags, rename files, remake archives and thumbnails, find duplicates, check the stores, train the classifier, fetch mail. | src/documents/management/commands/document_index.py, src/documents/management/commands/document_llmindex.py, src/documents/management/commands/document_retagger.py, src/documents/management/commands/document_renamer.py, src/documents/management/commands/document_archiver.py, src/documents/management/commands/document_thumbnails.py, src/documents/management/commands/document_fuzzy_match.py, src/documents/management/commands/document_sanity_checker.py, src/documents/management/commands/document_create_classifier.py, src/documents/management/commands/convert_mariadb_uuid.py, src/documents/management/commands/prune_audit_logs.py, src/paperless_mail/management/commands/mail_fetcher.py | `[{"at": "src/documents/management/commands/document_index.py:93", "has": "get_backend().rebuild"}]` |  |  |  |  |  |  |
| Superuser creation | funzionalità |  | Management commands |  | Creates the first administrator from environment variables. | src/documents/management/commands/manage_superuser.py, docker/rootfs/etc/s6-overlay/s6-rc.d/init-superuser | `[{"at": "src/documents/management/commands/manage_superuser.py:28", "has": "def handle"}]` |  |  |  |  |  |  |
| Export folder | filesystem |  | Management commands |  | The folder in which the container writes exports. | docker/rootfs/etc/s6-overlay/s6-rc.d/init-folders/run | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-folders/run:6", "has": "/usr/src/paperless/export"}]` |  |  |  |  |  |  |
| Database | database |  | Paperless-ngx | Postgres, MariaDB, SQLite | The relational database, on one of three engines chosen by configuration. | src/documents/models.py, src/paperless/models.py, src/paperless_mail/models.py, src/documents/migrations, src/paperless/migrations, src/paperless_mail/migrations, src/paperless/settings/custom.py::parse_db_settings | `[{"at": "src/paperless/settings/custom.py:244", "has": "match engine"}]` |  |  |  |  |  |  |
| Document | entità |  | Database | Database | A filed document, or a version of one, with its text and the names of its files. | src/documents/models.py::Document, src-ui/src/app/data/document.ts, store:db/documents_document | `[{"at": "src/documents/models.py:216", "has": "class Document("}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A label of documents, which can have a parent. | src/documents/models.py::Tag, src-ui/src/app/data/tag.ts, store:db/documents_tag | `[{"at": "src/documents/models.py:106", "has": "class Tag("}]` |  |  |  |  |  |  |
| Correspondent | entità |  | Database | Database | Who a document comes from. | src/documents/models.py::Correspondent, src-ui/src/app/data/correspondent.ts, store:db/documents_correspondent | `[{"at": "src/documents/models.py:100", "has": "class Correspondent("}]` |  |  |  |  |  |  |
| Document type | entità |  | Database | Database | The kind of a document, such as an invoice. | src/documents/models.py::DocumentType, src-ui/src/app/data/document-type.ts, store:db/documents_documenttype | `[{"at": "src/documents/models.py:200", "has": "class DocumentType("}]` |  |  |  |  |  |  |
| Storage path | entità |  | Database | Database | The template of the file name of a document. | src/documents/models.py::StoragePath, src-ui/src/app/data/storage-path.ts, store:db/documents_storagepath | `[{"at": "src/documents/models.py:206", "has": "class StoragePath("}]` |  |  |  |  |  |  |
| Custom field | entità |  | Database | Database | A field that people define, and its value on a document. | src/documents/models.py::CustomField, src/documents/models.py::CustomFieldInstance, src-ui/src/app/data/custom-field.ts, src-ui/src/app/data/custom-field-instance.ts, store:db/documents_customfield, store:db/documents_customfieldinstance | `[{"at": "src/documents/models.py:1318", "has": "class CustomField("}]` |  |  |  |  |  |  |
| Note | entità |  | Database | Database | A person's note on a document. | src/documents/models.py::Note, src-ui/src/app/data/document-note.ts, store:db/documents_note | `[{"at": "src/documents/models.py:1008", "has": "class Note("}]` |  |  |  |  |  |  |
| Barcode | entità |  | Database | Database | A barcode read on a document. | src/documents/models.py::DocumentBarcode, src-ui/src/app/data/document-barcode.ts, store:db/documents_documentbarcode | `[{"at": "src/documents/models.py:1059", "has": "class DocumentBarcode("}]` |  |  |  |  |  |  |
| Saved view | entità |  | Database | Database | A stored set of filters and columns. | src/documents/models.py::SavedView, src/documents/models.py::SavedViewFilterRule, src-ui/src/app/data/saved-view.ts, store:db/documents_savedview, store:db/documents_savedviewfilterrule | `[{"at": "src/documents/models.py:626", "has": "class SavedView("}]` |  |  |  |  |  |  |
| Interface settings | entità |  | Database | Database | A person's settings of the web app. | src/documents/models.py::UiSettings, src-ui/src/app/data/ui-settings.ts, store:db/documents_uisettings | `[{"at": "src/documents/models.py:831", "has": "class UiSettings("}]` |  |  |  |  |  |  |
| Task | entità |  | Database | Database | The record of one background task. | src/documents/models.py::PaperlessTask, src-ui/src/app/data/paperless-task.ts, store:db/documents_paperlesstask | `[{"at": "src/documents/models.py:843", "has": "class PaperlessTask("}]` |  |  |  |  |  |  |
| Share link | entità |  | Database | Database | A public address of one document. | src/documents/models.py::ShareLink, src-ui/src/app/data/share-link.ts, store:db/documents_sharelink | `[{"at": "src/documents/models.py:1140", "has": "class ShareLink("}]` |  |  |  |  |  |  |
| Share link bundle | entità |  | Database | Database | A public address of a ZIP of documents. | src/documents/models.py::ShareLinkBundle, src-ui/src/app/data/share-link-bundle.ts, store:db/documents_sharelinkbundle | `[{"at": "src/documents/models.py:1200", "has": "class ShareLinkBundle("}]` |  |  |  |  |  |  |
| Workflow | entità |  | Database | Database | A rule with its triggers and actions. | src/documents/models.py::Workflow, src/documents/models.py::WorkflowTrigger, src/documents/models.py::WorkflowAction, src/documents/models.py::WorkflowActionEmail, src/documents/models.py::WorkflowActionWebhook, src-ui/src/app/data/workflow.ts, store:db/documents_workflow, store:db/documents_workflowtrigger, store:db/documents_workflowaction | `[{"at": "src/documents/models.py:2160", "has": "class Workflow("}]` |  |  |  |  |  |  |
| Workflow run | entità |  | Database | Database | One run of a workflow on a document. | src/documents/models.py::WorkflowRun, store:db/documents_workflowrun | `[{"at": "src/documents/models.py:2185", "has": "class WorkflowRun("}]` |  |  |  |  |  |  |
| Mail account | entità |  | Database | Database | A mailbox to read, with its credentials. | src/paperless_mail/models.py::MailAccount, src-ui/src/app/data/mail-account.ts, store:db/paperless_mail_mailaccount | `[{"at": "src/paperless_mail/models.py:8", "has": "class MailAccount("}]` |  |  |  |  |  |  |
| Mail rule | entità |  | Database | Database | Which mails of an account to take and what to do with them. | src/paperless_mail/models.py::MailRule, src-ui/src/app/data/mail-rule.ts, store:db/paperless_mail_mailrule | `[{"at": "src/paperless_mail/models.py:87", "has": "class MailRule("}]` |  |  |  |  |  |  |
| Processed mail | entità |  | Database | Database | A mail already handled by a rule, with its outcome. | src/paperless_mail/models.py::ProcessedMail, src-ui/src/app/data/processed-mail.ts, store:db/paperless_mail_processedmail | `[{"at": "src/paperless_mail/models.py:316", "has": "class ProcessedMail("}]` |  |  |  |  |  |  |
| Application settings | entità |  | Database | Database | The single row of configuration that overrides the environment. | src/paperless/models.py::ApplicationConfiguration, src-ui/src/app/data/paperless-config.ts, store:db/paperless_applicationconfiguration | `[{"at": "src/paperless/models.py:109", "has": "class ApplicationConfiguration("}]` |  |  |  |  |  |  |
| User account | entità |  | Database | Database | A person who signs in, with groups and permissions. | src/paperless/serialisers.py::UserSerializer, src/paperless/serialisers.py::GroupSerializer, src-ui/src/app/data/user.ts, src-ui/src/app/data/group.ts, store:db/auth_user, store:db/auth_group | `[{"at": "src/paperless/serialisers.py:80", "has": "class UserSerializer"}]` |  |  |  |  |  |  |
| API token | entità |  | Database | Database | The token with which a client signs in to the API. | src/paperless/views.py::GenerateAuthTokenView, store:db/authtoken_token | `[{"at": "src/paperless/views.py:397", "has": "Token.objects.create"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | A signed-in browser, kept in the cache and in the database. | src/paperless/settings/__init__.py::SESSION_ENGINE, store:db/django_session | `[{"at": "src/paperless/settings/__init__.py:392", "has": "cached_db"}]` |  |  |  |  |  |  |
| Audit log entry | entità |  | Database | Database | Who changed what on a document. | src/documents/views.py::DocumentViewSet, src-ui/src/app/data/auditlog-entry.ts, store:db/auditlog_logentry | `[{"at": "src/documents/views.py:2053", "has": "LogEntry.objects.get_for_object"}]` |  |  |  |  |  |  |
| Container image | altro |  | Paperless-ngx |  | The image that holds web server, consumer, worker and scheduler under s6, and the compose files that start it. | Dockerfile, docker, .dockerignore | `[{"at": "Dockerfile:88", "has": "AS main-app"}]` |  |  |  |  |  |  |
| Container start | funzionalità |  | Container image |  | The steps before the services start: environment files, user, folders, waits, migrations, indexes and the superuser. | docker/rootfs/etc/s6-overlay | `[{"at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run:14", "has": "migrate --skip-checks --no-input"}]` |  |  |  |  |  |  |
| Installer | funzionalità |  | Paperless-ngx |  | The interactive script that downloads a compose file and starts an installation. | install-paperless-ngx.sh | `[{"at": "install-paperless-ngx.sh:407", "has": "docker compose up --detach"}]` |  |  |  |  |  |  |
| Development container | altro |  | Paperless-ngx |  | The development environment of VS Code, with its tasks and debug configurations. | .devcontainer | `[{"at": ".devcontainer/devcontainer.json:3", "has": "docker-compose.devcontainer.sqlite-tika.yml"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | Paperless-ngx |  | The workflows that test, build, publish and translate the project. | .github | `[{"at": ".github/workflows/ci-backend.yml:1", "has": "Backend Tests"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Paperless-ngx | Browser | The documentation, built with Zensical. | docs, zensical.toml | `[{"at": ".github/workflows/ci-docs.yml:96", "has": "zensical build --clean"}]` |  |  |  |  |  |  |
| Test support | altro |  | Paperless-ngx |  | Factories, fixtures, the disposable server of the browser tests and the services of the live tests. | src/paperless_testing, src/conftest.py, src-ui/e2e, docker/compose/docker-compose.ci-test.yml | `[{"at": "src-ui/e2e/backend.py:1", "has": "disposable Paperless instance"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | A person who files and finds documents. |  | `[{"at": "src-ui/src/app/app-routing.module.ts:37", "has": "dashboard"}]` |  | src-ui/src/app/app-routing.module.ts:37 |  |  |  |  |
| Administrator | attore | external |  |  | A person who manages users, configuration, tasks and logs. |  | `[{"at": "src-ui/src/app/app-routing.module.ts:182", "has": "requireAdmin: true"}]` |  | src-ui/src/app/app-routing.module.ts:182 |  |  |  |  |
| Link recipient | attore | external |  |  | Anybody who opens a share link, without an account. |  | `[{"at": "src/documents/views.py:4841", "has": "authentication_classes = []"}]` |  | src/documents/views.py:4841 |  |  |  |  |
| Operator | attore | external |  |  | A person who installs the system and runs its commands. |  | `[{"at": "install-paperless-ngx.sh:395", "has": "docker compose pull"}]` |  | docker/management_script.sh:9 |  |  |  |  |
| Developer | attore | external |  |  | A person who pushes changes and releases. |  | `[{"at": ".github/workflows/ci-backend.yml:3", "has": "push"}]` |  | .github/workflows/ci-backend.yml:3 |  |  |  |  |
| API client | attore | external |  |  | Another program of a person, such as a mobile app, that calls the API with a token. |  | `[{"at": "src/paperless/settings/__init__.py:169", "has": "TokenAuthentication"}]` |  | src/paperless/settings/__init__.py:169 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser in which the pages run. |  | `[{"at": "src-ui/playwright.config.ts:49", "has": "Desktop Chrome"}]` |  | src-ui/src/index.html |  |  |  |  |
| Postgres | database | external |  |  | One of the three database engines. |  | `[{"at": "docker/compose/docker-compose.postgres.yml:34", "has": "postgres:18"}]` |  | docker/compose/docker-compose.postgres.yml:34, src/paperless/settings/custom.py:270 | postgresql | provider | relational database of the default installation | SQL connection through psycopg |
| MariaDB | database | external |  |  | One of the three database engines. |  | `[{"at": "docker/compose/docker-compose.mariadb.yml:34", "has": "mariadb:12"}]` |  | docker/compose/docker-compose.mariadb.yml:34, src/paperless/settings/custom.py:296 | mariadb | provider | alternative relational database | SQL connection through mysqlclient |
| SQLite | database | external |  |  | One of the three database engines, and the default. |  | `[{"at": "src/paperless/settings/custom.py:248", "has": "db.sqlite3"}]` |  | src/paperless/settings/custom.py:247 | sqlite | provider | relational database when none is configured | a file in the data folder |
| Valkey | coda | external |  |  | The broker of the compose files. |  | `[{"at": "docker/compose/docker-compose.postgres.yml:29", "has": "valkey/valkey:9-alpine"}]` |  | docker/compose/docker-compose.postgres.yml:29, src/paperless/settings/__init__.py:707 | valkey | provider | task broker, task results, cache and message channel of the web socket | Redis protocol |
| Redis | coda | external |  |  | The broker of the development setups. |  | `[{"at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:25", "has": "redis:7"}]` |  | .devcontainer/docker-compose.devcontainer.sqlite-tika.yml:25, scripts/start_services.sh:4 | redis | provider | the same broker in the development container | Redis protocol |
| Tika | servizio o API | external |  |  | The optional Apache Tika server. |  | `[{"at": "docker/compose/docker-compose.postgres-tika.yml:79", "has": "apache/tika"}]` |  | docker/compose/docker-compose.postgres-tika.yml:79, src/paperless/parsers/tika.py:182 | apachetika | provider | text extraction from office files and HTML | HTTP calls |
| Gotenberg | servizio o API | external |  |  | The optional Gotenberg server. |  | `[{"at": "docker/compose/docker-compose.postgres-tika.yml:70", "has": "gotenberg/gotenberg"}]` |  | docker/compose/docker-compose.postgres-tika.yml:70, src/paperless/parsers/tika.py:188 | gotenberg | provider | conversion of office files and HTML to PDF | HTTP calls |
| GreenMail | servizio o API | external |  |  | A test mail server. |  | `[{"at": "docker/compose/docker-compose.ci-test.yml:27", "has": "greenmail/standalone"}]` |  | docker/compose/docker-compose.ci-test.yml:27 | greenmail | provider | IMAP server of the live tests | mail protocol |
| Nginx | gateway | external |  |  | It serves remote images to the tests of the mail parser. |  | `[{"at": "docker/compose/docker-compose.ci-test.yml:38", "has": "nginx:1.31.7-alpine"}]` |  | docker/compose/docker-compose.ci-test.yml:38 | nginx | provider | static file server of the live tests | HTTP calls |
| SMTP server | servizio o API | external |  |  | The configured mail server for outgoing messages. |  | `[{"at": "src/paperless/settings/__init__.py:293", "has": "PAPERLESS_EMAIL_HOST"}]` |  | src/paperless/settings/__init__.py:293 |  | provider | outgoing e-mail | mail protocol |
| IMAP server | servizio o API | external |  |  | The mailbox of any provider that a person configures. |  | `[{"at": "src/paperless_mail/mail.py:519", "has": "def get_mailbox"}]` |  | src/paperless_mail/mail.py:519 |  | piattaforma di integrazione | source of mails and attachments | mail protocol |
| Gmail | servizio o API | external |  |  | Google mailboxes connected with OAuth. |  | `[{"at": "src/paperless_mail/views.py:298", "has": "imap.gmail.com"}]` |  | src/paperless_mail/oauth.py:25, src/paperless_mail/views.py:298 | google.gmail | piattaforma di integrazione | source of mails and attachments | OAuth authorization, then IMAP |
| Microsoft Outlook | servizio o API | external |  |  | Microsoft mailboxes connected with OAuth. |  | `[{"at": "src/paperless_mail/views.py:311", "has": "outlook.office365.com"}]` |  | src/paperless_mail/oauth.py:34, src/paperless_mail/views.py:311 | microsoft.outlook | piattaforma di integrazione | source of mails and attachments | OAuth authorization, then IMAP |
| Openai | servizio o API | external |  |  | The OpenAI-like backend of the AI features. |  | `[{"at": "src/paperless_ai/client.py:107", "has": "OpenAILike("}]` |  | src/paperless_ai/client.py:107, src/paperless_ai/embedding.py:53 | openai | provider | language model and embeddings, or any server with the same API | API calls |
| Ollama | servizio o API | external |  |  | The Ollama backend of the AI features. |  | `[{"at": "src/paperless_ai/client.py:72", "has": "Ollama("}]` |  | src/paperless_ai/client.py:72, src/paperless_ai/embedding.py:89 | ollama | provider | language model and embeddings on an own server | API calls |
| Hugging Face | servizio o API | external |  |  | The hub from which the embedding model is downloaded. |  | `[{"at": "src/paperless_ai/embedding.py:74", "has": "HuggingFaceEmbedding"}]` |  | src/paperless_ai/embedding.py:74 | huggingface | provider | source of the local embedding model | download of the model files |
| Azure AI Document Intelligence | servizio o API | external |  |  | The only remote OCR engine. |  | `[{"at": "src/paperless/parsers/remote.py:485", "has": "begin_analyze_document"}]` |  | src/paperless/parsers/remote.py:467 | azure.documentintelligence | provider | remote OCR | API calls |
| GitHub | servizio o API | external |  |  | The releases of the project. |  | `[{"at": "src/documents/views.py:4312", "has": "api.github.com"}]` |  | src/documents/views.py:4312 | github | provider | source of the newest version number, and home of the code | API calls |
| Identity provider | autenticazione | external |  |  | Any provider named in PAPERLESS_SOCIALACCOUNT_PROVIDERS; the repository names none. |  | `[{"at": "src/paperless/settings/__init__.py:333", "has": "SOCIALACCOUNT_PROVIDERS"}]` |  | src/paperless/settings/__init__.py:333 |  | provider | sign-in with an account of others | OAuth or OpenID Connect, configured at run time |
| Authenticating proxy | gateway | external |  |  | A reverse proxy that has already signed the person in. |  | `[{"at": "src/paperless/auth.py:53", "has": "HttpRemoteUserMiddleware"}]` |  | src/paperless/auth.py:53 |  | provider | sign-in in front of the server | a request header with the user name |
| Webhook receiver | servizio o API | external |  |  | Any server named in a workflow action. |  | `[{"at": "src/documents/workflows/webhooks.py:63", "has": "client.post("}]` |  | src/documents/workflows/webhooks.py:63 |  | piattaforma di integrazione | receiver of workflow webhooks | HTTP calls to the address of the workflow |
| Github Actions | servizio o API | external |  |  | It runs the continuous integration. |  | `[{"at": ".github/workflows/ci-backend.yml:94", "has": "actions/checkout"}]` |  | .github/workflows/ci-backend.yml | github.actions | provider | runner of the workflows | workflow files |
| GitHub Container Registry | servizio o API | external |  |  | The registry the compose files pull from. |  | `[{"at": ".github/workflows/ci-docker.yml:20", "has": "ghcr.io"}]` |  | .github/workflows/ci-docker.yml:20 |  | provider | registry of the container image | image push and pull |
| Docker Hub | servizio o API | external |  |  | It receives a copy of the published images. |  | `[{"at": ".github/workflows/ci-docker.yml:246", "has": "docker.io/paperlessngx"}]` |  | .github/workflows/ci-docker.yml:246 | docker-hub | provider | copy of the container image | image push |
| Quay | servizio o API | external |  |  | It receives a copy of the published images. |  | `[{"at": ".github/workflows/ci-docker.yml:257", "has": "quay.io/paperlessngx"}]` |  | .github/workflows/ci-docker.yml:257 | quay | provider | copy of the container image | image push |
| Codecov | servizio o API | external |  |  | It collects coverage. |  | `[{"at": ".github/workflows/ci-backend.yml:140", "has": "codecov/codecov-action"}]` |  | .github/workflows/ci-backend.yml:140 | codecov | provider | test results and coverage reports | upload from the workflows |
| Crowdin | servizio o API | external |  |  | The translation platform. |  | `[{"at": ".github/workflows/crowdin.yml:25", "has": "crowdin/github-action"}]` |  | .github/workflows/crowdin.yml:25, crowdin.yml | crowdin | piattaforma di integrazione | source of the translations | two-way synchronisation from a workflow |
| Github Pages | servizio o API | external |  |  | It serves the documentation. |  | `[{"at": ".github/workflows/ci-docs.yml:115", "has": "actions/deploy-pages"}]` |  | .github/workflows/ci-docs.yml:115 | github.pages | provider | host of the documentation site | deployment from a workflow |
| GitHub CodeQL | servizio o API | external |  |  | It scans the code for defects. |  | `[{"at": ".github/workflows/codeql-analysis.yml:42", "has": "github/codeql-action/init"}]` |  | .github/workflows/codeql-analysis.yml:42 | github.codeql | provider | code scanning | workflow action |

## 4. Flows

### Document upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, App frame, Document upload API, Scratch folder, Valkey, Document consumption, Document, Originals, Archive versions, Thumbnails, Search index, Status web socket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App frame | Upload button or dropped files |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | a filed document |
| valore mostrato | App frame | the progress of the upload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | App frame | the files | attiva | src-ui/src/app/components/app-frame/app-frame.component.ts:575 | uploadFiles( |
| 2 | App frame | Document upload API | one file | chiama | src-ui/src/app/services/rest/document.service.ts:320 | post_document |
| 3 | Document upload API | Scratch folder | the file | scrive | src/documents/views.py:3456 | write_bytes |
| 4 | Document upload API | Valkey | a consumption task | trasferisce | src/documents/views.py:3482 | consume_file.apply_async |
| 5 | Valkey | Document consumption | the consumption task | attiva | src/documents/tasks.py:184 | @shared_task |
| 6 | Scratch folder | Document consumption | the file | legge | src/documents/consumer.py:419 | copy_file_with_basic_stats |
| 7 | Document consumption | Document | the text and metadata | scrive | src/documents/consumer.py:907 | Document.objects.create |
| 8 | Document consumption | Originals | the original file | scrive | src/documents/consumer.py:714 | self._write( |
| 9 | Document consumption | Thumbnails | the thumbnail | scrive | src/documents/consumer.py:723 | document.thumbnail_path |
| 10 | Document consumption | Archive versions | the archive PDF | scrive | src/documents/consumer.py:750 | archive_path |
| 11 | Document consumption | Search index | the document text | scrive | src/documents/signals/handlers.py:806 | add_or_update(document) |
| 12 | Document consumption | Valkey | the progress | trasferisce | src/documents/plugins/helpers.py:116 | group_send |
| 13 | Valkey | Status web socket | the progress | attiva | src/paperless/consumers.py:79 | def status_update |
| 14 | Status web socket | App frame | the progress | trasferisce | src/paperless/consumers.py:83 | self.send(json.dumps(event)) |

### Consumption of a dropped file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | User, Consumption folder, Consumer, Valkey, Document consumption, Document, Originals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Consumption folder | a file appears |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | a filed document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Consumption folder | a file | scrive | docker/compose/docker-compose.postgres.yml:54 | ./consume: |
| 2 | Consumption folder | Consumer | new and changed files | legge | src/documents/management/commands/document_consumer.py:639 | for changes in watch( |
| 3 | Consumer | Valkey | a consumption task | trasferisce | src/documents/management/commands/document_consumer.py:360 | consume_file.apply_async |
| 4 | Valkey | Document consumption | the consumption task | attiva | src/documents/tasks.py:184 | @shared_task |
| 5 | Document consumption | Document | the text and metadata | scrive | src/documents/consumer.py:907 | Document.objects.create |
| 6 | Document consumption | Originals | the original file | scrive | src/documents/consumer.py:714 | self._write( |
| 7 | Document consumption | Consumption folder | the removal of the taken file | scrive | src/documents/consumer.py:774 | original_file.unlink() |

### Scan splitting by barcode

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Document consumption, Barcode reading, Valkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Document consumption | a consumption task |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Valkey | one new task per document of the scan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document consumption | Barcode reading | the scanned file | chiama | src/documents/tasks.py:211 | BarcodePlugin |
| 2 | Barcode reading | Valkey | a consumption task per part | trasferisce | src/documents/barcodes.py:215 | consume_file.apply_async |
| 3 | Valkey | Document consumption | each part | attiva | src/documents/tasks.py:184 | @shared_task |

### Scheduled mail import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Scheduler, Check all e-mail accounts, Valkey, Mail fetching, Mail account, IMAP server, Scratch folder, Document consumption, Processed mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | every ten minutes by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Processed mail | the mail is recorded as processed |
| evento emesso | Document consumption | one consumption per attachment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Check all e-mail accounts | the due time | attiva | src/paperless/settings/custom.py:84 | */10 * * * * |
| 2 | Check all e-mail accounts | Valkey | a mail task | trasferisce | src/paperless/settings/custom.py:85 | process_mail_accounts |
| 3 | Valkey | Mail fetching | the mail task | attiva | src/paperless_mail/tasks.py:22 | @shared_task |
| 4 | Mail account | Mail fetching | the accounts | legge | src/paperless_mail/tasks.py:35 | MailAccount.objects.all() |
| 5 | Mail fetching | IMAP server | the search of a rule | chiama | src/paperless_mail/mail.py:829 | M.fetch( |
| 6 | Mail fetching | Scratch folder | the attachments or the whole mail | scrive | src/paperless_mail/mail.py:1064 | SCRATCH_DIR |
| 7 | Mail fetching | Valkey | consumption tasks and the mail action after them | trasferisce | src/paperless_mail/mail.py:378 | chord( |
| 8 | Valkey | Document consumption | each attachment | attiva | src/documents/tasks.py:184 | @shared_task |
| 9 | Mail fetching | IMAP server | the mark, move or deletion of the mail | scrive | src/paperless_mail/mail.py:289 | post_consume |
| 10 | Mail fetching | Processed mail | the outcome | scrive | src/paperless_mail/mail.py:297 | ProcessedMail.objects.create |

### Mail fetch of one account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Mail Settings, Mail API, Valkey, Mail fetching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mail Settings | Process mail of an account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Mail fetching | the account is read now |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mail Settings | the account to process | attiva | src-ui/src/app/components/manage/mail/mail.component.ts:226 | processAccount(account) |
| 2 | Mail Settings | Mail API | the account | chiama | src-ui/src/app/services/rest/mail-account.service.ts:50 | 'process' |
| 3 | Mail API | Valkey | a mail task for the account | trasferisce | src/paperless_mail/views.py:173 | process_mail_accounts.apply_async |
| 4 | Valkey | Mail fetching | the mail task | attiva | src/paperless_mail/tasks.py:22 | @shared_task |

### Gmail account connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Mail Settings, Configuration API, Gmail, Mail API, Mail account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mail Settings | Connect Gmail Account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mail account | a connected mailbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration API | Mail Settings | the authorization address | trasferisce | src/documents/views.py:4245 | gmail_oauth_url |
| 2 | User | Mail Settings | the choice to connect | attiva | src-ui/src/app/components/manage/mail/mail.component.html:17 | gmailOAuthUrl |
| 3 | Mail Settings | Gmail | the authorization request | chiama | src-ui/src/app/components/manage/mail/mail.component.html:17 | [href]="gmailOAuthUrl" |
| 4 | Gmail | Mail API | the authorization code | chiama | src/paperless/urls.py:272 | OauthCallbackView |
| 5 | Mail API | Gmail | the code, for the tokens | chiama | src/paperless_mail/views.py:306 | get_gmail_access_token |
| 6 | Mail API | Mail account | the new account with its tokens | scrive | src/paperless_mail/views.py:333 | update_or_create |

### Outlook account connection

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Mail Settings, Microsoft Outlook, Mail API, Mail account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mail Settings | Connect Outlook Account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mail account | a connected mailbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mail Settings | the choice to connect | attiva | src-ui/src/app/components/manage/mail/mail.component.ts:79 | OUTLOOK_OAUTH_URL |
| 2 | Mail Settings | Microsoft Outlook | the authorization request | chiama | src-ui/src/app/components/manage/mail/mail.component.html:22 | outlookOAuthUrl |
| 3 | Microsoft Outlook | Mail API | the authorization code | chiama | src/paperless/urls.py:272 | OauthCallbackView |
| 4 | Mail API | Microsoft Outlook | the code, for the tokens | chiama | src/paperless_mail/views.py:320 | get_outlook_access_token |
| 5 | Mail API | Mail account | the new account with its tokens | scrive | src/paperless_mail/views.py:333 | update_or_create |

### Mail account test

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Mail Settings, Mail API, IMAP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mail Settings | Test of the mail account |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Mail Settings | whether the sign-in worked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mail Settings | the account data | attiva | src-ui/src/app/components/common/edit-dialog/mail-account-edit-dialog/mail-account-edit-dialog.component.ts:87 | .test( |
| 2 | Mail Settings | Mail API | the account data | chiama | src-ui/src/app/services/rest/mail-account.service.ts:46 | 'test/' |
| 3 | Mail API | IMAP server | a sign-in | chiama | src/paperless_mail/views.py:162 | mailbox_login(M, account) |
| 4 | Mail API | Mail Settings | the result | trasferisce | src/paperless_mail/views.py:163 | success |

### Mail token refresh

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Mail fetching, Gmail, Microsoft Outlook, Mail account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Mail fetching | the access token has expired |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Mail account | a valid token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mail fetching | Gmail | the refresh token | chiama | src/paperless_mail/oauth.py:99 | refresh_token |
| 2 | Mail fetching | Microsoft Outlook | the refresh token | chiama | src/paperless_mail/oauth.py:105 | refresh_token |
| 3 | Mail fetching | Mail account | the new access token | scrive | src/paperless_mail/oauth.py:119 | account.save() |

### Office document conversion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Document consumption, Office parser, Tika, Gotenberg |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Document consumption | an office file is consumed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Office parser | text and PDF of the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document consumption | Office parser | the file | chiama | src/documents/consumer.py:502 | parser_class() |
| 2 | Office parser | Tika | the file, for its text | chiama | src/paperless/parsers/tika.py:248 | as_text.from_file |
| 3 | Office parser | Gotenberg | the file, for its PDF | chiama | src/paperless/parsers/tika.py:423 | libre_office.to_pdf |

### E-mail rendering

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Document consumption, E-mail parser, Tika, Gotenberg |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Document consumption | an e-mail file is consumed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | E-mail parser | text and PDF of the mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document consumption | E-mail parser | the .eml file | chiama | src/documents/consumer.py:502 | parser_class() |
| 2 | E-mail parser | Tika | the HTML, for its text | chiama | src/paperless/parsers/mail.py:521 | from_buffer |
| 3 | E-mail parser | Gotenberg | the HTML page of the mail, for a PDF | chiama | src/paperless/parsers/mail.py:720 | chromium.html_to_pdf |

### Remote OCR

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Document consumption, Remote OCR parser, Azure AI Document Intelligence |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Document consumption | a file is consumed with remote OCR |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Remote OCR parser | text and PDF |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document consumption | Remote OCR parser | the file | chiama | src/documents/consumer.py:502 | parser_class() |
| 2 | Remote OCR parser | Azure AI Document Intelligence | the file | chiama | src/paperless/parsers/remote.py:485 | begin_analyze_document |
| 3 | Azure AI Document Intelligence | Remote OCR parser | the searchable PDF | trasferisce | src/paperless/parsers/remote.py:499 | get_analyze_result_pdf |

### Document list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Documents, Documents API, Search index, Document |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | filters of the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Documents | the matching documents |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Documents | filters and search terms | attiva | src-ui/src/app/app-routing.module.ts:45 | DocumentListComponent |
| 2 | Documents | Documents API | the filters | chiama | src-ui/src/app/services/document-list-view.service.ts:357 | .listFiltered( |
| 3 | Search index | Documents API | the search terms | legge | src/documents/views.py:2721 | get_backend() |
| 4 | Document | Documents API | the page of documents | legge | src/documents/views.py:2571 | def list |

### Global search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Global search box, Search API, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Global search box | typed text |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Global search box | documents and objects found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Global search box | the search terms | attiva | src-ui/src/app/components/app-frame/global-search/global-search.component.ts:138 | globalSearch( |
| 2 | Global search box | Search API | the search terms | chiama | src-ui/src/app/services/rest/search.service.ts:57 | GlobalSearchResult |
| 3 | Search index | Search API | the search terms | legge | src/documents/views.py:3756 | search_ids |

### Search term completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Filter editor, Search API, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Filter editor | typed text |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Filter editor | the proposed terms |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Filter editor | the typed text | attiva | src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1441 | autocomplete( |
| 2 | Filter editor | Search API | the last word | chiama | src-ui/src/app/services/rest/search.service.ts:46 | this.http.get |
| 3 | Search index | Search API | the last word | legge | src/documents/views.py:3679 | autocomplete( |

### Document edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Document, Search index, Workflow engine, Valkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the new values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the changed fields | attiva | src-ui/src/app/components/document-detail/document-detail.component.ts:1362 | .patch( |
| 2 | Document details | Documents API | the changed fields | chiama | src-ui/src/app/services/rest/document.service.ts:313 | this.http.patch<Document> |
| 3 | Documents API | Document | the changed fields | scrive | src/documents/views.py:1270 | def update |
| 4 | Documents API | Workflow engine | the changed document | attiva | src/documents/views.py:1311 | document_updated.send |
| 5 | Documents API | Search index | the changed document | scrive | src/documents/views.py:1317 | get_backend() |
| 6 | Documents API | Valkey | the notice that the document changed | trasferisce | src/documents/signals/handlers.py:851 | send_document_updated |

### Document file rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Document update, Media lock, Originals, Archive versions, Document |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Document update | a document, its tags or a custom field value is saved |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Originals | the file at its new path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document update | Media lock | the lock | usa | src/documents/signals/handlers.py:480 | FileLock(settings.MEDIA_LOCK) |
| 2 | Document update | Originals | the new file name | scrive | src/documents/signals/handlers.py:509 | ORIGINALS_DIR |
| 3 | Document update | Archive versions | the new file name | scrive | src/documents/signals/handlers.py:546 | ARCHIVE_DIR |
| 4 | Document update | Document | the new file names | scrive | src/documents/signals/handlers.py:585 | update(**updates) |

### Bulk edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk operations API, Valkey, Bulk operations, Document, Search index, Audit log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | a change on the selection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the new values on every document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the selection and the change | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:352 | .bulkEdit( |
| 2 | Bulk editor | Bulk operations API | the selection and the change | chiama | src-ui/src/app/services/rest/document.service.ts:343 | bulk_edit |
| 3 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 4 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 5 | Bulk operations | Document | the new values | scrive | src/documents/bulk_operations.py:155 | method(document_ids |
| 6 | Bulk operations | Audit log entry | old and new values | scrive | src/documents/bulk_operations.py:161 | LogEntry.objects.log_create |
| 7 | Bulk operations | Search index | the changed documents | scrive | src/documents/tasks.py:336 | batch_update() |

### PDF editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Bulk editor, Bulk operations API, Valkey, Bulk operations, Scratch folder, Document consumption |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | PDF Editor |
| controllo dell'interfaccia | Bulk editor | Rotate or Merge |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Document consumption | the edited PDF becomes a version or a document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the page operations | attiva | src-ui/src/app/components/document-detail/document-detail.component.ts:1990 | editPdfDocuments( |
| 2 | Document details | Bulk operations API | the page operations | chiama | src-ui/src/app/services/rest/document.service.ts:419 | edit_pdf |
| 3 | Bulk editor | Bulk operations API | the documents to rotate or merge | chiama | src-ui/src/app/services/rest/document.service.ts:392 | 'merge' |
| 4 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 5 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 6 | Bulk operations | Scratch folder | the new PDF | scrive | src/documents/bulk_edit.py:133 | SCRATCH_DIR |
| 7 | Bulk operations | Valkey | a consumption task for the new PDF | trasferisce | src/documents/bulk_edit.py:997 | consume_file.apply_async |
| 8 | Valkey | Document consumption | the consumption task | attiva | src/documents/tasks.py:184 | @shared_task |

### Document reprocess

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk operations API, Valkey, Bulk operations, Document reprocessing, Document, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Reprocess |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | text, archive and thumbnail made again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the selection | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1022 | reprocessDocuments( |
| 2 | Bulk editor | Bulk operations API | the selection | chiama | src-ui/src/app/services/rest/document.service.ts:365 | reprocess |
| 3 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 4 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 5 | Bulk operations | Valkey | a reprocess task per document | trasferisce | src/documents/bulk_edit.py:461 | update_document_content_maybe_archive_file.apply_async |
| 6 | Valkey | Document reprocessing | the reprocess task | attiva | src/documents/tasks.py:372 | @shared_task |
| 7 | Document reprocessing | Document | the new text | scrive | src/documents/tasks.py:460 | update( |
| 8 | Document reprocessing | Search index | the new text | scrive | src/documents/tasks.py:499 | add_or_update |

### Document suggestions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Classifier model, Valkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Suggest |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document details | the proposed attributes and dates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the request | attiva | src-ui/src/app/components/document-detail/document-detail.component.ts:1140 | getSuggestions( |
| 2 | Document details | Documents API | the document | chiama | src-ui/src/app/services/rest/document.service.ts:453 | suggestions |
| 3 | Valkey | Documents API | cached suggestions | legge | src/documents/views.py:1553 | get_suggestion_cache |
| 4 | Classifier model | Documents API | the model | legge | src/documents/views.py:1559 | load_classifier() |
| 5 | Documents API | Valkey | the suggestions | scrive | src/documents/views.py:1590 | set_suggestions_cache |

### AI document suggestions

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Document details, Documents API, AI suggestions, LLM index, Openai, Ollama, Valkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Suggest, with AI on |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document details | the proposed title, attributes and dates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the request | attiva | src-ui/src/app/components/document-detail/document-detail.component.ts:1139 | getAiSuggestions( |
| 2 | Document details | Documents API | the document | chiama | src-ui/src/app/services/rest/document.service.ts:459 | ai_suggestions |
| 3 | Documents API | AI suggestions | the document | chiama | src/documents/views.py:1667 | get_ai_document_classification |
| 4 | LLM index | AI suggestions | similar documents | legge | src/paperless_ai/indexing.py:706 | read_store() |
| 5 | AI suggestions | Openai | the prompt with the document text | chiama | src/paperless_ai/client.py:159 | chat_with_tools |
| 6 | AI suggestions | Ollama | the prompt with the document text | chiama | src/paperless_ai/client.py:138 | self.llm.chat( |
| 7 | Documents API | Valkey | the suggestions | scrive | src/documents/views.py:1711 | set_llm_suggestions_cache |

### Document chat

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Chat box, Chat API, LLM index, Openai, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat box | a question |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Chat box | the answer with its sources |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat box | the question | attiva | src-ui/src/app/components/chat/chat/chat.component.ts:128 | streamChat( |
| 2 | Chat box | Chat API | the question | chiama | src-ui/src/app/services/chat.service.ts:65 | documents/chat/ |
| 3 | LLM index | Chat API | the nearest text chunks | legge | src/paperless_ai/chat.py:155 | read_store() |
| 4 | Chat API | Openai | the question with the chunks | chiama | src/paperless_ai/chat.py:185 | AIClient() |
| 5 | Chat API | Ollama | the question with the chunks | chiama | src/paperless_ai/chat.py:185 | AIClient() |
| 6 | Chat API | Chat box | the streamed answer | trasferisce | src/documents/views.py:2477 | StreamingHttpResponse |

### Note on a document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Note, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Add note |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Note | a new note |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the note | attiva | src-ui/src/app/components/document-notes/document-notes.component.ts:84 | addNote( |
| 2 | Document details | Documents API | the note | chiama | src-ui/src/app/services/rest/document-notes.service.ts:23 | 'notes' |
| 3 | Documents API | Note | the note | scrive | src/documents/views.py:1908 | Note.objects.create |
| 4 | Documents API | Search index | the document with its note | scrive | src/documents/views.py:1930 | add_or_update(doc) |

### New document version

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Valkey, Document consumption, Document |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Add version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | a new version of the document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the file | attiva | src-ui/src/app/components/document-detail/document-version-dropdown/document-version-dropdown.component.ts:216 | uploadVersion( |
| 2 | Document details | Documents API | the file | chiama | src-ui/src/app/services/rest/document.service.ts:268 | update_version |
| 3 | Documents API | Valkey | a consumption task | trasferisce | src/documents/views.py:2220 | consume_file.apply_async |
| 4 | Valkey | Document consumption | the consumption task | attiva | src/documents/tasks.py:184 | @shared_task |
| 5 | Document consumption | Document | the new version | scrive | src/documents/consumer.py:641 | original_document.save() |

### Document download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Originals, Archive versions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Download |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Document details | the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the choice of original or archive | attiva | src-ui/src/app/components/document-detail/document-detail.component.ts:1647 | downloadUrl |
| 2 | Document details | Documents API | the document | chiama | src-ui/src/app/services/rest/document.service.ts:248 | download |
| 3 | Originals | Documents API | the original file | legge | src/documents/views.py:1435 | serve_file( |
| 4 | Archive versions | Documents API | the archive PDF | legge | src/documents/views.py:1435 | serve_file( |

### Bulk download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk download API, Originals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Download |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Bulk editor | a ZIP file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the selection | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:994 | .bulkDownload( |
| 2 | Bulk editor | Bulk download API | the selection | chiama | src-ui/src/app/services/rest/document.service.ts:473 | bulk_download |
| 3 | Originals | Bulk download API | the files | legge | src/documents/bulk_download.py:77 | def add_document |

### E-mail of documents

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | User, Document details, Documents API, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Email |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | an e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | addresses, subject and message | attiva | src-ui/src/app/components/common/email-document-dialog/email-document-dialog.component.ts:38 | emailDocuments( |
| 2 | Document details | Documents API | addresses, subject and message | chiama | src-ui/src/app/services/rest/document.service.ts:498 | 'email' |
| 3 | Documents API | SMTP server | the message with the files | chiama | src/documents/mail.py:71 | email.send() |

### Share link creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Share links, Share links API, Share link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Share links | Create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Share link | a public address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Share links | document, version and expiration | attiva | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.ts:128 | createLinkForDocument( |
| 2 | Share links | Share links API | document, version and expiration | chiama | src-ui/src/app/services/rest/share-link.service.ts:27 | this.http.post<ShareLink> |
| 3 | Share links API | Share link | the new link | scrive | src/documents/views.py:4664 | class ShareLinkViewSet |

### Share link bundle creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Share links API, Share link bundle, Valkey, Share link bundle build, Share link bundle files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Create share link bundle |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Share link bundle files | the ZIP is ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the selection | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1186 | .createBundle( |
| 2 | Bulk editor | Share links API | the documents | chiama | src-ui/src/app/services/rest/share-link-bundle.service.ts:22 | ShareLinkBundleSummary |
| 3 | Share links API | Share link bundle | the new bundle | scrive | src/documents/views.py:4774 | serializer.save( |
| 4 | Share links API | Valkey | a build task | trasferisce | src/documents/views.py:4793 | build_share_link_bundle.apply_async |
| 5 | Valkey | Share link bundle build | the build task | attiva | src/documents/tasks.py:870 | @shared_task |
| 6 | Share link bundle build | Share link bundle files | the ZIP | scrive | src/documents/tasks.py:919 | shutil.move |
| 7 | Share link bundle build | Share link bundle | the state and size | scrive | src/documents/tasks.py:926 | bundle.save( |

### Share link opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Link recipient, Shared link page, Share link, Share link bundle, Share link bundle files, Originals |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Shared link page | GET /share/{slug} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Link recipient | the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Link recipient | Shared link page | the address | chiama | src/paperless/urls.py:301 | share/ |
| 2 | Share link | Shared link page | the link and its expiration | legge | src/documents/views.py:4845 | ShareLink.objects.filter |
| 3 | Originals | Shared link page | the file | legge | src/documents/views.py:4853 | serve_file( |
| 4 | Share link bundle | Shared link page | the bundle and its state | legge | src/documents/views.py:4864 | ShareLinkBundle.objects.filter |
| 5 | Share link bundle files | Shared link page | the ZIP | legge | src/documents/views.py:4896 | FileResponse( |

### Expired bundle cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Cleanup expired share link bundles, Valkey, Share link bundle build, Share link bundle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | daily at 02:00 by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Share link bundle | expired bundles are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Cleanup expired share link bundles | the due time | attiva | src/paperless/settings/custom.py:161 | 0 2 * * * |
| 2 | Cleanup expired share link bundles | Valkey | a cleanup task | trasferisce | src/paperless/settings/custom.py:162 | cleanup_expired_share_link_bundles |
| 3 | Valkey | Share link bundle build | the cleanup task | attiva | src/documents/tasks.py:962 | @shared_task |
| 4 | Share link bundle build | Share link bundle | the deletion of expired bundles | scrive | src/documents/tasks.py:973 | bundle.delete() |

### Document deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk operations API, Valkey, Bulk operations, Document, Search index, Status web socket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Delete |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the documents are in the trash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the selection | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:979 | deleteDocuments( |
| 2 | Bulk editor | Bulk operations API | the selection | chiama | src-ui/src/app/services/rest/document.service.ts:355 | 'delete' |
| 3 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 4 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 5 | Bulk operations | Document | the mark of deletion | scrive | src/documents/bulk_edit.py:414 | delete(transaction_id |
| 6 | Bulk operations | Search index | the removal | scrive | src/documents/bulk_edit.py:420 | batch.remove(id) |
| 7 | Bulk operations | Valkey | the deleted documents | trasferisce | src/documents/bulk_edit.py:423 | send_documents_deleted |
| 8 | Valkey | Status web socket | the deleted documents | attiva | src/paperless/consumers.py:85 | def documents_deleted |

### Trash restore

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Trash, Trash API, Document, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Trash | Restore |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the documents are back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Trash | the documents | attiva | src-ui/src/app/components/admin/trash/trash.component.ts:172 | restoreDocuments( |
| 2 | Trash | Trash API | the documents | chiama | src-ui/src/app/services/trash.service.ts:55 | trash/ |
| 3 | Trash API | Document | the restored documents | scrive | src/documents/views.py:5614 | doc.restore |
| 4 | Trash API | Search index | the restored documents | scrive | src/documents/views.py:5619 | add_or_update_ids |

### Trash emptying by a person

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Trash, Trash API, Trash emptying, Document, Originals, Archive versions, Thumbnails, Trash folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Trash | Empty trash |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the documents are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Trash | the documents | attiva | src-ui/src/app/components/admin/trash/trash.component.ts:124 | emptyTrash( |
| 2 | Trash | Trash API | the documents | chiama | src-ui/src/app/services/trash.service.ts:51 | trash/ |
| 3 | Trash API | Trash emptying | the documents | chiama | src/documents/views.py:5623 | empty_trash(doc_ids |
| 4 | Trash emptying | Document | the final deletion | scrive | src/documents/tasks.py:536 | documents.delete() |
| 5 | Trash emptying | Originals | the removal of the file | scrive | src/documents/signals/handlers.py:388 | filename.unlink() |
| 6 | Trash emptying | Archive versions | the removal of the file | scrive | src/documents/signals/handlers.py:388 | filename.unlink() |
| 7 | Trash emptying | Thumbnails | the removal of the file | scrive | src/documents/signals/handlers.py:388 | filename.unlink() |
| 8 | Trash emptying | Trash folder | the original, when the folder is set | scrive | src/documents/signals/handlers.py:365 | shutil.move |

### Scheduled trash emptying

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Empty trash, Valkey, Trash emptying, Document |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | daily at 01:00 by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | documents past the delay are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Empty trash | the due time | attiva | src/paperless/settings/custom.py:128 | 0 1 * * * |
| 2 | Empty trash | Valkey | a trash task | trasferisce | src/paperless/settings/custom.py:129 | empty_trash |
| 3 | Valkey | Trash emptying | the trash task | attiva | src/documents/tasks.py:517 | @shared_task |
| 4 | Trash emptying | Document | the final deletion | scrive | src/documents/tasks.py:536 | documents.delete() |

### Workflow definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Workflows, Workflows API, Workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workflows | Save of the workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Workflow | a stored workflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Workflows | triggers and actions | attiva | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 | create( |
| 2 | Workflows | Workflows API | triggers and actions | chiama | src-ui/src/app/services/rest/workflow.service.ts:12 | workflows |
| 3 | Workflows API | Workflow | the workflow | scrive | src/documents/views.py:5137 | class WorkflowViewSet |

### Workflow on a new document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Document consumption, Workflow engine, Workflow, Document, Workflow run |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Document consumption | a document was added |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the values of the workflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document consumption | Workflow engine | the new document | attiva | src/documents/consumer.py:682 | document_consumption_finished.send |
| 2 | Workflow | Workflow engine | the workflows of the trigger | legge | src/documents/signals/handlers.py:905 | get_workflows_for_trigger |
| 3 | Workflow engine | Document | the assigned values | scrive | src/documents/signals/handlers.py:1036 | document.save( |
| 4 | Workflow engine | Workflow run | the run | scrive | src/documents/signals/handlers.py:1047 | WorkflowRun.objects.create |

### Scheduled workflow run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Scheduler, Check and run scheduled workflows, Valkey, Scheduled workflow check, Workflow, Document, Workflow engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | hourly by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Workflow engine | the due workflows run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Check and run scheduled workflows | the due time | attiva | src/paperless/settings/custom.py:139 | 5 */1 * * * |
| 2 | Check and run scheduled workflows | Valkey | a check task | trasferisce | src/paperless/settings/custom.py:140 | check_scheduled_workflows |
| 3 | Valkey | Scheduled workflow check | the check task | attiva | src/documents/tasks.py:554 | @shared_task |
| 4 | Workflow | Scheduled workflow check | the scheduled workflows | legge | src/documents/tasks.py:566 | get_workflows_for_trigger |
| 5 | Document | Scheduled workflow check | the documents that are due | legge | src/documents/tasks.py:587 | Document.objects.filter |
| 6 | Scheduled workflow check | Workflow engine | workflow and document | chiama | src/documents/tasks.py:683 | run_workflows( |

### Manual workflow run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk operations API, Valkey, Bulk operations, Workflow engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Run workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Workflow engine | the workflow runs on the selection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the workflow and the documents | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:324 | run_workflow |
| 2 | Bulk editor | Bulk operations API | the workflow and the documents | chiama | src-ui/src/app/services/rest/document.service.ts:343 | bulk_edit |
| 3 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 4 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 5 | Bulk operations | Workflow engine | the workflow and the documents | chiama | src/documents/bulk_edit.py:480 | run_workflows_for_documents( |

### Workflow webhook

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Workflow engine, Valkey, Webhook delivery, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Workflow engine | a webhook action runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Webhook receiver | a webhook call |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflow engine | Valkey | a webhook task | trasferisce | src/documents/workflows/actions.py:277 | send_webhook.apply_async |
| 2 | Valkey | Webhook delivery | the webhook task | attiva | src/documents/workflows/webhooks.py:13 | @shared_task |
| 3 | Webhook delivery | Webhook receiver | the data or the file of the document | chiama | src/documents/workflows/webhooks.py:63 | client.post( |

### Workflow e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Workflow engine, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Workflow engine | an e-mail action runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | an e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflow engine | SMTP server | the message, with the document when asked | chiama | src/documents/workflows/actions.py:192 | send_email( |

### Workflow AI suggestions

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Workflow engine, Valkey, AI suggestions, Openai, Ollama, Document, Search index update |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Workflow engine | an AI action runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the suggested values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workflow engine | Valkey | a suggestion task | trasferisce | src/documents/signals/handlers.py:1019 | apply_ai_suggestions.delay_on_commit |
| 2 | Valkey | AI suggestions | the suggestion task | attiva | src/documents/tasks.py:817 | @shared_task |
| 3 | AI suggestions | Openai | the prompt with the document text | chiama | src/paperless_ai/client.py:159 | chat_with_tools |
| 4 | AI suggestions | Ollama | the prompt with the document text | chiama | src/paperless_ai/client.py:138 | self.llm.chat( |
| 5 | AI suggestions | Document | the chosen fields | scrive | src/documents/workflows/ai.py:113 | def apply_ai_suggestions_to_document |
| 6 | AI suggestions | Search index update | the changed document | attiva | src/documents/tasks.py:849 | index_document.delay |

### Attribute creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Attributes, Attributes API, Tag, Correspondent, Document type, Storage path, Custom field |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attributes | Create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Tag | a new attribute |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Attributes | name and matching rule | attiva | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 | create( |
| 2 | Attributes | Attributes API | name and matching rule | chiama | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | this.http.post<T> |
| 3 | Attributes API | Tag | the tag | scrive | src/documents/views.py:597 | class TagViewSet |
| 4 | Attributes API | Correspondent | the correspondent | scrive | src/documents/views.py:542 | class CorrespondentViewSet |
| 5 | Attributes API | Document type | the document type | scrive | src/documents/views.py:686 | class DocumentTypeViewSet |
| 6 | Attributes API | Storage path | the storage path | scrive | src/documents/views.py:4133 | class StoragePathViewSet |
| 7 | Attributes API | Custom field | the custom field | scrive | src/documents/views.py:5193 | class CustomFieldViewSet |

### Storage path test

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Attributes, Attributes API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attributes | the preview of a storage path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Attributes | the resulting path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Attributes | a path template and a document | attiva | src-ui/src/app/components/common/edit-dialog/storage-path-edit-dialog/storage-path-edit-dialog.component.ts:108 | .testPath( |
| 2 | Attributes | Attributes API | a path template and a document | chiama | src-ui/src/app/services/rest/storage-path.service.ts:16 | test/ |
| 3 | Attributes API | Attributes | the resulting path | trasferisce | src/documents/views.py:4177 | def test |

### Attribute deletion in bulk

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Attributes, Attributes API, Tag, Correspondent, Document type |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attributes | Delete of the selection |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Tag | the attributes are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Attributes | the selected attributes | attiva | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:460 | bulk_edit_objects( |
| 2 | Attributes | Attributes API | the selected attributes | chiama | src-ui/src/app/services/rest/abstract-name-filter-service.ts:61 | bulk_edit_objects/ |
| 3 | Attributes API | Tag | the deletion, with the child tags | scrive | src/documents/views.py:5089 | objs.delete() |
| 4 | Attributes API | Correspondent | the deletion | scrive | src/documents/views.py:5089 | objs.delete() |
| 5 | Attributes API | Document type | the deletion | scrive | src/documents/views.py:5089 | objs.delete() |

### Merge of documents as versions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Bulk editor, Bulk operations API, Valkey, Bulk operations, Document, Search index, Document update |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk editor | Merge as versions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | one document with several versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bulk editor | the documents and the root | attiva | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1120 | mergeDocumentsAsVersions( |
| 2 | Bulk editor | Bulk operations API | the documents and the root | chiama | src-ui/src/app/services/rest/document.service.ts:407 | merge_as_versions |
| 3 | Bulk operations API | Valkey | a bulk task | trasferisce | src/documents/views.py:2992 | execute_bulk_operation.apply_async |
| 4 | Valkey | Bulk operations | the bulk task | attiva | src/documents/bulk_operations.py:92 | @shared_task |
| 5 | Bulk operations | Document | the root of each version | scrive | src/documents/bulk_edit.py:759 | bulk_update( |
| 6 | Bulk operations | Search index | the removal of the versions | scrive | src/documents/bulk_edit.py:800 | batch.remove(source_id) |
| 7 | Bulk operations | Valkey | an update task for the root | trasferisce | src/documents/bulk_edit.py:809 | bulk_update_documents.apply_async |
| 8 | Valkey | Document update | the update task | attiva | src/documents/tasks.py:313 | @shared_task |

### Document version deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Document, Search index, Audit log entry, Workflow engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | Delete of a version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Document | the version is in the trash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the version | attiva | src-ui/src/app/components/document-detail/document-version-dropdown/document-version-dropdown.component.ts:144 | .deleteVersion( |
| 2 | Document details | Documents API | the version | chiama | src-ui/src/app/services/rest/document.service.ts:289 | versions/ |
| 3 | Documents API | Document | the deletion of the version | scrive | src/documents/views.py:2303 | version_doc.delete() |
| 4 | Documents API | Search index | the root without the version | scrive | src/documents/views.py:2306 | add_or_update(root_doc) |
| 5 | Documents API | Audit log entry | the deleted version | scrive | src/documents/views.py:2311 | LogEntry.objects.log_create |
| 6 | Documents API | Workflow engine | the changed document | attiva | src/documents/views.py:2328 | document_updated.send |

### Document history

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Document details, Documents API, Audit log entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document details | the history section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Document details | who changed what |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Document details | the visit | attiva | src-ui/src/app/components/document-detail/document-history/document-history.component.ts:59 | getHistory( |
| 2 | Document details | Documents API | the document | chiama | src-ui/src/app/services/rest/document.service.ts:464 | 'history' |
| 3 | Audit log entry | Documents API | the entries of the document | legge | src/documents/views.py:2053 | LogEntry.objects.get_for_object |

### Task dismissal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Tasks, Tasks API, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks | Dismiss |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Task | the tasks are acknowledged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Tasks | the tasks | attiva | src-ui/src/app/components/admin/tasks/tasks.component.ts:348 | dismissTasks( |
| 2 | Tasks | Tasks API | the tasks | chiama | src-ui/src/app/services/tasks.service.ts:98 | acknowledge/ |
| 3 | Tasks API | Task | the acknowledgement | scrive | src/documents/views.py:4542 | update(acknowledged=True) |

### Two-factor activation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, My Profile dialog, Profile API, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | My Profile dialog | Enable |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the account asks for a second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | My Profile dialog | the code of the authenticator | attiva | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.html:124 | activateTotp() |
| 2 | My Profile dialog | Profile API | the secret and the code | chiama | src-ui/src/app/services/profile.service.ts:63 | /totp/ |
| 3 | Profile API | User account | the authenticator | scrive | src/paperless/views.py:337 | totp_auth.TOTP.activate |
| 4 | Profile API | My Profile dialog | the recovery codes | trasferisce | src/paperless/views.py:353 | recovery_codes |

### Processed mail deletion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Mail Settings, Mail API, Processed mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mail Settings | delete in View Processed Mail |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Processed mail | the mails can be fetched again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Mail Settings | the processed mails | attiva | src-ui/src/app/components/manage/mail/processed-mail-dialog/processed-mail-dialog.component.ts:68 | bulk_delete( |
| 2 | Mail Settings | Mail API | the processed mails | chiama | src-ui/src/app/services/rest/processed-mail.service.ts:15 | bulk_delete/ |
| 3 | Mail API | Processed mail | the deletion | scrive | src/paperless_mail/views.py:241 | mails.delete() |

### Index optimization schedule

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Optimize the index, Valkey, Task worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | daily at midnight by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Task worker | a log line: the task does nothing any more |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Optimize the index | the due time | attiva | src/paperless/settings/custom.py:106 | 0 0 * * * |
| 2 | Optimize the index | Valkey | an index task | trasferisce | src/paperless/settings/custom.py:107 | index_optimize |
| 3 | Valkey | Task worker | the index task | attiva | src/documents/tasks.py:87 | @shared_task |

### Storage path deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Attributes, Attributes API, Storage path, Valkey, Document update, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Attributes | Delete of a storage path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Search index | the documents without the storage path, their files renamed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Attributes | the storage path | attiva | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 | .delete(object) |
| 2 | Attributes | Attributes API | the storage path | chiama | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | this.http.delete |
| 3 | Attributes API | Storage path | the deletion | scrive | src/documents/views.py:4166 | super().destroy |
| 4 | Attributes API | Valkey | an update task for the documents of a deleted storage path | trasferisce | src/documents/views.py:4169 | bulk_update_documents.apply_async |
| 5 | Valkey | Document update | the update task | attiva | src/documents/tasks.py:313 | @shared_task |
| 6 | Document update | Search index | the changed documents | scrive | src/documents/tasks.py:337 | add_or_update_ids |

### Saved view creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Documents, Saved views API, Saved view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | Save as |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Saved view | a new view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Documents | the name of the view | attiva | src-ui/src/app/components/document-list/document-list.component.ts:484 | .create(savedView) |
| 2 | Documents | Saved views API | filters and columns | chiama | src-ui/src/app/services/rest/saved-view.service.ts:28 | saved_views |
| 3 | Saved views API | Saved view | filters and columns | scrive | src/documents/views.py:2865 | class SavedViewViewSet |

### Dashboard statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dashboard, Statistics API, Document |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dashboard | the page opens |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Dashboard | the counts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dashboard | the visit | attiva | src-ui/src/app/app-routing.module.ts:38 | DashboardComponent |
| 2 | Dashboard | Statistics API | the request | chiama | src-ui/src/app/components/dashboard/widgets/statistics-widget/statistics-widget.component.ts:68 | statistics/ |
| 3 | Document | Statistics API | the counts | legge | src/documents/views.py:3954 | def get |

### Sign-in with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, Authentication, User account, Session, Web app page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | Sign in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | a signed-in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in | user name and password | attiva | src/documents/templates/account/login.html:36 | Sign in |
| 2 | Sign in | Authentication | user name and password | chiama | src/paperless/adapter.py:73 | def pre_authenticate |
| 3 | User account | Authentication | the account | legge | src/paperless/settings/__init__.py:313 | ModelBackend |
| 4 | Authentication | Session | the new session | scrive | src/paperless/settings/__init__.py:392 | SESSION_ENGINE |
| 5 | Sign in | Web app page | the redirect to the dashboard | trasferisce | src/paperless/settings/custom.py:21 | login_redirect_url |

### Sign-in with an identity provider

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, Identity provider, Authentication, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | the button of a provider |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in | the choice of the provider | attiva | src/documents/templates/account/login.html:65 | provider.name |
| 2 | Sign in | Identity provider | the authorization request | chiama | src/documents/templates/account/login.html:61 | provider_login_url |
| 3 | Identity provider | Authentication | the identity | chiama | src/paperless/urls.py:410 | build_provider_urlpatterns |
| 4 | Authentication | User account | a new account with its groups | scrive | src/paperless/adapter.py:173 | save_user |

### Sign-in by a proxy header

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Authenticating proxy, Authentication, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication | any request with the header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | User account | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authenticating proxy | Authentication | the user name in a header | chiama | src/paperless/auth.py:53 | HttpRemoteUserMiddleware |
| 2 | User account | Authentication | the account | legge | src/paperless/settings/__init__.py:409 | RemoteUserBackend |

### First registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, Sign up, Authentication, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | the page opens on a fresh installation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | an administrator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Sign up | the redirect on a fresh installation | trasferisce | src/documents/templates/account/login.html:21 | signup_url |
| 2 | User | Sign up | name, e-mail and password | attiva | src/documents/templates/account/signup.html:5 | sign up |
| 3 | Sign up | Authentication | name, e-mail and password | chiama | src/paperless/adapter.py:117 | def save_user |
| 4 | Authentication | User account | the first account, made superuser | scrive | src/paperless/adapter.py:136 | is_superuser = True |

### Password reset by e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Password reset, Authentication, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password reset | the request of a reset |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | an e-mail with the link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Password reset | the e-mail address | attiva | src/documents/templates/account/password_reset.html:5 | reset password |
| 2 | Password reset | Authentication | the e-mail address | chiama | src/paperless/adapter.py:102 | get_reset_password_from_key_url |
| 3 | Authentication | SMTP server | the reset link | chiama | src/paperless/settings/__init__.py:293 | EMAIL_HOST |

### API token request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Token API, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token API | POST /api/token/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | API client | the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Token API | user name and password | chiama | src/paperless/urls.py:228 | token/ |
| 2 | Token API | API token | the token | scrive | src/paperless/views.py:55 | ObtainAuthToken |

### API token renewal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, My Profile dialog, Profile API, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | My Profile dialog | Regenerate auth token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | API token | a new token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | My Profile dialog | the request | attiva | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:234 | generateAuthToken( |
| 2 | My Profile dialog | Profile API | the request | chiama | src-ui/src/app/services/profile.service.ts:34 | generate_auth_token |
| 3 | Profile API | API token | the new token | scrive | src/paperless/views.py:397 | Token.objects.create |

### Profile change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, My Profile dialog, Profile API, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | My Profile dialog | Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | the new data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | My Profile dialog | name, e-mail, password | attiva | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:203 | .update(profile) |
| 2 | My Profile dialog | Profile API | name, e-mail, password | chiama | src-ui/src/app/services/profile.service.ts:26 | this.http.patch |
| 3 | Profile API | User account | name, e-mail, password | scrive | src/paperless/views.py:258 | def patch |

### Interface settings change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Settings, Configuration API, Interface settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Interface settings | the new settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Settings | the settings | attiva | src-ui/src/app/components/admin/settings/settings.component.ts:640 | .storeSettings() |
| 2 | Settings | Configuration API | the settings | chiama | src-ui/src/app/services/settings.service.ts:643 | this.http.post(this.baseUrl |
| 3 | Configuration API | Interface settings | the settings | scrive | src/documents/views.py:4286 | serializer.save(user |

### Web app start

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | User, Web app page, Compiled web app, App frame, Configuration API, Interface settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web app page | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | App frame | the web app with the person's settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Web app page | the address | chiama | src/paperless/urls.py:423 | login_required |
| 2 | Compiled web app | Web app page | scripts and styles | legge | src/documents/views.py:402 | def get_context_data |
| 3 | Web app page | App frame | the loaded web app | attiva | src-ui/src/main.ts:125 | bootstrapApplication |
| 4 | App frame | Configuration API | the request of user, settings and permissions | chiama | src-ui/src/app/services/settings.service.ts:359 | this.http.get<UiSettings> |
| 5 | Interface settings | Configuration API | the settings | legge | src/documents/views.py:4209 | ui_settings |

### User creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users & Groups, Users API, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users & Groups | Add User |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User account | a new account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users & Groups | name, groups and permissions | attiva | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 | create( |
| 2 | Users & Groups | Users API | name, groups and permissions | chiama | src-ui/src/app/services/rest/user.service.ts:7 | users |
| 3 | Users API | User account | the account | scrive | src/paperless/views.py:144 | def create |

### Application configuration change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Application Configuration, Configuration API, Application settings, Valkey, LLM index update |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application Configuration | Save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Application settings | the new options |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Application Configuration | the options | attiva | src-ui/src/app/components/admin/config/config.component.ts:185 | .saveConfig( |
| 2 | Application Configuration | Configuration API | the options | chiama | src-ui/src/app/services/config.service.ts:26 | .patch<PaperlessConfig> |
| 3 | Configuration API | Application settings | the options | scrive | src/paperless/views.py:442 | serializer.save() |
| 4 | Configuration API | Valkey | a task to rebuild the LLM index, when its options changed | trasferisce | src/paperless/views.py:481 | llmindex_index.apply_async |
| 5 | Valkey | LLM index update | the rebuild task | attiva | src/documents/tasks.py:798 | @shared_task |

### Task list

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Tasks, Tasks API, Task |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tasks | the page opens |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Tasks | the tasks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Tasks | the visit | attiva | src-ui/src/app/components/admin/tasks/tasks.component.ts:809 | tasksService.list( |
| 2 | Tasks | Tasks API | the filters | chiama | src-ui/src/app/services/tasks.service.ts:73 | this.http.get<Results<PaperlessTask>> |
| 3 | Task | Tasks API | the tasks | legge | src/documents/views.py:4486 | PaperlessTask.objects.all() |

### Maintenance task start

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System status dialog, Tasks API, Valkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System status dialog | the run button of a task |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Valkey | the task is queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System status dialog | the task to run | attiva | src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.ts:121 | tasksService.run( |
| 2 | System status dialog | Tasks API | the task type | chiama | src-ui/src/app/services/tasks.service.ts:130 | /run/ |
| 3 | Tasks API | Valkey | the task | trasferisce | src/documents/views.py:4652 | task_func.apply_async |

### System status

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System status dialog, System API, Valkey, Search index, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System status dialog | Open System Status |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | System status dialog | the health of the parts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System status dialog | the visit | attiva | src-ui/src/app/components/admin/settings/settings.component.ts:480 | systemStatusService.get( |
| 2 | System status dialog | System API | the request | chiama | src-ui/src/app/services/system-status.service.ts:16 | this.http.get<SystemStatus> |
| 3 | System API | Database | the connection check | usa | src/documents/views.py:5319 | ensure_connection |
| 4 | System API | Valkey | a ping | chiama | src/documents/views.py:5346 | client.ping() |
| 5 | Search index | System API | the age of the index | legge | src/documents/views.py:5392 | get_backend() |

### Log view

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Logs, System API, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Logs | the page opens |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Logs | the lines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Logs | the chosen log | attiva | src-ui/src/app/components/admin/logs/logs.component.ts:92 | activeLog() |
| 2 | Logs | System API | the chosen log | chiama | src-ui/src/app/services/rest/log.service.ts:21 | logs/ |
| 3 | Log files | System API | the last lines | legge | src/documents/views.py:2824 | LOGGING_DIR |

### Update check

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | User, App frame, System API, Valkey, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App frame | the web app opens |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | App frame | whether an update exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App frame | System API | the request | chiama | src-ui/src/app/services/rest/remote-version.service.ts:18 | this.http.get<AppRemoteVersion> |
| 2 | Valkey | System API | the cached version | legge | src/documents/views.py:4308 | cache.get |
| 3 | System API | GitHub | the request of the newest release | chiama | src/documents/views.py:4311 | httpx.get( |
| 4 | App frame | User | the newer version | trasferisce | src-ui/src/app/components/app-frame/app-frame.component.html:388 | appRemoteVersion().version |

### Classifier training

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Train the classifier, Valkey, Classifier, Document, Classifier model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | hourly by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Classifier model | a newer model |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Train the classifier | the due time | attiva | src/paperless/settings/custom.py:95 | 5 */1 * * * |
| 2 | Train the classifier | Valkey | a training task | trasferisce | src/paperless/settings/custom.py:96 | train_classifier |
| 3 | Valkey | Classifier | the training task | attiva | src/documents/tasks.py:148 | @shared_task |
| 4 | Document | Classifier | texts and their attributes | legge | src/documents/classifier.py:335 | def train |
| 5 | Classifier | Classifier model | the model | scrive | src/documents/classifier.py:318 | MODEL_FILE |

### Scheduled sanity check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Perform sanity check, Valkey, Sanity check, Document, Originals, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | weekly by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Log files | the problems found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Perform sanity check | the due time | attiva | src/paperless/settings/custom.py:117 | 30 0 * * sun |
| 2 | Perform sanity check | Valkey | a check task | trasferisce | src/paperless/settings/custom.py:118 | sanity_check |
| 3 | Valkey | Sanity check | the check task | attiva | src/documents/tasks.py:284 | @shared_task |
| 4 | Document | Sanity check | the records | legge | src/documents/sanity_checker.py:305 | def check_sanity |
| 5 | Originals | Sanity check | the files and their checksums | legge | src/documents/sanity_checker.py:215 | def _check_original |
| 6 | Sanity check | Log files | the problems | scrive | src/documents/tasks.py:287 | log_messages() |

### LLM index rebuild

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Rebuild LLM index, Valkey, LLM index update, Document, LLM index, Openai, Ollama, Hugging Face, Model cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | daily at 02:10 by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | LLM index | an index of the current texts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Rebuild LLM index | the due time | attiva | src/paperless/settings/custom.py:150 | 10 2 * * * |
| 2 | Rebuild LLM index | Valkey | an index task | trasferisce | src/paperless/settings/custom.py:151 | llmindex_index |
| 3 | Valkey | LLM index update | the index task | attiva | src/documents/tasks.py:798 | @shared_task |
| 4 | Document | LLM index update | the texts | legge | src/paperless_ai/indexing.py:418 | def update_llm_index |
| 5 | LLM index update | Openai | text chunks, for embeddings | chiama | src/paperless_ai/embedding.py:53 | OpenAILikeEmbedding( |
| 6 | LLM index update | Ollama | text chunks, for embeddings | chiama | src/paperless_ai/embedding.py:89 | OllamaEmbedding( |
| 7 | LLM index update | Hugging Face | the request of the embedding model | chiama | src/paperless_ai/embedding.py:74 | HuggingFaceEmbedding(**hf_kwargs) |
| 8 | LLM index update | Model cache | the embedding model | scrive | src/paperless_ai/embedding.py:69 | cache_folder |
| 9 | LLM index update | LLM index | the chunks with their vectors | scrive | src/paperless_ai/indexing.py:484 | store.add(nodes) |

### Expired session cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Scheduler, Clear expired sessions, Valkey, Session cleanup, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Scheduler | daily at 03:00 by default |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session | expired sessions are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduler | Clear expired sessions | the due time | attiva | src/paperless/settings/custom.py:172 | 0 3 * * * |
| 2 | Clear expired sessions | Valkey | a cleanup task | trasferisce | src/paperless/settings/custom.py:173 | clear_expired_sessions |
| 3 | Valkey | Session cleanup | the cleanup task | attiva | src/documents/tasks.py:984 | @shared_task |
| 4 | Session cleanup | Session | the deletion of expired sessions | scrive | src/documents/tasks.py:993 | delete() |

### Task record

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Valkey, Task tracking, Task, Status web socket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Task tracking | a task is published, starts or ends |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Task | the state of the task |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Task tracking | Task | the pending task | scrive | src/documents/signals/handlers.py:1219 | PaperlessTask.objects.get_or_create |
| 2 | Task tracking | Task | the started task | scrive | src/documents/signals/handlers.py:1246 | PaperlessTask.objects.filter |
| 3 | Task tracking | Valkey | the result of a bulk operation | trasferisce | src/documents/signals/handlers.py:1260 | group_send |
| 4 | Valkey | Status web socket | the result of a bulk operation | attiva | src/paperless/consumers.py:97 | def bulk_operation_status |

### Document text copies

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Document, Search index, LLM index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Document | the text changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Search index | the same text in the index |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document | Search index | the text of the document | stessa informazione | src/documents/signals/handlers.py:806 | add_or_update(document) |
| 2 | Document | LLM index | the text of the document | stessa informazione | src/documents/signals/handlers.py:1493 | update_document_in_llm_index |

### Configuration copies

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Application settings, Application Configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Application settings | an option is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Application Configuration | the option and whether it overrides the environment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application settings | Application Configuration | the options, which override the environment | stessa informazione | src-ui/src/app/components/admin/config/config.component.ts:109 | .getConfig() |

### Export of the whole archive

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Document export, Media lock, Database, Export folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Document export | document_exporter |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Export folder | a full export |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Document export | the target folder | attiva | docs/administration.md:286 | document_exporter ../export |
| 2 | Document export | Media lock | the lock | usa | src/documents/management/commands/document_exporter.py:331 | FileLock(settings.MEDIA_LOCK) |
| 3 | Database | Document export | every record | legge | src/documents/management/commands/document_exporter.py:370 | Document.global_objects |
| 4 | Document export | Export folder | manifest and files | scrive | src/documents/management/commands/document_exporter.py:332 | self.dump(sink) |

### Import of an archive

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Document import, Export folder, Database, Originals, Archive versions, Maintenance commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Document import | document_importer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Database | the imported archive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Document import | the folder of the export | attiva | src/documents/management/commands/document_importer.py:468 | def handle |
| 2 | Export folder | Document import | the manifest | legge | src/documents/management/commands/document_importer.py:293 | load_manifest_files |
| 3 | Document import | Database | every record | scrive | src/documents/management/commands/document_importer.py:375 | load_data_to_database |
| 4 | Document import | Originals | the files | scrive | src/documents/management/commands/document_importer.py:671 | document.source_path |
| 5 | Document import | Archive versions | the archive PDFs | scrive | src/documents/management/commands/document_importer.py:684 | document.archive_path |
| 6 | Document import | Maintenance commands | the rebuild of the search index | chiama | src/documents/management/commands/document_importer.py:555 | call_command( |

### Installation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Installer, GitHub, GitHub Container Registry, Container image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Installer | install-paperless-ngx.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Container image | a running installation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Installer | the answers | attiva | install-paperless-ngx.sh:305 | Paperless username |
| 2 | Installer | GitHub | the request of a compose file | chiama | install-paperless-ngx.sh:325 | wget |
| 3 | Installer | GitHub Container Registry | the request of the image | chiama | install-paperless-ngx.sh:395 | docker compose pull |
| 4 | Installer | Container image | the start | attiva | install-paperless-ngx.sh:407 | docker compose up --detach |

### Container boot

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Container start, Valkey, Database, Search index, LLM index, Superuser creation, Web server, Task worker, Scheduler, Consumer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container start | /init of the image |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web server | the running services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container start | Valkey | a ping until it answers | chiama | docker/rootfs/usr/local/bin/wait-for-redis.py:42 | client.ping() |
| 2 | Container start | Database | the migrations | scrive | docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run:14 | migrate |
| 3 | Container start | Search index | the rebuild when needed | scrive | docker/rootfs/etc/s6-overlay/s6-rc.d/init-search-index/run:9 | document_index reindex --if-needed |
| 4 | Container start | LLM index | pending migrations | scrive | docker/rootfs/etc/s6-overlay/s6-rc.d/init-llmindex-migrate/run:9 | document_llmindex migrate |
| 5 | Container start | Superuser creation | the administrator of the environment | chiama | docker/rootfs/etc/s6-overlay/s6-rc.d/init-superuser/run:11 | manage_superuser |
| 6 | Container start | Task worker | the start | attiva | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-worker/run:8 | worker |
| 7 | Container start | Scheduler | the start | attiva | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-scheduler/run:8 | beat |
| 8 | Container start | Consumer | the start | attiva | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer/run:16 | document_consumer |
| 9 | Container start | Web server | the start | attiva | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:17 | granian |

### Back-end tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Continuous integration, Github Actions, Tika, Gotenberg, GreenMail, Nginx, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Codecov | results and coverage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | a push | attiva | .github/workflows/ci-backend.yml:3 | push |
| 2 | Github Actions | Continuous integration | the event | attiva | .github/workflows/ci-backend.yml:81 | test: |
| 3 | Continuous integration | Tika | the start of the test services | usa | .github/workflows/ci-backend.yml:100 | up --detach |
| 4 | Continuous integration | Gotenberg | the start of the test services | usa | .github/workflows/ci-backend.yml:100 | up --detach |
| 5 | Continuous integration | GreenMail | the start of the test services | usa | .github/workflows/ci-backend.yml:100 | up --detach |
| 6 | Continuous integration | Nginx | the start of the test services | usa | .github/workflows/ci-backend.yml:100 | up --detach |
| 7 | Continuous integration | Codecov | results and coverage | trasferisce | .github/workflows/ci-backend.yml:140 | codecov |

### Front-end tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Continuous integration, Test support, Web app, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Codecov | results and coverage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | a push | attiva | .github/workflows/ci-frontend.yml:3 | push |
| 2 | Github Actions | Continuous integration | the event | attiva | .github/workflows/ci-frontend.yml:138 | unit-tests |
| 3 | Continuous integration | Test support | the browser tests | chiama | .github/workflows/ci-frontend.yml:246 | playwright test |
| 4 | Test support | Web app | the page under test | usa | src-ui/playwright.config.ts:31 | start:e2e |
| 5 | Continuous integration | Codecov | results and coverage | trasferisce | .github/workflows/ci-frontend.yml:179 | codecov |

### Image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Continuous integration, Container image, GitHub Container Registry, Docker Hub, Quay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push of a branch or a tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | GitHub Container Registry | a new image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | a push or a tag | attiva | .github/workflows/ci-docker.yml:3 | push |
| 2 | Github Actions | Continuous integration | the event | attiva | .github/workflows/ci-docker.yml:3 | push |
| 3 | Continuous integration | Container image | the build | usa | .github/workflows/ci-docker.yml:136 | docker/build-push-action |
| 4 | Continuous integration | GitHub Container Registry | the image | trasferisce | .github/workflows/ci-docker.yml:233 | imagetools create |
| 5 | Continuous integration | Docker Hub | a copy of the image | trasferisce | .github/workflows/ci-docker.yml:246 | docker.io/paperlessngx |
| 6 | Continuous integration | Quay | a copy of the image | trasferisce | .github/workflows/ci-docker.yml:259 | skopeo copy |

### Release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Continuous integration, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | GitHub | a release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | a tag | attiva | .github/workflows/ci-release.yml:4 | tags: |
| 2 | Github Actions | Continuous integration | the event | attiva | .github/workflows/ci-release.yml:30 | build-release |
| 3 | Continuous integration | GitHub | the release with its notes | trasferisce | .github/workflows/ci-release.yml:175 | release-drafter |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Continuous integration, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push that changes the documentation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Github Pages | the published site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | a push | attiva | .github/workflows/ci-docs.yml:3 | push: |
| 2 | Github Actions | Continuous integration | the event | attiva | .github/workflows/ci-docs.yml:73 | actions/checkout |
| 3 | Continuous integration | Documentation site | the build | usa | .github/workflows/ci-docs.yml:96 | zensical build |
| 4 | Continuous integration | Github Pages | the built site | trasferisce | .github/workflows/ci-docs.yml:115 | deploy-pages |

### Translation download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | every twelve hours |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Continuous integration | the translated files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | the schedule | attiva | .github/workflows/crowdin.yml:5 | cron |
| 2 | Continuous integration | Crowdin | the request of translations | chiama | .github/workflows/crowdin.yml:28 | download_translations |

### Code scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | weekly |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | GitHub CodeQL | the findings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | the schedule or a push | attiva | .github/workflows/codeql-analysis.yml:20 | cron |
| 2 | Continuous integration | GitHub CodeQL | the code | chiama | .github/workflows/codeql-analysis.yml:50 | codeql-action/analyze |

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

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | pyproject.toml |
| npm-package | src-ui | src-ui/package.json |
| npm-package | src/paperless_mail/templates | src/paperless_mail/templates/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | code | start | test | description | build | lint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paperless-ngx | module | app | web | yes | . | uv | pyproject.toml | uv.lock | python, markup, css, bash | `[{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.14", "declared_in": "Dockerfile"}, {"tool": "uv", "version": ">=0.9.0", "declared_in": "pyproject.toml"}, {"tool": "uv", "version": "0.13.7", "declared_in": "Dockerfile"}]` | django, django-rest-framework, django-channels, celery, django-allauth, django-guardian, django-auditlog, drf-spectacular, whitenoise, granian, flower, s6-overlay, zensical, tantivy, sqlite-vec, sentence-transformers, scikitlearn, llamaindex, ocrmypdf, pytest, ruff, uv, docker | src, docker, scripts | `{"command": "granian --interface asginl --ws --loop uvloop \"paperless.asgi:application\"", "declared_in": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run", "port": 8000}` | `{"command": "uv run pytest", "declared_in": ".github/workflows/ci-backend.yml"}` | The Django back end of Paperless-ngx: REST API, sign-in and admin pages, document consumer, OCR and indexing with Celery workers and scheduler. |  |  |
| paperless-ngx-ui | module | app | web | yes | src-ui | pnpm | src-ui/package.json | src-ui/pnpm-lock.yaml | typescript, markup, scss | `[{"tool": "node", "version": "24", "declared_in": "Dockerfile"}, {"tool": "node", "version": "24.x", "declared_in": ".github/workflows/ci-frontend.yml"}, {"tool": "pnpm", "version": "11.15.1", "declared_in": "src-ui/package.json"}]` | angular, bootstrap, ng-bootstrap, rxjs, pdfjs, jest, playwright, eslint, prettier, typescript |  | `{"command": "ng serve", "declared_in": "src-ui/package.json", "port": 4200}` | `{"command": "ng test", "declared_in": "src-ui/package.json"}` | The Angular web app of Paperless-ngx that browses, edits and manages documents through the back end's API. | `{"command": "ng build", "declared_in": "src-ui/package.json"}` | `{"command": "ng lint", "declared_in": "src-ui/package.json"}` |
|  | support | config |  | no | src/paperless_mail/templates | npm | src/paperless_mail/templates/package.json | src/paperless_mail/templates/package-lock.json | markup, css, javascript |  | tailwind |  |  |  | Tailwind manifest and configuration that produce the committed stylesheet of the mail-to-PDF template. |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | paperless-ngx-ui | paperless-ngx | src-ui/src/environments/environment.prod.ts:7, src-ui/src/environments/environment.ts:9 | src-ui/src/environments/environment.prod.ts:7 | document.baseURI + 'api/' in production; http://localhost:8000/api/ in development |
| ipc | paperless-ngx-ui | paperless-ngx | src-ui/src/environments/environment.prod.ts:14, src-ui/src/environments/environment.ts:16 | src-ui/src/app/services/websocket-status.service.ts:182 | webSocketBaseUrl + 'status/' |
| embeds | paperless-ngx | paperless-ngx-ui | src-ui/angular.json:132, Dockerfile:216 | src-ui/angular.json:132 | ng build --configuration production writes into src/documents/static/frontend/ |
| tests | paperless-ngx-ui | paperless-ngx | src-ui/package.json:10, src-ui/playwright.config.ts:25 | src-ui/package.json:10 | the Playwright tests start e2e/backend.py with the Python project of the parent folder |
| dependency | paperless-ngx | src/paperless_mail/templates | src/paperless/parsers/mail.py:711 | src/paperless/parsers/mail.py:711 | output.css, the compiled stylesheet of the e-mail template, is committed |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | docker/compose/docker-compose.postgres.yml, docker/compose/docker-compose.postgres-tika.yml, docker/compose/docker-compose.portainer.yml, pyproject.toml | postgresql | src/paperless/settings/custom.py::parse_db_settings |
|  | database | docker/compose/docker-compose.mariadb.yml, docker/compose/docker-compose.mariadb-tika.yml, pyproject.toml | mariadb | src/paperless/settings/custom.py::parse_db_settings |
|  | database | src/paperless/settings/custom.py, docker/compose/docker-compose.sqlite.yml, docker/compose/docker-compose.sqlite-tika.yml | sqlite | src/paperless/settings/custom.py::parse_db_settings, src/paperless_ai/vector_store.py::PaperlessSqliteVecVectorStore |
|  | coda | docker/compose/docker-compose.postgres.yml, docker/compose/docker-compose.postgres-tika.yml, docker/compose/docker-compose.mariadb.yml, docker/compose/docker-compose.mariadb-tika.yml, docker/compose/docker-compose.sqlite.yml, docker/compose/docker-compose.sqlite-tika.yml, docker/compose/docker-compose.portainer.yml | valkey | src/paperless/settings/__init__.py::CELERY_BROKER_URL, src/paperless/settings/__init__.py::CHANNEL_LAYERS, src/paperless/settings/__init__.py::CACHES |
|  | coda | .devcontainer/docker-compose.devcontainer.sqlite-tika.yml, scripts/start_services.sh, pyproject.toml | redis | src/documents/views.py::SystemStatusView, docker/rootfs/usr/local/bin/wait-for-redis.py |
|  | servizio o API | docker/compose/docker-compose.postgres-tika.yml, docker/compose/docker-compose.mariadb-tika.yml, docker/compose/docker-compose.sqlite-tika.yml, docker/compose/docker-compose.ci-test.yml, .devcontainer/docker-compose.devcontainer.sqlite-tika.yml | apachetika | src/paperless/parsers/tika.py::TikaDocumentParser, src/paperless/parsers/mail.py::MailDocumentParser.tika_parse |
|  | servizio o API | docker/compose/docker-compose.postgres-tika.yml, docker/compose/docker-compose.mariadb-tika.yml, docker/compose/docker-compose.sqlite-tika.yml, docker/compose/docker-compose.ci-test.yml, .devcontainer/docker-compose.devcontainer.sqlite-tika.yml | gotenberg | src/paperless/parsers/tika.py::TikaDocumentParser, src/paperless/parsers/mail.py::MailDocumentParser.generate_pdf |
|  | servizio o API | docker/compose/docker-compose.ci-test.yml | greenmail | src/paperless_mail/tests/test_live_mail.py |
|  | gateway | docker/compose/docker-compose.ci-test.yml, docker/compose/test-nginx.conf | nginx | src/paperless/tests/parsers/test_mail_parser_live.py |
| SMTP server | servizio o API | src/paperless/settings/__init__.py |  | src/documents/mail.py::send_email |
| IMAP server | servizio o API | pyproject.toml |  | src/paperless_mail/mail.py::get_mailbox |
|  | servizio o API | src/paperless/settings/__init__.py | google.gmail | src/paperless_mail/oauth.py::PaperlessMailOAuth2Manager.gmail_client, src/paperless_mail/views.py::OauthCallbackView |
|  | servizio o API | src/paperless/settings/__init__.py | microsoft.outlook | src/paperless_mail/oauth.py::PaperlessMailOAuth2Manager.outlook_client, src/paperless_mail/views.py::OauthCallbackView |
|  | servizio o API | pyproject.toml | openai | src/paperless_ai/client.py::AIClient.get_llm, src/paperless_ai/embedding.py::get_embedding_model |
|  | servizio o API | pyproject.toml | ollama | src/paperless_ai/client.py::AIClient.get_llm, src/paperless_ai/embedding.py::get_embedding_model |
|  | servizio o API | pyproject.toml | huggingface | src/paperless_ai/embedding.py::get_embedding_model |
|  | servizio o API | pyproject.toml | azure.documentintelligence | src/paperless/parsers/remote.py::RemoteDocumentParser |
|  | servizio o API | src/documents/views.py | github | src/documents/views.py::RemoteVersionView |
|  | servizio o API | .github/workflows | github.actions |  |
|  | servizio o API | .github/workflows/ci-backend.yml, .github/workflows/ci-frontend.yml, .codecov.yml | codecov |  |
|  | servizio o API | .github/workflows/crowdin.yml, crowdin.yml | crowdin |  |
|  | servizio o API | .github/workflows/ci-docs.yml | github.pages |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml | github.codeql |  |
|  | servizio o API | .github/workflows/ci-docker.yml | docker-hub |  |
|  | servizio o API | .github/workflows/ci-docker.yml | quay |  |
| GitHub Container Registry | servizio o API | .github/workflows/ci-docker.yml |  |  |
| Identity provider | autenticazione | src/paperless/settings/__init__.py |  | src/paperless/adapter.py::CustomSocialAccountAdapter |

## 9. Entry points

### route

| module | method | path | what | handler | at | literal |
| --- | --- | --- | --- | --- | --- | --- |
| paperless-ngx | GET | /api/ | redirect to the Swagger page | src/paperless/urls.py::RedirectView.as_view | src/paperless/urls.py:294 | ^$ |
| paperless-ngx | GET | /api/auth/login/ |  | src/paperless/urls.py::allauth_account_views.login | src/paperless/urls.py:108 | login/ |
| paperless-ngx | POST | /api/auth/login/ |  | src/paperless/urls.py::allauth_account_views.login | src/paperless/urls.py:108 | login/ |
| paperless-ngx | GET | /api/auth/logout/ |  | src/paperless/urls.py::allauth_account_views.logout | src/paperless/urls.py:113 | logout/ |
| paperless-ngx | ANY | /api/auth/headless/* | the routes of django-allauth headless | src/paperless/urls.py::include | src/paperless/urls.py:292 | ^auth/headless/ |
| paperless-ngx | GET | /api/search/ |  | src/documents/views.py::GlobalSearchView.get | src/paperless/urls.py:124 | ^search/ |
| paperless-ngx | GET | /api/search/autocomplete/ |  | src/documents/views.py::SearchAutoCompleteView.get | src/paperless/urls.py:133 | ^autocomplete/ |
| paperless-ngx | GET | /api/statistics/ |  | src/documents/views.py::StatisticsView.get | src/paperless/urls.py:141 | ^statistics/ |
| paperless-ngx | POST | /api/documents/post_document/ |  | src/documents/views.py::PostDocumentView.post | src/paperless/urls.py:150 | ^post_document/ |
| paperless-ngx | POST | /api/documents/bulk_edit/ |  | src/documents/views.py::BulkEditView.post | src/paperless/urls.py:155 | ^bulk_edit/ |
| paperless-ngx | POST | /api/documents/delete/ |  | src/documents/views.py::DeleteDocumentsView.post | src/paperless/urls.py:160 | ^delete/ |
| paperless-ngx | POST | /api/documents/reprocess/ |  | src/documents/views.py::ReprocessDocumentsView.post | src/paperless/urls.py:165 | ^reprocess/ |
| paperless-ngx | POST | /api/documents/rotate/ |  | src/documents/views.py::RotateDocumentsView.post | src/paperless/urls.py:170 | ^rotate/ |
| paperless-ngx | POST | /api/documents/merge/ |  | src/documents/views.py::MergeDocumentsView.post | src/paperless/urls.py:175 | ^merge/ |
| paperless-ngx | POST | /api/documents/merge_as_versions/ |  | src/documents/views.py::MergeDocumentsAsVersionsView.post | src/paperless/urls.py:180 | ^merge_as_versions/ |
| paperless-ngx | POST | /api/documents/edit_pdf/ |  | src/documents/views.py::EditPdfDocumentsView.post | src/paperless/urls.py:185 | ^edit_pdf/ |
| paperless-ngx | POST | /api/documents/remove_password/ |  | src/documents/views.py::RemovePasswordDocumentsView.post | src/paperless/urls.py:190 | ^remove_password/ |
| paperless-ngx | POST | /api/documents/bulk_download/ |  | src/documents/views.py::BulkDownloadView.post | src/paperless/urls.py:195 | ^bulk_download/ |
| paperless-ngx | POST | /api/documents/selection_data/ |  | src/documents/views.py::SelectionDataView.post | src/paperless/urls.py:200 | ^selection_data/ |
| paperless-ngx | POST | /api/documents/chat/ |  | src/documents/views.py::ChatStreamingView.post | src/paperless/urls.py:205 | ^chat/ |
| paperless-ngx | POST | /api/bulk_edit_objects/ |  | src/documents/views.py::BulkEditObjectsView.post | src/paperless/urls.py:213 | ^bulk_edit_objects/ |
| paperless-ngx | GET | /api/remote_version/ |  | src/documents/views.py::RemoteVersionView.get | src/paperless/urls.py:218 | ^remote_version/ |
| paperless-ngx | GET | /api/ui_settings/ |  | src/documents/views.py::UiSettingsView.get | src/paperless/urls.py:223 | ^ui_settings/ |
| paperless-ngx | POST | /api/ui_settings/ |  | src/documents/views.py::UiSettingsView.post | src/paperless/urls.py:223 | ^ui_settings/ |
| paperless-ngx | POST | /api/token/ |  | src/paperless/views.py::PaperlessObtainAuthTokenView | src/paperless/urls.py:228 | token/ |
| paperless-ngx | GET | /api/profile/ |  | src/paperless/views.py::ProfileView.get | src/paperless/urls.py:232 | ^profile/ |
| paperless-ngx | PATCH | /api/profile/ |  | src/paperless/views.py::ProfileView.patch | src/paperless/urls.py:232 | ^profile/ |
| paperless-ngx | POST | /api/profile/generate_auth_token/ |  | src/paperless/views.py::GenerateAuthTokenView.post | src/paperless/urls.py:241 | generate_auth_token/ |
| paperless-ngx | POST | /api/profile/disconnect_social_account/ |  | src/paperless/views.py::DisconnectSocialAccountView.post | src/paperless/urls.py:245 | disconnect_social_account/ |
| paperless-ngx | GET | /api/profile/social_account_providers/ |  | src/paperless/views.py::SocialAccountProvidersView.get | src/paperless/urls.py:249 | social_account_providers/ |
| paperless-ngx | GET | /api/profile/totp/ |  | src/paperless/views.py::TOTPView.get | src/paperless/urls.py:253 | totp/ |
| paperless-ngx | POST | /api/profile/totp/ |  | src/paperless/views.py::TOTPView.post | src/paperless/urls.py:253 | totp/ |
| paperless-ngx | DELETE | /api/profile/totp/ |  | src/paperless/views.py::TOTPView.delete | src/paperless/urls.py:253 | totp/ |
| paperless-ngx | GET | /api/status/ |  | src/documents/views.py::SystemStatusView.get | src/paperless/urls.py:261 | ^status/ |
| paperless-ngx | GET | /api/trash/ |  | src/documents/views.py::TrashView.get | src/paperless/urls.py:266 | ^trash/ |
| paperless-ngx | POST | /api/trash/ |  | src/documents/views.py::TrashView.post | src/paperless/urls.py:266 | ^trash/ |
| paperless-ngx | GET | /api/oauth/callback/ |  | src/paperless_mail/views.py::OauthCallbackView.get | src/paperless/urls.py:271 | ^oauth/callback/ |
| paperless-ngx | GET | /api/schema/ |  | src/paperless/urls.py::SpectacularAPIView | src/paperless/urls.py:276 | ^schema/ |
| paperless-ngx | GET | /api/schema/view/ |  | src/paperless/urls.py::SpectacularSwaggerView | src/paperless/urls.py:285 | ^view/ |
| paperless-ngx | GET | /api/correspondents/ |  | src/documents/views.py::CorrespondentViewSet.list | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | POST | /api/correspondents/ |  | src/documents/views.py::CorrespondentViewSet | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | GET | /api/correspondents/{id}/ |  | src/documents/views.py::CorrespondentViewSet.retrieve | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | PUT | /api/correspondents/{id}/ |  | src/documents/views.py::CorrespondentViewSet | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | PATCH | /api/correspondents/{id}/ |  | src/documents/views.py::CorrespondentViewSet | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | DELETE | /api/correspondents/{id}/ |  | src/documents/views.py::CorrespondentViewSet | src/paperless/urls.py:75 | correspondents |
| paperless-ngx | GET | /api/document_types/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | POST | /api/document_types/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | GET | /api/document_types/{id}/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | PUT | /api/document_types/{id}/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | PATCH | /api/document_types/{id}/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | DELETE | /api/document_types/{id}/ |  | src/documents/views.py::DocumentTypeViewSet | src/paperless/urls.py:76 | document_types |
| paperless-ngx | GET | /api/documents/ |  | src/documents/views.py::UnifiedSearchViewSet.list | src/paperless/urls.py:77 | documents |
| paperless-ngx | GET | /api/documents/{id}/ |  | src/documents/views.py::DocumentViewSet.retrieve | src/paperless/urls.py:77 | documents |
| paperless-ngx | PUT | /api/documents/{id}/ |  | src/documents/views.py::DocumentViewSet.update | src/paperless/urls.py:77 | documents |
| paperless-ngx | PATCH | /api/documents/{id}/ |  | src/documents/views.py::DocumentViewSet.update | src/paperless/urls.py:77 | documents |
| paperless-ngx | DELETE | /api/documents/{id}/ |  | src/documents/views.py::DocumentViewSet.destroy | src/paperless/urls.py:77 | documents |
| paperless-ngx | GET | /api/documents/{id}/root/ |  | src/documents/views.py::DocumentViewSet.root | src/documents/views.py:1228 | root |
| paperless-ngx | GET | /api/documents/{id}/metadata/ |  | src/documents/views.py::DocumentViewSet.metadata | src/documents/views.py:1473 | metadata |
| paperless-ngx | GET | /api/documents/{id}/suggestions/ |  | src/documents/views.py::DocumentViewSet.suggestions | src/documents/views.py:1538 | suggestions |
| paperless-ngx | GET | /api/documents/{id}/ai_suggestions/ |  | src/documents/views.py::DocumentViewSet.ai_suggestions | src/documents/views.py:1598 | ai_suggestions |
| paperless-ngx | GET | /api/documents/{id}/preview/ |  | src/documents/views.py::DocumentViewSet.preview | src/documents/views.py:1800 | preview |
| paperless-ngx | GET | /api/documents/{id}/thumb/ |  | src/documents/views.py::DocumentViewSet.thumb | src/documents/views.py:1829 | thumb |
| paperless-ngx | GET | /api/documents/{id}/download/ |  | src/documents/views.py::DocumentViewSet.download | src/documents/views.py:1847 | download |
| paperless-ngx | GET | /api/documents/{id}/notes/ |  | src/documents/views.py::DocumentViewSet.notes | src/documents/views.py:1860 | notes |
| paperless-ngx | POST | /api/documents/{id}/notes/ |  | src/documents/views.py::DocumentViewSet.notes | src/documents/views.py:1860 | notes |
| paperless-ngx | DELETE | /api/documents/{id}/notes/ |  | src/documents/views.py::DocumentViewSet.notes | src/documents/views.py:1860 | notes |
| paperless-ngx | GET | /api/documents/{id}/share_links/ |  | src/documents/views.py::DocumentViewSet.share_links | src/documents/views.py:1987 | share_links |
| paperless-ngx | GET | /api/documents/{id}/history/ |  | src/documents/views.py::DocumentViewSet.history | src/documents/views.py:2023 | history |
| paperless-ngx | POST | /api/documents/{id}/email/ |  | src/documents/views.py::DocumentViewSet.email_document | src/documents/views.py:2091 | email |
| paperless-ngx | POST | /api/documents/email/ |  | src/documents/views.py::DocumentViewSet.email_documents | src/documents/views.py:2103 | email |
| paperless-ngx | POST | /api/documents/{id}/update_version/ |  | src/documents/views.py::DocumentViewSet.update_version | src/documents/views.py:2169 | update_version |
| paperless-ngx | DELETE | /api/documents/{id}/versions/{version_id}/ |  | src/documents/views.py::DocumentViewSet.delete_version | src/documents/views.py:2279 | versions/ |
| paperless-ngx | PATCH | /api/documents/{id}/versions/{version_id}/ |  | src/documents/views.py::DocumentViewSet.update_version_label | src/documents/views.py:2366 | delete_version.mapping.patch |
| paperless-ngx | GET | /api/documents/next_asn/ |  | src/documents/views.py::UnifiedSearchViewSet.next_asn | src/documents/views.py:2771 | next_asn |
| paperless-ngx | GET | /api/logs/ |  | src/documents/views.py::LogViewSet.list | src/paperless/urls.py:78 | logs |
| paperless-ngx | GET | /api/logs/{id}/ |  | src/documents/views.py::LogViewSet.retrieve | src/paperless/urls.py:78 | logs |
| paperless-ngx | GET | /api/tags/ |  | src/documents/views.py::TagViewSet.list | src/paperless/urls.py:79 | tags |
| paperless-ngx | POST | /api/tags/ |  | src/documents/views.py::TagViewSet | src/paperless/urls.py:79 | tags |
| paperless-ngx | GET | /api/tags/{id}/ |  | src/documents/views.py::TagViewSet | src/paperless/urls.py:79 | tags |
| paperless-ngx | PUT | /api/tags/{id}/ |  | src/documents/views.py::TagViewSet.perform_update | src/paperless/urls.py:79 | tags |
| paperless-ngx | PATCH | /api/tags/{id}/ |  | src/documents/views.py::TagViewSet.perform_update | src/paperless/urls.py:79 | tags |
| paperless-ngx | DELETE | /api/tags/{id}/ |  | src/documents/views.py::TagViewSet.perform_destroy | src/paperless/urls.py:79 | tags |
| paperless-ngx | GET | /api/saved_views/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | POST | /api/saved_views/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | GET | /api/saved_views/{id}/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | PUT | /api/saved_views/{id}/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | PATCH | /api/saved_views/{id}/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | DELETE | /api/saved_views/{id}/ |  | src/documents/views.py::SavedViewViewSet | src/paperless/urls.py:80 | saved_views |
| paperless-ngx | GET | /api/storage_paths/ |  | src/documents/views.py::StoragePathViewSet | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | POST | /api/storage_paths/ |  | src/documents/views.py::StoragePathViewSet | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | GET | /api/storage_paths/{id}/ |  | src/documents/views.py::StoragePathViewSet | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | PUT | /api/storage_paths/{id}/ |  | src/documents/views.py::StoragePathViewSet | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | PATCH | /api/storage_paths/{id}/ |  | src/documents/views.py::StoragePathViewSet | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | DELETE | /api/storage_paths/{id}/ |  | src/documents/views.py::StoragePathViewSet.destroy | src/paperless/urls.py:81 | storage_paths |
| paperless-ngx | POST | /api/storage_paths/test/ |  | src/documents/views.py::StoragePathViewSet.test | src/documents/views.py:4177 | test |
| paperless-ngx | GET | /api/tasks/ |  | src/documents/views.py::TasksViewSet | src/paperless/urls.py:82 | tasks |
| paperless-ngx | GET | /api/tasks/{id}/ |  | src/documents/views.py::TasksViewSet | src/paperless/urls.py:82 | tasks |
| paperless-ngx | POST | /api/tasks/acknowledge/ |  | src/documents/views.py::TasksViewSet.acknowledge | src/documents/views.py:4530 | acknowledge |
| paperless-ngx | GET | /api/tasks/summary/ |  | src/documents/views.py::TasksViewSet.summary | src/documents/views.py:4553 | summary |
| paperless-ngx | GET | /api/tasks/status_counts/ |  | src/documents/views.py::TasksViewSet.status_counts | src/documents/views.py:4595 | status_counts |
| paperless-ngx | GET | /api/tasks/active/ |  | src/documents/views.py::TasksViewSet.active | src/documents/views.py:4623 | active |
| paperless-ngx | POST | /api/tasks/run/ |  | src/documents/views.py::TasksViewSet.run | src/documents/views.py:4636 | run |
| paperless-ngx | GET | /api/users/ |  | src/paperless/views.py::UserViewSet | src/paperless/urls.py:83 | users |
| paperless-ngx | POST | /api/users/ |  | src/paperless/views.py::UserViewSet.create | src/paperless/urls.py:83 | users |
| paperless-ngx | GET | /api/users/{id}/ |  | src/paperless/views.py::UserViewSet | src/paperless/urls.py:83 | users |
| paperless-ngx | PUT | /api/users/{id}/ |  | src/paperless/views.py::UserViewSet.update | src/paperless/urls.py:83 | users |
| paperless-ngx | PATCH | /api/users/{id}/ |  | src/paperless/views.py::UserViewSet.update | src/paperless/urls.py:83 | users |
| paperless-ngx | DELETE | /api/users/{id}/ |  | src/paperless/views.py::UserViewSet.destroy | src/paperless/urls.py:83 | users |
| paperless-ngx | POST | /api/users/{id}/deactivate_totp/ |  | src/paperless/views.py::UserViewSet.deactivate_totp | src/paperless/views.py:213 | deactivate_totp |
| paperless-ngx | GET | /api/groups/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | POST | /api/groups/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | GET | /api/groups/{id}/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | PUT | /api/groups/{id}/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | PATCH | /api/groups/{id}/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | DELETE | /api/groups/{id}/ |  | src/paperless/views.py::GroupViewSet | src/paperless/urls.py:84 | groups |
| paperless-ngx | GET | /api/mail_accounts/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | POST | /api/mail_accounts/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | GET | /api/mail_accounts/{id}/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | PUT | /api/mail_accounts/{id}/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | PATCH | /api/mail_accounts/{id}/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | DELETE | /api/mail_accounts/{id}/ |  | src/paperless_mail/views.py::MailAccountViewSet | src/paperless/urls.py:85 | mail_accounts |
| paperless-ngx | POST | /api/mail_accounts/test/ |  | src/paperless_mail/views.py::MailAccountViewSet.test | src/paperless_mail/views.py:99 | test |
| paperless-ngx | POST | /api/mail_accounts/{id}/process/ |  | src/paperless_mail/views.py::MailAccountViewSet.process | src/paperless_mail/views.py:171 | process |
| paperless-ngx | GET | /api/mail_rules/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | POST | /api/mail_rules/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | GET | /api/mail_rules/{id}/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | PUT | /api/mail_rules/{id}/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | PATCH | /api/mail_rules/{id}/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | DELETE | /api/mail_rules/{id}/ |  | src/paperless_mail/views.py::MailRuleViewSet | src/paperless/urls.py:86 | mail_rules |
| paperless-ngx | GET | /api/share_link_bundles/ |  | src/documents/views.py::ShareLinkBundleViewSet | src/paperless/urls.py:87 | share_link_bundles |
| paperless-ngx | POST | /api/share_link_bundles/ |  | src/documents/views.py::ShareLinkBundleViewSet.create | src/paperless/urls.py:87 | share_link_bundles |
| paperless-ngx | GET | /api/share_link_bundles/{id}/ |  | src/documents/views.py::ShareLinkBundleViewSet | src/paperless/urls.py:87 | share_link_bundles |
| paperless-ngx | DELETE | /api/share_link_bundles/{id}/ |  | src/documents/views.py::ShareLinkBundleViewSet | src/paperless/urls.py:87 | share_link_bundles |
| paperless-ngx | POST | /api/share_link_bundles/{id}/rebuild/ |  | src/documents/views.py::ShareLinkBundleViewSet.rebuild | src/documents/views.py:4807 | rebuild |
| paperless-ngx | GET | /api/share_links/ |  | src/documents/views.py::ShareLinkViewSet | src/paperless/urls.py:88 | share_links |
| paperless-ngx | POST | /api/share_links/ |  | src/documents/views.py::ShareLinkViewSet | src/paperless/urls.py:88 | share_links |
| paperless-ngx | GET | /api/share_links/{id}/ |  | src/documents/views.py::ShareLinkViewSet | src/paperless/urls.py:88 | share_links |
| paperless-ngx | DELETE | /api/share_links/{id}/ |  | src/documents/views.py::ShareLinkViewSet | src/paperless/urls.py:88 | share_links |
| paperless-ngx | GET | /api/workflow_triggers/ |  | src/documents/views.py::WorkflowTriggerViewSet | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | POST | /api/workflow_triggers/ |  | src/documents/views.py::WorkflowTriggerViewSet | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | GET | /api/workflow_triggers/{id}/ |  | src/documents/views.py::WorkflowTriggerViewSet | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | PUT | /api/workflow_triggers/{id}/ |  | src/documents/views.py::WorkflowTriggerViewSet | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | PATCH | /api/workflow_triggers/{id}/ |  | src/documents/views.py::WorkflowTriggerViewSet.partial_update | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | DELETE | /api/workflow_triggers/{id}/ |  | src/documents/views.py::WorkflowTriggerViewSet | src/paperless/urls.py:89 | workflow_triggers |
| paperless-ngx | GET | /api/workflow_actions/ |  | src/documents/views.py::WorkflowActionViewSet | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | POST | /api/workflow_actions/ |  | src/documents/views.py::WorkflowActionViewSet | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | GET | /api/workflow_actions/{id}/ |  | src/documents/views.py::WorkflowActionViewSet | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | PUT | /api/workflow_actions/{id}/ |  | src/documents/views.py::WorkflowActionViewSet | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | PATCH | /api/workflow_actions/{id}/ |  | src/documents/views.py::WorkflowActionViewSet.partial_update | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | DELETE | /api/workflow_actions/{id}/ |  | src/documents/views.py::WorkflowActionViewSet | src/paperless/urls.py:90 | workflow_actions |
| paperless-ngx | GET | /api/workflows/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | POST | /api/workflows/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | GET | /api/workflows/{id}/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | PUT | /api/workflows/{id}/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | PATCH | /api/workflows/{id}/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | DELETE | /api/workflows/{id}/ |  | src/documents/views.py::WorkflowViewSet | src/paperless/urls.py:91 | workflows |
| paperless-ngx | GET | /api/custom_fields/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | POST | /api/custom_fields/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | GET | /api/custom_fields/{id}/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | PUT | /api/custom_fields/{id}/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | PATCH | /api/custom_fields/{id}/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | DELETE | /api/custom_fields/{id}/ |  | src/documents/views.py::CustomFieldViewSet | src/paperless/urls.py:92 | custom_fields |
| paperless-ngx | GET | /api/config/ |  | src/paperless/views.py::ApplicationConfigurationViewSet | src/paperless/urls.py:93 | config |
| paperless-ngx | POST | /api/config/ | answers 405 | src/paperless/views.py::ApplicationConfigurationViewSet.create | src/paperless/urls.py:93 | config |
| paperless-ngx | GET | /api/config/{id}/ |  | src/paperless/views.py::ApplicationConfigurationViewSet | src/paperless/urls.py:93 | config |
| paperless-ngx | PUT | /api/config/{id}/ |  | src/paperless/views.py::ApplicationConfigurationViewSet.perform_update | src/paperless/urls.py:93 | config |
| paperless-ngx | PATCH | /api/config/{id}/ |  | src/paperless/views.py::ApplicationConfigurationViewSet.perform_update | src/paperless/urls.py:93 | config |
| paperless-ngx | DELETE | /api/config/{id}/ |  | src/paperless/views.py::ApplicationConfigurationViewSet | src/paperless/urls.py:93 | config |
| paperless-ngx | GET | /api/processed_mail/ |  | src/paperless_mail/views.py::ProcessedMailViewSet | src/paperless/urls.py:94 | processed_mail |
| paperless-ngx | GET | /api/processed_mail/{id}/ |  | src/paperless_mail/views.py::ProcessedMailViewSet | src/paperless/urls.py:94 | processed_mail |
| paperless-ngx | POST | /api/processed_mail/bulk_delete/ |  | src/paperless_mail/views.py::ProcessedMailViewSet.bulk_delete | src/paperless_mail/views.py:224 | bulk_delete |
| paperless-ngx | GET | /share/{slug} |  | src/documents/views.py::SharedLinkView.get | src/paperless/urls.py:301 | ^share/ |
| paperless-ngx | GET | /favicon.ico |  | src/paperless/views.py::FaviconView.get | src/paperless/urls.py:302 | favicon.ico |
| paperless-ngx | ANY | /admin/* |  | src/paperless/urls.py::admin.site.urls | src/paperless/urls.py:303 | ^admin/ |
| paperless-ngx | GET | /fetch/doc/{id} |  | src/paperless/urls.py::RedirectView.as_view | src/paperless/urls.py:309 | ^doc/ |
| paperless-ngx | GET | /fetch/thumb/{id} |  | src/paperless/urls.py::RedirectView.as_view | src/paperless/urls.py:315 | ^thumb/ |
| paperless-ngx | GET | /fetch/preview/{id} |  | src/paperless/urls.py::RedirectView.as_view | src/paperless/urls.py:321 | ^preview/ |
| paperless-ngx | GET | /assets/{path} |  | src/paperless/urls.py::RedirectView.as_view | src/paperless/urls.py:331 | assets/ |
| paperless-ngx | GET | /logo/{filename} |  | src/documents/views.py::serve_logo | src/paperless/urls.py:338 | ^logo |
| paperless-ngx | GET | /accounts/login/ |  | src/paperless/urls.py::allauth_account_views.login | src/paperless/urls.py:346 | login/ |
| paperless-ngx | POST | /accounts/login/ |  | src/paperless/urls.py::allauth_account_views.login | src/paperless/urls.py:346 | login/ |
| paperless-ngx | GET | /accounts/logout/ |  | src/paperless/urls.py::allauth_account_views.logout | src/paperless/urls.py:347 | logout/ |
| paperless-ngx | GET | /accounts/signup/ |  | src/paperless/urls.py::allauth_account_views.signup | src/paperless/urls.py:348 | signup/ |
| paperless-ngx | POST | /accounts/signup/ |  | src/paperless/urls.py::allauth_account_views.signup | src/paperless/urls.py:348 | signup/ |
| paperless-ngx | GET | /accounts/account_inactive/ |  | src/paperless/urls.py::allauth_account_views.account_inactive | src/paperless/urls.py:350 | account_inactive/ |
| paperless-ngx | GET | /accounts/password/reset/ |  | src/paperless/urls.py::allauth_account_views.password_reset | src/paperless/urls.py:360 | reset/ |
| paperless-ngx | POST | /accounts/password/reset/ |  | src/paperless/urls.py::allauth_account_views.password_reset | src/paperless/urls.py:360 | reset/ |
| paperless-ngx | GET | /accounts/password/reset/done/ |  | src/paperless/urls.py::allauth_account_views.password_reset_done | src/paperless/urls.py:365 | reset/done/ |
| paperless-ngx | GET | /accounts/password/reset/key/done/ |  | src/paperless/urls.py::allauth_account_views.password_reset_from_key_done | src/paperless/urls.py:370 | reset/key/done/ |
| paperless-ngx | GET | /accounts/confirm-email/{key}/ |  | src/paperless/urls.py::allauth_account_views.ConfirmEmailView | src/paperless/urls.py:378 | confirm-email/ |
| paperless-ngx | GET | /accounts/password/reset/key/{uidb36}-{key}/ |  | src/paperless/urls.py::allauth_account_views.password_reset_from_key | src/paperless/urls.py:383 | password/reset/key/ |
| paperless-ngx | POST | /accounts/password/reset/key/{uidb36}-{key}/ |  | src/paperless/urls.py::allauth_account_views.password_reset_from_key | src/paperless/urls.py:383 | password/reset/key/ |
| paperless-ngx | GET | /accounts/3rdparty/login/cancelled/ |  | src/paperless/urls.py::allauth_social_account_views.login_cancelled | src/paperless/urls.py:393 | login/cancelled/ |
| paperless-ngx | GET | /accounts/3rdparty/login/error/ |  | src/paperless/urls.py::allauth_social_account_views.login_error | src/paperless/urls.py:398 | login/error/ |
| paperless-ngx | GET | /accounts/3rdparty/signup/ |  | src/paperless/urls.py::allauth_social_account_views.signup | src/paperless/urls.py:403 | signup/ |
| paperless-ngx | POST | /accounts/3rdparty/signup/ |  | src/paperless/urls.py::allauth_social_account_views.signup | src/paperless/urls.py:403 | signup/ |
| paperless-ngx | ANY | /accounts/* | the routes of the identity providers that are installed and configured | src/paperless/urls.py::build_provider_urlpatterns | src/paperless/urls.py:410 | build_provider_urlpatterns |
| paperless-ngx | GET | /accounts/2fa/authenticate/ |  | src/paperless/urls.py::allauth_mfa_views.authenticate | src/paperless/urls.py:413 | 2fa/authenticate/ |
| paperless-ngx | POST | /accounts/2fa/authenticate/ |  | src/paperless/urls.py::allauth_mfa_views.authenticate | src/paperless/urls.py:413 | 2fa/authenticate/ |
| paperless-ngx | GET | /.* | the page of the web app, behind the sign-in | src/documents/views.py::IndexView | src/paperless/urls.py:422 | .* |
| paperless-ngx | WS | /ws/status/ |  | src/paperless/consumers.py::StatusConsumer | src/paperless/urls.py:430 | ws/status/ |

### page

| module | template | rendered_by | route | title | at |
| --- | --- | --- | --- | --- | --- |
| paperless-ngx-ui | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.ts::AppFrameComponent | (frame of every page) | Paperless-ngx | src-ui/src/app/app-routing.module.ts:33 |
| paperless-ngx-ui | src-ui/src/app/components/dashboard/dashboard.component.html | src-ui/src/app/components/dashboard/dashboard.component.ts::DashboardComponent | /dashboard | Dashboard | src-ui/src/app/app-routing.module.ts:37 |
| paperless-ngx-ui | src-ui/src/app/components/document-list/document-list.component.html | src-ui/src/app/components/document-list/document-list.component.ts::DocumentListComponent | /documents | {getTitle()} | src-ui/src/app/app-routing.module.ts:44 |
| paperless-ngx-ui | src-ui/src/app/components/document-list/document-list.component.html | src-ui/src/app/components/document-list/document-list.component.ts::DocumentListComponent | /view/:id | {getTitle()} | src-ui/src/app/app-routing.module.ts:57 |
| paperless-ngx-ui | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.ts::DocumentDetailComponent | /documents/:id | {document title} | src-ui/src/app/app-routing.module.ts:70 |
| paperless-ngx-ui | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.ts::DocumentDetailComponent | /documents/:id/:section | {document title} | src-ui/src/app/app-routing.module.ts:82 |
| paperless-ngx-ui | src-ui/src/app/components/document-asn/document-asn.component.html | src-ui/src/app/components/document-asn/document-asn.component.ts::DocumentAsnComponent | /asn/:id | (redirects to the document) | src-ui/src/app/app-routing.module.ts:94 |
| paperless-ngx-ui | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.ts::DocumentAttributesComponent | /attributes | Attributes | src-ui/src/app/app-routing.module.ts:106 |
| paperless-ngx-ui | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.ts::DocumentAttributesComponent | /attributes/:section | Attributes | src-ui/src/app/app-routing.module.ts:127 |
| paperless-ngx-ui | src-ui/src/app/components/admin/logs/logs.component.html | src-ui/src/app/components/admin/logs/logs.component.ts::LogsComponent | /logs | Logs | src-ui/src/app/app-routing.module.ts:178 |
| paperless-ngx-ui | src-ui/src/app/components/admin/trash/trash.component.html | src-ui/src/app/components/admin/trash/trash.component.ts::TrashComponent | /trash | Trash | src-ui/src/app/app-routing.module.ts:187 |
| paperless-ngx-ui | src-ui/src/app/components/admin/settings/settings.component.html | src-ui/src/app/components/admin/settings/settings.component.ts::SettingsComponent | /settings | Settings | src-ui/src/app/app-routing.module.ts:212 |
| paperless-ngx-ui | src-ui/src/app/components/admin/settings/settings.component.html | src-ui/src/app/components/admin/settings/settings.component.ts::SettingsComponent | /settings/:section | Settings | src-ui/src/app/app-routing.module.ts:225 |
| paperless-ngx-ui | src-ui/src/app/components/admin/config/config.component.html | src-ui/src/app/components/admin/config/config.component.ts::ConfigComponent | /config | Application Configuration | src-ui/src/app/app-routing.module.ts:238 |
| paperless-ngx-ui | src-ui/src/app/components/admin/tasks/tasks.component.html | src-ui/src/app/components/admin/tasks/tasks.component.ts::TasksComponent | /tasks | Tasks | src-ui/src/app/app-routing.module.ts:250 |
| paperless-ngx-ui | src-ui/src/app/components/manage/workflows/workflows.component.html | src-ui/src/app/components/manage/workflows/workflows.component.ts::WorkflowsComponent | /workflows | Workflows | src-ui/src/app/app-routing.module.ts:267 |
| paperless-ngx-ui | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.ts::MailComponent | /mail | Mail Settings | src-ui/src/app/app-routing.module.ts:279 |
| paperless-ngx-ui | src-ui/src/app/components/admin/users-groups/users-groups.component.html | src-ui/src/app/components/admin/users-groups/users-groups.component.ts::UsersAndGroupsComponent | /usersgroups | Users & Groups | src-ui/src/app/app-routing.module.ts:291 |
| paperless-ngx-ui | src-ui/src/app/components/manage/saved-views/saved-views.component.html | src-ui/src/app/components/manage/saved-views/saved-views.component.ts::SavedViewsComponent | /savedviews | Saved Views | src-ui/src/app/app-routing.module.ts:303 |
| paperless-ngx-ui | src-ui/src/app/components/manage/share-links/share-links.component.html | src-ui/src/app/components/manage/share-links/share-links.component.ts::ShareLinksComponent | /share-links | Share links | src-ui/src/app/app-routing.module.ts:315 |
| paperless-ngx-ui | src-ui/src/app/components/not-found/not-found.component.html | src-ui/src/app/components/not-found/not-found.component.ts::NotFoundComponent | /404 | Not Found | src-ui/src/app/app-routing.module.ts:335 |
| paperless-ngx | src/documents/templates/index.html | src/documents/views.py::IndexView | /.* | Paperless-ngx | src/paperless/urls.py:423 |
| paperless-ngx | src/documents/templates/account/login.html | src/paperless/urls.py::allauth_account_views.login | /accounts/login/ | Paperless-ngx sign in | src/paperless/urls.py:346 |
| paperless-ngx | src/documents/templates/account/signup.html | src/paperless/urls.py::allauth_account_views.signup | /accounts/signup/ | Paperless-ngx sign up | src/paperless/urls.py:348 |
| paperless-ngx | src/documents/templates/account/account_inactive.html | src/paperless/urls.py::allauth_account_views.account_inactive | /accounts/account_inactive/ | Paperless-ngx account inactive | src/paperless/urls.py:351 |
| paperless-ngx | src/documents/templates/account/password_reset.html | src/paperless/urls.py::allauth_account_views.password_reset | /accounts/password/reset/ | Paperless-ngx reset password request | src/paperless/urls.py:361 |
| paperless-ngx | src/documents/templates/account/password_reset_done.html | src/paperless/urls.py::allauth_account_views.password_reset_done | /accounts/password/reset/done/ | Paperless-ngx reset password sent | src/paperless/urls.py:366 |
| paperless-ngx | src/documents/templates/account/password_reset_from_key.html | src/paperless/urls.py::allauth_account_views.password_reset_from_key | /accounts/password/reset/key/{uidb36}-{key}/ | Paperless-ngx reset password confirmation | src/paperless/urls.py:384 |
| paperless-ngx | src/documents/templates/account/password_reset_from_key_done.html | src/paperless/urls.py::allauth_account_views.password_reset_from_key_done | /accounts/password/reset/key/done/ | Paperless-ngx reset password complete | src/paperless/urls.py:371 |
| paperless-ngx | src/documents/templates/mfa/authenticate.html | src/paperless/urls.py::allauth_mfa_views.authenticate | /accounts/2fa/authenticate/ | Paperless-ngx Two-Factor Authentication | src/paperless/urls.py:414 |
| paperless-ngx | src/documents/templates/socialaccount/login.html | src/paperless/urls.py::build_provider_urlpatterns | /accounts/{provider}/login/ | Paperless-ngx social account sign in | src/paperless/urls.py:410 |
| paperless-ngx | src/documents/templates/socialaccount/signup.html | src/paperless/urls.py::allauth_social_account_views.signup | /accounts/3rdparty/signup/ | Paperless-ngx social account sign up | src/paperless/urls.py:404 |
| paperless-ngx | src/documents/templates/socialaccount/authentication_error.html | src/paperless/urls.py::allauth_social_account_views.login_error | /accounts/3rdparty/login/error/ | Paperless-ngx social account sign in | src/paperless/urls.py:399 |

### action

| on | label | in | at | does | handler |
| --- | --- | --- | --- | --- | --- |
|  | Upload | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:36 | POST /api/documents/post_document/ for each chosen file | src-ui/src/app/components/app-frame/app-frame.component.ts:575 |
|  | My Profile | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:65 | opens the profile dialog (GET /api/profile/) |  |
|  | Logout | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:72 | GET /accounts/logout/ |  |
|  | Documents | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:115 | opens /documents |  |
|  | Attributes | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:206 | opens /attributes |  |
|  | Trash | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:304 | opens /trash |  |
|  | Settings | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:320 | opens /settings |  |
|  | Configuration | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:327 | opens /config |  |
|  | Users & Groups | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:334 | opens /usersgroups |  |
|  | Tasks | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:343 | opens /tasks |  |
|  | Logs | src-ui/src/app/components/app-frame/app-frame.component.html | src-ui/src/app/components/app-frame/app-frame.component.html:357 | opens /logs |  |
| one document | Delete | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:2 | DELETE /api/documents/{id}/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1516 |
| one document | Download | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:17 | GET /api/documents/{id}/download/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1646 |
| one document | Reprocess | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:48 | POST /api/documents/reprocess/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1558 |
| one document | Run workflow | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:53 | POST /api/documents/bulk_edit/ with run_workflow | src-ui/src/app/components/document-detail/document-detail.component.ts:1599 |
| one document | Print | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:58 | GET /api/documents/{id}/download/ | src-ui/src/app/components/document-detail/document-detail.component.ts:2089 |
| one document | PDF Editor | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:66 | POST /api/documents/edit_pdf/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1990 |
| one document | Remove Password | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:71 | POST /api/documents/remove_password/ | src-ui/src/app/components/document-detail/document-detail.component.ts:2049 |
| one document | Share Links | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:83 | opens the share links dialog |  |
| one document | Email | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:87 | opens the e-mail dialog |  |
| one document | Save & close | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:454 | PATCH /api/documents/{id}/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1362 |
| one document | Save & next | src-ui/src/app/components/document-detail/document-detail.component.html | src-ui/src/app/components/document-detail/document-detail.component.html:452 | PATCH /api/documents/{id}/ | src-ui/src/app/components/document-detail/document-detail.component.ts:1424 |
|  | Add note | src-ui/src/app/components/document-notes/document-notes.component.html | src-ui/src/app/components/document-notes/document-notes.component.html:29 | POST /api/documents/{id}/notes/ | src-ui/src/app/components/document-notes/document-notes.component.ts:84 |
|  | Delete note | src-ui/src/app/components/document-notes/document-notes.component.html | src-ui/src/app/components/document-notes/document-notes.component.html:46 | DELETE /api/documents/{id}/notes/ | src-ui/src/app/components/document-notes/document-notes.component.ts:100 |
| selected documents | Permissions | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:77 | POST /api/documents/bulk_edit/ with set_permissions | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:352 |
| selected documents | Reprocess | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:89 | POST /api/documents/reprocess/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1022 |
| selected documents | Rotate | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:92 | POST /api/documents/rotate/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1063 |
| selected documents | Merge | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:95 | POST /api/documents/merge/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1097 |
| selected documents | Merge as versions | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:98 | POST /api/documents/merge_as_versions/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1120 |
| selected documents | Run workflow | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:102 | POST /api/documents/bulk_edit/ with run_workflow | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:324 |
| selected documents | Create a share link bundle | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:123 | POST /api/share_link_bundles/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1186 |
| selected documents | Email | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:140 | opens the e-mail dialog |  |
| selected documents | Download | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:147 | POST /api/documents/bulk_download/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:994 |
| selected documents | Delete | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.html:183 | POST /api/documents/delete/ | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:979 |
|  | Save "{view title}" | src-ui/src/app/components/document-list/document-list.component.html | src-ui/src/app/components/document-list/document-list.component.html:110 | PATCH /api/saved_views/{id}/ | src-ui/src/app/components/document-list/document-list.component.ts:416 |
|  | Save as... | src-ui/src/app/components/document-list/document-list.component.html | src-ui/src/app/components/document-list/document-list.component.html:112 | POST /api/saved_views/ | src-ui/src/app/components/document-list/document-list.component.ts:484 |
|  | Restore selected | src-ui/src/app/components/admin/trash/trash.component.html | src-ui/src/app/components/admin/trash/trash.component.html:10 | POST /api/trash/ with restore | src-ui/src/app/components/admin/trash/trash.component.ts:172 |
|  | Delete selected | src-ui/src/app/components/admin/trash/trash.component.html | src-ui/src/app/components/admin/trash/trash.component.html:13 | POST /api/trash/ with empty, for the selected documents | src-ui/src/app/components/admin/trash/trash.component.ts:124 |
|  | Empty trash | src-ui/src/app/components/admin/trash/trash.component.html | src-ui/src/app/components/admin/trash/trash.component.html:16 | POST /api/trash/ with empty | src-ui/src/app/components/admin/trash/trash.component.ts:124 |
| one document of the trash | Restore | src-ui/src/app/components/admin/trash/trash.component.html | src-ui/src/app/components/admin/trash/trash.component.html:79 | POST /api/trash/ with restore | src-ui/src/app/components/admin/trash/trash.component.ts:148 |
|  | Dismiss selected / Dismiss visible | src-ui/src/app/components/admin/tasks/tasks.component.html | src-ui/src/app/components/admin/tasks/tasks.component.html:12 | POST /api/tasks/acknowledge/ | src-ui/src/app/components/admin/tasks/tasks.component.ts:348 |
|  | System Status | src-ui/src/app/components/admin/settings/settings.component.html | src-ui/src/app/components/admin/settings/settings.component.html:11 | opens the system status dialog (GET /api/status/) | src-ui/src/app/components/admin/settings/settings.component.ts:480 |
|  | Run Task | src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.html | src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.html:222 | POST /api/tasks/run/ | src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.ts:121 |
|  | Add User | src-ui/src/app/components/admin/users-groups/users-groups.component.html | src-ui/src/app/components/admin/users-groups/users-groups.component.html:13 | opens the user dialog (POST /api/users/) |  |
| one user | Delete | src-ui/src/app/components/admin/users-groups/users-groups.component.html | src-ui/src/app/components/admin/users-groups/users-groups.component.html:37 | DELETE /api/users/{id}/ | src-ui/src/app/components/admin/users-groups/users-groups.component.ts:151 |
|  | Add Group | src-ui/src/app/components/admin/users-groups/users-groups.component.html | src-ui/src/app/components/admin/users-groups/users-groups.component.html:51 | opens the group dialog (POST /api/groups/) |  |
| one attribute | Edit | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.html | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.html:138 | opens the edit dialog of the attribute |  |
| one attribute | Delete | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.html | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.html:141 | DELETE of the attribute | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 |
|  | Create | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html:52 | opens the edit dialog of a new attribute (POST of the attribute) |  |
| selected attributes | Permissions | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html:44 | POST /api/bulk_edit_objects/ with set_permissions | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:420 |
| selected attributes | Delete | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html:48 | POST /api/bulk_edit_objects/ with delete | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:460 |
|  | Add Field | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html | src-ui/src/app/components/manage/document-attributes/document-attributes.component.html:55 | opens the custom field dialog (POST /api/custom_fields/) |  |
| one custom field | Delete | src-ui/src/app/components/manage/document-attributes/custom-fields/custom-fields.component.html | src-ui/src/app/components/manage/document-attributes/custom-fields/custom-fields.component.html:49 | DELETE /api/custom_fields/{id}/ | src-ui/src/app/components/manage/document-attributes/custom-fields/custom-fields.component.ts:111 |
|  | Connect Gmail Account | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.html:17 | opens the authorization page of Google |  |
|  | Connect Outlook Account | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.html:22 | opens the authorization page of Microsoft |  |
|  | Add Account | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.html:13 | opens the mail account dialog (POST /api/mail_accounts/) |  |
|  | Process Mail | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.html:85 | POST /api/mail_accounts/{id}/process/ | src-ui/src/app/components/manage/mail/mail.component.ts:226 |
|  | View Processed Mail | src-ui/src/app/components/manage/mail/mail.component.html | src-ui/src/app/components/manage/mail/mail.component.html:142 | opens the list of processed mails |  |
|  | Add Workflow | src-ui/src/app/components/manage/workflows/workflows.component.html | src-ui/src/app/components/manage/workflows/workflows.component.html:8 | opens the workflow dialog (POST /api/workflows/) |  |
| one workflow | Delete | src-ui/src/app/components/manage/workflows/workflows.component.html | src-ui/src/app/components/manage/workflows/workflows.component.html:55 | DELETE /api/workflows/{id}/ | src-ui/src/app/components/manage/workflows/workflows.component.ts:138 |
|  | Send | src-ui/src/app/components/chat/chat/chat.component.html | src-ui/src/app/components/chat/chat/chat.component.html:83 | POST /api/documents/chat/ | src-ui/src/app/components/chat/chat/chat.component.ts:128 |
| two-factor authentication of the profile | Enable | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.html | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.html:124 | POST /api/profile/totp/ | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:298 |
| share link of a document | Create | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.html | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.html:58 | POST /api/share_links/ | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.ts:128 |
|  | Sign in | src/documents/templates/account/login.html | src/documents/templates/account/login.html:36 | POST /accounts/login/ |  |
|  | Sign up | src/documents/templates/account/login.html | src/documents/templates/account/login.html:12 | GET /accounts/signup/ |  |
|  | Forgot your password? | src/documents/templates/account/login.html | src/documents/templates/account/login.html:40 | GET /accounts/password/reset/ |  |

### main

| module | symbol | how |
| --- | --- | --- |
| paperless-ngx | src/paperless/asgi.py::application | ASGI application started by granian (HTTP and web socket) |
| paperless-ngx | src/paperless/wsgi.py::application | WSGI application, named in the settings, started by no file of the project |
| paperless-ngx | src/paperless/celery.py::app | Celery application of worker, beat and Flower |
| paperless-ngx | src/manage.py | Django management commands |
| paperless-ngx | docker/rootfs/usr/local/bin/wait-for-redis.py::wait | run by the container before its services |
| paperless-ngx-ui | src-ui/src/main.ts::bootstrapApplication | browser entry of the Angular application |
| paperless-ngx-ui | src-ui/e2e/backend.py::main | disposable server of the Playwright tests |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
| paperless-ngx | Check all e-mail accounts | src/paperless_mail/tasks.py::process_mail_accounts | src/paperless/settings/custom.py:81 | PAPERLESS_EMAIL_TASK_CRON, every ten minutes by default (the minute is spread by the secret key) |  |
| paperless-ngx | Train the classifier | src/documents/tasks.py::train_classifier | src/paperless/settings/custom.py:92 | PAPERLESS_TRAIN_TASK_CRON, 5 */1 * * * by default |  |
| paperless-ngx | Optimize the index | src/documents/tasks.py::index_optimize | src/paperless/settings/custom.py:103 | PAPERLESS_INDEX_TASK_CRON, 0 0 * * * by default |  |
| paperless-ngx | Perform sanity check | src/documents/tasks.py::sanity_check | src/paperless/settings/custom.py:114 | PAPERLESS_SANITY_TASK_CRON, 30 0 * * sun by default |  |
| paperless-ngx | Empty trash | src/documents/tasks.py::empty_trash | src/paperless/settings/custom.py:125 | PAPERLESS_EMPTY_TRASH_TASK_CRON, 0 1 * * * by default |  |
| paperless-ngx | Check and run scheduled workflows | src/documents/tasks.py::check_scheduled_workflows | src/paperless/settings/custom.py:136 | PAPERLESS_WORKFLOW_SCHEDULED_TASK_CRON, 5 */1 * * * by default |  |
| paperless-ngx | Rebuild LLM index | src/documents/tasks.py::llmindex_index | src/paperless/settings/custom.py:147 | PAPERLESS_LLM_INDEX_TASK_CRON, 10 2 * * * by default |  |
| paperless-ngx | Cleanup expired share link bundles | src/documents/tasks.py::cleanup_expired_share_link_bundles | src/paperless/settings/custom.py:158 | PAPERLESS_SHARE_LINK_BUNDLE_CLEANUP_CRON, 0 2 * * * by default |  |
| paperless-ngx | Clear expired sessions | src/documents/tasks.py::clear_expired_sessions | src/paperless/settings/custom.py:169 | PAPERLESS_SESSION_CLEANUP_TASK_CRON, 0 3 * * * by default |  |
| paperless-ngx | heartbeat of the status web socket | src/paperless/consumers.py::StatusConsumer._heartbeat_loop | src/paperless/consumers.py:74 | 30 seconds per open connection |  |
|  | Crowdin synchronisation |  | .github/workflows/crowdin.yml:5 | 2 */12 * * * | Github Actions |
|  | repository maintenance |  | .github/workflows/repo-maintenance.yml:4 | 0 3 * * * | Github Actions |
|  | cleanup of image tags |  | .github/workflows/cleanup-tags.yml:11 | 0 0 * * 0 | Github Actions |
|  | CodeQL analysis |  | .github/workflows/codeql-analysis.yml:20 | 28 13 * * 5 | Github Actions |

### watcher

| module | what | symbol | at |
| --- | --- | --- | --- |
| paperless-ngx | new and changed files of the consumption folder | src/documents/management/commands/document_consumer.py::Command._watch_directory | src/documents/management/commands/document_consumer.py:639 |

### command

| module | what | symbol |
| --- | --- | --- |
| paperless-ngx | document_consumer | src/documents/management/commands/document_consumer.py::Command.handle |
| paperless-ngx | document_exporter | src/documents/management/commands/document_exporter.py::Command.handle |
| paperless-ngx | document_importer | src/documents/management/commands/document_importer.py::Command.handle |
| paperless-ngx | document_index | src/documents/management/commands/document_index.py::Command.handle |
| paperless-ngx | document_llmindex | src/documents/management/commands/document_llmindex.py::Command.handle |
| paperless-ngx | document_retagger | src/documents/management/commands/document_retagger.py::Command.handle |
| paperless-ngx | document_renamer | src/documents/management/commands/document_renamer.py::Command.handle |
| paperless-ngx | document_archiver | src/documents/management/commands/document_archiver.py::Command.handle |
| paperless-ngx | document_thumbnails | src/documents/management/commands/document_thumbnails.py::Command.handle |
| paperless-ngx | document_fuzzy_match | src/documents/management/commands/document_fuzzy_match.py::Command.handle |
| paperless-ngx | document_sanity_checker | src/documents/management/commands/document_sanity_checker.py::Command.handle |
| paperless-ngx | document_create_classifier | src/documents/management/commands/document_create_classifier.py::Command.handle |
| paperless-ngx | manage_superuser | src/documents/management/commands/manage_superuser.py::Command.handle |
| paperless-ngx | convert_mariadb_uuid | src/documents/management/commands/convert_mariadb_uuid.py::Command |
| paperless-ngx | prune_audit_logs | src/documents/management/commands/prune_audit_logs.py::Command |
| paperless-ngx | mail_fetcher | src/paperless_mail/management/commands/mail_fetcher.py::Command |

### signal

| module | what | symbol | at |
| --- | --- | --- | --- |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::add_inbox_tags | src/documents/apps.py:24 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::set_correspondent | src/documents/apps.py:25 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::set_document_type | src/documents/apps.py:26 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::set_tags | src/documents/apps.py:27 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::set_storage_path | src/documents/apps.py:28 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::run_workflows_added | src/documents/apps.py:29 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::add_to_index | src/documents/apps.py:30 |
| paperless-ngx | document_consumption_finished | src/documents/signals/handlers.py::add_or_update_document_in_llm_index | src/documents/apps.py:31 |
| paperless-ngx | document_updated | src/documents/signals/handlers.py::run_workflows_updated | src/documents/apps.py:32 |
| paperless-ngx | document_updated | src/documents/signals/handlers.py::send_websocket_document_updated | src/documents/apps.py:33 |
| paperless-ngx | document_updated | src/documents/signals/handlers.py::add_or_update_document_in_llm_index | src/documents/apps.py:34 |
| paperless-ngx | post_save of Document and CustomFieldInstance, m2m_changed of the tags of a document | src/documents/signals/handlers.py::update_filename_and_move_files | src/documents/signals/handlers.py:435 |
| paperless-ngx | post_save of CustomField | src/documents/signals/handlers.py::check_paths_and_prune_custom_fields | src/documents/signals/handlers.py:700 |
| paperless-ngx | post_delete of CustomField | src/documents/signals/handlers.py::cleanup_custom_field_deletion | src/documents/signals/handlers.py:717 |
| paperless-ngx | post_save of Document | src/documents/signals/handlers.py::update_llm_suggestions_cache | src/documents/signals/handlers.py:744 |
| paperless-ngx | post_delete of User and Group | src/documents/signals/handlers.py::cleanup_user_deletion | src/documents/signals/handlers.py:753 |
| paperless-ngx | post_delete of Document | src/documents/signals/handlers.py::delete_document_from_llm_index | src/documents/signals/handlers.py:1496 |
| paperless-ngx | post_delete of Document, connected only while the trash is emptied | src/documents/signals/handlers.py::cleanup_document_deletion | src/documents/tasks.py:535 |
| paperless-ngx | Celery before_task_publish | src/documents/signals/handlers.py::before_task_publish_handler | src/documents/signals/handlers.py:1173 |
| paperless-ngx | Celery task_prerun | src/documents/signals/handlers.py::task_prerun_handler | src/documents/signals/handlers.py:1233 |
| paperless-ngx | Celery task_postrun | src/documents/signals/handlers.py::task_postrun_handler | src/documents/signals/handlers.py:1278 |
| paperless-ngx | Celery task_failure | src/documents/signals/handlers.py::task_failure_handler | src/documents/signals/handlers.py:1341 |
| paperless-ngx | Celery task_revoked | src/documents/signals/handlers.py::task_revoked_handler | src/documents/signals/handlers.py:1408 |
| paperless-ngx | Celery worker_process_init | src/documents/signals/handlers.py::close_connection_pool_on_worker_init | src/documents/signals/handlers.py:1454 |
| paperless-ngx | Celery worker_process_init | src/paperless/celery.py::on_worker_process_init | src/paperless/celery.py:41 |
| paperless-ngx | Celery worker_process_shutdown | src/documents/signals/handlers.py::close_connection_pool_on_worker_shutdown | src/documents/signals/handlers.py:1469 |
| paperless-ngx | user_login_failed | src/paperless/signals.py::handle_failed_login | src/paperless/apps.py:16 |
| paperless-ngx | social_account_updated | src/paperless/signals.py::handle_social_account_updated | src/paperless/apps.py:20 |

### message

| module | what | symbol | at |
| --- | --- | --- | --- |
| paperless-ngx | channel message status_update | src/paperless/consumers.py::StatusConsumer.status_update | src/paperless/consumers.py:79 |
| paperless-ngx | channel message documents_deleted | src/paperless/consumers.py::StatusConsumer.documents_deleted | src/paperless/consumers.py:85 |
| paperless-ngx | channel message document_updated | src/paperless/consumers.py::StatusConsumer.document_updated | src/paperless/consumers.py:91 |
| paperless-ngx | channel message bulk_operation_status | src/paperless/consumers.py::StatusConsumer.bulk_operation_status | src/paperless/consumers.py:97 |
| paperless-ngx-ui | web socket messages in the browser | src-ui/src/app/services/websocket-status.service.ts::onmessage | src-ui/src/app/services/websocket-status.service.ts:194 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| paperless-ngx | src/paperless/middleware.py::StreamAwareCompressionMiddleware | src/paperless/settings/__init__.py:207 | on every request when compression is on |
| paperless-ngx | src/paperless/middleware.py::ApiVersionMiddleware | src/paperless/settings/__init__.py:197 | on every request |
| paperless-ngx | src/paperless/auth.py::AutoLoginMiddleware | src/paperless/settings/__init__.py:398 | on every request when PAPERLESS_AUTO_LOGIN_USERNAME is set |
| paperless-ngx | src/paperless/auth.py::HttpRemoteUserMiddleware | src/paperless/settings/__init__.py:406 | on every request when the remote-user sign-in is on |
| paperless-ngx-ui | src-ui/src/app/interceptors/csrf.interceptor.ts::withCsrfInterceptor | src-ui/src/main.ts:156 | on every HTTP request of the web app |
| paperless-ngx-ui | src-ui/src/app/interceptors/api-version.interceptor.ts::withApiVersionInterceptor | src-ui/src/main.ts:157 | on every HTTP request of the web app |
| paperless-ngx-ui | src-ui/src/app/interceptors/auth-expiry.interceptor.ts::withAuthExpiryInterceptor | src-ui/src/main.ts:158 | on every HTTP request of the web app |
| paperless-ngx-ui | src-ui/src/main.ts::initializeApp | src-ui/src/main.ts:138 | before the application starts: loads the settings |

### event

| what | at | runs_in |
| --- | --- | --- |
| Backend Tests, on a push or a pull request | .github/workflows/ci-backend.yml:3 | Github Actions |
| Frontend Tests, on a push or a pull request | .github/workflows/ci-frontend.yml:3 | Github Actions |
| Docker Build, on a push or a pull request | .github/workflows/ci-docker.yml:3 | Github Actions |
| Linting, on a push | .github/workflows/ci-lint.yml:3 | Github Actions |
| static analysis, on a push | .github/workflows/ci-static-analysis.yml:3 | Github Actions |
| Documentation, on a push or a pull request | .github/workflows/ci-docs.yml:3 | Github Actions |
| Release, on a version tag | .github/workflows/ci-release.yml:4 | Github Actions |
| Generate Translation Strings, on a push to dev | .github/workflows/translate-strings.yml:3 | Github Actions |
| Crowdin, on a push | .github/workflows/crowdin.yml:6 | Github Actions |
| project actions, on a pull request target | .github/workflows/project-actions.yml:3 | Github Actions |

### test

| module | what | at | runner | files |
| --- | --- | --- | --- | --- |
| paperless-ngx |  | src/documents/tests | pytest | 116 |
| paperless-ngx |  | src/paperless/tests | pytest | 36 |
| paperless-ngx |  | src/paperless_mail/tests | pytest | 8 |
| paperless-ngx |  | src/paperless_ai/tests | pytest | 13 |
| paperless-ngx | live tests, only with PAPERLESS_CI_TEST | src/paperless/tests/parsers/test_mail_parser_live.py:47 | pytest |  |
| paperless-ngx | live tests, only with PAPERLESS_CI_TEST | src/paperless/tests/parsers/test_tika_liva.py:10 | pytest |  |
| paperless-ngx | live tests on GreenMail | src/paperless_mail/tests/test_live_mail.py:9 | pytest |  |
| paperless-ngx-ui |  | src-ui/src/app | jest | 191 |
| paperless-ngx-ui |  | src-ui/e2e/admin/settings.spec.ts:20 | playwright |  |
| paperless-ngx-ui |  | src-ui/e2e/dashboard/dashboard.spec.ts:3 | playwright |  |
| paperless-ngx-ui |  | src-ui/e2e/document-detail/document-detail.spec.ts:3 | playwright |  |
| paperless-ngx-ui |  | src-ui/e2e/document-list/document-list.spec.ts:3 | playwright |  |
| paperless-ngx-ui |  | src-ui/e2e/permissions/global-permissions.spec.ts:17 | playwright |  |

### job

| kind | module | what | symbol | at | queued_by |
| --- | --- | --- | --- | --- | --- |
| task | paperless-ngx | does nothing any more | src/documents/tasks.py::index_optimize | src/documents/tasks.py:88 | beat |
| task | paperless-ngx |  | src/documents/tasks.py::index_document | src/documents/tasks.py:102 | src/documents/search/_backend.py:730, src/documents/tasks.py:849 |
| task | paperless-ngx |  | src/documents/tasks.py::remove_document_from_index | src/documents/tasks.py:134 | src/documents/search/_backend.py:759, src/documents/bulk_edit.py:807 |
| task | paperless-ngx |  | src/documents/tasks.py::train_classifier | src/documents/tasks.py:149 | beat, src/documents/views.py:4652 |
| task | paperless-ngx |  | src/documents/tasks.py::consume_file | src/documents/tasks.py:185 | src/documents/views.py:3482, src/documents/views.py:2220, src/documents/management/commands/document_consumer.py:360, src/documents/barcodes.py:215, src/documents/bulk_edit.py:562, src/documents/bulk_edit.py:668, src/documents/bulk_edit.py:863, src/documents/bulk_edit.py:922, src/documents/bulk_edit.py:997, src/documents/bulk_edit.py:1037, src/documents/bulk_edit.py:1122, src/documents/bulk_edit.py:1145, src/paperless_mail/mail.py:1097, src/paperless_mail/mail.py:1194 |
| task | paperless-ngx |  | src/documents/tasks.py::sanity_check | src/documents/tasks.py:285 | beat, src/documents/views.py:4652 |
| task | paperless-ngx |  | src/documents/tasks.py::bulk_update_documents | src/documents/tasks.py:314 | src/documents/bulk_edit.py:143, src/documents/bulk_edit.py:809, src/documents/serialisers.py:2591, src/documents/tasks.py:792, src/documents/views.py:4169 |
| task | paperless-ngx |  | src/documents/tasks.py::update_document_content_maybe_archive_file | src/documents/tasks.py:373 | src/documents/bulk_edit.py:461 |
| task | paperless-ngx |  | src/documents/tasks.py::empty_trash | src/documents/tasks.py:518 | beat |
| task | paperless-ngx |  | src/documents/tasks.py::check_scheduled_workflows | src/documents/tasks.py:555 | beat |
| task | paperless-ngx | called directly by the bulk operation | src/documents/tasks.py::run_workflows_for_documents | src/documents/tasks.py:696 |  |
| task | paperless-ngx |  | src/documents/tasks.py::llmindex_index | src/documents/tasks.py:799 | beat, src/paperless/views.py:481, src/paperless_ai/indexing.py:65, src/documents/views.py:4652 |
| task | paperless-ngx |  | src/documents/tasks.py::apply_ai_suggestions | src/documents/tasks.py:825 | src/documents/signals/handlers.py:1019 |
| task | paperless-ngx |  | src/documents/tasks.py::update_document_in_llm_index | src/documents/tasks.py:857 | src/documents/signals/handlers.py:1493, src/documents/tasks.py:853 |
| task | paperless-ngx |  | src/documents/tasks.py::remove_document_from_llm_index | src/documents/tasks.py:864 | src/documents/signals/handlers.py:1509 |
| task | paperless-ngx |  | src/documents/tasks.py::build_share_link_bundle | src/documents/tasks.py:871 | src/documents/views.py:4793, src/documents/views.py:4829 |
| task | paperless-ngx |  | src/documents/tasks.py::cleanup_expired_share_link_bundles | src/documents/tasks.py:963 | beat |
| task | paperless-ngx |  | src/documents/tasks.py::clear_expired_sessions | src/documents/tasks.py:985 | beat |
| task | paperless-ngx |  | src/documents/bulk_operations.py::execute_bulk_operation | src/documents/bulk_operations.py:93 | src/documents/views.py:2992 |
| task | paperless-ngx |  | src/documents/bulk_edit.py::delete | src/documents/bulk_edit.py:399 | src/documents/bulk_edit.py:683, src/documents/bulk_edit.py:880, src/documents/bulk_edit.py:1051, src/documents/bulk_edit.py:1157 |
| task | paperless-ngx |  | src/documents/bulk_edit.py::restore_archive_serial_numbers_task | src/documents/bulk_edit.py:76 | src/documents/bulk_edit.py:684, src/documents/bulk_edit.py:882, src/documents/bulk_edit.py:1053 |
| task | paperless-ngx |  | src/documents/signals/handlers.py::process_cf_select_update | src/documents/signals/handlers.py:675 | src/documents/signals/handlers.py:714 |
| task | paperless-ngx |  | src/documents/workflows/webhooks.py::send_webhook | src/documents/workflows/webhooks.py:19 | src/documents/workflows/actions.py:277 |
| task | paperless-ngx |  | src/paperless_mail/tasks.py::process_mail_accounts | src/paperless_mail/tasks.py:23 | beat, src/paperless_mail/views.py:173 |
| task | paperless-ngx |  | src/paperless_mail/mail.py::apply_mail_action | src/paperless_mail/mail.py:254 | src/paperless_mail/mail.py:378 |
| task | paperless-ngx |  | src/paperless_mail/mail.py::error_callback | src/paperless_mail/mail.py:324 | src/paperless_mail/mail.py:379 |

## 10. Routes and their callers

| module | method | path | from | what | caller | handler | resource | used_by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paperless-ngx | GET | /api/documents/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::UnifiedSearchViewSet.list | src-ui/src/app/services/rest/document.service.ts:104 | src-ui/src/app/services/document-list-view.service.ts:357, src-ui/src/app/components/dashboard/widgets/saved-view-widget/saved-view-widget.component.ts:188 |
| paperless-ngx | DELETE | /api/documents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::DocumentViewSet.destroy | src-ui/src/app/services/rest/document.service.ts:104 | src-ui/src/app/components/document-detail/document-detail.component.ts:1516 |
| paperless-ngx | GET | /api/documents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:213 | src/documents/views.py::DocumentViewSet.retrieve |  | src-ui/src/app/components/document-detail/document-detail.component.ts:585, src-ui/src/app/services/open-documents.service.ts:52 |
| paperless-ngx | GET | /api/documents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:274 | src/documents/views.py::DocumentViewSet.retrieve |  |  |
| paperless-ngx | PATCH | /api/documents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:313 | src/documents/views.py::DocumentViewSet.update |  | src-ui/src/app/components/document-detail/document-detail.component.ts:1362, src-ui/src/app/components/document-detail/document-detail.component.ts:1424 |
| paperless-ngx | GET | /api/documents/{id}/preview/ | paperless-ngx-ui | builds the address that a viewer loads | src-ui/src/app/services/rest/document.service.ts:223 | src/documents/views.py::DocumentViewSet.preview |  | src-ui/src/app/components/document-detail/document-detail.component.ts:564, src-ui/src/app/components/document-detail/document-detail.component.ts:1059, src-ui/src/app/components/document-detail/document-detail.component.ts:2176, src-ui/src/app/components/common/preview-popup/preview-popup.component.ts:108 |
| paperless-ngx | GET | /api/documents/{id}/thumb/ | paperless-ngx-ui | builds the address of an image | src-ui/src/app/services/rest/document.service.ts:235 | src/documents/views.py::DocumentViewSet.thumb |  |  |
| paperless-ngx | GET | /api/documents/{id}/download/ | paperless-ngx-ui | builds the address of the file | src-ui/src/app/services/rest/document.service.ts:248 | src/documents/views.py::DocumentViewSet.download |  | src-ui/src/app/components/document-detail/document-detail.component.ts:1646, src-ui/src/app/components/document-detail/document-detail.component.ts:2089 |
| paperless-ngx | POST | /api/documents/{id}/update_version/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:267 | src/documents/views.py::DocumentViewSet.update_version |  | src-ui/src/app/components/document-detail/document-version-dropdown/document-version-dropdown.component.ts:216 |
| paperless-ngx | GET | /api/documents/{id}/root/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:282 | src/documents/views.py::DocumentViewSet.root |  | src-ui/src/app/components/document-detail/document-detail.component.ts:590 |
| paperless-ngx | DELETE | /api/documents/{id}/versions/{version_id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:288 | src/documents/views.py::DocumentViewSet.delete_version |  | src-ui/src/app/components/document-detail/document-version-dropdown/document-version-dropdown.component.ts:144 |
| paperless-ngx | PATCH | /api/documents/{id}/versions/{version_id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:298 | src/documents/views.py::DocumentViewSet.update_version_label |  | src-ui/src/app/components/document-detail/document-version-dropdown/document-version-dropdown.component.ts:175 |
| paperless-ngx | GET | /api/documents/next_asn/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:305 | src/documents/views.py::UnifiedSearchViewSet.next_asn |  | src-ui/src/app/components/common/input/number/number.component.ts:37 |
| paperless-ngx | POST | /api/documents/post_document/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:319 | src/documents/views.py::PostDocumentView.post |  | src-ui/src/app/services/upload-documents.service.ts:44 |
| paperless-ngx | GET | /api/documents/{id}/metadata/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:334 | src/documents/views.py::DocumentViewSet.metadata |  | src-ui/src/app/components/document-detail/document-detail.component.ts:448 |
| paperless-ngx | POST | /api/documents/bulk_edit/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:342 | src/documents/views.py::BulkEditView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:324, src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:352, src-ui/src/app/components/document-list/bulk-editor/custom-fields-bulk-edit-dialog/custom-fields-bulk-edit-dialog.component.ts:110, src-ui/src/app/components/document-detail/document-detail.component.ts:1599 |
| paperless-ngx | POST | /api/documents/delete/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:354 | src/documents/views.py::DeleteDocumentsView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:979 |
| paperless-ngx | POST | /api/documents/reprocess/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:364 | src/documents/views.py::ReprocessDocumentsView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1022, src-ui/src/app/components/document-detail/document-detail.component.ts:1558 |
| paperless-ngx | POST | /api/documents/rotate/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:379 | src/documents/views.py::RotateDocumentsView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1063 |
| paperless-ngx | POST | /api/documents/merge/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:391 | src/documents/views.py::MergeDocumentsView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1097 |
| paperless-ngx | POST | /api/documents/merge_as_versions/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:406 | src/documents/views.py::MergeDocumentsAsVersionsView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1120 |
| paperless-ngx | POST | /api/documents/edit_pdf/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:418 | src/documents/views.py::EditPdfDocumentsView.post |  | src-ui/src/app/components/document-detail/document-detail.component.ts:1990 |
| paperless-ngx | POST | /api/documents/remove_password/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:432 | src/documents/views.py::RemovePasswordDocumentsView.post |  | src-ui/src/app/components/document-detail/document-detail.component.ts:2049 |
| paperless-ngx | POST | /api/documents/selection_data/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:445 | src/documents/views.py::SelectionDataView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:464 |
| paperless-ngx | GET | /api/documents/{id}/suggestions/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:452 | src/documents/views.py::DocumentViewSet.suggestions |  | src-ui/src/app/components/document-detail/document-detail.component.ts:1140 |
| paperless-ngx | GET | /api/documents/{id}/ai_suggestions/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:458 | src/documents/views.py::DocumentViewSet.ai_suggestions |  | src-ui/src/app/components/document-detail/document-detail.component.ts:1139 |
| paperless-ngx | GET | /api/documents/{id}/history/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:464 | src/documents/views.py::DocumentViewSet.history |  | src-ui/src/app/components/document-detail/document-history/document-history.component.ts:59 |
| paperless-ngx | POST | /api/documents/bulk_download/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:472 | src/documents/views.py::BulkDownloadView.post |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:994 |
| paperless-ngx | POST | /api/documents/email/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document.service.ts:498 | src/documents/views.py::DocumentViewSet.email_documents |  | src-ui/src/app/components/common/email-document-dialog/email-document-dialog.component.ts:38 |
| paperless-ngx | GET | /api/documents/{id}/notes/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document-notes.service.ts:17 | src/documents/views.py::DocumentViewSet.notes |  |  |
| paperless-ngx | POST | /api/documents/{id}/notes/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document-notes.service.ts:23 | src/documents/views.py::DocumentViewSet.notes |  | src-ui/src/app/components/document-notes/document-notes.component.ts:84 |
| paperless-ngx | DELETE | /api/documents/{id}/notes/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/document-notes.service.ts:30 | src/documents/views.py::DocumentViewSet.notes |  | src-ui/src/app/components/document-notes/document-notes.component.ts:100 |
| paperless-ngx | GET | /api/documents/{id}/share_links/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/share-link.service.ts:16 | src/documents/views.py::DocumentViewSet.share_links |  | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.ts:58 |
| paperless-ngx | POST | /api/share_links/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/share-link.service.ts:27 | src/documents/views.py::ShareLinkViewSet |  | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.ts:128 |
| paperless-ngx | DELETE | /api/share_links/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::ShareLinkViewSet | src-ui/src/app/services/rest/share-link.service.ts:12 | src-ui/src/app/components/common/share-links-dialog/share-links-dialog.component.ts:110, src-ui/src/app/components/manage/share-links/share-link-list/share-link-list.component.ts:149 |
| paperless-ngx | GET | /api/share_links/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::ShareLinkViewSet | src-ui/src/app/services/rest/share-link.service.ts:12 |  |
| paperless-ngx | POST | /api/share_link_bundles/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/share-link-bundle.service.ts:22 | src/documents/views.py::ShareLinkBundleViewSet.create |  | src-ui/src/app/components/document-list/bulk-editor/bulk-editor.component.ts:1186 |
| paperless-ngx | POST | /api/share_link_bundles/{id}/rebuild/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/share-link-bundle.service.ts:29 | src/documents/views.py::ShareLinkBundleViewSet.rebuild |  | src-ui/src/app/components/manage/share-links/share-link-bundle-list/share-link-bundle-list.component.ts:196 |
| paperless-ngx | GET | /api/share_link_bundles/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::ShareLinkBundleViewSet | src-ui/src/app/services/rest/share-link-bundle.service.ts:15 |  |
| paperless-ngx | DELETE | /api/share_link_bundles/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::ShareLinkBundleViewSet | src-ui/src/app/services/rest/share-link-bundle.service.ts:15 | src-ui/src/app/components/manage/share-links/share-link-bundle-list/share-link-bundle-list.component.ts:176 |
| paperless-ngx | POST | /api/documents/chat/ | paperless-ngx-ui |  | src-ui/src/app/services/chat.service.ts:64 | src/documents/views.py::ChatStreamingView.post |  | src-ui/src/app/components/chat/chat/chat.component.ts:128 |
| paperless-ngx | GET | /api/search/autocomplete/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/search.service.ts:46 | src/documents/views.py::SearchAutoCompleteView.get |  | src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1441 |
| paperless-ngx | GET | /api/search/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/search.service.ts:57 | src/documents/views.py::GlobalSearchView.get |  | src-ui/src/app/components/app-frame/global-search/global-search.component.ts:138 |
| paperless-ngx | GET | /api/statistics/ | paperless-ngx-ui |  | src-ui/src/app/components/dashboard/widgets/statistics-widget/statistics-widget.component.ts:68 | src/documents/views.py::StatisticsView.get |  |  |
| paperless-ngx | POST | /api/bulk_edit_objects/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-name-filter-service.ts:61 | src/documents/views.py::BulkEditObjectsView.post |  | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:420, src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:460 |
| paperless-ngx | GET | /api/remote_version/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/remote-version.service.ts:18 | src/documents/views.py::RemoteVersionView.get |  |  |
| paperless-ngx | GET | /api/ui_settings/ | paperless-ngx-ui |  | src-ui/src/app/services/settings.service.ts:359 | src/documents/views.py::UiSettingsView.get |  |  |
| paperless-ngx | POST | /api/ui_settings/ | paperless-ngx-ui |  | src-ui/src/app/services/settings.service.ts:643 | src/documents/views.py::UiSettingsView.post |  | src-ui/src/app/components/admin/settings/settings.component.ts:640, src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:322 |
| paperless-ngx | GET | /api/profile/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:20 | src/paperless/views.py::ProfileView.get |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:97 |
| paperless-ngx | PATCH | /api/profile/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:26 | src/paperless/views.py::ProfileView.patch |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:203 |
| paperless-ngx | POST | /api/profile/generate_auth_token/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:33 | src/paperless/views.py::GenerateAuthTokenView.post |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:234 |
| paperless-ngx | POST | /api/profile/disconnect_social_account/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:40 | src/paperless/views.py::DisconnectSocialAccountView.post |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:257 |
| paperless-ngx | GET | /api/profile/social_account_providers/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:47 | src/paperless/views.py::SocialAccountProvidersView.get |  |  |
| paperless-ngx | GET | /api/profile/totp/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:53 | src/paperless/views.py::TOTPView.get |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:277 |
| paperless-ngx | POST | /api/profile/totp/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:62 | src/paperless/views.py::TOTPView.post |  | src-ui/src/app/components/common/profile-edit-dialog/profile-edit-dialog.component.ts:298 |
| paperless-ngx | DELETE | /api/profile/totp/ | paperless-ngx-ui |  | src-ui/src/app/services/profile.service.ts:72 | src/paperless/views.py::TOTPView.delete |  |  |
| paperless-ngx | GET | /api/status/ | paperless-ngx-ui |  | src-ui/src/app/services/system-status.service.ts:16 | src/documents/views.py::SystemStatusView.get |  | src-ui/src/app/components/admin/settings/settings.component.ts:480, src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.ts:124 |
| paperless-ngx | GET | /api/trash/ | paperless-ngx-ui |  | src-ui/src/app/services/trash.service.ts:39 | src/documents/views.py::TrashView.get |  | src-ui/src/app/components/admin/trash/trash.component.ts:61 |
| paperless-ngx | POST | /api/trash/ | paperless-ngx-ui |  | src-ui/src/app/services/trash.service.ts:51 | src/documents/views.py::TrashView.post |  | src-ui/src/app/components/admin/trash/trash.component.ts:124 |
| paperless-ngx | POST | /api/trash/ | paperless-ngx-ui |  | src-ui/src/app/services/trash.service.ts:55 | src/documents/views.py::TrashView.post |  | src-ui/src/app/components/admin/trash/trash.component.ts:172 |
| paperless-ngx | GET | /api/logs/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/log.service.ts:13 | src/documents/views.py::LogViewSet.list |  | src-ui/src/app/components/admin/logs/logs.component.ts:60 |
| paperless-ngx | GET | /api/logs/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/log.service.ts:21 | src/documents/views.py::LogViewSet.retrieve |  | src-ui/src/app/components/admin/logs/logs.component.ts:92 |
| paperless-ngx | GET | /api/tasks/ | paperless-ngx-ui |  | src-ui/src/app/services/tasks.service.ts:73 | src/documents/views.py::TasksViewSet |  | src-ui/src/app/components/admin/tasks/tasks.component.ts:809 |
| paperless-ngx | GET | /api/tasks/status_counts/ | paperless-ngx-ui |  | src-ui/src/app/services/tasks.service.ts:88 | src/documents/views.py::TasksViewSet.status_counts |  |  |
| paperless-ngx | POST | /api/tasks/acknowledge/ | paperless-ngx-ui |  | src-ui/src/app/services/tasks.service.ts:98 | src/documents/views.py::TasksViewSet.acknowledge |  | src-ui/src/app/components/admin/tasks/tasks.component.ts:348 |
| paperless-ngx | POST | /api/tasks/acknowledge/ | paperless-ngx-ui |  | src-ui/src/app/services/tasks.service.ts:112 | src/documents/views.py::TasksViewSet.acknowledge |  | src-ui/src/app/components/admin/tasks/tasks.component.ts:382 |
| paperless-ngx | POST | /api/tasks/run/ | paperless-ngx-ui |  | src-ui/src/app/services/tasks.service.ts:129 | src/documents/views.py::TasksViewSet.run |  | src-ui/src/app/components/common/system-status-dialog/system-status-dialog.component.ts:121 |
| paperless-ngx | GET | /api/config/ | paperless-ngx-ui |  | src-ui/src/app/services/config.service.ts:16 | src/paperless/views.py::ApplicationConfigurationViewSet |  | src-ui/src/app/components/admin/config/config.component.ts:109 |
| paperless-ngx | PATCH | /api/config/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/config.service.ts:26 | src/paperless/views.py::ApplicationConfigurationViewSet.perform_update |  | src-ui/src/app/components/admin/config/config.component.ts:185 |
| paperless-ngx | PATCH | /api/config/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/config.service.ts:38 | src/paperless/views.py::ApplicationConfigurationViewSet.perform_update |  | src-ui/src/app/components/admin/config/config.component.ts:212 |
| paperless-ngx | POST | /api/storage_paths/test/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/storage-path.service.ts:16 | src/documents/views.py::StoragePathViewSet.test |  | src-ui/src/app/components/common/edit-dialog/storage-path-edit-dialog/storage-path-edit-dialog.component.ts:108 |
| paperless-ngx | POST | /api/users/{id}/deactivate_totp/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/user.service.ts:36 | src/paperless/views.py::UserViewSet.deactivate_totp |  |  |
| paperless-ngx | POST | /api/mail_accounts/test/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/mail-account.service.ts:46 | src/paperless_mail/views.py::MailAccountViewSet.test |  | src-ui/src/app/components/common/edit-dialog/mail-account-edit-dialog/mail-account-edit-dialog.component.ts:87 |
| paperless-ngx | POST | /api/mail_accounts/{id}/process/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/mail-account.service.ts:50 | src/paperless_mail/views.py::MailAccountViewSet.process |  | src-ui/src/app/components/manage/mail/mail.component.ts:226 |
| paperless-ngx | POST | /api/processed_mail/bulk_delete/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/processed-mail.service.ts:15 | src/paperless_mail/views.py::ProcessedMailViewSet.bulk_delete |  | src-ui/src/app/components/manage/mail/processed-mail-dialog/processed-mail-dialog.component.ts:68 |
| paperless-ngx | GET | /api/processed_mail/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/paperless_mail/views.py::ProcessedMailViewSet | src-ui/src/app/services/rest/processed-mail.service.ts:11 |  |
| paperless-ngx | GET | /api/tags/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::TagViewSet.list | src-ui/src/app/services/rest/tag.service.ts:11 | src-ui/src/app/components/common/input/tags/tags.component.ts:79, src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1230 |
| paperless-ngx | POST | /api/tags/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::TagViewSet | src-ui/src/app/services/rest/tag.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/tags/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::TagViewSet.perform_update | src-ui/src/app/services/rest/tag.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/tags/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::TagViewSet.perform_destroy | src-ui/src/app/services/rest/tag.service.ts:11 | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 |
| paperless-ngx | GET | /api/correspondents/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::CorrespondentViewSet.list | src-ui/src/app/services/rest/correspondent.service.ts:11 | src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1242 |
| paperless-ngx | POST | /api/correspondents/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::CorrespondentViewSet | src-ui/src/app/services/rest/correspondent.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/correspondents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::CorrespondentViewSet | src-ui/src/app/services/rest/correspondent.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/correspondents/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::CorrespondentViewSet | src-ui/src/app/services/rest/correspondent.service.ts:11 | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 |
| paperless-ngx | GET | /api/document_types/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::DocumentTypeViewSet | src-ui/src/app/services/rest/document-type.service.ts:11 | src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1254 |
| paperless-ngx | POST | /api/document_types/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::DocumentTypeViewSet | src-ui/src/app/services/rest/document-type.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/document_types/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::DocumentTypeViewSet | src-ui/src/app/services/rest/document-type.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/document_types/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::DocumentTypeViewSet | src-ui/src/app/services/rest/document-type.service.ts:11 | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 |
| paperless-ngx | GET | /api/storage_paths/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::StoragePathViewSet | src-ui/src/app/services/rest/storage-path.service.ts:12 | src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1266 |
| paperless-ngx | POST | /api/storage_paths/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::StoragePathViewSet | src-ui/src/app/services/rest/storage-path.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/storage_paths/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::StoragePathViewSet | src-ui/src/app/services/rest/storage-path.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/storage_paths/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::StoragePathViewSet.destroy | src-ui/src/app/services/rest/storage-path.service.ts:12 | src-ui/src/app/components/manage/document-attributes/management-list/management-list.component.ts:279 |
| paperless-ngx | GET | /api/custom_fields/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::CustomFieldViewSet | src-ui/src/app/services/rest/custom-fields.service.ts:11 | src-ui/src/app/services/rest/document.service.ts:115, src-ui/src/app/components/document-list/filter-editor/filter-editor.component.ts:1278 |
| paperless-ngx | POST | /api/custom_fields/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::CustomFieldViewSet | src-ui/src/app/services/rest/custom-fields.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/custom_fields/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::CustomFieldViewSet | src-ui/src/app/services/rest/custom-fields.service.ts:11 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/custom_fields/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::CustomFieldViewSet | src-ui/src/app/services/rest/custom-fields.service.ts:11 | src-ui/src/app/components/manage/document-attributes/custom-fields/custom-fields.component.ts:111 |
| paperless-ngx | GET | /api/saved_views/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::SavedViewViewSet | src-ui/src/app/services/rest/saved-view.service.ts:28 | src-ui/src/app/components/dashboard/dashboard.component.ts:52 |
| paperless-ngx | POST | /api/saved_views/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::SavedViewViewSet | src-ui/src/app/services/rest/saved-view.service.ts:28 | src-ui/src/app/components/document-list/document-list.component.ts:484 |
| paperless-ngx | PATCH | /api/saved_views/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:162 | src/documents/views.py::SavedViewViewSet | src-ui/src/app/services/rest/saved-view.service.ts:142 | src-ui/src/app/components/document-list/document-list.component.ts:416, src-ui/src/app/components/manage/saved-views/saved-views.component.ts:316 |
| paperless-ngx | DELETE | /api/saved_views/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::SavedViewViewSet | src-ui/src/app/services/rest/saved-view.service.ts:158 | src-ui/src/app/components/manage/saved-views/saved-views.component.ts:181 |
| paperless-ngx | GET | /api/workflows/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/documents/views.py::WorkflowViewSet | src-ui/src/app/services/rest/workflow.service.ts:12 |  |
| paperless-ngx | POST | /api/workflows/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/documents/views.py::WorkflowViewSet | src-ui/src/app/services/rest/workflow.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/workflows/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/documents/views.py::WorkflowViewSet | src-ui/src/app/services/rest/workflow.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | PATCH | /api/workflows/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:162 | src/documents/views.py::WorkflowViewSet | src-ui/src/app/services/rest/workflow.service.ts:12 | src-ui/src/app/components/manage/workflows/workflows.component.ts:158 |
| paperless-ngx | DELETE | /api/workflows/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/documents/views.py::WorkflowViewSet | src-ui/src/app/services/rest/workflow.service.ts:38 | src-ui/src/app/components/manage/workflows/workflows.component.ts:138 |
| paperless-ngx | GET | /api/mail_accounts/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/paperless_mail/views.py::MailAccountViewSet | src-ui/src/app/services/rest/mail-account.service.ts:12 | src-ui/src/app/components/manage/mail/mail.component.ts:88 |
| paperless-ngx | POST | /api/mail_accounts/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/paperless_mail/views.py::MailAccountViewSet | src-ui/src/app/services/rest/mail-account.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/mail_accounts/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/paperless_mail/views.py::MailAccountViewSet | src-ui/src/app/services/rest/mail-account.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | PATCH | /api/mail_accounts/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:162 | src/paperless_mail/views.py::MailAccountViewSet | src-ui/src/app/services/rest/mail-account.service.ts:12 | src-ui/src/app/components/manage/mail/mail.component.ts:343 |
| paperless-ngx | DELETE | /api/mail_accounts/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/paperless_mail/views.py::MailAccountViewSet | src-ui/src/app/services/rest/mail-account.service.ts:40 | src-ui/src/app/components/manage/mail/mail.component.ts:202 |
| paperless-ngx | GET | /api/mail_rules/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/paperless_mail/views.py::MailRuleViewSet | src-ui/src/app/services/rest/mail-rule.service.ts:12 | src-ui/src/app/components/common/edit-dialog/workflow-edit-dialog/workflow-edit-dialog.component.ts:546 |
| paperless-ngx | POST | /api/mail_rules/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/paperless_mail/views.py::MailRuleViewSet | src-ui/src/app/services/rest/mail-rule.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/mail_rules/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/paperless_mail/views.py::MailRuleViewSet | src-ui/src/app/services/rest/mail-rule.service.ts:12 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | PATCH | /api/mail_rules/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:162 | src/paperless_mail/views.py::MailRuleViewSet | src-ui/src/app/services/rest/mail-rule.service.ts:12 | src-ui/src/app/components/manage/mail/mail.component.ts:278 |
| paperless-ngx | DELETE | /api/mail_rules/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/paperless_mail/views.py::MailRuleViewSet | src-ui/src/app/services/rest/mail-rule.service.ts:38 | src-ui/src/app/components/manage/mail/mail.component.ts:306 |
| paperless-ngx | GET | /api/users/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/paperless/views.py::UserViewSet | src-ui/src/app/services/rest/user.service.ts:16 | src-ui/src/app/components/admin/users-groups/users-groups.component.ts:128 |
| paperless-ngx | POST | /api/users/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/paperless/views.py::UserViewSet.create | src-ui/src/app/services/rest/user.service.ts:16 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/users/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/paperless/views.py::UserViewSet.update | src-ui/src/app/services/rest/user.service.ts:16 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/users/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/paperless/views.py::UserViewSet.destroy | src-ui/src/app/services/rest/user.service.ts:16 | src-ui/src/app/components/admin/users-groups/users-groups.component.ts:151 |
| paperless-ngx | GET | /api/groups/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:69 | src/paperless/views.py::GroupViewSet | src-ui/src/app/services/rest/group.service.ts:15 | src-ui/src/app/components/admin/users-groups/users-groups.component.ts:186 |
| paperless-ngx | POST | /api/groups/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:147 | src/paperless/views.py::GroupViewSet | src-ui/src/app/services/rest/group.service.ts:15 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:181 |
| paperless-ngx | PUT | /api/groups/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:157 | src/paperless/views.py::GroupViewSet | src-ui/src/app/services/rest/group.service.ts:15 | src-ui/src/app/components/common/edit-dialog/edit-dialog.component.ts:184 |
| paperless-ngx | DELETE | /api/groups/{id}/ | paperless-ngx-ui |  | src-ui/src/app/services/rest/abstract-paperless-service.ts:152 | src/paperless/views.py::GroupViewSet | src-ui/src/app/services/rest/group.service.ts:15 | src-ui/src/app/components/admin/users-groups/users-groups.component.ts:208 |
| paperless-ngx | WS | /ws/status/ | paperless-ngx-ui |  | src-ui/src/app/services/websocket-status.service.ts:182 | src/paperless/consumers.py::StatusConsumer |  |  |
| paperless-ngx | GET | /accounts/logout/ | paperless-ngx-ui |  | src-ui/src/app/components/app-frame/app-frame.component.html:72 | src/paperless/urls.py::allauth_account_views.logout |  |  |
| paperless-ngx | POST | /accounts/login/ | paperless-ngx |  | src/documents/templates/account/login.html:36 | src/paperless/urls.py::allauth_account_views.login |  |  |
| paperless-ngx | GET | /accounts/signup/ | paperless-ngx |  | src/documents/templates/account/login.html:12 | src/paperless/urls.py::allauth_account_views.signup |  |  |
| paperless-ngx | GET | /accounts/password/reset/ | paperless-ngx |  | src/documents/templates/account/login.html:40 | src/paperless/urls.py::allauth_account_views.password_reset |  |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| GET | /repos/paperless-ngx/paperless-ngx/releases/latest | github | the newest release, cached for fifteen minutes | src/documents/views.py:4311 |
|  |  | redis | ping of the broker for the system status | src/documents/views.py:5346 |
| POST |  | Webhook receiver | the address of the workflow action | src/documents/workflows/webhooks.py:63 |
|  |  | SMTP server | an e-mail with documents | src/documents/mail.py:71 |
|  |  | apachetika | text of an office file | src/paperless/parsers/tika.py:248 |
|  |  | apachetika | text of an office file sent as bytes, after the first call failed | src/paperless/parsers/tika.py:256 |
|  |  | apachetika | metadata of a file | src/paperless/parsers/tika.py:376 |
|  |  | gotenberg | office file to PDF | src/paperless/parsers/tika.py:423 |
|  |  | apachetika | text of the HTML of a mail | src/paperless/parsers/mail.py:521 |
|  |  | gotenberg | merge of two PDFs | src/paperless/parsers/mail.py:584 |
|  |  | gotenberg | PDF of the mail page | src/paperless/parsers/mail.py:720 |
|  |  | gotenberg | PDF of the HTML of a mail | src/paperless/parsers/mail.py:803 |
|  |  | azure.documentintelligence | analysis of a document | src/paperless/parsers/remote.py:485 |
|  |  | azure.documentintelligence | the searchable PDF of the analysis | src/paperless/parsers/remote.py:499 |
|  |  | google.gmail | the authorization address | src/paperless_mail/oauth.py:50 |
|  |  | google.gmail | access token for a code | src/paperless_mail/oauth.py:72 |
|  |  | google.gmail | refresh of the access token | src/paperless_mail/oauth.py:99 |
|  |  | microsoft.outlook | the authorization address | src/paperless_mail/oauth.py:60 |
|  |  | microsoft.outlook | access token for a code | src/paperless_mail/oauth.py:80 |
|  |  | microsoft.outlook | refresh of the access token | src/paperless_mail/oauth.py:105 |
|  |  | IMAP server | sign-in with an OAuth token | src/paperless_mail/mail.py:229 |
|  |  | IMAP server | sign-in with a password | src/paperless_mail/mail.py:238 |
|  |  | IMAP server | the mails of a rule | src/paperless_mail/mail.py:829 |
|  |  | IMAP server | the action on a mail after its consumption | src/paperless_mail/mail.py:289 |
|  |  | ollama | chat with a fixed answer schema | src/paperless_ai/client.py:138 |
|  |  | openai | chat that must call a tool | src/paperless_ai/client.py:159 |
|  |  | openai | streamed answer, from Openai or Ollama by configuration | src/paperless_ai/chat.py:207 |
|  |  | ollama | streamed answer, from Openai or Ollama by configuration | src/paperless_ai/chat.py:207 |
|  |  | openai | client of the embeddings | src/paperless_ai/embedding.py:53 |
|  |  | ollama | client of the embeddings | src/paperless_ai/embedding.py:89 |
|  |  | huggingface | embedding model, downloaded when it is not cached | src/paperless_ai/embedding.py:74 |
|  |  | redis | ping before the services start | docker/rootfs/usr/local/bin/wait-for-redis.py:42 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| db/documents_document | relational table, soft delete | src/documents/models.py:216 | entità | src/documents/consumer.py::ConsumerPlugin.run, src/documents/views.py::DocumentViewSet.update, src/documents/views.py::DocumentViewSet.destroy, src/documents/views.py::DocumentViewSet.update_version_label, src/documents/bulk_edit.py::delete, src/documents/bulk_edit.py::set_correspondent, src/documents/tasks.py::update_document_content_maybe_archive_file, src/documents/tasks.py::empty_trash, src/documents/signals/handlers.py::run_workflows, src/documents/signals/handlers.py::update_filename_and_move_files, src/documents/workflows/ai.py::apply_ai_suggestions_to_document, src/documents/views.py::TrashView.post, src/documents/management/commands/document_importer.py::Command.load_data_to_database | src/documents/views.py::DocumentViewSet, src/documents/views.py::UnifiedSearchViewSet.list, src/documents/views.py::StatisticsView.get, src/documents/views.py::GlobalSearchView.get, src/documents/views.py::TrashView.get, src/documents/views.py::SharedLinkView.get, src/documents/tasks.py::bulk_update_documents, src/documents/tasks.py::check_scheduled_workflows, src/documents/sanity_checker.py::check_sanity, src/documents/classifier.py::DocumentClassifier.train, src/documents/management/commands/document_exporter.py::Command.dump, src/paperless_ai/indexing.py::update_llm_index |
| db/documents_tag | relational table | src/documents/models.py:106 | entità | src/documents/views.py::TagViewSet, src/documents/barcodes.py::BarcodePlugin.tags, src/documents/management/commands/document_consumer.py::_tags_from_path, src/documents/workflows/ai.py::resolve_tags, src/documents/views.py::BulkEditObjectsView.post | src/documents/views.py::TagViewSet.list, src/documents/signals/handlers.py::add_inbox_tags, src/documents/tasks.py::train_classifier |
| db/documents_correspondent | relational table | src/documents/models.py:100 | entità | src/documents/views.py::CorrespondentViewSet, src/paperless_mail/mail.py::MailAccountHandler._correspondent_from_name, src/documents/workflows/ai.py::resolve_object, src/documents/views.py::BulkEditObjectsView.post | src/documents/views.py::CorrespondentViewSet.list, src/documents/consumer.py::ConsumerPlugin.apply_overrides |
| db/documents_documenttype | relational table | src/documents/models.py:200 | entità | src/documents/views.py::DocumentTypeViewSet, src/documents/workflows/ai.py::resolve_object, src/documents/views.py::BulkEditObjectsView.post | src/documents/views.py::DocumentTypeViewSet, src/documents/consumer.py::ConsumerPlugin.apply_overrides |
| db/documents_storagepath | relational table | src/documents/models.py:206 | entità | src/documents/views.py::StoragePathViewSet, src/documents/workflows/ai.py::resolve_object, src/documents/views.py::BulkEditObjectsView.post | src/documents/views.py::StoragePathViewSet, src/documents/file_handling.py::generate_filename |
| db/documents_customfield | relational table | src/documents/models.py:1318 | entità | src/documents/views.py::CustomFieldViewSet | src/documents/views.py::CustomFieldViewSet, src/documents/consumer.py::ConsumerPlugin.apply_overrides |
| db/documents_customfieldinstance | relational table, soft delete | src/documents/models.py:1375 | entità | src/documents/consumer.py::ConsumerPlugin.apply_overrides, src/documents/bulk_edit.py::modify_custom_fields, src/documents/bulk_edit.py::reflect_doclinks, src/documents/workflows/mutations.py, src/documents/signals/handlers.py::process_cf_select_update, src/documents/serialisers.py | src/documents/tasks.py::check_scheduled_workflows, src/documents/bulk_operations.py::snapshot_field |
| db/documents_note | relational table, soft delete | src/documents/models.py:1008 | entità | src/documents/views.py::DocumentViewSet.notes | src/documents/views.py::DocumentViewSet.notes, src/documents/management/commands/document_exporter.py::Command.dump |
| db/documents_documentbarcode | relational table | src/documents/models.py:1059 | entità | src/documents/consumer.py::ConsumerPlugin._store_barcodes, src/documents/tasks.py::update_document_content_maybe_archive_file | src/documents/management/commands/document_exporter.py::Command.dump |
| db/documents_savedview | relational table, with documents_savedviewfilterrule | src/documents/models.py:626, src/documents/models.py:756 | entità | src/documents/views.py::SavedViewViewSet, src/documents/serialisers.py::SavedViewSerializer, src/documents/signals/handlers.py::cleanup_custom_field_deletion | src/documents/views.py::SavedViewViewSet |
| db/documents_uisettings | relational table, one JSON per user | src/documents/models.py:831 | entità | src/documents/views.py::UiSettingsView.post, src/documents/signals/handlers.py::cleanup_user_deletion | src/documents/views.py::UiSettingsView.get, src/paperless_ai/ai_classifier.py::get_llm_output_language |
| db/documents_paperlesstask | relational table | src/documents/models.py:843 | entità | src/documents/signals/handlers.py::before_task_publish_handler, src/documents/signals/handlers.py::task_prerun_handler, src/documents/signals/handlers.py::task_postrun_handler, src/documents/signals/handlers.py::task_failure_handler, src/documents/signals/handlers.py::task_revoked_handler, src/documents/views.py::TasksViewSet.acknowledge | src/documents/views.py::TasksViewSet, src/documents/views.py::SystemStatusView.get |
| db/documents_sharelink | relational table, soft delete | src/documents/models.py:1140 | entità | src/documents/views.py::ShareLinkViewSet | src/documents/views.py::ShareLinkViewSet, src/documents/views.py::SharedLinkView.get, src/documents/views.py::DocumentViewSet.share_links |
| db/documents_sharelinkbundle | relational table | src/documents/models.py:1200 | entità | src/documents/views.py::ShareLinkBundleViewSet.create, src/documents/views.py::ShareLinkBundleViewSet.rebuild, src/documents/tasks.py::build_share_link_bundle, src/documents/tasks.py::cleanup_expired_share_link_bundles | src/documents/views.py::ShareLinkBundleViewSet, src/documents/views.py::SharedLinkView.get |
| db/documents_workflow | relational tables of workflow, trigger, action, e-mail action and webhook action | src/documents/models.py:1531, src/documents/models.py:1758, src/documents/models.py:1795, src/documents/models.py:1845, src/documents/models.py:2160 | entità | src/documents/views.py::WorkflowViewSet, src/documents/views.py::WorkflowTriggerViewSet, src/documents/views.py::WorkflowActionViewSet, src/documents/serialisers.py::WorkflowSerializer | src/documents/signals/handlers.py::run_workflows, src/documents/tasks.py::check_scheduled_workflows, src/documents/workflows/utils.py::get_workflows_for_trigger |
| db/documents_workflowrun | relational table, soft delete | src/documents/models.py:2185 | entità | src/documents/signals/handlers.py::run_workflows | src/documents/tasks.py::check_scheduled_workflows |
| db/paperless_mail_mailaccount | relational table | src/paperless_mail/models.py:8 | entità | src/paperless_mail/views.py::MailAccountViewSet, src/paperless_mail/views.py::OauthCallbackView.get, src/paperless_mail/oauth.py::PaperlessMailOAuth2Manager.refresh_account_oauth_token | src/paperless_mail/tasks.py::process_mail_accounts, src/paperless_mail/mail.py::apply_mail_action |
| db/paperless_mail_mailrule | relational table | src/paperless_mail/models.py:87 | entità | src/paperless_mail/views.py::MailRuleViewSet | src/paperless_mail/tasks.py::process_mail_accounts, src/paperless_mail/mail.py::MailAccountHandler.handle_mail_account, src/paperless_mail/mail.py::apply_mail_action |
| db/paperless_mail_processedmail | relational table | src/paperless_mail/models.py:316 | entità | src/paperless_mail/mail.py::apply_mail_action, src/paperless_mail/mail.py::error_callback, src/paperless_mail/mail.py::MailAccountHandler._record_processed_without_consumption, src/paperless_mail/views.py::ProcessedMailViewSet.bulk_delete | src/paperless_mail/views.py::ProcessedMailViewSet, src/paperless_mail/mail.py::MailAccountHandler._handle_mail_rule |
| db/paperless_applicationconfiguration | relational table of one row | src/paperless/models.py:109 | entità | src/paperless/views.py::ApplicationConfigurationViewSet.perform_update, src/paperless/config.py | src/paperless/config.py, src/documents/views.py::serve_logo |
| db/auth_user | relational table of Django, with auth_group | src/paperless/settings/__init__.py:138 | entità | src/paperless/views.py::UserViewSet, src/paperless/views.py::GroupViewSet, src/paperless/views.py::ProfileView.patch, src/paperless/adapter.py::CustomAccountAdapter.save_user, src/documents/management/commands/manage_superuser.py::Command.handle | src/paperless/auth.py::AutoLoginMiddleware, src/paperless/views.py::UserViewSet |
| db/authtoken_token | relational table of Django REST framework | src/paperless/settings/__init__.py:150 | entità | src/paperless/views.py::GenerateAuthTokenView.post, src/paperless/views.py::PaperlessObtainAuthTokenView, src/paperless/adapter.py::DrfTokenStrategy.create_access_token | src/paperless/views.py::GenerateAuthTokenView.post |
| db/django_session | relational table of Django behind the cache | src/paperless/settings/__init__.py:392 | entità | src/paperless/auth.py::AutoLoginMiddleware, src/documents/tasks.py::clear_expired_sessions | src/documents/tasks.py::clear_expired_sessions |
| db/auditlog_logentry | relational table of django-auditlog | src/paperless/settings/__init__.py:1061 | entità | src/documents/views.py::DocumentViewSet.notes, src/documents/bulk_operations.py::execute_bulk_operation, src/documents/tasks.py::update_document_content_maybe_archive_file, src/documents/tasks.py::empty_trash, src/documents/consumer.py::ConsumerPlugin.run | src/documents/views.py::DocumentViewSet.history |
| redis/celery queue | Celery broker and results, signed pickle | src/paperless/settings/__init__.py:707 | coda | src/documents/views.py::PostDocumentView.post, src/documents/views.py::DocumentOperationPermissionMixin._queue_bulk_operation, src/documents/management/commands/document_consumer.py::_consume_file, src/paperless_mail/mail.py::queue_consumption_tasks, src/documents/workflows/actions.py::execute_webhook_action | src/paperless/celery.py |
| redis/channel layer | Channels groups status_updates and bulk_operations_{user} | src/paperless/settings/__init__.py:275 | coda | src/documents/plugins/helpers.py::BaseStatusManager.send, src/documents/signals/handlers.py::_send_bulk_operation_status | src/paperless/consumers.py::StatusConsumer |
| redis/cache | Django cache: suggestions, LLM suggestions, metadata, thumbnail dates, classifier version, newest release, mail lock | src/paperless/settings/__init__.py:813 | altro | src/documents/caching.py::set_suggestions_cache, src/documents/caching.py::set_llm_suggestions_cache, src/documents/caching.py::set_metadata_cache, src/documents/classifier.py::DocumentClassifier.train, src/documents/views.py::RemoteVersionView.get, src/paperless_mail/tasks.py::process_mail_accounts | src/documents/caching.py::get_suggestion_cache, src/documents/caching.py::get_llm_suggestion_cache, src/documents/caching.py::get_metadata_cache, src/documents/conditionals.py, src/documents/views.py::RemoteVersionView.get |
| redis/read cache | second cache: predictions of the classifier and, when on, query results of cachalot | src/paperless/settings/__init__.py:805 | altro | src/documents/classifier.py::DocumentClassifier | src/documents/classifier.py::DocumentClassifier |
| media/originals | folder | src/paperless/settings/__init__.py:69 | filesystem | src/documents/consumer.py::ConsumerPlugin.run, src/documents/signals/handlers.py::update_filename_and_move_files, src/documents/signals/handlers.py::cleanup_document_deletion, src/documents/management/commands/document_importer.py::Command._import_files_from_manifest | src/documents/views.py::serve_file, src/documents/bulk_download.py::OriginalsOnlyStrategy.add_document, src/documents/sanity_checker.py::_check_original, src/documents/mail.py::send_email |
| media/archive | folder | src/paperless/settings/__init__.py:70 | filesystem | src/documents/consumer.py::ConsumerPlugin.run, src/documents/tasks.py::update_document_content_maybe_archive_file, src/documents/signals/handlers.py::update_filename_and_move_files | src/documents/views.py::serve_file, src/documents/bulk_download.py::ArchiveOnlyStrategy.add_document, src/documents/sanity_checker.py::_check_archive |
| media/thumbnails | folder | src/paperless/settings/__init__.py:71 | filesystem | src/documents/consumer.py::ConsumerPlugin.run, src/documents/tasks.py::update_document_content_maybe_archive_file | src/documents/views.py::DocumentViewSet.thumb, src/documents/sanity_checker.py::_check_thumbnail |
| media/share_link_bundles | folder of ZIP files | src/paperless/settings/__init__.py:72 | filesystem | src/documents/tasks.py::build_share_link_bundle | src/documents/views.py::SharedLinkView.get |
| media/media.lock | lock file | src/paperless/settings/__init__.py:85 | filesystem | src/documents/consumer.py::ConsumerPlugin.run, src/documents/signals/handlers.py::update_filename_and_move_files, src/documents/signals/handlers.py::cleanup_document_deletion, src/documents/tasks.py::update_document_content_maybe_archive_file, src/documents/mail.py::send_email, src/documents/management/commands/document_exporter.py::Command.handle |  |
| data/index | Tantivy index | src/paperless/settings/__init__.py:86 | filesystem | src/documents/search/_backend.py::TantivyBackend.add_or_update, src/documents/search/_backend.py::TantivyBackend.remove, src/documents/search/_backend.py::TantivyBackend.rebuild, src/documents/search/_backend.py::WriteBatch | src/documents/search/_backend.py::TantivyBackend.search_ids, src/documents/search/_backend.py::TantivyBackend.autocomplete, src/documents/search/_backend.py::TantivyBackend.more_like_this_ids |
| data/classification_model.pickle | signed file | src/paperless/settings/__init__.py:92 | filesystem | src/documents/classifier.py::DocumentClassifier.save, src/documents/tasks.py::train_classifier | src/documents/classifier.py::DocumentClassifier.load |
| data/llm_index | SQLite file with the sqlite-vec extension | src/paperless/settings/__init__.py:107 | filesystem | src/paperless_ai/indexing.py::update_llm_index, src/paperless_ai/indexing.py::llm_index_add_or_update_document, src/paperless_ai/indexing.py::llm_index_remove_document, src/paperless_ai/indexing.py::llm_index_migrate, src/paperless_ai/indexing.py::llm_index_compact | src/paperless_ai/indexing.py::retrieve_similar_nodes, src/paperless_ai/chat.py::stream_chat_with_documents |
| data/hf_cache | folder of downloaded models | src/paperless_ai/embedding.py:69 | filesystem | src/paperless_ai/embedding.py::get_embedding_model | src/paperless_ai/embedding.py::get_embedding_model |
| data/log | rotating log files | src/paperless/settings/__init__.py:117 | filesystem | src/paperless/settings/__init__.py::LOGGING | src/documents/views.py::LogViewSet |
| data/celerybeat-schedule.db | schedule file of beat | src/paperless/settings/__init__.py:753 | filesystem | src/paperless/celery.py | src/paperless/celery.py |
| consume | watched folder | src/paperless/settings/__init__.py:119 | filesystem | src/documents/consumer.py::ConsumerPlugin.run | src/documents/management/commands/document_consumer.py::Command._watch_directory |
| scratch | temporary folder | src/paperless/settings/__init__.py:125 | filesystem | src/documents/views.py::PostDocumentView.post, src/paperless_mail/mail.py::MailAccountHandler._process_attachments, src/paperless_mail/mail.py::MailAccountHandler._process_eml, src/documents/bulk_edit.py::merge | src/documents/consumer.py::ConsumerPlugin.run |
| trash folder | optional folder | src/paperless/settings/__init__.py:77 | filesystem | src/documents/signals/handlers.py::cleanup_document_deletion |  |
| browser/localStorage list view | localStorage of the browser | src-ui/src/app/data/storage-keys.ts | entità | src-ui/src/app/services/document-list-view.service.ts:611 | src-ui/src/app/services/document-list-view.service.ts:186 |
| browser/sessionStorage open documents | sessionStorage of the browser | src-ui/src/app/data/storage-keys.ts | entità | src-ui/src/app/services/open-documents.service.ts:202 | src-ui/src/app/services/open-documents.service.ts:26 |
| cookies/language | cookie django_language | src/paperless/settings/__init__.py:551 | entità | src-ui/src/app/services/settings.service.ts:542 | src-ui/src/app/services/settings.service.ts:671 |
| cookies/csrf | cookie csrftoken | src/paperless/settings/__init__.py:549 | entità | src/paperless/urls.py::ensure_csrf_cookie | src-ui/src/app/interceptors/csrf.interceptor.ts:23 |
| db/documents_savedviewfilterrule | relational table, soft delete | src/documents/models.py:626 | entità |  |  |
| db/documents_workflowtrigger | relational table, soft delete | src/documents/models.py:2160 | entità |  |  |
| db/documents_workflowaction | relational table, soft delete | src/documents/models.py:2160 | entità |  |  |
| db/auth_group | relational table, soft delete | src/paperless/serialisers.py:80 | entità |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | paperless.conf.example:28 | PAPERLESS_SECRET_KEY | src/paperless/settings/__init__.py:517, src/paperless/settings/custom.py:191 |
|  | docker/compose/docker-compose.postgres.yml:57, .devcontainer/docker-compose.devcontainer.sqlite-tika.yml:53, paperless.conf.example:6 | PAPERLESS_REDIS | src/paperless/settings/__init__.py:250, docker/rootfs/usr/local/bin/wait-for-redis.py:32 |
|  | docker/compose/docker-compose.postgres.yml:59, docker/compose/docker-compose.mariadb.yml:59, docker/compose/docker-compose.sqlite.yml:45 | PAPERLESS_DBENGINE | src/paperless/settings/custom.py:233, src/paperless/settings/__init__.py:566 |
|  | docker/compose/docker-compose.postgres.yml:58, docker/compose/docker-compose.mariadb.yml:60 | PAPERLESS_DBHOST | src/paperless/settings/custom.py:239, src/paperless/settings/custom.py:271 |
|  | docker/compose/docker-compose.postgres-tika.yml:66, docker/compose/docker-compose.mariadb-tika.yml:70, docker/compose/docker-compose.sqlite-tika.yml:55 | PAPERLESS_TIKA_ENABLED | src/paperless/settings/__init__.py:1049 |
|  | docker/compose/docker-compose.postgres-tika.yml:68 | PAPERLESS_TIKA_ENDPOINT | src/paperless/settings/__init__.py:1050 |
|  | docker/compose/docker-compose.postgres-tika.yml:67 | PAPERLESS_TIKA_GOTENBERG_ENDPOINT | src/paperless/settings/__init__.py:1052 |
|  | src/paperless/settings/__init__.py:1249 | PAPERLESS_AI_LLM_BACKEND | src/paperless/settings/__init__.py:1249 |
|  | src/paperless/settings/__init__.py:1230 | PAPERLESS_AI_LLM_EMBEDDING_BACKEND | src/paperless/settings/__init__.py:1230 |
|  | src/paperless/settings/__init__.py:1212 | PAPERLESS_REMOTE_OCR_ENGINE | src/paperless/settings/__init__.py:1212 |
|  | src/paperless/settings/__init__.py:334 | PAPERLESS_SOCIALACCOUNT_PROVIDERS | src/paperless/settings/__init__.py:334 |
| constant of the Angular environment files | src-ui/src/environments/environment.ts:9, src-ui/src/environments/environment.prod.ts:7, src-ui/src/environments/environment.e2e.ts:5 | apiBaseUrl | src-ui/src/app/services/rest/abstract-paperless-service.ts:12, src-ui/src/app/services/config.service.ts:13, src-ui/src/app/services/settings.service.ts:299 |
| constant of the Angular environment files | src-ui/src/environments/environment.ts:16, src-ui/src/environments/environment.prod.ts:14, src-ui/src/environments/environment.e2e.ts:12 | webSocketBaseUrl | src-ui/src/app/services/websocket-status.service.ts:183 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | before | needs | note | in_daodan | shell | runner | scope | evidence | also_in | surface | port | port_in | interactive | from_docs | configured_in | whole_system | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | paperless-ngx |  |  | . | docker, compose, --file, docker/compose/docker-compose.ci-test.yml, up, --detach | ci | dichiarato | .github/workflows/ci-backend.yml:100 | up --detach | Starts Gotenberg, Tika, GreenMail and nginx for the live tests. | `[{"root": ".", "argv": ["docker", "compose", "--file", "docker/compose/docker-compose.ci-test.yml", "pull", "--quiet"], "declared_in": ".github/workflows/ci-backend.yml:99"}]` | `{"tools": [{"name": "docker", "at": ".github/workflows/ci-backend.yml:100"}]}` | It starts only services of the tests, not Paperless. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --python, ${PYTHON_VERSION}, --group, testing, --frozen | ci | dichiarato | .github/workflows/ci-backend.yml:121 | uv sync | Installs the Python dependencies of the tests. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/ci-backend.yml:107"}, {"name": "python", "at": ".github/workflows/ci-backend.yml:103"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | paperless-ngx |  |  | . | uv, run, --python, ${PYTHON_VERSION}, --dev, --frozen, pytest | ci | dichiarato | .github/workflows/ci-backend.yml:133 | uv run | Runs the whole back-end test suite, with the live integration tests. | `[{"root": ".", "argv": ["docker", "compose", "--file", "docker/compose/docker-compose.ci-test.yml", "up", "--detach"], "declared_in": ".github/workflows/ci-backend.yml:100"}, {"root": ".", "argv": ["uv", "sync", "--python", "${PYTHON_VERSION}", "--group", "testing", "--frozen"], "declared_in": ".github/workflows/ci-backend.yml:121"}]` | `{"services": [{"name": "Gotenberg", "at": "docker/compose/docker-compose.ci-test.yml:6"}, {"name": "Tika", "at": "docker/compose/docker-compose.ci-test.yml:20"}, {"name": "GreenMail", "at": "docker/compose/docker-compose.ci-test.yml:26"}, {"name": "nginx", "at": "docker/compose/docker-compose.ci-test.yml:37"}], "env": [{"name": "PAPERLESS_CI_TEST", "at": ".github/workflows/ci-backend.yml:130"}], "tools": [{"name": "uv", "at": ".github/workflows/ci-backend.yml:107"}, {"name": "unpaper, tesseract-ocr, ghostscript, poppler-utils, qpdf", "at": ".github/workflows/ci-backend.yml:116"}]}` | The suite holds unit and live integration tests; the second need the four services and PAPERLESS_CI_TEST. The database is SQLite and cache and channels are in memory. | not measured | yes | pytest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | paperless-ngx |  |  | . | pytest | convention | dichiarato | pyproject.toml:282 | [tool.pytest] | Runs the back-end tests with the configuration of pyproject.toml. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | pytest-env sets the secret key and the in-memory back ends; without PAPERLESS_CI_TEST the live parser tests skip themselves. | not measured |  | pytest | unit | src/documents/tests/test_api_documents.py:73 |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --python, ${PYTHON_VERSION}, --no-dev, --frozen | ci | dichiarato | .github/workflows/ci-frontend.yml:244 | uv sync | Installs the back end for the browser tests. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/ci-frontend.yml:221"}, {"name": "libmagic1", "at": ".github/workflows/ci-frontend.yml:239"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --python, ${PYTHON_VERSION}, --dev, --frozen | ci | dichiarato | .github/workflows/ci-release.yml:71 | uv sync | Installs the Python dependencies of a release build. |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --python, ${{ steps.setup-python.outputs.python-version }}, --dev, --frozen | ci | dichiarato | .github/workflows/ci-docs.yml:89 | uv sync | Installs the dependencies of the documentation build. |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --group, dev, --frozen | ci | dichiarato | .github/workflows/translate-strings.yml:39 | uv sync | Installs the development dependencies. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | src | uv, run, manage.py, makemessages, -l, en_US, -i, "samples*" | ci | dichiarato | .github/workflows/translate-strings.yml:45 | makemessages | Extracts the translatable strings of the back end. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": ".github/workflows/translate-strings.yml:44"}], "tools": [{"name": "gettext", "at": ".github/workflows/translate-strings.yml:31"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx | Documentation site |  | . | uv, run, --python, ${PYTHON_VERSION}, --dev, --frozen, zensical, build, --clean | ci | dichiarato | .github/workflows/ci-release.yml:86 | zensical build --clean | Builds the documentation site. |  |  |  | not measured | yes |  |  |  | .github/workflows/ci-docs.yml:96 |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | . | uv, export, --quiet, --no-dev, --all-extras, --emit-index-url, --format, requirements-txt, --output-file, requirements.txt | ci | dichiarato | .github/workflows/ci-release.yml:90 | uv export | Writes the requirements file of the release. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | src | uv, run, --python, ${PYTHON_VERSION}, manage.py, compilemessages | ci | dichiarato | .github/workflows/ci-release.yml:99 | manage.py compilemessages | Compiles the translations of the back end. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": ".github/workflows/ci-release.yml:93"}], "tools": [{"name": "gettext", "at": ".github/workflows/ci-release.yml:76"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | src | uv, run, --python, ${PYTHON_VERSION}, manage.py, collectstatic, --no-input, --clear | ci | dichiarato | .github/workflows/ci-release.yml:108 | collectstatic | Collects the static files, with the built web app. | `[{"root": "src-ui", "argv": ["pnpm", "run", "build", "--configuration", "production"], "declared_in": ".github/workflows/ci-release.yml:54"}]` | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": ".github/workflows/ci-release.yml:102"}]}` |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx-ui |  |  | src-ui | pnpm, install | ci | dichiarato | .github/workflows/ci-frontend.yml:104 | pnpm install | Installs the dependencies of the web app. |  | `{"tools": [{"name": "pnpm", "at": ".github/workflows/ci-frontend.yml:86"}, {"name": "node", "at": ".github/workflows/ci-frontend.yml:92"}]}` |  | not measured |  |  |  |  | .github/workflows/ci-release.yml:52 |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx-ui |  |  | src-ui | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci-frontend.yml:174 | pnpm install --frozen-lockfile | Installs the locked dependencies of the web app. |  | `{"tools": [{"name": "pnpm", "at": ".github/workflows/ci-frontend.yml:157"}, {"name": "node", "at": ".github/workflows/ci-frontend.yml:163"}]}` |  | not measured |  |  |  |  | .github/workflows/ci-frontend.yml:135, .github/workflows/ci-frontend.yml:234, .github/workflows/ci-frontend.yml:278, .github/workflows/translate-strings.yml:65 |  |  |  |  |  |  |  |  |
| tests | paperless-ngx-ui |  |  | src-ui | pnpm, run, test, --max-workers=2, --shard=${{ matrix.shard-index }}/${{ matrix.shard-count }} | ci | dichiarato | .github/workflows/ci-frontend.yml:176 | pnpm run test | Runs one shard of the unit tests of the web app. | `[{"root": "src-ui", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci-frontend.yml:174"}]` | `{"tools": [{"name": "pnpm", "at": ".github/workflows/ci-frontend.yml:157"}, {"name": "node", "at": ".github/workflows/ci-frontend.yml:163"}]}` |  | not measured | yes | jest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | paperless-ngx-ui | Web app |  | src-ui | pnpm, exec, playwright, test | ci | dichiarato | .github/workflows/ci-frontend.yml:246 | playwright test | Runs the browser tests of the web app on a disposable server. | `[{"root": "src-ui", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci-frontend.yml:234"}, {"root": ".", "argv": ["uv", "sync", "--python", "${PYTHON_VERSION}", "--no-dev", "--frozen"], "declared_in": ".github/workflows/ci-frontend.yml:244"}]` | `{"commands": [{"name": "npm run e2e:backend", "at": "src-ui/playwright.config.ts:25"}, {"name": "npm run start:e2e", "at": "src-ui/playwright.config.ts:31"}], "tools": [{"name": "browsers of the Playwright image", "at": ".github/workflows/ci-frontend.yml:196"}]}` |  | not measured |  | playwright | ui |  |  | web | 4200 | src-ui/playwright.config.ts:3 |  |  |  |  |  |
| builds | paperless-ngx-ui |  |  | src-ui | pnpm, run, build, --configuration=production | ci | dichiarato | .github/workflows/ci-frontend.yml:280 | pnpm run build | Builds the web app for production into the static folder of the back end. | `[{"root": "src-ui", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci-frontend.yml:278"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx-ui |  |  | src-ui | pnpm, run, build, --configuration, production | ci | dichiarato | .github/workflows/ci-release.yml:54 | pnpm run build --configuration production | Builds the web app of a release. | `[{"root": "src-ui", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/ci-release.yml:52"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx-ui |  |  | src-ui | pnpm, run, ng, extract-i18n | ci | dichiarato | .github/workflows/translate-strings.yml:69 | pnpm run ng extract-i18n | Extracts the translatable strings of the web app. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx-ui | Web app |  | src-ui | ng, serve | project | dichiarato | src-ui/package.json:7 | "start": "ng serve" | Starts the development server of the web app. |  | `{"commands": [{"name": "the back end on port 8000", "at": "src-ui/src/environments/environment.ts:9"}]}` |  | not measured |  |  |  |  |  | web | 4200 | .devcontainer/vscode/launch.json:9 |  |  |  |  |  |
| starts | paperless-ngx-ui | Web app |  | src-ui | pnpm, exec, ng, serve, --host, 0.0.0.0 | project | dichiarato | .devcontainer/vscode/tasks.json:36 | pnpm exec ng serve --host 0.0.0.0 | Starts the development server of the web app in the development container. |  | `{"commands": [{"name": "the back end on port 8000", "at": "src-ui/src/environments/environment.ts:9"}]}` |  | not measured |  |  |  |  |  | web | 4200 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx-ui | Web app |  | src-ui | ng, serve, --configuration=e2e | project | dichiarato | src-ui/package.json:12 | ng serve --configuration=e2e | Starts the web app against the disposable server of the browser tests. |  | `{"commands": [{"name": "e2e:backend on port 8001", "at": "src-ui/src/environments/environment.e2e.ts:5"}]}` |  | not measured |  |  |  |  |  | web | 4200 | src-ui/playwright.config.ts:3 |  |  |  |  |  |
| starts | paperless-ngx-ui | Web app |  | src-ui | npm, run, start:e2e | project | dichiarato | src-ui/playwright.config.ts:31 | npm run start:e2e | The web server that Playwright starts for the page under test. |  |  |  | not measured |  |  |  |  |  | web | 4200 | src-ui/playwright.config.ts:3 |  |  |  |  |  |
| starts | paperless-ngx-ui |  |  | src-ui | uv, run, --project, .., --no-sync, python, e2e/backend.py | project | dichiarato | src-ui/package.json:10 | e2e/backend.py | Starts a disposable, seeded Paperless server for the browser tests. |  | `{"commands": [{"name": "uv sync of the back end", "at": "docs/development.md:235"}]}` | It sets its own environment, migrates an SQLite database and seeds it; tasks run in the process, so no broker is needed. | not measured |  |  |  |  |  |  | 8001 | src-ui/e2e/backend.py:251 |  |  |  |  |  |
| starts | paperless-ngx-ui |  |  | src-ui | npm, run, e2e:backend | project | dichiarato | src-ui/playwright.config.ts:25 | npm run e2e:backend | The disposable server that Playwright starts. |  |  |  | not measured |  |  |  |  |  |  | 8001 | src-ui/playwright.config.ts:24 |  |  |  |  |  |
| builds | paperless-ngx-ui |  |  | src-ui | ng, build | project | dichiarato | src-ui/package.json:8 | "build": "ng build" | Builds the web app into dist/paperless-ui. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | paperless-ngx-ui |  |  | src-ui | ng, test | project | dichiarato | src-ui/package.json:13 | "test": "ng test" | Runs the unit tests of the web app through the Jest builder. |  |  |  | not measured |  | jest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | paperless-ngx-ui | Web app |  | src-ui | playwright, test | project | dichiarato | src-ui/package.json:9 | "e2e": "playwright test" | Runs the browser tests. |  | `{"commands": [{"name": "npm run e2e:backend", "at": "src-ui/playwright.config.ts:25"}, {"name": "npm run start:e2e", "at": "src-ui/playwright.config.ts:31"}]}` |  | not measured |  | playwright | ui |  |  | web | 4200 | src-ui/playwright.config.ts:3 |  |  |  |  |  |
| tests | paperless-ngx-ui | Web app |  | src-ui | playwright, test, --ui | project | dichiarato | src-ui/package.json:11 | playwright test --ui | Opens the window of the Playwright runner. |  |  |  | not measured |  | playwright | ui |  |  | web | 4200 | src-ui/playwright.config.ts:3 | yes |  |  |  |  |
| prepares | paperless-ngx-ui |  |  | src-ui | pnpm, install | project | dichiarato | .devcontainer/vscode/tasks.json:178 | pnpm install | Installs the dependencies of the web app. |  |  |  | not measured |  |  |  |  | Dockerfile:15 |  |  |  |  |  |  |  |  |
| builds | paperless-ngx-ui |  |  | src-ui | ./node_modules/.bin/ng, build, --configuration, production | project | dichiarato | Dockerfile:27 | ng build --configuration production | Builds the web app inside the image. | `[{"root": "src-ui", "argv": ["pnpm", "install"], "declared_in": "Dockerfile:15"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx-ui |  |  | src-ui | ./node_modules/.bin/ng, build, --configuration, production | project | dichiarato | .devcontainer/vscode/tasks.json:198 | ng build --configuration production | Builds the web app for production after installing its dependencies. | `[{"root": "src-ui", "argv": ["pnpm", "install"], "declared_in": ".devcontainer/vscode/tasks.json:178"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, export, --quiet, --no-dev, --all-extras, --format, requirements-txt, --output-file, requirements.txt | project | dichiarato | Dockerfile:195 | uv export | Writes the requirements of the image. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, pip, install, --no-cache, --system, --no-python-downloads, --python-preference, system, --index, https://pypi.org/simple, --index, https://download.pytorch.org/whl/cpu, --index-strategy, unsafe-best-match, --requirements, requirements.txt | project | dichiarato | Dockerfile:196 | uv pip install | Installs the Python dependencies into the image. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | src | s6-setuidgid, paperless, python3, manage.py, collectstatic, --clear, --no-input, --link | project | dichiarato | Dockerfile:241 | manage.py collectstatic --clear --no-input --link | Collects the static files inside the image. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "Dockerfile:241"}]}` | The line sets a throwaway secret key in front of the command; it is not copied here. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | src | s6-setuidgid, paperless, python3, manage.py, compilemessages | project | dichiarato | Dockerfile:242 | manage.py compilemessages | Compiles the translations inside the image. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "Dockerfile:242"}]}` | The line sets a throwaway secret key in front of the command; it is not copied here. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | paperless-ngx |  |  | . | docker, build, --file, Dockerfile, --tag, paperless:local, . | project | dichiarato | docs/development.md:375 | docker build --file Dockerfile | Builds the container image. |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes | Dockerfile:88 |  |  |
| starts |  |  |  | . | /init | project | dichiarato | Dockerfile:250 | ENTRYPOINT ["/init"] | Starts the container: preparation steps, then web server, consumer, worker, scheduler and, when asked, Flower. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}], "services": [{"name": "Redis or Valkey", "at": "docker/rootfs/usr/local/bin/wait-for-redis.py:32"}]}` | The entry point of the image; the compose files start it. | not measured |  |  |  |  |  | web | 8000 | Dockerfile:252 |  |  |  | yes |  |
| starts | paperless-ngx | Web app page | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run | src | granian, --interface, asginl, --ws, --loop, uvloop, paperless.asgi:application | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:17 | granian --interface asginl | Starts the web server. |  | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}], "services": [{"name": "Redis or Valkey", "at": "scripts/paperless-webserver.service:5"}], "files": [{"name": "the compiled web app and static files", "at": "Dockerfile:216"}]}` | It also serves the API, the sign-in pages, the admin site and the web socket. | not measured |  |  |  |  | scripts/paperless-webserver.service:26 | web | 8000 | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:8 |  |  |  |  |  |
| starts | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer/run | src | python3, manage.py, document_consumer, --skip-checks | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer/run:16 | manage.py document_consumer --skip-checks | Starts the consumer in the container. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-worker/run | src | /usr/local/bin/celery, --skip-checks, --app, paperless, worker, --loglevel, INFO, --without-mingle, --without-gossip | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-worker/run:8 | --app paperless worker | Starts the task worker in the container. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-scheduler/run | src | /usr/local/bin/celery, --skip-checks, --app, paperless, beat, --loglevel, INFO | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-scheduler/run:8 | --app paperless beat | Starts the scheduler in the container. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx | Flower | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower/run | src | /usr/local/bin/celery, --app, paperless, flower, ${conf_args[@]} | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower/run:24 | --app paperless flower | Starts the Flower monitoring page in the container. |  | `{"env": [{"name": "PAPERLESS_ENABLE_FLOWER", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower/run:9"}]}` |  | not measured | yes |  |  |  |  | web |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run | src | python3, manage.py, check, --tag, compatibility, paperless | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run:13 | check --tag compatibility | Checks that the database can be migrated. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run | src | s6-setlock, -n, ${data_dir}/migration_lock, python3, manage.py, migrate, --skip-checks, --no-input | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-migrations/run:14 | migrate --skip-checks --no-input | Applies the migrations in the container. |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-search-index/run | src | python3, manage.py, document_index, reindex, --if-needed, --no-progress-bar | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-search-index/run:9 | document_index reindex --if-needed | Rebuilds the search index when needed. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-llmindex-migrate/run | src | python3, manage.py, document_llmindex, migrate | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-llmindex-migrate/run:9 | document_llmindex migrate | Migrates the LLM index. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-superuser/run | src | python3, manage.py, manage_superuser | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-superuser/run:11 | manage.py manage_superuser | Creates the first administrator from the environment. |  | `{"env": [{"name": "PAPERLESS_ADMIN_USER", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-superuser/run:6"}, {"name": "PAPERLESS_ADMIN_PASSWORD", "at": "src/documents/management/commands/manage_superuser.py:31"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-system-checks/run | src | python3, manage.py, check | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-system-checks/run:12 | manage.py check | Runs the Django system checks in the container. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | docker/rootfs/etc/s6-overlay/s6-rc.d/init-wait-for-redis/run | . | python3, /usr/local/bin/wait-for-redis.py | project | dichiarato | docker/rootfs/etc/s6-overlay/s6-rc.d/init-wait-for-redis/run:10 | wait-for-redis.py | Waits for the broker. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  |  | src | python3, manage.py, document_consumer | project | dichiarato | scripts/paperless-consumer.service:9 | manage.py document_consumer | Starts the consumer as a systemd service. |  | `{"services": [{"name": "Redis", "at": "scripts/paperless-consumer.service:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  |  | src | celery, --app, paperless, beat, --loglevel, INFO | project | dichiarato | scripts/paperless-scheduler.service:9 | --app paperless beat | Starts the scheduler as a systemd service. |  | `{"services": [{"name": "Redis", "at": "scripts/paperless-scheduler.service:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  |  | src | celery, --app, paperless, worker, --loglevel, INFO | project | dichiarato | scripts/paperless-task-queue.service:9 | --app paperless worker | Starts the task worker as a systemd service. |  | `{"services": [{"name": "Redis", "at": "scripts/paperless-task-queue.service:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  |  | src | uv, run, celery, --app, paperless, worker, -l, DEBUG | project | dichiarato | .devcontainer/vscode/tasks.json:8 | uv run celery --app paperless worker -l DEBUG | Starts the task worker for development. |  | `{"services": [{"name": "Redis", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:24"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx |  |  | src | uv, run, python, manage.py, document_consumer | project | dichiarato | .devcontainer/vscode/tasks.json:64 | manage.py document_consumer | Starts the consumer for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | paperless-ngx | Web app page |  | src | uv, run, python, manage.py, runserver | project | dichiarato | .devcontainer/vscode/tasks.json:83 | manage.py runserver | Starts the back end for development. | `[{"root": "src", "argv": ["uv", "run", "python", "manage.py", "migrate"], "declared_in": ".devcontainer/vscode/tasks.json:102"}]` | `{"env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}], "services": [{"name": "Redis", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:24"}]}` |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx | Sign-in pages |  | src | uv, run, python, manage.py, runserver | project | dichiarato | .devcontainer/vscode/tasks.json:83 | manage.py runserver | The same server offers the sign-in pages at /accounts/login/. |  |  |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx | Admin site |  | src | uv, run, python, manage.py, runserver | project | dichiarato | .devcontainer/vscode/tasks.json:83 | manage.py runserver | The same server offers the admin site at /admin/. |  |  |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx | API documentation |  | src | uv, run, python, manage.py, runserver | project | dichiarato | .devcontainer/vscode/tasks.json:83 | manage.py runserver | The same server offers the Swagger page at /api/schema/view/. |  |  |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx | Web app |  | src | uv, run, python, manage.py, runserver | project | dichiarato | .devcontainer/vscode/tasks.json:83 | manage.py runserver | The same server offers the compiled web app. | `[{"root": "src-ui", "argv": ["pnpm", "install"], "declared_in": ".devcontainer/vscode/tasks.json:178"}, {"root": "src-ui", "argv": ["./node_modules/.bin/ng", "build", "--configuration", "production"], "declared_in": ".devcontainer/vscode/tasks.json:198"}]` |  |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  |  |
| starts | paperless-ngx | Documentation site |  | . | uv, run, zensical, serve | project | dichiarato | .devcontainer/vscode/tasks.json:121 | zensical build && uv run zensical serve | Serves the documentation after building it. | `[{"root": ".", "argv": ["uv", "run", "zensical", "build"], "declared_in": ".devcontainer/vscode/tasks.json:121"}]` |  |  | not measured |  |  |  |  |  | web |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | src | uv, run, python, manage.py, migrate | project | dichiarato | .devcontainer/vscode/tasks.json:102 | manage.py migrate | Applies the migrations. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | src | uv, run, python, manage.py, createsuperuser | project | dichiarato | .devcontainer/vscode/tasks.json:140 | manage.py createsuperuser | Asks for and creates an administrator. |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |  |
| prepares | paperless-ngx |  |  | . | uv, sync, --dev | project | dichiarato | .devcontainer/vscode/tasks.json:159 | uv sync --dev | Makes the virtual environment again. | `[{"root": ".", "argv": ["uv", "venv"], "declared_in": ".devcontainer/vscode/tasks.json:159"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | /bin/bash, -c, rm -rf .venv/.* && uv sync --group dev && uv run prek install | project | dichiarato | .devcontainer/devcontainer.json:10 | uv sync --group dev | Prepares the development container after its creation. |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . |  | project | dichiarato | .devcontainer/vscode/tasks.json:214 | Project Setup: Run all Init Tasks | Migrates, creates an administrator and builds the web app. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | yes | `{"tool": "vscode", "type": "task", "request": "Project Setup: Run all Init Tasks", "dependsOn": ["Maintenance: manage.py migrate", "Maintenance: manage.py createsuperuser", "Maintenance: Compile frontend for production"]}` |
| starts |  |  |  | . |  | project | dichiarato | .devcontainer/vscode/tasks.json:224 | Project Start: Run all Services | Starts worker, consumer and back end together. |  |  | The scheduler is not among them. | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  | yes | `{"tool": "vscode", "type": "task", "request": "Project Start: Run all Services", "dependsOn": ["Start: Celery Worker", "Start: Consumer Service (manage.py document_consumer)", "Start: Backend Server (manage.py runserver)"]}` |
| prepares |  |  |  | .devcontainer |  | project | dichiarato | .devcontainer/devcontainer.json:3 | docker-compose.devcontainer.sqlite-tika.yml | Starts the development container with Redis, Gotenberg and Tika. |  |  | The compose file keeps an idle container for the editor; Paperless itself is started by the tasks. | not measured |  |  |  |  |  |  |  |  |  |  |  | yes | `{"tool": "devcontainer", "type": "dockerComposeFile", "request": "docker-compose.devcontainer.sqlite-tika.yml", "service": "paperless-development"}` |
| prepares | paperless-ngx |  |  | . | scripts/start_services.sh | project | dichiarato | docs/development.md:99 | scripts/start_services.sh | Starts containers of PostgreSQL, Redis, Gotenberg and Tika for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes | scripts/start_services.sh:4 |  |  |
| prepares | paperless-ngx |  | scripts/start_services.sh | . | docker, run, -p, 5432:5432, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -v, paperless_pgdata:/var/lib/postgresql/data, -d, postgres:15 | project | dichiarato | scripts/start_services.sh:3 | docker run -p 5432:5432 | Starts a PostgreSQL container for development. |  |  | The password is written in the line and replaced here. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | scripts/start_services.sh | . | docker, run, -d, -p, 6379:6379, redis:latest | project | dichiarato | scripts/start_services.sh:4 | redis:latest | Starts a Redis container for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | scripts/start_services.sh | . | docker, run, -p, 3000:3000, -d, gotenberg/gotenberg:7.8, gotenberg, --chromium-disable-javascript=true, --chromium-allow-list="^file:///tmp/.*" | project | dichiarato | scripts/start_services.sh:5 | gotenberg/gotenberg:7.8 | Starts a Gotenberg container for development. |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  | scripts/start_services.sh | . | docker, run, -p, 9998:9998, -d, docker.io/apache/tika:latest | project | dichiarato | scripts/start_services.sh:6 | apache/tika:latest | Starts a Tika container for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | paperless-ngx |  |  | . | docker, run, -d, -p, 6379:6379, --restart, unless-stopped, docker.io/valkey/valkey:9-alpine | project | dichiarato | docs/development.md:106 | docker.io/valkey/valkey:9-alpine | Starts a Valkey container as the broker for development. |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |  |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.postgres.yml:23 | docker compose up -d | Starts Paperless with Valkey and PostgreSQL. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.postgres.yml:22"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.postgres.yml:55"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.postgres.yml:49 |  | yes | docker/compose/docker-compose.postgres.yml:27 | yes |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.postgres-tika.yml:27 | docker compose up -d | Starts Paperless with Valkey, PostgreSQL, Gotenberg and Tika. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.postgres-tika.yml:26"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.postgres-tika.yml:61"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.postgres-tika.yml:55 |  | yes | docker/compose/docker-compose.postgres-tika.yml:31 | yes |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.mariadb.yml:23 | docker compose up -d | Starts Paperless with Valkey and MariaDB. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.mariadb.yml:22"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.mariadb.yml:56"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.mariadb.yml:50 |  | yes | docker/compose/docker-compose.mariadb.yml:27 | yes |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.mariadb-tika.yml:27 | docker compose up -d | Starts Paperless with Valkey, MariaDB, Gotenberg and Tika. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.mariadb-tika.yml:26"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.mariadb-tika.yml:62"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.mariadb-tika.yml:56 |  | yes | docker/compose/docker-compose.mariadb-tika.yml:31 | yes |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.sqlite.yml:20 | docker compose up -d | Starts Paperless with Valkey and SQLite. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.sqlite.yml:19"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.sqlite.yml:17"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.sqlite.yml:36 |  | yes | docker/compose/docker-compose.sqlite.yml:24 | yes |  |
| starts |  |  |  | docker/compose | docker, compose, up, -d | project | dichiarato | docker/compose/docker-compose.sqlite-tika.yml:27 | docker compose up -d | Starts Paperless with Valkey, SQLite, Gotenberg and Tika. | `[{"root": "docker/compose", "argv": ["docker", "compose", "pull"], "declared_in": "docker/compose/docker-compose.sqlite-tika.yml:26"}]` | `{"files": [{"name": "this file copied as docker-compose.yml, with docker-compose.env and .env", "at": "docker/compose/docker-compose.sqlite-tika.yml:51"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The command is in the header comment, for a folder that holds the copied files; the image is the published one. | not measured |  |  |  |  |  | web | 8000 | docker/compose/docker-compose.sqlite-tika.yml:45 |  | yes | docker/compose/docker-compose.sqlite-tika.yml:31 | yes |  |
| starts |  |  |  | docker/compose |  | project | dichiarato | docker/compose/docker-compose.portainer.yml:24 | Deploy the stack | Starts Paperless with Valkey and PostgreSQL as a Portainer stack. |  | `{"files": [{"name": "stack.env, written by Portainer", "at": "docker/compose/docker-compose.portainer.yml:61"}], "env": [{"name": "PAPERLESS_SECRET_KEY", "at": "src/paperless/settings/__init__.py:517"}]}` | The file is pasted into Portainer; its header comment gives the steps, not a command. | not measured |  |  |  |  |  | web | 8010 | docker/compose/docker-compose.portainer.yml:50 |  | yes | docker/compose/docker-compose.portainer.yml:28 | yes | `{"tool": "portainer", "type": "stack", "request": "Deploy the stack", "file": "docker-compose.portainer.yml"}` |
| starts |  |  | install-paperless-ngx.sh | . | docker, compose, up, --detach | project | dichiarato | install-paperless-ngx.sh:407 | docker compose up --detach | The last step of the installer: starts the chosen compose file. | `[{"root": ".", "argv": ["docker", "compose", "pull"], "declared_in": "install-paperless-ngx.sh:395"}, {"root": ".", "argv": ["docker", "compose", "up", "--detach", "db"], "declared_in": "install-paperless-ngx.sh:399"}, {"root": ".", "argv": ["docker", "compose", "run", "--rm", "-e", "DJANGO_SUPERUSER_PASSWORD=\"$PASSWORD\"", "webserver", "createsuperuser", "--noinput", "--username", "\"$USERNAME\"", "--email", "\"$EMAIL\""], "declared_in": "install-paperless-ngx.sh:405"}]` |  | The script asks for port, folders and account, and works in the folder that the person chose. | not measured |  |  |  |  |  | web |  |  | yes |  |  | yes |  |
| debug | paperless-ngx-ui | Web app |  | src-ui |  | project | dichiarato | .devcontainer/vscode/launch.json:5 | Chrome: Debug Angular Frontend | Debugs the web app in Chrome. |  |  |  | not measured |  |  |  |  |  | web | 4200 | .devcontainer/vscode/launch.json:9 |  |  |  |  | `{"tool": "vscode", "type": "chrome", "request": "launch", "url": "http://localhost:4200", "preLaunchTask": "Start: Frontend Angular"}` |
| debug | paperless-ngx | Web app page |  | . |  | project | dichiarato | .devcontainer/vscode/launch.json:14 | Debug: Backend Server | Debugs the back end. |  |  |  | not measured |  |  |  |  |  | web | 8000 | .devcontainer/devcontainer.json:6 |  |  |  |  | `{"tool": "vscode", "type": "python", "request": "launch", "program": "${workspaceFolder}/src/manage.py", "args": ["runserver"], "django": true}` |
| debug | paperless-ngx |  |  | . |  | project | dichiarato | .devcontainer/vscode/launch.json:30 | Debug: Consumer Service | Debugs the consumer. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "vscode", "type": "python", "request": "launch", "program": "${workspaceFolder}/src/manage.py", "args": ["document_consumer"], "django": true}` |
| debug |  |  |  | . |  | project | dichiarato | .devcontainer/vscode/launch.json:48 | Debug: FullStack | Debugs web app, back end and consumer together. |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | yes | `{"tool": "vscode", "type": "compound", "request": "Debug: FullStack", "configurations": ["Chrome: Debug Angular Frontend", "Debug: Backend Server (manage.py runserver)", "Debug: Consumer Service (manage.py document_consumer)"], "preLaunchTask": "Start: Celery Worker"}` |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PAPERLESS_SECRET_KEY | The secret key that signs sessions, task messages and the classifier file. | yes | paperless-ngx | tests, starts, builds, prepares, debug | src/paperless/settings/__init__.py:517 | yes |  | `[{"where": "env file", "at": "docker/compose/docker-compose.env", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:28", "how": "literal"}, {"where": "script", "at": "install-paperless-ngx.sh:353", "how": "reference"}, {"where": "script", "at": "pyproject.toml:324", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:39", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci-backend.yml:165", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci-release.yml:93", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci-release.yml:102", "how": "literal"}, {"where": "ci", "at": ".github/workflows/translate-strings.yml:44", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:241", "how": "literal"}]` |  |
| PAPERLESS_CONFIGURATION_PATH | The path of a configuration file to load. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:34 | no | src/paperless/settings/__init__.py:35 |  |  |
| PAPERLESS_DEBUG | Turns on the debug mode. | no | paperless-ngx | starts, debug | src/paperless/settings/__init__.py:57 | no | src/paperless/settings/__init__.py:57 | `[{"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:58", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:38", "how": "literal"}]` |  |
| PAPERLESS_STATICDIR | The folder of the collected static files. | no | paperless-ngx | starts, builds | src/paperless/settings/__init__.py:66 | no | src/paperless/settings/__init__.py:66 | `[{"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:57", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:21", "how": "literal"}]` |  |
| PAPERLESS_MEDIA_ROOT | The folder of the documents. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:68 | no | src/paperless/settings/__init__.py:68 | `[{"where": "template", "at": "paperless.conf.example:20", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:25", "how": "reference"}]` |  |
| PAPERLESS_DATA_DIR | The folder of the database, the indexes and the logs. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:74 | no | src/paperless/settings/__init__.py:74 | `[{"where": "template", "at": "paperless.conf.example:17", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:24", "how": "reference"}]` |  |
| PAPERLESS_TRASH_DIR | The older name of the folder for deleted originals. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:78 | no |  |  | keeping deleted originals |
| PAPERLESS_EMPTY_TRASH_DIR | The folder that receives the originals of deleted documents. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:78 | no |  | `[{"where": "template", "at": "paperless.conf.example:18", "how": "empty"}]` | keeping deleted originals |
| PAPERLESS_ADVANCED_FUZZY_SEARCH_THRESHOLD | The threshold of fuzzy search results. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:89 | no |  |  | fuzzy search |
| PAPERLESS_MODEL_FILE | The file of the classifier model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:93 | no | src/paperless/settings/__init__.py:94 |  |  |
| PAPERLESS_CLASSIFIER_MATCH_THRESHOLD | The confidence the classifier needs to assign a value. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:100 | no | src/paperless/settings/__init__.py:101 |  |  |
| PAPERLESS_MATCH_REGEX_TIMEOUT_SECONDS | The time limit of a matching regular expression. | no | paperless-ngx | starts, tests | src/paperless/settings/__init__.py:104 | no | src/paperless/settings/__init__.py:105 | `[{"where": "script", "at": "pyproject.toml:331", "how": "literal"}]` |  |
| PAPERLESS_LOGGING_DIR | The folder of the log files. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:117 | no | src/paperless/settings/__init__.py:117 |  |  |
| PAPERLESS_CONSUMPTION_DIR | The watched folder. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:120 | no | src/paperless/settings/__init__.py:121 | `[{"where": "template", "at": "paperless.conf.example:16", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:23", "how": "reference"}]` |  |
| PAPERLESS_SCRATCH_DIR | The folder of temporary files. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:126 | no | src/paperless/settings/__init__.py:127 | `[{"where": "template", "at": "paperless.conf.example:19", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:26", "how": "reference"}]` |  |
| PAPERLESS_APPS | Extra Django applications to load. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:134 | no |  |  | extra Django applications, such as identity providers |
| PAPERLESS_TOKEN_THROTTLE_RATE | How often a token can be asked for. | no | paperless-ngx | starts, tests | src/paperless/settings/__init__.py:180 | no | src/paperless/settings/__init__.py:180 | `[{"where": "script", "at": "pyproject.toml:329", "how": "literal"}]` |  |
| PAPERLESS_ENABLE_COMPRESSION | Compresses the responses. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:206 | no | src/paperless/settings/__init__.py:206 |  |  |
| PAPERLESS_STATIC_URL | The address of the static files. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:239 | no | src/paperless/settings/__init__.py:239 | `[{"where": "template", "at": "paperless.conf.example:34", "how": "literal"}]` |  |
| PAPERLESS_REDIS | The address of the broker; it can hold a password, none does here. | no | paperless-ngx | starts, prepares | src/paperless/settings/__init__.py:250 | no | src/paperless/settings/custom.py:39 | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:57", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:63", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:58", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:64", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite.yml:44", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite-tika.yml:53", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:57", "how": "literal"}, {"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:53", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:6", "how": "literal"}]` |  |
| PAPERLESS_REDIS_PREFIX | A prefix of the keys in the broker. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:252 | no | src/paperless/settings/__init__.py:252 |  |  |
| PAPERLESS_CHANNELS_BACKEND | The class of the channel layer. | no | paperless-ngx | starts, tests | src/paperless/settings/__init__.py:272 | no | src/paperless/settings/__init__.py:273 | `[{"where": "script", "at": "pyproject.toml:327", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:37", "how": "literal"}]` |  |
| PAPERLESS_CACHE_BACKEND | The class of the cache. | no | paperless-ngx | starts, tests | src/paperless/settings/__init__.py:791 | no | src/paperless/settings/__init__.py:794 | `[{"where": "script", "at": "pyproject.toml:326", "how": "literal"}]` |  |
| PAPERLESS_DISABLE_DBHANDLER | Set for the tests; no code reads it any more. | no | paperless-ngx | tests | pyproject.toml:325 | no |  | `[{"where": "script", "at": "pyproject.toml:325", "how": "literal"}]` |  |
| PAPERLESS_EMAIL_HOST | The SMTP server. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:293 | no | src/paperless/settings/__init__.py:293 |  | outgoing e-mail |
| PAPERLESS_EMAIL_PORT | The port of the SMTP server. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:294 | no | src/paperless/settings/__init__.py:294 |  | outgoing e-mail |
| PAPERLESS_EMAIL_HOST_USER | The user of the SMTP server. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:295 | no | src/paperless/settings/__init__.py:295 |  | outgoing e-mail |
| PAPERLESS_EMAIL_HOST_PASSWORD | The password of the SMTP server. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:296 | no | src/paperless/settings/__init__.py:296 |  | outgoing e-mail |
| PAPERLESS_EMAIL_FROM | The sender of the messages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:297 | no | src/paperless/settings/__init__.py:297 |  | outgoing e-mail |
| PAPERLESS_EMAIL_USE_TLS | Uses STARTTLS. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:298 | no |  |  | outgoing e-mail |
| PAPERLESS_EMAIL_USE_SSL | Uses TLS from the start. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:299 | no |  |  | outgoing e-mail |
| PAPERLESS_ACCOUNT_DEFAULT_HTTP_PROTOCOL | The protocol of the addresses that the sign-in writes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:319 | no | src/paperless/settings/__init__.py:320 |  |  |
| PAPERLESS_ACCOUNT_ALLOW_SIGNUPS | Lets anybody register. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:324 | no |  |  | open registration |
| PAPERLESS_ACCOUNT_DEFAULT_GROUPS | The groups of a new account. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:325 | no |  |  |  |
| PAPERLESS_SOCIALACCOUNT_ALLOW_SIGNUPS | Lets a new person register through an identity provider. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:329 | no | src/paperless/settings/__init__.py:330 |  |  |
| PAPERLESS_SOCIAL_AUTO_SIGNUP | Registers without asking after a provider sign-in. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:332 | no |  |  |  |
| PAPERLESS_SOCIALACCOUNT_PROVIDERS | The identity providers, with their client secrets, as JSON. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:334 | no | src/paperless/settings/__init__.py:335 |  | sign-in with an identity provider |
| PAPERLESS_SOCIAL_ACCOUNT_DEFAULT_GROUPS | The groups of a new account from a provider. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:339 | no |  |  |  |
| PAPERLESS_SOCIAL_ACCOUNT_SYNC_GROUPS | Takes the groups from the provider. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:341 | no |  |  |  |
| PAPERLESS_SOCIAL_ACCOUNT_SYNC_GROUPS_CLAIM | The claim that holds the groups. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:343 | no | src/paperless/settings/__init__.py:344 |  |  |
| PAPERLESS_SOCIAL_ACCOUNT_SYNC_SUPERUSER_GROUP | The group that makes a superuser. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:347 | no |  | `[{"where": "template", "at": "paperless.conf.example:38", "how": "empty"}]` |  |
| PAPERLESS_SOCIAL_ACCOUNT_SYNC_STAFF_GROUP | The group that makes a staff member. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:350 | no |  | `[{"where": "template", "at": "paperless.conf.example:39", "how": "empty"}]` |  |
| PAPERLESS_SOCIAL_ACCOUNT_MFA_TRUSTED_AMR | The provider methods that replace the own second factor. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:353 | no | src/paperless/settings/__init__.py:354 |  |  |
| PAPERLESS_DISABLE_REGULAR_LOGIN | Turns the password form off. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:363 | no |  |  |  |
| PAPERLESS_REDIRECT_LOGIN_TO_SSO | Sends the sign-in page to the first provider. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:364 | no |  |  |  |
| PAPERLESS_AUTO_LOGIN_USERNAME | The user signed in without asking. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:366 | no |  | `[{"where": "template", "at": "paperless.conf.example:35", "how": "empty"}]` | automatic sign-in |
| PAPERLESS_ACCOUNT_EMAIL_VERIFICATION | Whether an e-mail address must be verified. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:372 | no | src/paperless/settings/__init__.py:373 |  |  |
| PAPERLESS_ACCOUNT_EMAIL_UNKNOWN_ACCOUNTS | Answers a reset request for an unknown address. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:378 | no | src/paperless/settings/__init__.py:379 |  |  |
| PAPERLESS_ACCOUNT_SESSION_REMEMBER | Keeps the session after the browser closes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:383 | no | src/paperless/settings/__init__.py:384 |  |  |
| PAPERLESS_SESSION_COOKIE_AGE | The life of a session in seconds. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:388 | no | src/paperless/settings/__init__.py:389 |  |  |
| PAPERLESS_ENABLE_HTTP_REMOTE_USER | Trusts the user name of a proxy for the pages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:403 | no |  | `[{"where": "template", "at": "paperless.conf.example:37", "how": "literal"}]` | sign-in by a proxy header |
| PAPERLESS_ENABLE_HTTP_REMOTE_USER_API | Trusts the user name of a proxy for the API. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:404 | no |  |  | sign-in by a proxy header |
| PAPERLESS_HTTP_REMOTE_USER_HEADER_NAME | The header that carries the user name. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:419 | no | src/paperless/settings/__init__.py:420 |  |  |
| PAPERLESS_CSRF_TRUSTED_ORIGINS | The trusted origins of requests. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:432 | no |  | `[{"where": "template", "at": "paperless.conf.example:30", "how": "literal"}]` |  |
| PAPERLESS_CORS_ALLOWED_HOSTS | The origins allowed to call the API. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:440 | no | src/paperless/settings/__init__.py:441 | `[{"where": "template", "at": "paperless.conf.example:32", "how": "literal"}]` |  |
| PAPERLESS_ALLOWED_HOSTS | The host names the server answers to. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:456 | no | src/paperless/settings/__init__.py:459 | `[{"where": "template", "at": "paperless.conf.example:31", "how": "literal"}]` |  |
| PAPERLESS_URL | The public address of the installation. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:471 | no |  | `[{"where": "template", "at": "paperless.conf.example:29", "how": "literal"}, {"where": "script", "at": "install-paperless-ngx.sh:343", "how": "reference"}]` |  |
| PAPERLESS_ALLAUTH_TRUSTED_PROXY_COUNT | How many proxies stand in front. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:492 | no | src/paperless/settings/__init__.py:493 |  |  |
| PAPERLESS_TRUSTED_PROXIES | The addresses of the trusted proxies. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:503 | no |  |  |  |
| PAPERLESS_ALLAUTH_TRUSTED_CLIENT_IP_HEADER | The header with the address of the client. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:506 | no |  |  |  |
| PAPERLESS_USE_X_FORWARD_HOST | Takes the host from the proxy. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:509 | no | src/paperless/settings/__init__.py:509 |  |  |
| PAPERLESS_USE_X_FORWARD_PORT | Takes the port from the proxy. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:510 | no | src/paperless/settings/__init__.py:510 |  |  |
| PAPERLESS_PROXY_SSL_HEADER | The header that says a request came over TLS. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:512 | no |  |  |  |
| PAPERLESS_COOKIE_PREFIX | A prefix of the cookie names. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:547 | no | src/paperless/settings/__init__.py:547 | `[{"where": "template", "at": "paperless.conf.example:36", "how": "empty"}]` |  |
| PAPERLESS_EMAIL_CERTIFICATE_LOCATION | A certificate to trust for IMAP. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:553 | no |  |  |  |
| PAPERLESS_EMAIL_ALLOW_INTERNAL_HOSTS | Allows mail servers on internal addresses. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:555 | no | src/paperless/settings/__init__.py:556 |  |  |
| PAPERLESS_TIME_ZONE | The time zone. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:623 | no | src/paperless/settings/__init__.py:623 | `[{"where": "template", "at": "paperless.conf.example:59", "how": "literal"}, {"where": "script", "at": "install-paperless-ngx.sh:351", "how": "reference"}]` |  |
| PAPERLESS_LOGROTATE_MAX_SIZE | The size of a log file. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:637 | no | src/paperless/settings/__init__.py:637 |  |  |
| PAPERLESS_LOGROTATE_MAX_BACKUPS | How many old log files stay. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:638 | no | src/paperless/settings/__init__.py:638 |  |  |
| PAPERLESS_TASK_WORKERS | How many worker processes run. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:716 | no | src/paperless/settings/__init__.py:716 | `[{"where": "template", "at": "paperless.conf.example:57", "how": "literal"}]` |  |
| PAPERLESS_WORKER_TIMEOUT | The time limit of a task. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:732 | no | src/paperless/settings/__init__.py:732 |  |  |
| PAPERLESS_READ_CACHE_TTL | The life of cached queries. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:758 | no | src/paperless/settings/__init__.py:758 |  |  |
| PAPERLESS_READ_CACHE_REDIS_URL | The address of the cache of queries. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:761 | no | src/paperless/settings/__init__.py:761 |  |  |
| PAPERLESS_DB_READ_CACHE_ENABLED | Caches database queries. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:766 | no | src/paperless/settings/__init__.py:767 |  | cache of database queries |
| PAPERLESS_THREADS_PER_WORKER | Threads of OCR per worker. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:826 | no | src/paperless/settings/__init__.py:827 | `[{"where": "template", "at": "paperless.conf.example:58", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_POLLING_INTERVAL | Polls the folder instead of being notified. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:846 | no | src/paperless/settings/__init__.py:846 | `[{"where": "template", "at": "paperless.conf.example:60", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_STABILITY_DELAY | How long a file must stay unchanged. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:848 | no | src/paperless/settings/__init__.py:848 |  |  |
| PAPERLESS_CONSUMER_DELETE_DUPLICATES | Deletes a file that is already filed. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:850 | no |  | `[{"where": "template", "at": "paperless.conf.example:61", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_RECURSIVE | Watches subfolders. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:852 | no |  | `[{"where": "template", "at": "paperless.conf.example:62", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_IGNORE_PATTERNS | File names to ignore. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:856 | no | src/paperless/settings/__init__.py:857 | `[{"where": "template", "at": "paperless.conf.example:63", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_IGNORE_DIRS | Folder names to ignore. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:863 | no | src/paperless/settings/__init__.py:864 |  |  |
| PAPERLESS_CONSUMER_SUBDIRS_AS_TAGS | Makes tags of subfolders. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:868 | no |  | `[{"where": "template", "at": "paperless.conf.example:64", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_ENABLE_BARCODES | Splits a scan at separator barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:871 | no |  | `[{"where": "template", "at": "paperless.conf.example:65", "how": "literal"}]` | barcode separators |
| PAPERLESS_CONSUMER_BARCODE_TIFF_SUPPORT | Reads barcodes in TIFF files. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:875 | no |  |  |  |
| PAPERLESS_CONSUMER_BARCODE_STRING | The text of the separator barcode. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:879 | no | src/paperless/settings/__init__.py:880 | `[{"where": "template", "at": "paperless.conf.example:66", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_ENABLE_ASN_BARCODE | Takes the archive number from a barcode. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:884 | no |  |  | archive numbers from barcodes |
| PAPERLESS_CONSUMER_ASN_BARCODE_PREFIX | The prefix of an archive number barcode. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:888 | no | src/paperless/settings/__init__.py:889 |  |  |
| PAPERLESS_CONSUMER_BARCODE_UPSCALE | Enlarges the pages before reading barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:893 | no | src/paperless/settings/__init__.py:894 | `[{"where": "template", "at": "paperless.conf.example:67", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_BARCODE_DPI | The resolution for barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:898 | no | src/paperless/settings/__init__.py:899 | `[{"where": "template", "at": "paperless.conf.example:68", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_BARCODE_MAX_PAGES | How many pages are read for barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:903 | no | src/paperless/settings/__init__.py:904 |  |  |
| PAPERLESS_CONSUMER_BARCODE_RETAIN_SPLIT_PAGES | Keeps the separator pages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:908 | no |  |  |  |
| PAPERLESS_CONSUMER_ENABLE_TAG_BARCODE | Takes tags from barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:912 | no |  | `[{"where": "template", "at": "paperless.conf.example:69", "how": "literal"}]` | tags from barcodes |
| PAPERLESS_CONSUMER_TAG_BARCODE_MAPPING | How a barcode becomes a tag. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:916 | no | src/paperless/settings/__init__.py:917 | `[{"where": "template", "at": "paperless.conf.example:70", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_TAG_BARCODE_SPLIT | Splits a scan at tag barcodes. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:922 | no |  | `[{"where": "template", "at": "paperless.conf.example:71", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_STORE_BARCODE_VALUES | Keeps the barcodes that were read. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:926 | no |  |  |  |
| PAPERLESS_CONSUMER_ENABLE_COLLATE_DOUBLE_SIDED | Joins odd and even pages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:930 | no |  | `[{"where": "template", "at": "paperless.conf.example:72", "how": "literal"}]` | double-sided collation |
| PAPERLESS_CONSUMER_COLLATE_DOUBLE_SIDED_SUBDIR_NAME | The subfolder of double-sided scans. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:934 | no | src/paperless/settings/__init__.py:935 | `[{"where": "template", "at": "paperless.conf.example:73", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_COLLATE_DOUBLE_SIDED_TIFF_SUPPORT | Collates TIFF files too. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:939 | no |  | `[{"where": "template", "at": "paperless.conf.example:74", "how": "literal"}]` |  |
| PAPERLESS_OCR_PAGES | How many pages are read. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:944 | no |  | `[{"where": "template", "at": "paperless.conf.example:47", "how": "literal"}]` |  |
| PAPERLESS_OCR_LANGUAGE | The languages of the OCR. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:948 | no | src/paperless/settings/__init__.py:948 | `[{"where": "template", "at": "paperless.conf.example:43", "how": "literal"}, {"where": "script", "at": "install-paperless-ngx.sh:352", "how": "reference"}]` |  |
| PAPERLESS_OCR_OUTPUT_TYPE | The kind of the archive PDF. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:951 | no | src/paperless/settings/__init__.py:951 | `[{"where": "template", "at": "paperless.conf.example:46", "how": "literal"}]` |  |
| PAPERLESS_OCR_MODE | When OCR runs. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:960 | no | src/paperless/settings/__init__.py:962 | `[{"where": "template", "at": "paperless.conf.example:44", "how": "literal"}]` |  |
| PAPERLESS_OCR_SKIP_ARCHIVE_FILE | An option that was removed; a check only warns when it is set. | no | paperless-ngx | starts | src/paperless/checks.py:316 | no |  | `[{"where": "template", "at": "paperless.conf.example:45", "how": "literal"}]` |  |
| PAPERLESS_ARCHIVE_FILE_GENERATION | When an archive version is made. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:966 | no | src/paperless/settings/__init__.py:968 |  |  |
| PAPERLESS_OCR_IMAGE_DPI | The resolution of images without one. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:971 | no |  | `[{"where": "template", "at": "paperless.conf.example:48", "how": "literal"}]` |  |
| PAPERLESS_OCR_CLEAN | Cleans the pages before OCR. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:973 | no | src/paperless/settings/__init__.py:973 | `[{"where": "template", "at": "paperless.conf.example:49", "how": "literal"}]` |  |
| PAPERLESS_OCR_DESKEW | Straightens the pages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:975 | no | src/paperless/settings/__init__.py:975 | `[{"where": "template", "at": "paperless.conf.example:50", "how": "literal"}]` |  |
| PAPERLESS_OCR_ROTATE_PAGES | Rotates the pages. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:977 | no | src/paperless/settings/__init__.py:977 | `[{"where": "template", "at": "paperless.conf.example:51", "how": "literal"}]` |  |
| PAPERLESS_OCR_ROTATE_PAGES_THRESHOLD | The confidence needed to rotate. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:980 | no | src/paperless/settings/__init__.py:981 | `[{"where": "template", "at": "paperless.conf.example:52", "how": "literal"}]` |  |
| PAPERLESS_OCR_MAX_IMAGE_PIXELS | The largest image for OCR. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:985 | no |  |  |  |
| PAPERLESS_OCR_COLOR_CONVERSION_STRATEGY | The colours of the archive PDF. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:989 | no | src/paperless/settings/__init__.py:990 |  |  |
| PAPERLESS_OCR_USER_ARGS | Extra options of OCRmyPDF. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:993 | no |  | `[{"where": "template", "at": "paperless.conf.example:53", "how": "literal"}]` |  |
| PAPERLESS_MAX_IMAGE_PIXELS | The largest image that is opened. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:996 | no |  |  |  |
| HOME | The home folder, used for GnuPG. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1000 | no | src/paperless/settings/__init__.py:1000 | `[{"where": "script", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-start/run:18", "how": "literal"}]` |  |
| PAPERLESS_EMAIL_PARSE_DEFAULT_LAYOUT | The layout of a rendered mail. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1004 | no | src/paperless/settings/__init__.py:1005 |  |  |
| PAPERLESS_PRE_CONSUME_SCRIPT | A script run before a document is consumed. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1009 | no |  | `[{"where": "template", "at": "paperless.conf.example:75", "how": "literal"}]` | a script before consumption |
| PAPERLESS_POST_CONSUME_SCRIPT | A script run after a document is consumed. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1010 | no |  | `[{"where": "template", "at": "paperless.conf.example:76", "how": "literal"}]` | a script after consumption |
| PAPERLESS_DATE_ORDER | The order of day, month and year in texts. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1013 | no | src/paperless/settings/__init__.py:1013 |  |  |
| PAPERLESS_FILENAME_DATE_ORDER | The order of a date in a file name. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1014 | no |  | `[{"where": "template", "at": "paperless.conf.example:77", "how": "literal"}]` | dates from file names |
| PAPERLESS_FILENAME_PARSE_TRANSFORMS | Named by the template; no code reads it any more. | no |  | starts | paperless.conf.example:78 | no |  | `[{"where": "template", "at": "paperless.conf.example:78", "how": "literal"}]` |  |
| PAPERLESS_DATE_PARSER_LANGUAGES | The languages of dates. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1020 | no |  |  |  |
| PAPERLESS_NUMBER_OF_SUGGESTED_DATES | How many dates are suggested. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1030 | no | src/paperless/settings/__init__.py:1030 | `[{"where": "template", "at": "paperless.conf.example:79", "how": "literal"}]` |  |
| PAPERLESS_FILENAME_FORMAT | The template of the stored file names. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1033 | no |  | `[{"where": "template", "at": "paperless.conf.example:22", "how": "empty"}]` |  |
| PAPERLESS_FILENAME_FORMAT_REMOVE_NONE | Leaves out empty parts of a file name. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1039 | no | src/paperless/settings/__init__.py:1040 | `[{"where": "template", "at": "paperless.conf.example:23", "how": "empty"}]` |  |
| PAPERLESS_THUMBNAIL_FONT_NAME | The font of text thumbnails. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1044 | no | src/paperless/settings/__init__.py:1045 | `[{"where": "template", "at": "paperless.conf.example:80", "how": "empty"}]` |  |
| PAPERLESS_TIKA_ENABLED | Turns Tika and Gotenberg on. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1049 | no | src/paperless/settings/__init__.py:1049 | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:66", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:70", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite-tika.yml:55", "how": "literal"}, {"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:54", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:86", "how": "literal"}]` | office documents |
| PAPERLESS_TIKA_ENDPOINT | The address of Tika. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1050 | no | src/paperless/settings/__init__.py:1050 | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:68", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:72", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite-tika.yml:57", "how": "literal"}, {"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:56", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:87", "how": "literal"}]` | office documents |
| PAPERLESS_TIKA_GOTENBERG_ENDPOINT | The address of Gotenberg. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1052 | no | src/paperless/settings/__init__.py:1053 | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:67", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:71", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite-tika.yml:56", "how": "literal"}, {"where": "compose", "at": ".devcontainer/docker-compose.devcontainer.sqlite-tika.yml:55", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:88", "how": "literal"}]` | office documents |
| PAPERLESS_AUDIT_LOG_ENABLED | Keeps the audit log. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1059 | no | src/paperless/settings/__init__.py:1059 |  |  |
| PAPERLESS_IGNORE_DATES | Dates to ignore in texts. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1068 | no |  | `[{"where": "template", "at": "paperless.conf.example:81", "how": "empty"}]` |  |
| PAPERLESS_ENABLE_UPDATE_CHECK | Whether the web app looks for updates. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1071 | no | src/paperless/settings/__init__.py:1071 | `[{"where": "template", "at": "paperless.conf.example:82", "how": "empty"}]` |  |
| PAPERLESS_APP_TITLE | An own title of the web app. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1075 | no |  |  |  |
| PAPERLESS_APP_LOGO | An own logo of the web app. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1076 | no |  |  |  |
| PAPERLESS_SEARCH_LANGUAGE | The stemming language of the search. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1119 | no |  |  |  |
| PAPERLESS_EMAIL_GNUPG_HOME | The GnuPG folder for mails. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1160 | no |  |  | decryption of mails |
| PAPERLESS_ENABLE_GPG_DECRYPTOR | Decrypts mails with GnuPG. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1162 | no |  |  | decryption of mails |
| PAPERLESS_EMPTY_TRASH_DELAY | How many days a document stays in the trash. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1169 | no | src/paperless/settings/__init__.py:1169 |  |  |
| PAPERLESS_OAUTH_CALLBACK_BASE_URL | The address of the OAuth callback. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1175 | no |  |  | Gmail and Outlook mailboxes |
| PAPERLESS_GMAIL_OAUTH_CLIENT_ID | The OAuth client of Google. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1176 | no |  |  | Gmail mailboxes |
| PAPERLESS_GMAIL_OAUTH_CLIENT_SECRET | The secret of the OAuth client of Google. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:1177 | no |  |  | Gmail mailboxes |
| PAPERLESS_OUTLOOK_OAUTH_CLIENT_ID | The OAuth client of Microsoft. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1183 | no |  |  | Outlook mailboxes |
| PAPERLESS_OUTLOOK_OAUTH_CLIENT_SECRET | The secret of the OAuth client of Microsoft. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:1184 | no |  |  | Outlook mailboxes |
| PAPERLESS_WEBHOOKS_ALLOWED_SCHEMES | The schemes a webhook may use. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1197 | no | src/paperless/settings/__init__.py:1198 |  |  |
| PAPERLESS_WEBHOOKS_ALLOWED_PORTS | The ports a webhook may use. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1202 | no | src/paperless/settings/__init__.py:1202 |  |  |
| PAPERLESS_WEBHOOKS_ALLOW_INTERNAL_REQUESTS | Allows webhooks to internal addresses. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1205 | no | src/paperless/settings/__init__.py:1206 |  |  |
| PAPERLESS_REMOTE_OCR_ENGINE | The remote OCR engine. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1212 | no |  |  | remote OCR |
| PAPERLESS_REMOTE_OCR_API_KEY | The key of the remote OCR engine. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:1213 | no |  |  | remote OCR |
| PAPERLESS_REMOTE_OCR_ENDPOINT | The address of the remote OCR engine. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1214 | no |  |  | remote OCR |
| PAPERLESS_REMOTE_OCR_MODE | When remote OCR runs. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1216 | no | src/paperless/settings/__init__.py:1218 |  |  |
| PAPERLESS_REMOTE_OCR_ALLOW_INTERNAL_ENDPOINTS | Allows a remote engine on an internal address. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1221 | no | src/paperless/settings/__init__.py:1222 |  |  |
| PAPERLESS_AI_ENABLED | Turns the AI features on. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1228 | no | src/paperless/settings/__init__.py:1228 | `[{"where": "script", "at": "src-ui/e2e/backend.py:36", "how": "literal"}]` | AI suggestions and chat |
| PAPERLESS_AI_LLM_EMBEDDING_BACKEND | The backend of the embeddings. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1230 | no |  |  | LLM index |
| PAPERLESS_AI_LLM_EMBEDDING_MODEL | The embedding model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1233 | no | src/paperless_ai/embedding.py:116 |  |  |
| PAPERLESS_AI_LLM_EMBEDDING_API_KEY | The key of the embedding backend. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:1234 | no |  |  | LLM index |
| PAPERLESS_AI_LLM_EMBEDDING_ENDPOINT | The address of the embedding backend. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1235 | no |  |  |  |
| PAPERLESS_AI_LLM_EMBEDDING_CHUNK_SIZE | The size of a text chunk. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1237 | no | src/paperless/settings/__init__.py:1238 |  |  |
| PAPERLESS_AI_LLM_CONTEXT_SIZE | The context of the model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1242 | no | src/paperless/settings/__init__.py:1242 |  |  |
| PAPERLESS_AI_LLM_REQUEST_TIMEOUT | The time limit of a model call. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1245 | no | src/paperless/settings/__init__.py:1245 |  |  |
| PAPERLESS_AI_LLM_BACKEND | The backend of the language model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1249 | no |  |  | AI suggestions and chat |
| PAPERLESS_AI_LLM_MODEL | The language model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1252 | no | src/paperless_ai/client.py:73 |  |  |
| PAPERLESS_AI_LLM_API_KEY | The key of the language model. | yes | paperless-ngx | starts | src/paperless/settings/__init__.py:1253 | no |  |  | AI suggestions and chat |
| PAPERLESS_AI_LLM_ENDPOINT | The address of the language model. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1254 | no | src/paperless_ai/client.py:61 |  |  |
| PAPERLESS_AI_LLM_OUTPUT_LANGUAGE | The language of the answers. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1255 | no |  |  |  |
| PAPERLESS_AI_LLM_ALLOW_INTERNAL_ENDPOINTS | Allows a model on an internal address. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1257 | no | src/paperless/settings/__init__.py:1258 |  |  |
| PAPERLESS_AI_LLM_EXTRA_PARAMS | Extra parameters of a model call. | no | paperless-ngx | starts | src/paperless/settings/__init__.py:1261 | no | src/paperless/settings/__init__.py:1261 |  |  |
| PAPERLESS_FORCE_SCRIPT_NAME | The path prefix of the installation. | no | paperless-ngx | starts | src/paperless/settings/custom.py:18 | no |  | `[{"where": "template", "at": "paperless.conf.example:33", "how": "empty"}]` |  |
| PAPERLESS_LOGOUT_REDIRECT_URL | Where a sign-out leads. | no | paperless-ngx | starts | src/paperless/settings/custom.py:23 | no | src/paperless/settings/custom.py:24 |  |  |
| PAPERLESS_EMAIL_TASK_CRON | When mail is fetched. | no | paperless-ngx | starts | src/paperless/settings/custom.py:82 | no | src/paperless/settings/custom.py:84 |  |  |
| PAPERLESS_TRAIN_TASK_CRON | When the classifier is trained. | no | paperless-ngx | starts | src/paperless/settings/custom.py:93 | no | src/paperless/settings/custom.py:95 |  |  |
| PAPERLESS_INDEX_TASK_CRON | When the index task runs. | no | paperless-ngx | starts | src/paperless/settings/custom.py:104 | no | src/paperless/settings/custom.py:106 |  |  |
| PAPERLESS_SANITY_TASK_CRON | When the sanity check runs. | no | paperless-ngx | starts | src/paperless/settings/custom.py:115 | no | src/paperless/settings/custom.py:117 |  |  |
| PAPERLESS_EMPTY_TRASH_TASK_CRON | When the trash is emptied. | no | paperless-ngx | starts | src/paperless/settings/custom.py:126 | no | src/paperless/settings/custom.py:128 |  |  |
| PAPERLESS_WORKFLOW_SCHEDULED_TASK_CRON | When scheduled workflows are checked. | no | paperless-ngx | starts | src/paperless/settings/custom.py:137 | no | src/paperless/settings/custom.py:139 |  |  |
| PAPERLESS_LLM_INDEX_TASK_CRON | When the LLM index is updated. | no | paperless-ngx | starts | src/paperless/settings/custom.py:148 | no | src/paperless/settings/custom.py:150 |  |  |
| PAPERLESS_SHARE_LINK_BUNDLE_CLEANUP_CRON | When expired bundles are deleted. | no | paperless-ngx | starts | src/paperless/settings/custom.py:159 | no | src/paperless/settings/custom.py:161 |  |  |
| PAPERLESS_SESSION_CLEANUP_TASK_CRON | When expired sessions are deleted. | no | paperless-ngx | starts | src/paperless/settings/custom.py:170 | no | src/paperless/settings/custom.py:172 |  |  |
| PAPERLESS_DBENGINE | The database engine. | no | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:233 | no | src/paperless/settings/custom.py:239 | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:59", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:65", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:59", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:65", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite.yml:45", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.sqlite-tika.yml:54", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:59", "how": "literal"}]` |  |
| PAPERLESS_DBHOST | The host of the database server. | no | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:271 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:58", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:64", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:60", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:66", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:58", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:7", "how": "literal"}]` |  |
| PAPERLESS_DBPORT | The port of the database server. | no | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:326 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:63", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:69", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:8", "how": "literal"}]` |  |
| PAPERLESS_DBNAME | The name of the database. | no | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:272 | no | src/paperless/settings/custom.py:272 | `[{"where": "template", "at": "paperless.conf.example:9", "how": "literal"}]` |  |
| PAPERLESS_DBUSER | The user of the database. | no | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:273 | no | src/paperless/settings/custom.py:273 | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:61", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:67", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:10", "how": "literal"}]` |  |
| PAPERLESS_DBPASS | The password of the database. | yes | paperless-ngx | starts, prepares | src/paperless/settings/custom.py:274 | no | src/paperless/settings/custom.py:274 | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:62", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:68", "how": "literal"}, {"where": "template", "at": "paperless.conf.example:11", "how": "literal"}]` |  |
| PAPERLESS_DBSSLMODE | How the connection is encrypted (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:281 | no | src/paperless/settings/custom.py:281 | `[{"where": "template", "at": "paperless.conf.example:12", "how": "literal"}]` |  |
| PAPERLESS_DBSSLROOTCERT | The root certificate of the database (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:282 | no |  |  |  |
| PAPERLESS_DBSSLCERT | The client certificate of the database (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:283 | no |  |  |  |
| PAPERLESS_DBSSLKEY | The path of the client key of the database (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:284 | no |  |  |  |
| PAPERLESS_DB_POOLSIZE | The size of the connection pool (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:288 | no |  |  |  |
| PAPERLESS_DB_TIMEOUT | The time limit of a connection (deprecated). | no | paperless-ngx | starts | src/paperless/settings/custom.py:331 | no |  |  |  |
| PAPERLESS_DB_OPTIONS | Options of the database connection. | no | paperless-ngx | starts | src/paperless/settings/custom.py:337 | no |  |  |  |
| PAPERLESS_ADMIN_USER | The name of the first administrator. | no | paperless-ngx | prepares | src/documents/management/commands/manage_superuser.py:29 | no | src/documents/management/commands/manage_superuser.py:29 |  | a first administrator |
| PAPERLESS_ADMIN_MAIL | The e-mail of the first administrator. | no | paperless-ngx | prepares | src/documents/management/commands/manage_superuser.py:30 | no | src/documents/management/commands/manage_superuser.py:30 |  |  |
| PAPERLESS_ADMIN_PASSWORD | The password of the first administrator. | yes | paperless-ngx | prepares | src/documents/management/commands/manage_superuser.py:31 | no |  |  | a first administrator |
| PAPERLESS_CI_TEST | Turns the live parser tests on. | no | paperless-ngx | tests | src/paperless/tests/parsers/test_tika_liva.py:11 | no |  | `[{"where": "ci", "at": ".github/workflows/ci-backend.yml:130", "how": "literal"}]` | live parser tests |
| PNGX_CONTAINERIZED | Says that the server runs in the image. | no | paperless-ngx | starts | src/documents/views.py:5309 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:109", "how": "literal"}]` |  |
| KUBERNETES_SERVICE_HOST | Set by Kubernetes; only named in the system status. | no | paperless-ngx | starts | src/documents/views.py:5307 | no |  |  |  |
| DJANGO_SETTINGS_MODULE | The settings module of Django. | no | paperless-ngx | tests, starts, prepares | src/manage.py:6 | no | src/manage.py:6 | `[{"where": "script", "at": "pyproject.toml:297", "how": "literal"}, {"where": "script", "at": "src-ui/e2e/backend.py:35", "how": "literal"}]` |  |
| PAPERLESS_CONSUMER_DISABLE | Keeps the consumer of the container off. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-consumer/run:5 | no |  |  |  |
| PAPERLESS_ENABLE_FLOWER | Starts Flower in the container. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-flower/run:9 | no |  |  | Flower |
| PAPERLESS_SRC_DIR | The folder of the source in the container. | no | paperless-ngx | starts, prepares | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:4 | yes |  | `[{"where": "script", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-start/run:10", "how": "literal"}]` |  |
| PAPERLESS_START_TIME_S | When the container started, for its log. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/init-complete/run:5 | no |  | `[{"where": "script", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-start/run:11", "how": "reference"}]` |  |
| USER_IS_NON_ROOT | Says that the container does not run as root. | no | paperless-ngx | starts, prepares | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:16 | no |  | `[{"where": "script", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/init-start/run:15", "how": "literal"}]` |  |
| PAPERLESS_OCR_LANGUAGES | OCR languages that the container installs. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/init-tesseract-langs/run:59 | no |  | `[{"where": "script", "at": "install-paperless-ngx.sh:355", "how": "reference"}]` |  |
| USERMAP_UID | The user id of the container's user. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/init-modify-user/run:18 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/init-modify-user/run:18 | `[{"where": "script", "at": "install-paperless-ngx.sh:346", "how": "reference"}]` |  |
| USERMAP_GID | The group id of the container's user. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/init-modify-user/run:19 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/init-modify-user/run:19 | `[{"where": "script", "at": "install-paperless-ngx.sh:349", "how": "reference"}]` |  |
| GRANIAN_HOST | The address the server binds to. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:7 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:7 | `[{"where": "script", "at": "scripts/paperless-webserver.service:13", "how": "literal"}]` |  |
| GRANIAN_PORT | The port of the server. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:8 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:8 | `[{"where": "script", "at": "scripts/paperless-webserver.service:14", "how": "literal"}]` |  |
| GRANIAN_WORKERS | How many server processes run. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:9 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:9 | `[{"where": "script", "at": "scripts/paperless-webserver.service:15", "how": "literal"}]` |  |
| GRANIAN_URL_PATH_PREFIX | The path prefix of the server. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:13 | no |  | `[{"where": "script", "at": "docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:13", "how": "reference"}, {"where": "script", "at": "scripts/paperless-webserver.service:25", "how": "reference"}]` |  |
| PAPERLESS_BIND_ADDR | The address the server binds to. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:7 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:7 |  |  |
| PAPERLESS_PORT | The port of the server. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:8 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:8 |  |  |
| PAPERLESS_WEBSERVER_WORKERS | How many server processes run. | no | paperless-ngx | starts | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:9 | no | docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run:9 |  |  |
| PNGX_TAG_VERSION | The tag written into the web app of a development image. | no | paperless-ngx-ui | builds | Dockerfile:20 | no | Dockerfile:17 |  |  |
| CI | Changes retries and server reuse of the browser tests; a CI system sets it. | no | paperless-ngx-ui | tests | src-ui/playwright.config.ts:16 | no |  |  |  |
| NODE_ENV | Says that Jest runs; Jest sets it. | no | paperless-ngx-ui | tests | src-ui/setup-jest.ts:5 | no |  |  |  |
| PLAYWRIGHT_BROWSERS_PATH | Where the browsers of the CI image are. | no |  | tests | .github/workflows/ci-frontend.yml:198 | no |  | `[{"where": "ci", "at": ".github/workflows/ci-frontend.yml:198", "how": "literal"}]` |  |
| PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD | Does not download browsers in CI. | no |  | tests | .github/workflows/ci-frontend.yml:199 | no |  | `[{"where": "ci", "at": ".github/workflows/ci-frontend.yml:199", "how": "literal"}]` |  |
| UV_LINK_MODE | Makes uv copy packages instead of linking them. | no |  | tests, builds | .github/workflows/ci-backend.yml:18 | no |  | `[{"where": "ci", "at": ".github/workflows/ci-backend.yml:18", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:111", "how": "literal"}]` |  |
| PYTHON_VERSION | The Python version of a CI step. | no |  | tests, prepares, builds | .github/workflows/ci-backend.yml:122 | no |  | `[{"where": "ci", "at": ".github/workflows/ci-backend.yml:119", "how": "variable"}]` |  |
| UV_CACHE_DIR | The cache of uv in the development container. | no |  | prepares | .devcontainer/devcontainer.json:8 | no |  | `[{"where": "script", "at": ".devcontainer/devcontainer.json:8", "how": "literal"}]` |  |
| COMPOSE_PROJECT_NAME | The project name of Docker Compose. | no |  | starts | docker/compose/.env | no |  | `[{"where": "env file", "at": "docker/compose/.env", "how": "literal"}, {"where": "env file", "at": ".env", "how": "literal"}]` |  |
| POSTGRES_DB | The database of the PostgreSQL container. | no |  | starts | docker/compose/docker-compose.postgres.yml:39 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:39", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:43", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:40", "how": "literal"}]` |  |
| POSTGRES_USER | The user of the PostgreSQL container. | no |  | starts | docker/compose/docker-compose.postgres.yml:40 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:40", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:44", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:41", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | The password of the PostgreSQL container. | yes |  | starts, prepares | docker/compose/docker-compose.postgres.yml:41 | yes |  | `[{"where": "compose", "at": "docker/compose/docker-compose.postgres.yml:41", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.postgres-tika.yml:45", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.portainer.yml:42", "how": "literal"}, {"where": "script", "at": "scripts/start_services.sh:3", "how": "literal"}]` |  |
| MARIADB_DATABASE | The database of the MariaDB container. | no |  | starts | docker/compose/docker-compose.mariadb.yml:39 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:39", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:43", "how": "literal"}]` |  |
| MARIADB_USER | The user of the MariaDB container. | no |  | starts | docker/compose/docker-compose.mariadb.yml:40 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:40", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:44", "how": "literal"}]` |  |
| MARIADB_PASSWORD | The password of the MariaDB user. | yes |  | starts | docker/compose/docker-compose.mariadb.yml:41 | yes |  | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:41", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:45", "how": "literal"}]` |  |
| MARIADB_ROOT_PASSWORD | The password of the MariaDB administrator. | yes |  | starts | docker/compose/docker-compose.mariadb.yml:42 | yes |  | `[{"where": "compose", "at": "docker/compose/docker-compose.mariadb.yml:42", "how": "literal"}, {"where": "compose", "at": "docker/compose/docker-compose.mariadb-tika.yml:46", "how": "literal"}]` |  |
| GREENMAIL_OPTS | The options of GreenMail, with the account of the tests. | yes |  | tests | docker/compose/docker-compose.ci-test.yml:32 | no |  | `[{"where": "compose", "at": "docker/compose/docker-compose.ci-test.yml:32", "how": "literal"}]` |  |
| DJANGO_SUPERUSER_PASSWORD | The password of the administrator that the installer creates; Django reads it. | yes | paperless-ngx | prepares | install-paperless-ngx.sh:405 | yes |  | `[{"where": "script", "at": "install-paperless-ngx.sh:405", "how": "reference"}]` |  |
| GITHUB_TOKEN | The token of the workflows. | yes |  | release | .github/workflows/ci-release.yml:184 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci-release.yml:184", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci-docker.yml:116", "how": "secret"}]` |  |
| DOCKERHUB_USERNAME | The account of Docker Hub. | no |  | release | .github/workflows/ci-docker.yml:197 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci-docker.yml:197", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | The token of Docker Hub. | yes |  | release | .github/workflows/ci-docker.yml:198 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci-docker.yml:198", "how": "secret"}]` |  |
| QUAY_USERNAME | The account of Quay. | no |  | release | .github/workflows/ci-docker.yml:204 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci-docker.yml:204", "how": "secret"}]` |  |
| QUAY_ROBOT_TOKEN | The token of Quay. | yes |  | release | .github/workflows/ci-docker.yml:205 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci-docker.yml:205", "how": "secret"}]` |  |
| GHA_CONTAINER_DELETE_TOKEN | The token that deletes old images. | yes |  | release | .github/workflows/cleanup-tags.yml:28 | yes |  | `[{"where": "ci", "at": ".github/workflows/cleanup-tags.yml:28", "how": "secret"}]` |  |
| PNGX_BOT_PAT | The token of the bot that commits translations. | yes |  | release | .github/workflows/translate-strings.yml:21 | yes |  | `[{"where": "ci", "at": ".github/workflows/translate-strings.yml:21", "how": "secret"}, {"where": "ci", "at": ".github/workflows/crowdin.yml:22", "how": "secret"}]` |  |
| CROWDIN_PROJECT_ID | The project at Crowdin. | no |  | release | .github/workflows/crowdin.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/crowdin.yml:34", "how": "secret"}]` |  |
| CROWDIN_PERSONAL_TOKEN | The token of Crowdin. | yes |  | release | .github/workflows/crowdin.yml:35 | yes |  | `[{"where": "ci", "at": ".github/workflows/crowdin.yml:35", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paperless-ngx | Sign in | form | Sign in | The password form; on a fresh installation the first person who registers becomes the administrator. | src/documents/templates/account/login.html:36 | src/paperless/adapter.py:73 | `{"from": "registration", "at": "src/paperless/adapter.py:136"}` | Sign-in with a password, Document list, Document upload |  |
| paperless-ngx | Sign in | form | Sign in | The password form with the administrator that the container creates from the environment. | src/documents/templates/account/login.html:36 | src/paperless/adapter.py:73 | `{"from": "seed", "env": ["PAPERLESS_ADMIN_USER", "PAPERLESS_ADMIN_PASSWORD"], "at": "src/documents/management/commands/manage_superuser.py:61"}` | Sign-in with a password, User creation, System status |  |
| paperless-ngx | Sign in | form | Sign in | The administrator of the disposable server on port 8001; the browser tests do not use the form, since the debug mode signs the page on port 4200 in as this account. | src/documents/templates/account/login.html:36 | src/paperless/adapter.py:73 | `{"from": "fixture", "at": "src-ui/e2e/backend.py:63", "user": "playwright"}` |  |  |
| paperless-ngx |  | basic | Authorization | The permission tests send a basic authorization header of a person with few permissions. | src-ui/e2e/permissions/global-permissions.spec.ts:5 | src/paperless/auth.py:80 | `{"from": "fixture", "at": "src-ui/e2e/backend.py:67", "user": "viewer"}` | tests of paperless-ngx-ui |  |
|  | Sign in | external provider | provider.name | Sign-in with any OAuth or OpenID Connect provider named in the environment. | src/documents/templates/account/login.html:65 | src/paperless/urls.py:410 | `{"from": "external", "env": ["PAPERLESS_SOCIALACCOUNT_PROVIDERS"], "at": "src/paperless/settings/__init__.py:333"}` | Sign-in with an identity provider | Identity provider |
| paperless-ngx |  | external provider | HttpRemoteUserMiddleware | A proxy that has signed the person in gives the user name in a header. | src/paperless/settings/__init__.py:406 | src/paperless/auth.py:53 | `{"from": "external", "env": ["PAPERLESS_HTTP_REMOTE_USER_HEADER_NAME"], "at": "src/paperless/settings/__init__.py:419"}` | Sign-in by a proxy header | Authenticating proxy |
| paperless-ngx |  | token | TokenAuthentication | API clients sign in with the token of a user account. | src/paperless/settings/__init__.py:169 | src/paperless/urls.py:229 | `{"from": "registration", "at": "src/paperless/views.py:397"}` | API token request, API token renewal |  |
| paperless-ngx |  | basic | PaperlessBasicAuthentication | API clients sign in with user name and password, unless the account has a second factor. | src/paperless/settings/__init__.py:168 | src/paperless/auth.py:80 | `{"from": "registration", "at": "src/paperless/adapter.py:136"}` |  |  |
| paperless-ngx | Admin site | form | secure_admin_login | The admin site uses the same sign-in; only staff may enter. | src/paperless/urls.py:72 | src/paperless/urls.py:72 | `{"from": "seed", "env": ["PAPERLESS_ADMIN_USER", "PAPERLESS_ADMIN_PASSWORD"], "at": "src/documents/management/commands/manage_superuser.py:61"}` |  |  |
| paperless-ngx | Two-Factor Authentication | form | 2fa/authenticate/ | The code of an authenticator, only for an account that turned the second factor on. | src/paperless/urls.py:413 | src/paperless/adapter.py:31 | `{"from": "registration", "at": "src/paperless/views.py:327"}` |  |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the identity providers of the social sign-in | they are named at run time in PAPERLESS_SOCIALACCOUNT_PROVIDERS; the repository names none |
| the endpoint that receives a workflow webhook, the IMAP server of a mail account and the SMTP server | their addresses are data of an installation, not of the repository |
| third-party document parsers | the registry loads them from installed entry points and none is in the repository |
| src/locale, src-ui/src/locale and src-ui/messages.xlf | generated and downloaded translations, owned by no node of their own |
| src/paperless_ai/prompts, base_model.py, matching.py and taxonomy.py | internals of the AI suggestions and of the chat, not separate nodes |
| the root files README.md, AGENTS.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, LICENSE, CODEOWNERS and the tool configurations (.pre-commit-config.yaml, .hadolint.yml, .codecov.yml, .editorconfig, .prettierrc.js, .yamlfmt, baselines, crowdin.yml, paperless-ngx.code-workspace) | documentation and tooling, not parts of the system |
| scripts/post-consumption-example.sh and the pre- and post-consumption scripts | an example; the scripts that run belong to an installation |
| src-ui/README.md and __mocks__ | documentation and test doubles |

### Of the graph

| what | class |
| --- | --- |
| the generated routes of a Django REST framework router (format suffixes such as /api/tags.json and the router's own API root, which the redirect at ^$ hides) are not listed | generated_routes |
| the routes of the admin site, of allauth headless and of the identity providers come from installed packages and from run-time configuration; each is one entry with a star | routes_of_a_dependency |
| a path of urls.py is written in pieces (include inside include) and as a regular expression without an end, so the cited line holds only its last piece | nested_routes |
| standard CRUD methods of a viewset are not written in the project: their handler is the class | inherited_handler |
| most calls of the web app go through AbstractPaperlessService, whose resource is set in the constructor of each service: the caller is the line of the HTTP call and resource the line that names the resource | indirect_call |
| getFew (GET with id__in) and get of AbstractPaperlessService are used by many components and are not enumerated per resource; used_by lists the main component callers, not all of them | not_enumerated |
| the actions are the navigation links and the buttons that call the API; the web app's 108 component templates hold many more controls (dialogs, filters, inputs) | not_enumerated |
| 173 test files of the back end and 191 spec files of the web app are given as folders with a count; the browser tests one by one | not_enumerated |
| config lists the keys that decide an external service and an address; every environment variable is in commands.json | not_enumerated |
| management commands write and read most stores; only import and export are listed as writers or readers | not_enumerated |
| which of Openai and Ollama, and which database engine, a run uses is decided by configuration, from the environment or from the configuration row of the database | address_from_environment |
| third-party document parsers are loaded from installed entry points; none is in the repository | plugin |
| src/paperless_mail/templates declares only Tailwind and no script: no file says how output.css is built from input.css | undeclared_build |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| paperless-ngx | pyrefly check, mypy with mypy-baseline (ci-backend.yml), prek linting (ci-lint.yml), zizmor, CodeQL, prek install, the image build and push actions, the release archive, codecov uploads, the cleanup of image tags, and the management commands document_exporter, document_importer, document_retagger, document_renamer, document_archiver, document_thumbnails, document_fuzzy_match, document_sanity_checker, document_create_classifier, convert_mariadb_uuid, prune_audit_logs and mail_fetcher | type checks, linting, scans, release, and the operation of a running installation | other_kind |
| paperless-ngx-ui | lint (ng lint), ng and the preinstall check npx only-allow pnpm | linting and a package manager check | other_kind |
| paperless-ngx | the port of Flower | the service passes no port and the image ships no configuration of Flower | port_not_declared |
| paperless-ngx | the port of zensical serve | neither the task nor zensical.toml names one | port_not_declared |
|  | the published port of an installation made by the installer | the script asks the person for it | port_not_declared |
| paperless-ngx | the sign-in pages, the admin site, the API documentation and Flower have no browser tests | the Playwright tests open only the web app | no_ui_tests |
| paperless-ngx-ui | no browser test covers trash, users and groups, mail, workflows, saved views, share links, application configuration, chat and profile | the five spec files cover settings, dashboard, document details, document list and permissions | no_ui_tests |
| paperless-ngx | the task worker and the scheduler have no debug configuration | launch.json debugs only the back end and the consumer | no_debug |
| paperless-ngx | docker/compose/docker-compose.env: PAPERLESS_SECRET_KEY | a tracked file of values: its names were read, its values were not | environment_file |
|  | docker/compose/.env: COMPOSE_PROJECT_NAME | a tracked file of values: its names were read, its values were not | environment_file |
|  | .env: COMPOSE_PROJECT_NAME | a tracked file of values: its names were read, its values were not | environment_file |
|  | database passwords at docker/compose/docker-compose.postgres.yml:41, docker-compose.postgres-tika.yml:45, docker-compose.portainer.yml:42, docker-compose.mariadb.yml:41, 42 and 62, docker-compose.mariadb-tika.yml:45, 46 and 68 | written in the compose files | secret_in_source |
|  | the account of the test mail server at docker/compose/docker-compose.ci-test.yml:33 | written in the compose file | secret_in_source |
| paperless-ngx | the default of PAPERLESS_DBPASS at src/paperless/settings/custom.py:274 and 300 | the code gives a default password of the database | secret_in_source |
| paperless-ngx | POSTGRES_PASSWORD at scripts/start_services.sh:3 | written in the script and replaced in the command | secret_in_source |
| paperless-ngx | a secret key for tests at pyproject.toml:324, for builds at Dockerfile:241 and 242, and in the workflows ci-backend.yml:165, ci-release.yml:93 and 102, translate-strings.yml:44 | throwaway keys written in the files | secret_in_source |
| paperless-ngx-ui | the secret key and two passwords at src-ui/e2e/backend.py:39, 65 and 69, and the authorization header at src-ui/e2e/permissions/global-permissions.spec.ts:5 | the fixture of the browser tests | secret_in_source |
| paperless-ngx | Gmail, Outlook, an identity provider, remote OCR, an OpenAI-like model and an IMAP mailbox need an account of a third party | each feature is off without it; neither the start nor the tests need one | external_account_required |
|  | stack.env of the Portainer stack | Portainer writes it; it is not in the repository | outside_repository |
|  | the image ghcr.io/paperless-ngx/paperless-ngx:latest that the compose files start | it is the published image, not a build of this checkout | outside_repository |
| paperless-ngx | the variables with the suffix _FILE that the container reads (init-env-file) | any PAPERLESS_ variable can be given as a file; the names are not enumerated | not_established |
| paperless-ngx | which of the values of paperless.conf.example a local run has | every entry except the secret key is commented out: set_in of a template is the line that names it | not_established |
| paperless-ngx | two sign-ins without credentials are not login entries: PAPERLESS_AUTO_LOGIN_USERNAME (src/paperless/auth.py:16) and, in debug mode, a request from the Angular development server, taken as the first staff member (src/paperless/auth.py:35) | no method of the closed list says a sign-in that asks for nothing; both need an account that already exists | not_established |
| paperless-ngx | the working folder of the container's and of systemd's commands | they run in /usr/src/paperless/src or /opt/paperless/src; root gives the folder of the checkout they were copied from | not_established |
