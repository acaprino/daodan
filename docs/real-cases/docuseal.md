# DocuSeal (`docuseal`)

Written by `python tests/references/case_pages.py` from the references in `examples/docuseal/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/docusealco/docuseal |
| commit | 0dac1abe842798633aac85ff975ec719c39e85dd |
| licence | AGPL-3.0 |
| why | Rails app with a webpack, Vue and Turbo front end in the same root; the database is picked from DATABASE_URL and storage from Active Storage services |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 133 |
| flows | 72 |
| flow steps | 276 |
| modules | 2 |
| entry points | 426 |
| routes joined to callers | 139 |
| external calls | 16 |
| stores | 49 |
| declared commands | 34 |
| proposed commands | 1 |
| environment variables | 85 |
| of which secret | 18 |
| logins | 6 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | where | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DocuSeal | altro |  |  |  | The whole system: an open source platform to build document templates, send them for signature, collect the signed PDFs and integrate through an API, webhooks and an MCP endpoint. | . | `[{"at": "config/application.rb:18", "has": "module DocuSeal"}, {"at": "lib/docuseal.rb:7", "has": "PRODUCT_NAME = 'DocuSeal'"}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | DocuSeal | Browser | The signed-in application of an account: templates, submissions and settings, rendered by Rails with Turbo, custom elements and the Vue template builder. | app/controllers, app/views, app/javascript/application.js, app/javascript/application.scss, app/javascript/native.js, app/javascript/elements, app/javascript/template_builder, config/routes.rb, config/locales, public | `[{"at": "config/routes.rb:12", "has": "root 'dashboard#index'"}, {"at": "app/controllers/application_controller.rb:14", "has": "before_action :authenticate_user!"}]` | GET / |  |  |  |  |  |  |
| Public signing pages | applicazione |  | DocuSeal | Browser | The pages a recipient opens without an account: the share link start page, the signing form, the completed page and the preview of a submission. | app/controllers/submit_form_controller.rb, app/controllers/start_form_controller.rb, app/views/submit_form, app/views/start_form, app/views/layouts/form.html.erb, app/javascript/form.js, app/javascript/form.scss, app/javascript/submission_form, app/javascript/draw.js | `[{"at": "config/routes.rb:147", "has": "resources :submit_form, only: %i[show update], path: 's'"}, {"at": "app/controllers/submit_form_controller.rb:7", "has": "skip_before_action :authenticate_user!"}]` |  |  |  |  |  |  |  |
| API | servizio o API |  | DocuSeal |  | The JSON REST API under /api, authenticated by the X-Auth-Token header, with the file proxy and the embedding script endpoint. | app/controllers/api, app/controllers/embed_scripts_controller.rb, app/controllers/preview_document_page_controller.rb, lib/api_path_consider_json_middleware.rb, lib/params | `[{"at": "config/routes.rb:26", "has": "namespace :api, defaults: { format: :json }"}]` |  |  |  |  |  |  |  |
| MCP server | servizio o API |  | DocuSeal |  | The Model Context Protocol endpoint /mcp: JSON-RPC requests of an AI assistant dispatched to five tools. | app/controllers/mcp_controller.rb, app/controllers/mcp | `[{"at": "config/routes.rb:223", "has": "match '/mcp', to: 'mcp#call'"}, {"at": "app/controllers/mcp_controller.rb:4", "has": "TOOL_CONTROLLERS"}]` | GET /mcp, POST /mcp |  |  |  |  |  |  |
| Background jobs | coda |  | DocuSeal | Redis | The Sidekiq jobs, run by a Sidekiq embedded in the Puma process and queued in Redis. | app/jobs, config/sidekiq.yml, config/initializers/sidekiq.rb | `[{"at": "config/sidekiq.yml:1", "has": "queues:"}, {"at": "config/environments/production.rb:29", "has": "config.active_job.queue_adapter = :sidekiq"}]` |  |  |  |  |  |  |  |
| Mailers | funzionalità |  | DocuSeal |  | The e-mails the system sends (invitations, completed documents, verification codes, user invitations) and the interceptor that picks the SMTP settings. | app/mailers, app/views/submitter_mailer, app/views/user_mailer, app/views/settings_mailer, app/views/template_mailer, app/views/devise/mailer, lib/action_mailer_configs_interceptor.rb, lib/action_mailer_events_observer.rb, lib/html_to_plain_text_interceptor.rb, lib/replace_email_variables.rb | `[{"at": "app/mailers/application_mailer.rb:7", "has": "register_interceptor ActionMailerConfigsInterceptor"}]` |  |  |  |  |  |  |  |
| Document processing | funzionalità |  | DocuSeal |  | The library that reads uploaded documents, renders page previews, detects fields, fills and signs the result PDFs and verifies signatures. | lib/templates, lib/submissions, lib/pdfium.rb, lib/pdf_utils.rb, lib/pdf_icons.rb, lib/pdf_icons, lib/image_utils.rb, lib/leptonica.rb, lib/verify_pdf_signature.rb, lib/generate_certificate.rb, config/initializers/hexapdf.rb | `[{"at": "lib/templates/process_document.rb:22", "has": "def call(attachment, data"}, {"at": "lib/submissions/generate_result_attachments.rb:85", "has": "def call(submitter)"}]` |  |  |  |  |  |  |  |
| Database | database |  | DocuSeal | Postgres, MySQL, SQLite | The relational database of the application, reached through Active Record: PostgreSQL by default, SQLite when DATABASE_URL is empty in production, MySQL through trilogy. | db/schema.rb, db/migrate, config/database.yml, app/models | `[{"at": "config/database.yml:2", "has": "adapter: postgresql"}, {"at": "db/schema.rb:371", "has": "create_table \"submissions\""}]` |  |  |  |  |  |  |  |
| Server start-up | funzionalità |  | DocuSeal |  | What the Puma process does when it starts: loads the environment (a generated docuseal.env or AWS Secrets Manager), runs the migrations, forks a local Redis and embeds Sidekiq. | config/puma.rb, config/dotenv.rb, lib/puma/plugin, config/initializers/migrate.rb, config.ru, Procfile, bin | `[{"at": "config/puma.rb:56", "has": "plugin :sidekiq_embed"}, {"at": "config/puma.rb:9", "has": "require_relative 'dotenv'"}]` |  |  |  |  |  |  |  |
| Build and release pipeline | altro |  | DocuSeal |  | The GitHub Actions workflows, the Dockerfile and the compose file that test, package and deploy the product. | .github/workflows, Dockerfile, docker-compose.yml | `[{"at": ".github/workflows/ci.yml:2", "has": "name: CI"}, {"at": "Dockerfile:108", "has": "puma"}]` |  |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | The sign-in form with e-mail and password, and the second step that asks the one-time code when two-factor authentication is on. | app/controllers/sessions_controller.rb, app/views/devise/sessions | `[{"at": "config/routes.rb:17", "has": "devise_for :users, path: '/', only: %i[sessions passwords]"}, {"at": "app/controllers/sessions_controller.rb:3", "has": "class SessionsController < Devise::SessionsController"}]` | GET /sign_in, POST /sign_in, DELETE /sign_out |  |  |  |  |  |  |
| Password reset | schermata |  | Web app | Browser | The forms that ask for a reset link by e-mail and set a new password. | app/controllers/passwords_controller.rb, app/views/devise/passwords | `[{"at": "app/controllers/passwords_controller.rb:3", "has": "class PasswordsController < Devise::PasswordsController"}]` | GET /password/new, POST /password, GET /password/edit, PATCH /password, PUT /password |  |  |  |  |  |  |
| Invitation acceptance | schermata |  | Web app | Browser | The page where an invited user sets a password and confirms the account. | app/controllers/invitations_controller.rb, app/views/invitations | `[{"at": "config/routes.rb:21", "has": "resource :invitation, only: %i[update]"}]` | GET /invitation, PATCH /invitation, PUT /invitation |  |  |  |  |  |  |
| Initial setup | schermata |  | Web app | Browser | The first-run form that creates the first account and its administrator, stores the app URL and offers the newsletter. | app/controllers/setup_controller.rb, app/views/setup, app/controllers/newsletters_controller.rb, app/views/newsletters | `[{"at": "config/routes.rb:60", "has": "resources :setup, only: %i[index create]"}, {"at": "app/controllers/application_controller.rb:143", "has": "redirect_to setup_index_path unless User.exists?"}]` | GET /setup, POST /setup, GET /newsletter, PATCH /newsletter, PUT /newsletter |  |  |  |  |  |  |
| Templates dashboard | schermata |  | Web app | Browser | The home page: the list of templates and folders, the archived and shared lists, the search and the upload of a new document. | app/controllers/dashboard_controller.rb, app/controllers/templates_dashboard_controller.rb, app/controllers/templates_archived_controller.rb, app/controllers/templates_shared_controller.rb, app/controllers/template_folders_controller.rb, app/controllers/template_folders_autocomplete_controller.rb, app/controllers/templates_uploads_controller.rb, app/controllers/search_controller.rb, app/views/dashboard, app/views/templates_dashboard, app/views/templates_archived, app/views/templates_shared, app/views/template_folders, app/views/templates_uploads, app/views/search | `[{"at": "config/routes.rb:96", "has": "controller: 'templates_dashboard'"}, {"at": "app/views/templates_dashboard/index.html.erb:33", "has": "render 'templates/upload_button'"}]` | GET /, GET /dashboard, GET /templates, GET /templates/archived, GET /templates/shared, GET /folders/:id, GET /search, POST /templates_upload, GET /new |  |  |  |  |  |  |
| Template page | schermata |  | Web app | Browser | The page of one template: its submissions, the preferences, the share link, the embedding code, the clone, the archive and the export of the submissions. | app/controllers/templates_controller.rb, app/views/templates/show.html.erb, app/controllers/templates_preferences_controller.rb, app/controllers/templates_share_link_controller.rb, app/controllers/templates_share_link_qr_controller.rb, app/controllers/templates_code_modal_controller.rb, app/controllers/templates_clone_controller.rb, app/controllers/templates_archived_submissions_controller.rb, app/controllers/templates_restore_controller.rb, app/controllers/templates_folders_controller.rb, app/controllers/submissions_export_controller.rb, app/views/templates_preferences, app/views/templates_share_link, app/views/templates_share_link_qr, app/views/templates_code_modal, app/views/templates_clone, app/views/templates_archived_submissions, app/views/templates_folders, app/views/submissions_export | `[{"at": "app/controllers/templates_controller.rb:6", "has": "def show"}, {"at": "app/views/templates/show.html.erb:35", "has": "add_recipients_button"}]` | GET /templates/:id, DELETE /templates/:id, GET /templates/:template_id/preferences, POST /templates/:template_id/preferences, GET /templates/:template_id/share_link, POST /templates/:template_id/share_link, GET /templates/:template_id/submissions_export, POST /templates/:template_id/clone |  |  |  |  |  |  |
| Template builder | schermata |  | Web app | Browser | The Vue editor of a template: documents, pages, parties and fields drawn on the pages, with autosave, versions and field detection. | app/javascript/template_builder, app/views/templates/edit.html.erb, app/controllers/templates_controller.rb, app/controllers/template_documents_controller.rb, app/controllers/template_documents_modify_controller.rb, app/controllers/template_documents_crop_controller.rb, app/controllers/template_documents_page_objects_controller.rb, app/controllers/templates_versions_controller.rb, app/controllers/templates_detect_fields_controller.rb, app/controllers/templates_clone_and_replace_controller.rb, app/controllers/account_custom_fields_controller.rb, app/controllers/templates_preview_controller.rb, app/views/templates_preview | `[{"at": "app/views/templates/edit.html.erb:14", "has": "<template-builder"}, {"at": "app/javascript/application.js:5", "has": "import TemplateBuilder from './template_builder/builder'"}]` | GET /templates/:id/edit, PATCH /templates/:id, PUT /templates/:id, GET /templates/:template_id/documents, POST /templates/:template_id/documents, POST /templates/:template_id/detect_fields, GET /templates/:template_id/versions, POST /templates/:template_id/versions |  |  |  |  |  |  |
| Add recipients | schermata |  | Web app | Browser | The modal that sends a template for signature: recipients by e-mail, phone, detailed form or list, with the message and the signing order. | app/controllers/submissions_controller.rb, app/views/submissions/new.html.erb, app/views/submissions/_detailed_form.html.erb, app/views/submissions/_email_form.html.erb, app/views/submissions/_phone_form.html.erb, app/views/submissions/_list_form.html.erb, app/controllers/templates_recipients_controller.rb, app/controllers/submitters_autocomplete_controller.rb | `[{"at": "config/routes.rb:109", "has": "resources :submissions, only: %i[new create]"}, {"at": "app/views/submissions/_detailed_form.html.erb:2", "has": "template_submissions_path(template)"}]` | GET /templates/:template_id/submissions/new, POST /templates/:template_id/submissions |  |  |  |  |  |  |
| Submissions dashboard | schermata |  | Web app | Browser | The list of all submissions of the account, with the archived list and the filters. | app/controllers/submissions_dashboard_controller.rb, app/controllers/submissions_archived_controller.rb, app/controllers/submissions_filters_controller.rb, app/views/submissions_dashboard, app/views/submissions_archived, app/views/submissions_filters | `[{"at": "config/routes.rb:68", "has": "controller: 'submissions_dashboard'"}]` | GET /submissions, GET /submissions/archived, GET /submissions_filters/:name |  |  |  |  |  |  |
| Submission page | schermata |  | Web app | Browser | The page of one submission: the document with the filled values, the recipients and their status, the event log, the download and the resend of the invitation. | app/controllers/submissions_controller.rb, app/views/submissions/show.html.erb, app/controllers/submission_events_controller.rb, app/controllers/submissions_download_controller.rb, app/controllers/submissions_resend_email_controller.rb, app/controllers/submissions_unarchive_controller.rb, app/controllers/submitters_controller.rb, app/controllers/submitters_send_email_controller.rb, app/controllers/submitters_download_controller.rb, app/views/submission_events, app/views/submitters | `[{"at": "config/routes.rb:69", "has": "resources :submissions, only: %i[show destroy]"}, {"at": "app/controllers/submissions_controller.rb:31", "has": "def show"}]` | GET /submissions/:id, DELETE /submissions/:id, GET /submissions/:submission_id/events, GET /submissions/:submission_id/download, POST /submissions/:submission_id/resend_email, GET /submitters/:id/edit, PATCH /submitters/:id |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | The settings area with its navigation: profile, account, e-mail, storage, notifications, e-signature, personalization, users, API, webhooks, SSO, SMS and MCP. | app/controllers/settings_controller.rb, app/views/settings, app/views/shared/_settings_nav.html.erb | `[{"at": "config/routes.rb:182", "has": "resources :settings, only: %i[index]"}, {"at": "app/views/shared/_settings_nav.html.erb:30", "has": "settings_profile_index_path"}]` | GET /settings |  |  |  |  |  |  |
| Console redirect | servizio o API |  | Web app |  | The routes /console_redirect, /upgrade and /manage: they sign a one-minute token for the user and redirect the browser to the DocuSeal Console. | app/controllers/console_redirect_controller.rb, lib/json_web_token.rb | `[{"at": "config/routes.rb:77", "has": "resources :console_redirect, only: %i[index]"}]` | GET /console_redirect, GET /upgrade, GET /manage |  |  |  |  |  |  |
| Access control | autenticazione |  | Web app |  | Devise sessions with two-factor authentication and the CanCanCan abilities that every controller checks. | lib/ability.rb, lib/abilities, config/initializers/devise.rb | `[{"at": "app/controllers/application_controller.rb:9", "has": "check_authorization unless: :devise_controller?"}, {"at": "app/models/user.rb:74", "has": "devise :two_factor_authenticatable"}]` |  |  |  |  |  |  |  |
| Error pages | schermata |  | Web app | Browser | The pages shown for a missing page or a server error. | app/controllers/errors_controller.rb, app/views/errors | `[{"at": "config/application.rb:48", "has": "ErrorsController.action(:show)"}]` |  |  |  |  |  |  |  |
| Profile settings | schermata |  | Settings | Browser | The user's own data: name and e-mail, password, saved signature and initials, two-factor authentication. | app/controllers/profile_controller.rb, app/controllers/mfa_setup_controller.rb, app/controllers/user_signatures_controller.rb, app/controllers/user_initials_controller.rb, app/views/profile, app/views/mfa_setup, app/views/user_signatures, app/views/user_initials | `[{"at": "config/routes.rb:214", "has": "resources :profile, only: %i[index]"}, {"at": "config/routes.rb:52", "has": "resource :mfa_setup"}]` | GET /settings/profile, PATCH /settings/profile/update_contact, PATCH /settings/profile/update_password, GET /mfa_setup, POST /mfa_setup, DELETE /mfa_setup |  |  |  |  |  |  |
| Account settings | schermata |  | Settings | Browser | The account's name, time zone, language and app URL, the switches of the account preferences, the search index and the deletion of the account. | app/controllers/accounts_controller.rb, app/controllers/account_configs_controller.rb, app/controllers/search_entries_reindex_controller.rb, app/controllers/testing_accounts_controller.rb, app/views/accounts | `[{"at": "config/routes.rb:213", "has": "resource :account, only: %i[show update destroy]"}]` | GET /settings/account, PATCH /settings/account, DELETE /settings/account, POST /account_configs, POST /settings/search_entries_reindex |  |  |  |  |  |  |
| Email settings | schermata |  | Settings | Browser | The SMTP server the account sends its e-mails through. | app/controllers/email_smtp_settings_controller.rb, app/views/email_smtp_settings | `[{"at": "config/routes.rb:195", "has": "controller: 'email_smtp_settings'"}]` | GET /settings/email, POST /settings/email, DELETE /settings/email/:id |  |  |  |  |  |  |
| Storage settings | schermata |  | Settings | Browser | The choice of where the documents are stored: the local disk, AWS S3, Google Cloud Storage or Azure. | app/controllers/storage_settings_controller.rb, app/views/storage_settings, lib/load_active_storage_configs.rb, config/storage.yml | `[{"at": "config/routes.rb:186", "has": "controller: 'storage_settings'"}]` | GET /settings/storage, POST /settings/storage |  |  |  |  |  |  |
| Notifications settings | schermata |  | Settings | Browser | Which e-mails the user and the account receive and send (completed, declined, BCC, reminders). | app/controllers/notifications_settings_controller.rb, app/controllers/user_configs_controller.rb, app/views/notifications_settings | `[{"at": "config/routes.rb:197", "has": "controller: 'notifications_settings'"}]` | GET /settings/notifications, POST /settings/notifications, POST /user_configs |  |  |  |  |  |  |
| E-signature settings | schermata |  | Settings | Browser | The signing certificates of the account, the timestamp server, the signing preferences and the check of a signed PDF. | app/controllers/esign_settings_controller.rb, app/controllers/verify_pdf_signature_controller.rb, app/controllers/timestamp_server_controller.rb, app/views/esign_settings, app/views/verify_pdf_signature | `[{"at": "config/routes.rb:198", "has": "controller: 'esign_settings'"}, {"at": "app/views/esign_settings/show.html.erb:14", "has": "verify_pdf_signature_index_path"}]` | GET /settings/esign, POST /settings/esign, PATCH /settings/esign, DELETE /settings/esign, POST /verify_pdf_signature, POST /timestamp_server |  |  |  |  |  |  |
| Personalization settings | schermata |  | Settings | Browser | The texts of the e-mails, the logo and the messages of the signing form. | app/controllers/personalization_settings_controller.rb, app/views/personalization_settings | `[{"at": "config/routes.rb:204", "has": "controller: 'personalization_settings'"}]` | GET /settings/personalization, POST /settings/personalization |  |  |  |  |  |  |
| Users settings | schermata |  | Settings | Browser | The users of the account: list, invitation, edit, archive and the reset of a password. | app/controllers/users_controller.rb, app/controllers/users_send_reset_password_controller.rb, app/views/users | `[{"at": "config/routes.rb:199", "has": "resources :users, only: %i[index]"}, {"at": "config/routes.rb:62", "has": "resources :users, only: %i[new create edit update destroy]"}]` | GET /settings/users, GET /users/new, POST /users, GET /users/:id/edit, PATCH /users/:id, DELETE /users/:id |  |  |  |  |  |  |
| API settings | schermata |  | Settings | Browser | The API key of the user: reveal, rotate, and the testing mode. | app/controllers/api_settings_controller.rb, app/controllers/reveal_access_token_controller.rb, app/controllers/testing_api_settings_controller.rb, app/views/api_settings, app/views/reveal_access_token, app/views/testing_api_settings | `[{"at": "config/routes.rb:192", "has": "controller: 'api_settings'"}]` | GET /settings/api, POST /settings/api, GET /settings/reveal_access_token, POST /settings/reveal_access_token, GET /testing_api_settings |  |  |  |  |  |  |
| Webhooks settings | schermata |  | Settings | Browser | The webhook URLs of the account with their events, secret and signature key, the log of the delivered events and the test and resend buttons. | app/controllers/webhook_settings_controller.rb, app/controllers/webhook_events_controller.rb, app/controllers/webhook_secret_controller.rb, app/controllers/webhook_hmac_controller.rb, app/controllers/webhook_preferences_controller.rb, app/views/webhook_settings, app/views/webhook_events, app/views/webhook_secret, app/views/webhook_hmac | `[{"at": "config/routes.rb:205", "has": "controller: 'webhook_settings'"}]` | GET /settings/webhooks, POST /settings/webhooks, GET /settings/webhooks/:id, PATCH /settings/webhooks/:id, DELETE /settings/webhooks/:id, POST /settings/webhooks/:webhook_id/resend, GET /settings/webhooks/:webhook_id/events/:id |  |  |  |  |  |  |
| SSO settings | schermata |  | Settings | Browser | The page of single sign-on; in this repository it only presents the feature. | app/controllers/sso_settings_controller.rb, app/views/sso_settings | `[{"at": "config/routes.rb:196", "has": "controller: 'sso_settings'"}]` | GET /settings/sso |  |  |  |  |  |  |
| SMS settings | schermata |  | Settings | Browser | The page of the SMS gateway; in this repository it only presents the feature. | app/controllers/sms_settings_controller.rb, app/views/sms_settings | `[{"at": "config/routes.rb:188", "has": "controller: 'sms_settings'"}]` | GET /settings/sms |  |  |  |  |  |  |
| MCP settings | schermata |  | Settings | Browser | The switch that enables the MCP endpoint for the account and the tokens of the AI assistants. | app/controllers/mcp_settings_controller.rb, app/views/mcp_settings | `[{"at": "config/routes.rb:189", "has": "controller: 'mcp_settings'"}]` | GET /settings/mcp, GET /settings/mcp/new, POST /settings/mcp, DELETE /settings/mcp/:id |  |  |  |  |  |  |
| Share link start page | schermata |  | Public signing pages | Browser | The page of a template's shared link (/d/:slug): the visitor gives name and e-mail, passes the e-mail code when asked, and becomes a recipient of a new submission; a signed-in user who signs a template alone enters through its self-start route, which checks the session. | app/controllers/start_form_controller.rb, app/controllers/start_form_resubmit_controller.rb, app/controllers/start_form_self_controller.rb, app/controllers/start_form_email_2fa_send_controller.rb, app/views/start_form, lib/submitters/start_form.rb | `[{"at": "config/routes.rb:134", "has": "resources :start_form, only: %i[show update], path: 'd'"}]` | GET /d/:slug, PATCH /d/:slug, PUT /d/:slug, GET /d/:start_form_slug/completed, PATCH /resubmit_form, PUT /resubmit_form, PATCH /start_form_self/:id, PUT /start_form_self/:id, POST /start_form_email_2fa_send |  |  |  |  |  |  |
| Signing form | schermata |  | Public signing pages | Browser | The form a recipient fills and signs (/s/:slug): the Vue form over the document pages, with upload of signatures and files, decline, delegate and the completed page. | app/controllers/submit_form_controller.rb, app/controllers/submit_form_upload_controller.rb, app/controllers/submit_form_view_controller.rb, app/controllers/submit_form_decline_controller.rb, app/controllers/submit_form_delegate_controller.rb, app/controllers/submit_form_invite_controller.rb, app/controllers/submit_form_values_controller.rb, app/controllers/submit_form_download_controller.rb, app/controllers/submit_form_completed_download_controller.rb, app/controllers/submit_form_metadata_controller.rb, app/controllers/submit_form_click_email_controller.rb, app/controllers/submit_form_prefill_attachments_controller.rb, app/controllers/submit_form_email_2fas_controller.rb, app/controllers/send_submission_email_controller.rb, app/views/submit_form, app/javascript/form.js, app/javascript/submission_form, lib/submitters/submit_values.rb, lib/submitters/authorized_for_form.rb | `[{"at": "app/views/submit_form/_submission_form.html.erb:5", "has": "<submission-form"}, {"at": "app/javascript/form.js:29", "has": "createApp(Form"}]` | GET /s/:slug, PATCH /s/:slug, PUT /s/:slug, POST /s/:submit_form_slug/upload, POST /s/:submit_form_slug/view, POST /s/:submit_form_slug/decline, POST /s/:submit_form_slug/delegate, GET /s/:submit_form_slug/completed, GET /s/:submit_form_slug/delegated, GET /success, POST /s/:submit_form_slug/invite, GET /s/:submit_form_slug/values, GET /s/:submit_form_slug/metadata, POST /s/:submit_form_slug/click_email, POST /s/:submit_form_slug/prefill_attachments, GET /s/:submit_form_slug/documents, GET /s/:submit_form_slug/download, POST /submit_form_email_2fa, PATCH /submit_form_email_2fa, PUT /submit_form_email_2fa, POST /send_submission_email |  |  |  |  |  |  |
| Draw signature page | schermata |  | Public signing pages | Browser | The page opened on a phone (/p/:slug) to draw the signature for a form that is open on another device. | app/controllers/submit_form_draw_signature_controller.rb, app/views/submit_form_draw_signature, app/javascript/draw.js | `[{"at": "config/routes.rb:164", "has": "resources :submit_form_draw_signature, only: %i[show], path: 'p'"}, {"at": "app/javascript/draw.js:5", "has": "draw-signature"}]` | GET /p/:slug |  |  |  |  |  |  |
| Submission preview | schermata |  | Public signing pages | Browser | The read-only page of a submission reached by its slug (/e/:slug), with the download of the documents. | app/controllers/submissions_preview_controller.rb, app/controllers/submissions_preview_download_controller.rb, app/views/submissions_preview | `[{"at": "config/routes.rb:166", "has": "resources :submissions_preview, only: %i[show], path: 'e'"}]` | GET /e/:slug, GET /e/:submissions_preview_slug/completed, GET /e/:submissions_preview_slug/download |  |  |  |  |  |  |
| API token authentication | autenticazione |  | API |  | The check of the X-Auth-Token header against the hash of the user's access token, common to every API controller. | app/controllers/api/api_base_controller.rb | `[{"at": "app/controllers/api/api_base_controller.rb:93", "has": "User.joins(:access_token).active.find_by(access_token: { sha256: })"}]` |  |  |  |  |  |  |  |
| Templates API | servizio o API |  | API |  | List, read, update, archive and clone templates. | app/controllers/api/templates_controller.rb, app/controllers/api/templates_clone_controller.rb, lib/templates/serialize_for_api.rb | `[{"at": "config/routes.rb:37", "has": "resources :templates, only: %i[update show index destroy]"}]` | GET /api/templates, GET /api/templates/:id, PATCH /api/templates/:id, PUT /api/templates/:id, DELETE /api/templates/:id, POST /api/templates/:template_id/clone |  |  |  |  |  |  |
| Submissions API | servizio o API |  | API |  | Create submissions (signature requests) from a template, list, read, update and archive them, and list their documents. | app/controllers/api/submissions_controller.rb, app/controllers/api/submission_documents_controller.rb, lib/submissions/serialize_for_api.rb | `[{"at": "config/routes.rb:30", "has": "resources :submissions, only: %i[index show create update destroy]"}]` | GET /api/submissions, GET /api/submissions/:id, POST /api/submissions, PATCH /api/submissions/:id, PUT /api/submissions/:id, DELETE /api/submissions/:id, GET /api/submissions/:submission_id/documents, POST /api/submissions/init, POST /api/submissions/emails, GET /api/templates/:template_id/submissions, POST /api/templates/:template_id/submissions |  |  |  |  |  |  |
| Submitters API | servizio o API |  | API |  | List, read and update the recipients of the submissions, including completing a form by API. | app/controllers/api/submitters_controller.rb, lib/submitters/serialize_for_api.rb | `[{"at": "config/routes.rb:29", "has": "resources :submitters, only: %i[index show update]"}]` | GET /api/submitters, GET /api/submitters/:id, PATCH /api/submitters/:id, PUT /api/submitters/:id |  |  |  |  |  |  |
| Tools API | servizio o API |  | API |  | Merge PDF files and verify the signatures of a PDF. | app/controllers/api/tools_controller.rb | `[{"at": "config/routes.rb:42", "has": "post :merge, on: :collection"}]` | POST /api/tools/merge, POST /api/tools/verify |  |  |  |  |  |  |
| Events API | servizio o API |  | API |  | The lists of form and submission events, by type, for clients that poll instead of receiving webhooks. | app/controllers/api/form_events_controller.rb, app/controllers/api/submission_events_controller.rb | `[{"at": "config/routes.rb:46", "has": "resources :form_events, only: %i[index], path: 'form/:type'"}]` | GET /api/events/form/:type, GET /api/events/submission/:type |  |  |  |  |  |  |
| User API | servizio o API |  | API |  | The user the token belongs to. | app/controllers/api/users_controller.rb | `[{"at": "config/routes.rb:27", "has": "resource :user, only: %i[show]"}]` | GET /api/user |  |  |  |  |  |  |
| Form view tracking API | servizio o API |  | API |  | The route an embedded signing form calls to record that the form was viewed. | app/controllers/api/submitter_form_views_controller.rb | `[{"at": "config/routes.rb:28", "has": "resources :submitter_form_views, only: %i[create]"}]` | POST /api/submitter_form_views |  |  |  |  |  |  |
| File proxy | servizio o API |  | API |  | The routes that serve a stored file or a page preview from a signed id, whatever the storage service. | app/controllers/api/active_storage_blobs_proxy_controller.rb, app/controllers/preview_document_page_controller.rb, config/initializers/active_storage.rb | `[{"at": "config/routes.rb:123", "has": "path: '/file/:signed_uuid/*filename'"}]` | GET /file/:signed_uuid/*filename, GET /blobs_proxy/:signed_uuid/*filename, GET /preview/:signed_key/:id, GET /disk/:encoded_key/*filename |  |  |  |  |  |  |
| Embedding script endpoint | servizio o API |  | API |  | The route /js/:filename: in this edition it answers a placeholder script that defines docuseal-builder and docuseal-form with an upgrade notice. | app/controllers/embed_scripts_controller.rb | `[{"at": "config/routes.rb:225", "has": "get '/js/:filename', to: 'embed_scripts#show'"}]` | GET /js/:filename |  |  |  |  |  |  |
| MCP token authentication | autenticazione |  | MCP server |  | The check of the Bearer token against the hash of an MCP token, and of the account switch that enables MCP. | app/controllers/mcp/mcp_base_controller.rb | `[{"at": "app/controllers/mcp/mcp_base_controller.rb:78", "has": "User.joins(:mcp_tokens).active.find_by"}]` |  |  |  |  |  |  |  |
| MCP tools | funzionalità |  | MCP server |  | The five tools an assistant can call: search templates, load a template, create a template, send documents, search documents. | app/controllers/mcp/search_templates_controller.rb, app/controllers/mcp/load_template_controller.rb, app/controllers/mcp/create_template_controller.rb, app/controllers/mcp/send_documents_controller.rb, app/controllers/mcp/search_documents_controller.rb, app/controllers/mcp/protocol_controller.rb | `[{"at": "app/controllers/mcp_controller.rb:8", "has": "'send_documents' => Mcp::SendDocumentsController"}]` |  |  |  |  |  |  |  |
| Submitter completion job | coda |  | Background jobs |  | The job that runs when a recipient completes the form: it generates the signed documents and the audit trail, records the completion, sends the e-mails and queues the webhooks. | app/jobs/process_submitter_completion_job.rb | `[{"at": "app/jobs/process_submitter_completion_job.rb:3", "has": "class ProcessSubmitterCompletionJob"}]` |  |  |  |  |  |  |  |
| Submission expiration job | coda |  | Background jobs |  | The job queued for the expiry time of a submission: when the submission is still open it queues the submission.expired webhooks. | app/jobs/process_submission_expired_job.rb | `[{"at": "app/jobs/process_submission_expired_job.rb:3", "has": "class ProcessSubmissionExpiredJob"}]` |  |  |  |  |  |  |  |
| Webhook delivery jobs | coda |  | Background jobs |  | The jobs of the webhooks queue: one per event type, each posts the event to a webhook URL and retries with a growing delay. | app/jobs/send_form_completed_webhook_request_job.rb, app/jobs/send_form_declined_webhook_request_job.rb, app/jobs/send_form_started_webhook_request_job.rb, app/jobs/send_form_viewed_webhook_request_job.rb, app/jobs/send_submission_archived_webhook_request_job.rb, app/jobs/send_submission_completed_webhook_request_job.rb, app/jobs/send_submission_created_webhook_request_job.rb, app/jobs/send_submission_expired_webhook_request_job.rb, app/jobs/send_template_archived_webhook_request_job.rb, app/jobs/send_template_created_webhook_request_job.rb, app/jobs/send_template_updated_webhook_request_job.rb, app/jobs/send_test_webhook_request_job.rb, lib/send_webhook_request.rb, lib/webhook_urls.rb, lib/webhook_urls | `[{"at": "lib/webhook_urls.rb:4", "has": "EVENT_TYPE_TO_JOB_CLASS"}, {"at": "app/jobs/send_form_completed_webhook_request_job.rb:6", "has": "sidekiq_options queue: :webhooks"}]` |  |  |  |  |  |  |  |
| Invitation e-mail job | coda |  | Background jobs |  | The job that sends a recipient the invitation to sign or to view and records the send_email event. | app/jobs/send_submitter_invitation_email_job.rb | `[{"at": "app/jobs/send_submitter_invitation_email_job.rb:3", "has": "class SendSubmitterInvitationEmailJob"}]` |  |  |  |  |  |  |  |
| Verification e-mail job | coda |  | Background jobs |  | The job that sends a recipient the one-time code that protects the signing form. | app/jobs/send_submitter_verification_email_job.rb | `[{"at": "app/jobs/send_submitter_verification_email_job.rb:11", "has": "SubmitterMailer.otp_verification_email"}]` |  |  |  |  |  |  |  |
| Confirmation instructions job | coda |  | Background jobs |  | The job that sends a user the e-mail that confirms a changed address. | app/jobs/send_confirmation_instructions_job.rb | `[{"at": "app/jobs/send_confirmation_instructions_job.rb:9", "has": "user.send_confirmation_instructions"}]` |  |  |  |  |  |  |  |
| Search reindex jobs | coda |  | Background jobs |  | The jobs that rebuild the full-text search entry of a template, a submission or a recipient, one record or all. | app/jobs/reindex_search_entry_job.rb, app/jobs/reindex_all_search_entries_job.rb, lib/search_entries.rb | `[{"at": "app/jobs/reindex_search_entry_job.rb:9", "has": "SearchEntries.reindex_record"}]` |  |  |  |  |  |  |  |
| Template document processing | funzionalità |  | Document processing |  | Turns an uploaded PDF, image, Word document or ZIP archive into the documents of a template: converts a Word file to PDF, stores the file, reads the form fields and renders the page previews. | lib/templates/create_attachments.rb, lib/templates/process_document.rb, lib/templates/find_pdfium_acro_fields.rb, lib/templates/build_pdfium_annotations.rb, lib/templates/build_image_page_pdf.rb, lib/templates/modify_documents.rb, lib/templates/create_document_crop.rb, lib/templates/replace_attachments.rb, lib/templates/clone_attachments.rb, lib/pdfium.rb | `[{"at": "lib/templates/create_attachments.rb:28", "has": "def call(template, params, extract_fields: false"}]` |  |  |  |  |  |  |  |
| Field detection | funzionalità |  | Document processing |  | Finds the fields of a document page with an ONNX model and the text of the page. | lib/templates/detect_fields.rb, lib/templates/image_to_fields.rb | `[{"at": "lib/templates/image_to_fields.rb:522", "has": "OnnxRuntime::Model.new"}]` |  |  |  |  |  |  |  |
| Signed document generation | funzionalità |  | Document processing |  | Fills the values into the PDFs, signs them with the account's certificate and an optional timestamp, and builds the audit trail and the combined document. | lib/submissions/generate_result_attachments.rb, lib/submissions/generate_audit_trail.rb, lib/submissions/generate_combined_attachment.rb, lib/submissions/generate_preview_attachments.rb, lib/submissions/ensure_result_generated.rb, lib/submissions/ensure_audit_generated.rb, lib/submissions/ensure_combined_generated.rb, lib/submissions/timestamp_handler.rb | `[{"at": "lib/submissions/generate_result_attachments.rb:788", "has": "pdf.sign(io"}]` |  |  |  |  |  |  |  |
| PDF signature verification | funzionalità |  | Document processing |  | Reads the signatures of a PDF and says whether each is valid and made with a trusted certificate. | lib/verify_pdf_signature.rb | `[{"at": "lib/verify_pdf_signature.rb:12", "has": "def call(io, trusted_certs)"}]` |  |  |  |  |  |  |  |
| Signing certificates | funzionalità |  | Document processing |  | Generates the root, intermediate and signing certificates of an installation and loads the certificate used to sign. | lib/generate_certificate.rb | `[{"at": "lib/generate_certificate.rb:10", "has": "def call(name = Docuseal.product_name)"}]` |  |  |  |  |  |  |  |
| CI workflow | altro |  | Build and release pipeline |  | The workflow that runs on every push: RuboCop, erb_lint, ESLint, Brakeman and the RSpec suite against a Postgres service. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:3", "has": "on: [push]"}]` |  |  |  |  |  |  |  |
| Docker image release | altro |  | Build and release pipeline |  | The workflow that builds the multi-platform image from the Dockerfile on a version tag and pushes it to Docker Hub. | .github/workflows/docker.yml, Dockerfile | `[{"at": ".github/workflows/docker.yml:44", "has": "docker/build-push-action"}]` |  |  |  |  |  |  |  |
| Compose deployment | altro |  | Build and release pipeline |  | The compose file of a self-hosted installation: the published image, a Postgres and a Caddy reverse proxy. | docker-compose.yml | `[{"at": "docker-compose.yml:6", "has": "image: docuseal/docuseal:latest"}]` |  |  |  |  |  |  |  |
| Account | entità |  | Database | Database | A tenant: the organisation that owns users, templates and submissions. | app/models/account.rb, store:database/accounts | `[{"at": "app/models/account.rb:21", "has": "class Account < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | A person who signs in to an account, with password, role and two-factor secret. | app/models/user.rb, store:database/users | `[{"at": "app/models/user.rb:49", "has": "class User < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Access token | entità |  | Database | Database | The API key of a user, kept encrypted with its SHA-256 hash. | app/models/access_token.rb, store:database/access_tokens | `[{"at": "app/models/access_token.rb:23", "has": "class AccessToken < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| MCP token | entità |  | Database | Database | A token an AI assistant uses to call the MCP endpoint for a user. | app/models/mcp_token.rb, store:database/mcp_tokens | `[{"at": "app/models/mcp_token.rb:25", "has": "class McpToken < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Account config | entità |  | Database | Database | A preference of an account by key: e-mail texts, form options, signing and download rules. | app/models/account_config.rb, store:database/account_configs | `[{"at": "app/models/account_config.rb:23", "has": "class AccountConfig < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Encrypted config | entità |  | Database | Database | An encrypted setting of an account: the storage service, the SMTP server, the signing certificates, the timestamp server, the app URL. | app/models/encrypted_config.rb, store:database/encrypted_configs | `[{"at": "app/models/encrypted_config.rb:23", "has": "class EncryptedConfig < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| User config | entità |  | Database | Database | A preference of a user by key: saved signature and initials, e-mail notifications, the app tour. | app/models/user_config.rb, store:database/user_configs | `[{"at": "app/models/user_config.rb:23", "has": "class UserConfig < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Encrypted user config | entità |  | Database | Database | An encrypted setting of a user. | app/models/encrypted_user_config.rb, store:database/encrypted_user_configs | `[{"at": "app/models/encrypted_user_config.rb:23", "has": "class EncryptedUserConfig < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Account access | entità |  | Database | Database | The link that lets a user enter an account. | app/models/account_access.rb, store:database/account_accesses | `[{"at": "app/models/account_access.rb:21", "has": "class AccountAccess < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Account linked account | entità |  | Database | Database | The link between an account and another account of a given type, such as its testing account. | app/models/account_linked_account.rb, store:database/account_linked_accounts | `[{"at": "app/models/account_linked_account.rb:25", "has": "class AccountLinkedAccount < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Template | entità |  | Database | Database | A reusable document form: its documents, parties (submitters), fields and preferences. | app/models/template.rb, store:database/templates | `[{"at": "app/models/template.rb:41", "has": "class Template < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Template folder | entità |  | Database | Database | A folder that groups templates. | app/models/template_folder.rb, store:database/template_folders | `[{"at": "app/models/template_folder.rb:28", "has": "class TemplateFolder < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Template version | entità |  | Database | Database | A saved revision of a template's data, with its author. | app/models/template_version.rb, store:database/template_versions | `[{"at": "app/models/template_version.rb:28", "has": "class TemplateVersion < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Template access | entità |  | Database | Database | The permission of a user on a template. | app/models/template_access.rb, store:database/template_accesses | `[{"at": "app/models/template_access.rb:21", "has": "class TemplateAccess < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Template sharing | entità |  | Database | Database | The sharing of a template with another account, or with all. | app/models/template_sharing.rb, store:database/template_sharings | `[{"at": "app/models/template_sharing.rb:23", "has": "class TemplateSharing < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Dynamic document | entità |  | Database | Database | A document of a template written as text with variables, from which a PDF is generated. | app/models/dynamic_document.rb, store:database/dynamic_documents | `[{"at": "app/models/dynamic_document.rb:24", "has": "class DynamicDocument < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Dynamic document version | entità |  | Database | Database | A generated version of a dynamic document, with its field areas and the attached PDF. | app/models/dynamic_document_version.rb, store:database/dynamic_document_versions | `[{"at": "app/models/dynamic_document_version.rb:22", "has": "class DynamicDocumentVersion < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Document metadata | entità |  | Database | Database | The text runs read from a document, kept per account. | app/models/document_metadata.rb, store:database/document_metadata | `[{"at": "app/models/document_metadata.rb:21", "has": "class DocumentMetadata < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Submission | entità |  | Database | Database | One sending of a template for signature, with its copy of the template's fields and its recipients. | app/models/submission.rb, store:database/submissions | `[{"at": "app/models/submission.rb:44", "has": "class Submission < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Submitter | entità |  | Database | Database | A recipient of a submission: the party who fills and signs, with the values given and the status. | app/models/submitter.rb, store:database/submitters | `[{"at": "app/models/submitter.rb:44", "has": "class Submitter < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Submitter version | entità |  | Database | Database | An earlier state of a recipient, kept when the form is delegated to another person. | app/models/submitter_version.rb, store:database/submitter_versions | `[{"at": "app/models/submitter_version.rb:25", "has": "class SubmitterVersion < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Submission event | entità |  | Database | Database | An entry of the audit log of a submission: sent, opened, viewed, started, completed, declined, with IP and user agent. | app/models/submission_event.rb, store:database/submission_events | `[{"at": "app/models/submission_event.rb:31", "has": "class SubmissionEvent < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Completed submitter | entità |  | Database | Database | The record of a completed signing, kept for counting: source, SMS count and verification method. | app/models/completed_submitter.rb, store:database/completed_submitters | `[{"at": "app/models/completed_submitter.rb:27", "has": "class CompletedSubmitter < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Completed document | entità |  | Database | Database | The SHA-256 of a signed document, by which a file is later recognised as signed here. | app/models/completed_document.rb, store:database/completed_documents | `[{"at": "app/models/completed_document.rb:18", "has": "class CompletedDocument < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Document generation event | entità |  | Database | Database | A start, retry, completion or failure of the generation of a recipient's documents. | app/models/document_generation_event.rb, store:database/document_generation_events | `[{"at": "app/models/document_generation_event.rb:22", "has": "class DocumentGenerationEvent < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Lock event | entità |  | Database | Database | A row used as a lock by key, so that the result documents and the audit trail are generated once. | app/models/lock_event.rb, store:database/lock_events | `[{"at": "app/models/lock_event.rb:18", "has": "class LockEvent < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| OTP challenge | entità |  | Database | Database | A one-time code issued to verify an e-mail before a form. | app/models/otp_challenge.rb, store:database/otp_challenges | `[{"at": "app/models/otp_challenge.rb:20", "has": "class OtpChallenge < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Email message | entità |  | Database | Database | A custom subject and body written by a user for a signature request. | app/models/email_message.rb, store:database/email_messages | `[{"at": "app/models/email_message.rb:28", "has": "class EmailMessage < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Email message asset | entità |  | Database | Database | A piece of data embedded in an e-mail message, kept once by its SHA-1. | app/models/email_message_asset.rb, store:database/email_message_assets | `[{"at": "app/models/email_message_asset.rb:22", "has": "class EmailMessageAsset < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Email event | entità |  | Database | Database | An event of an e-mail sent to a recipient or a user: sent, bounced, complained. | app/models/email_event.rb, store:database/email_events | `[{"at": "app/models/email_event.rb:31", "has": "class EmailEvent < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Search entry | entità |  | Database | Database | The full-text index row of a template, a submission or a recipient. | app/models/search_entry.rb, store:database/search_entries | `[{"at": "app/models/search_entry.rb:26", "has": "class SearchEntry < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Webhook URL | entità |  | Database | Database | An address of the customer that receives events, with the event types, the secret header and the signing key. | app/models/webhook_url.rb, store:database/webhook_urls | `[{"at": "app/models/webhook_url.rb:26", "has": "class WebhookUrl < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Webhook event | entità |  | Database | Database | One event to deliver to a webhook URL, with its status. | app/models/webhook_event.rb, store:database/webhook_events | `[{"at": "app/models/webhook_event.rb:24", "has": "class WebhookEvent < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Webhook attempt | entità |  | Database | Database | One delivery attempt of a webhook event, with the response status. | app/models/webhook_attempt.rb, store:database/webhook_attempts | `[{"at": "app/models/webhook_attempt.rb:19", "has": "class WebhookAttempt < ApplicationRecord"}]` |  |  |  |  |  |  |  |
| Document file | entità |  | Database | Database, Attachments folder, AWS S3, Cloud Storage (Google), Azure Blob Storage | A stored file: a template document, a page preview, a signature image, an uploaded attachment, a signed PDF or an audit trail. Its row is an Active Storage blob, its bytes are on the configured storage service. | config/initializers/active_storage.rb, config/storage.yml, store:database/active_storage_blobs, store:database/active_storage_attachments | `[{"at": "db/schema.rb:81", "has": "create_table \"active_storage_blobs\""}, {"at": "lib/templates/create_attachments.rb:78", "has": "ActiveStorage::Blob.create_and_upload!"}]` |  |  |  |  |  |  |  |
| Account user | attore | external |  |  | A person who signs in to an account and works with templates, submissions and settings; in this edition every user is an administrator of the account. |  | `[{"at": "app/models/user.rb:51", "has": "ADMIN_ROLE = 'admin'"}]` |  | app/views/devise/sessions/new.html.erb:5, app/models/user.rb:51 |  |  |  |  |  |
| Signer | attore | external |  |  | A recipient of a document: fills and signs the form from a link, without an account. |  | `[{"at": "app/controllers/submit_form_controller.rb:149", "has": "Submitter.find_by(slug:"}]` |  | app/controllers/submit_form_controller.rb:7, app/models/submitter.rb:44 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and runs the webpack bundles. |  | `[{"at": "package.json:80", "has": "browserslist"}]` |  | package.json:80, app/views/layouts/application.html.erb:14 |  |  |  |  |  |
| Mobile app | applicazione | unseen |  |  | The native shell that opens the web app on a phone. |  | `[{"at": "app/controllers/application_controller.rb:83", "has": "Hotwire Native"}, {"at": "lib/docuseal.rb:15", "has": "GOOGLE_PLAY_URL"}]` |  | lib/docuseal.rb:14, app/javascript/native.js:49 | The Hotwire Native iOS and Android apps published in the App Store and on Google Play; their code is not in this repository, which only detects their user agent and talks to their bridge. |  |  |  |  |
| Pro and cloud extensions | altro | unseen |  |  | The routes, jobs and settings of the paid and cloud editions. |  | `[{"at": "config/routes.rb:227", "has": "ActiveSupport.run_load_hooks(:routes, self)"}, {"at": "app/javascript/submission_form/verification_step.vue:208", "has": "/identity_verification"}]` |  | config/routes.rb:132, config/routes.rb:227, config/application.rb:63, lib/puma/plugin/sidekiq_embed.rb:49 | Not in this repository: code of the paid and multitenant editions that adds itself through the load hooks multitenant_routes, routes, application_config, sidekiq_config and rails_specs; the front end already calls its routes (SMS and phone verification, payments, KBA, identity verification, dynamic documents). |  |  |  |  |
| Customer application | servizio o API | external |  |  | The software of a customer that calls the API and receives the webhook events. |  | `[{"at": "lib/send_webhook_request.rb:31", "has": "Faraday.post(uri)"}, {"at": "app/controllers/api/api_base_controller.rb:90", "has": "X-Auth-Token"}]` |  | app/controllers/api/api_base_controller.rb:90, lib/send_webhook_request.rb:31, docs/openapi.json |  | piattaforma di integrazione | the customer's own system that requests signatures and follows their progress | REST API calls with an access token, and webhooks it receives |  |
| AI assistant | servizio o API | external |  |  | An MCP client that calls the /mcp endpoint. |  | `[{"at": "app/controllers/mcp/mcp_base_controller.rb:72", "has": "Bearer"}]` |  | app/controllers/mcp_controller.rb:27, app/controllers/mcp/mcp_base_controller.rb:72 |  | piattaforma di integrazione | an assistant that searches templates and sends documents for a user | MCP requests (JSON-RPC over HTTP) with a Bearer token |  |
| Postgres | database | external |  |  | The PostgreSQL server that holds the database by default, also the service of the compose file and of the CI. |  | `[{"at": "docker-compose.yml:16", "has": "image: postgres:18"}, {"at": "config/database.yml:2", "has": "adapter: postgresql"}]` |  | config/database.yml:2, docker-compose.yml:16, .github/workflows/ci.yml:120, Gemfile:29 |  | provider | the default database server | Active Record connection from DATABASE_URL or the DATABASE_* variables | postgresql |
| MySQL | database | external |  |  | A MySQL server chosen by DATABASE_URL. |  | `[{"at": "config/database.yml:36", "has": "'trilogy'"}]` |  | config/database.yml:33, Gemfile:44 |  | provider | an alternative database server | Active Record connection through the trilogy adapter when DATABASE_URL starts with mysql | mysql |
| SQLite | database | external |  |  | The SQLite database file used when no database URL is given. |  | `[{"at": "config/database.yml:27", "has": "db.sqlite3"}]` |  | config/database.yml:26, Gemfile:42 |  | provider | the embedded database of a single-container installation | a file db.sqlite3 in the working directory, when DATABASE_URL is empty in production | sqlite |
| Redis | coda | external |  |  | The Redis that holds the job queues. |  | `[{"at": "lib/puma/plugin/redis_server.rb:56", "has": "exec('redis-server'"}]` |  | lib/puma/plugin/redis_server.rb:56, config/dotenv.rb:108, Dockerfile:56 |  | provider | the store of the Sidekiq queues | a redis-server forked on 127.0.0.1:16379 by a Puma plugin, or the server of REDIS_URL | redis |
| Caddy | gateway | external |  |  | The Caddy reverse proxy of the compose deployment. |  | `[{"at": "docker-compose.yml:31", "has": "caddy reverse-proxy --from $HOST --to app:3000"}]` |  | docker-compose.yml:29 |  | provider | the reverse proxy that issues the TLS certificate of a self-hosted installation | a container of the compose file in front of the app container | caddy |
| AWS S3 | servizio o API | external |  |  | An S3 bucket, or an S3-compatible endpoint, that stores the files. |  | `[{"at": "config/storage.yml:7", "has": "service: S3"}]` |  | config/storage.yml:6, config/environments/production.rb:41, Gemfile:9 |  | provider | a storage of the document files | Active Storage service, from environment variables or from the storage settings | aws.s3 |
| Cloud Storage (Google) | servizio o API | external |  |  | A Google Cloud Storage bucket that stores the files. |  | `[{"at": "config/storage.yml:21", "has": "service: GCS"}]` |  | config/storage.yml:20, config/environments/production.rb:43, Gemfile:22 |  | provider | a storage of the document files | Active Storage service, from environment variables or from the storage settings | gcp.gcs |
| Azure Blob Storage | servizio o API | external |  |  | An Azure container that stores the files. |  | `[{"at": "config/storage.yml:29", "has": "service: AzureBlob"}]` |  | config/storage.yml:28, config/environments/production.rb:45, Gemfile:11 |  | provider | a storage of the document files | Active Storage service, from environment variables or from the storage settings | azure.blobstorage |
| SMTP server | servizio o API | external |  |  | The mail server the e-mails are delivered through. |  | `[{"at": "lib/action_mailer_configs_interceptor.rb:34", "has": "message.delivery_method(:smtp"}, {"at": "config/environments/production.rb:83", "has": "SMTP_ADDRESS"}]` |  | config/environments/production.rb:80, lib/action_mailer_configs_interceptor.rb:34 |  | provider | outgoing e-mail | mail protocol, with the server of the SMTP_* variables or of the e-mail settings |  |
| AWS Secrets Manager | servizio o API | external |  |  | The AWS secret whose lines become environment variables. |  | `[{"at": "config/dotenv.rb:25", "has": "client.get_secret_value(secret_id:)"}]` |  | config/dotenv.rb:18, Gemfile:10 |  | provider | the source of the environment variables at start | one API call at boot, when AWS_SECRET_MANAGER_ID is set | aws.secretsmanager |
| Rollbar | servizio o API | external |  |  | The error tracker that receives the uncaught errors of the pages. |  | `[{"at": "app/javascript/rollbar.js:6", "has": "new Rollbar({"}]` |  | app/javascript/rollbar.js:1, app/views/layouts/application.html.erb:12, package.json:49 |  | provider | error reporting | the Rollbar JavaScript client loaded in the page when ROLLBAR_CLIENT_TOKEN is set | rollbar |
| eID Easy | servizio o API | external |  |  | The identity service the verification step of the form opens. |  | `[{"at": "app/javascript/submission_form/verification_step.vue:155", "has": "@eid-easy/eideasy-widget"}]` |  | app/javascript/submission_form/verification_step.vue:155, package.json:11 |  | provider | identity verification and qualified signature of a signer | its widget loaded in the signing form, and a redirect to id.eideasy.com | eideasy |
| Timestamp authority | servizio o API | external |  |  | The timestamp server (TSA) whose URL comes from TIMESERVER_URL or the e-signature settings. |  | `[{"at": "lib/submissions/timestamp_handler.rb:42", "has": "application/timestamp-query"}]` |  | lib/submissions/timestamp_handler.rb:35, app/controllers/timestamp_server_controller.rb:34, lib/docuseal.rb:40 |  | provider | trusted timestamps of the signatures | RFC 3161 timestamp queries over HTTP to the configured server |  |
| DocuSeal Console | servizio o API | external |  |  | The console of the vendor at console.docuseal.com. |  | `[{"at": "lib/docuseal.rb:24", "has": "https://console.docuseal.com"}]` |  | lib/docuseal.rb:19, app/controllers/console_redirect_controller.rb:23 |  | provider | the vendor's console for plans, on-premises licences and embedding | browser redirect with a short-lived signed token |  |
| DocuSeal website | servizio o API | external |  |  | The vendor's site www.docuseal.com, which receives the newsletter subscription. |  | `[{"at": "lib/docuseal.rb:6", "has": "/newsletters"}]` |  | lib/docuseal.rb:6, app/controllers/newsletters_controller.rb:9 |  | provider | the vendor's newsletter | one HTTP POST with the e-mail address |  |
| Github Actions | servizio o API | external |  |  | The runner of the two workflows. |  | `[{"at": ".github/workflows/ci.yml:8", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml, .github/workflows/docker.yml |  | provider | continuous integration and image release | workflows started by a push or a version tag | github.actions |
| Docker Hub | servizio o API | external |  |  | The registry that holds docuseal/docuseal. |  | `[{"at": ".github/workflows/docker.yml:37", "has": "Login to Docker Hub"}]` |  | .github/workflows/docker.yml:23, docker-compose.yml:6 |  | provider | the registry of the released image | push from the release workflow, pull by the compose file | docker-hub |
| GitHub | servizio o API | external |  |  | The GitHub releases and raw files the Dockerfile and the CI download. |  | `[{"at": "Dockerfile:11", "has": "fields-detection/releases/download"}]` |  | Dockerfile:6, Dockerfile:11, .github/workflows/ci.yml:155 |  | provider | the source of the fonts, the field detection model and the PDFium binaries of the image | downloads at image build and in the CI | github |
| Attachments folder | filesystem | external |  |  | The folder attachments of the working directory, where the Disk service stores the files when no cloud storage is configured. |  | `[{"at": "config/storage.yml:3", "has": "/attachments"}]` |  | config/storage.yml:3 |  |  |  |  |  |
| docuseal.env file | filesystem | external |  |  | The file of the working directory that the server writes at the first production start with a generated secret key, and loads at every start. |  | `[{"at": "config/dotenv.rb:36", "has": "docuseal.env"}]` |  | config/dotenv.rb:36 |  |  |  |  |  |
| Field detection model file | filesystem | external |  |  | The ONNX model tmp/model.onnx that the image downloads at build and the field detection loads. |  | `[{"at": "lib/templates/image_to_fields.rb:17", "has": "tmp/model.onnx"}]` |  | lib/templates/image_to_fields.rb:17, Dockerfile:91 |  |  |  |  |  |
| Page preview cache | filesystem | external |  |  | The files attachment-* of the temporary directory: a copy of a stored document, kept a few minutes while its page previews are rendered, when the storage is not the local disk. |  | `[{"at": "app/controllers/preview_document_page_controller.rb:51", "has": "Dir.tmpdir"}]` |  | app/controllers/preview_document_page_controller.rb:51 |  |  |  |  |  |

## 4. Flows

### Sign-in with password and one-time code

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Sign in, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | the sign-in form (POST /sign_in) |

**Effects**

| node | what |
| --- | --- |
| Sign in | the session of the user, or the step that asks the one-time code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Sign in | e-mail, password and one-time code | attiva | app/views/devise/sessions/new.html.erb:5 | session_path(resource_name) |
| 2 | User | Sign in | user by e-mail and its two-factor flag | legge | app/controllers/sessions_controller.rb:31 | otp_required_for_login: true |

### First account setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Initial setup, Account, User, Signing certificates, Encrypted config, Account config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Initial setup | the setup form shown while no user exists (POST /setup) |

**Effects**

| node | what |
| --- | --- |
| User | the first administrator, signed in |
| Encrypted config | the app URL and the certificates of the installation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Initial setup | name, e-mail, password, company and app URL | attiva | app/views/setup/index.html.erb:6 | url: setup_index_path |
| 2 | Initial setup | Account | the first account | scrive | app/controllers/setup_controller.rb:18 | Account.new(account_params) |
| 3 | Initial setup | User | the first user of the account | scrive | app/controllers/setup_controller.rb:31 | @user.save |
| 4 | Initial setup | Signing certificates | request of a new certificate chain | usa | app/controllers/setup_controller.rb:34 | GenerateCertificate.call |
| 5 | Initial setup | Encrypted config | app URL and signing certificates | scrive | app/controllers/setup_controller.rb:36 | encrypted_configs.create! |
| 6 | Initial setup | Account config | full-text search switch | scrive | app/controllers/setup_controller.rb:37 | account_configs.create!(key: :fulltext_search |

### Newsletter subscription

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Account user, Initial setup, DocuSeal website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Initial setup | the newsletter form shown after the setup (PATCH /newsletter) |

**Effects**

| node | what |
| --- | --- |
| DocuSeal website | the address subscribed to the vendor's newsletter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Initial setup | e-mail address | attiva | app/views/newsletters/show.html.erb:3 | url: newsletter_path |
| 2 | Initial setup | DocuSeal website | e-mail address | chiama | app/controllers/newsletters_controller.rb:9 | Faraday.post(Docuseal::NEWSLETTER_URL |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Password reset, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password reset | the forgot-password form (POST /password) and the new-password form (PUT /password) |

**Effects**

| node | what |
| --- | --- |
| User | the password changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Password reset | e-mail address, then the new password | attiva | app/views/devise/passwords/new.html.erb:8 | password_path(resource_name) |
| 2 | Password reset | User | new password, written by Devise's update | scrive | app/controllers/passwords_controller.rb:20 | super do \|resource\| |

### User invitation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Users settings, User, Mailers, SMTP server, Invitation acceptance |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users settings | the new user form (POST /users) |
| controllo dell'interfaccia | Invitation acceptance | the form opened from the invitation link (PUT /invitation) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the invitation e-mail |
| User | the user created, then confirmed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Users settings | name, e-mail and role of the new user | attiva | app/views/users/_form.html.erb:1 | form_for user |
| 2 | Users settings | User | the new user | scrive | app/controllers/users_controller.rb:61 | @user.save |
| 3 | Users settings | Mailers | invitation e-mail | attiva | app/controllers/users_controller.rb:62 | UserMailer.invitation_email(@user).deliver_later! |
| 4 | Mailers | SMTP server | invitation e-mail | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |
| 5 | Account user | Invitation acceptance | password of the invited user | attiva | app/views/invitations/edit.html.erb:6 | url: invitation_path |
| 6 | Invitation acceptance | User | password and confirmation time | scrive | app/controllers/invitations_controller.rb:6 | resource.confirmed_at \|\|= Time.current |

### Two-factor authentication setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account user, Profile settings, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile settings | the two-factor form (POST /mfa_setup) |

**Effects**

| node | what |
| --- | --- |
| User | two-factor authentication required at sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile settings | one-time code of the authenticator app | attiva | app/views/mfa_setup/_form.html.erb:1 | url: mfa_setup_path |
| 2 | Profile settings | User | two-factor secret and flag | scrive | app/controllers/mfa_setup_controller.rb:20 | otp_required_for_login = true |

### Template creation from an uploaded document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Templates dashboard, Template document processing, Document file, Template, Webhook delivery jobs, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Templates dashboard | the Upload button and the drop zone (POST /templates_upload) |

**Effects**

| node | what |
| --- | --- |
| Template | the new template, opened in the builder |
| Document file | the stored document and previews |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Templates dashboard | document file | attiva | app/views/templates/_upload_button.html.erb:1 | url: templates_upload_path |
| 2 | Templates dashboard | Template document processing | uploaded files | chiama | app/controllers/templates_uploads_controller.rb:19 | Templates::CreateAttachments.call |
| 3 | Template document processing | Document file | the document and its page previews | scrive | lib/templates/create_attachments.rb:78 | ActiveStorage::Blob.create_and_upload! |
| 4 | Templates dashboard | Template | template with its documents and the fields found in them | scrive | app/controllers/templates_uploads_controller.rb:28 | @template.update!(schema:) |
| 5 | Templates dashboard | Webhook delivery jobs | template.created event | attiva | app/controllers/templates_uploads_controller.rb:30 | WebhookUrls.enqueue_events(@template, 'template.created') |
| 6 | Templates dashboard | Search reindex jobs | template to index | attiva | app/controllers/templates_uploads_controller.rb:32 | SearchEntries.enqueue_reindex(@template) |

### Template editing in the builder

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template builder, Template, Template version, Template document processing, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template builder | the autosave and the Save button of the builder (PUT /templates/:id) |

**Effects**

| node | what |
| --- | --- |
| Template | the template saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template builder | fields, parties and documents | attiva | app/views/templates/edit.html.erb:14 | <template-builder |
| 2 | Template builder | Template | name, schema, submitters and fields | scrive | app/controllers/templates_controller.rb:63 | @template.save! |
| 3 | Template builder | Template version | saved revision | scrive | app/controllers/templates_versions_controller.rb:21 | TemplateVersions.find_or_create_for(@template |
| 4 | Template builder | Template document processing | added document | chiama | app/controllers/template_documents_controller.rb:31 | Templates::CreateAttachments.call |
| 5 | Template builder | Webhook delivery jobs | template.updated event | attiva | app/controllers/templates_controller.rb:67 | WebhookUrls.enqueue_events(@template, 'template.updated') |

### Field detection in a template document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template builder, Field detection, Field detection model file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template builder | the detect fields button (POST /templates/:template_id/detect_fields) |

**Effects**

| node | what |
| --- | --- |
| Template builder | the detected fields streamed to the editor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template builder | request to detect the fields | attiva | app/javascript/template_builder/builder.vue:3904 | /detect_fields |
| 2 | Template builder | Field detection | document pages | chiama | app/controllers/templates_detect_fields_controller.rb:32 | Templates::DetectFields.call |
| 3 | Field detection model file | Field detection | ONNX model | legge | lib/templates/image_to_fields.rb:522 | OnnxRuntime::Model.new |

### Signature request to recipients

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Add recipients, Submission, Submitter, Invitation e-mail job, Mailers, SMTP server, Submission event, Webhook delivery jobs, Submission expiration job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add recipients | the Add recipients form (POST /templates/:template_id/submissions) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the invitation e-mail to each recipient |
| Submission | the submissions created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Add recipients | recipients, message and signing order | attiva | app/views/submissions/_detailed_form.html.erb:2 | template_submissions_path(template) |
| 2 | Add recipients | Submission | new submissions of the template | scrive | app/controllers/submissions_controller.rb:118 | Submissions.create_from_submitters |
| 3 | Add recipients | Submitter | the recipients of each submission | scrive | app/controllers/submissions_controller.rb:66 | create_submissions(@template, submissions_params, params) |
| 4 | Add recipients | Webhook delivery jobs | submission.created event | attiva | app/controllers/submissions_controller.rb:71 | WebhookUrls.enqueue_events(submissions, 'submission.created') |
| 5 | Add recipients | Invitation e-mail job | recipients to invite | attiva | app/controllers/submissions_controller.rb:73 | Submissions.send_signature_requests(submissions) |
| 6 | Add recipients | Submission expiration job | expiry time of the submission | attiva | lib/submissions/create_from_submitters.rb:185 | ProcessSubmissionExpiredJob.perform_at |
| 7 | Invitation e-mail job | Mailers | recipient to invite | chiama | app/jobs/send_submitter_invitation_email_job.rb:26 | SubmitterMailer.invitation_email(submitter) |
| 8 | Mailers | SMTP server | invitation e-mail with the signing link | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |
| 9 | Invitation e-mail job | Submission event | send_email event | scrive | app/jobs/send_submitter_invitation_email_job.rb:33 | event_type: 'send_email' |
| 10 | Invitation e-mail job | Submitter | time the invitation was sent | scrive | app/jobs/send_submitter_invitation_email_job.rb:35 | submitter.sent_at \|\|= Time.current |

### Form filling and signing by a recipient

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Signing form, Document file, Submitter, Submission event, Webhook delivery jobs, Search reindex jobs, Submitter completion job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Next and Complete buttons of the form (PUT /s/:slug) |

**Effects**

| node | what |
| --- | --- |
| Submitter | the values saved and, at the last step, the form completed |
| Submitter completion job | the completion job queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | field values and signature | attiva | app/javascript/submission_form/form.vue:1714 | fetch(this.baseUrl + this.submitPath |
| 2 | Signing form | Document file | signature image or uploaded file | scrive | app/controllers/submit_form_upload_controller.rb:34 | Submitters.create_attachment! |
| 3 | Signing form | Submitter | values, opened time and completed time | scrive | lib/submitters/submit_values.rb:66 | submitter.save! |
| 4 | Signing form | Submission event | start_form and complete_form events | scrive | lib/submitters/submit_values.rb:63 | 'complete_form' |
| 5 | Signing form | Webhook delivery jobs | form.started event | attiva | lib/submitters/submit_values.rb:31 | WebhookUrls.enqueue_events(submitter, 'form.started') |
| 6 | Signing form | Search reindex jobs | completed recipient to index | attiva | lib/submitters/submit_values.rb:69 | SearchEntries.enqueue_reindex(submitter) |
| 7 | Signing form | Submitter completion job | completed recipient | attiva | lib/submitters/submit_values.rb:41 | ProcessSubmitterCompletionJob.perform_async |

### Signed documents and audit trail after completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Submitter completion job, Completed submitter, Signed document generation, Lock event, Document file, Timestamp authority, Completed document, Mailers, SMTP server, Webhook delivery jobs, Invitation e-mail job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Submitter completion job | the job queued when a recipient completes the form |

**Effects**

| node | what |
| --- | --- |
| Invitation e-mail job | the next recipients invited |
| Document file | the signed PDFs and the audit trail |
| SMTP server | the completion e-mails |
| Webhook delivery jobs | the completion events queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submitter completion job | Completed submitter | record of the completion | scrive | app/jobs/process_submitter_completion_job.rb:83 | completed_submitter.save! |
| 2 | Submitter completion job | Signed document generation | completed recipient | chiama | app/jobs/process_submitter_completion_job.rb:28 | Submissions::EnsureResultGenerated.call(submitter) |
| 3 | Signed document generation | Lock event | start and completion of the generation | scrive | lib/submissions/ensure_result_generated.rb:29 | LockEvent.create! |
| 4 | Signed document generation | Timestamp authority | digest of the signature | chiama | lib/submissions/timestamp_handler.rb:41 | conn.post(uri.request_uri |
| 5 | Signed document generation | Document file | signed PDFs and audit trail | scrive | lib/submissions/generate_result_attachments.rb:819 | ActiveStorage::Blob.create_and_upload! |
| 6 | Submitter completion job | Completed document | SHA-256 of each signed document | scrive | app/jobs/process_submitter_completion_job.rb:94 | CompletedDocument.find_or_create_by! |
| 7 | Submitter completion job | Mailers | completed and documents-copy e-mails | attiva | app/jobs/process_submitter_completion_job.rb:139 | SubmitterMailer.completed_email(submitter, user).deliver_later! |
| 8 | Mailers | SMTP server | e-mails with the signed documents | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |
| 9 | Submitter completion job | Webhook delivery jobs | form.completed and submission.completed events | attiva | app/jobs/process_submitter_completion_job.rb:105 | SendFormCompletedWebhookRequestJob.perform_async |
| 10 | Submitter completion job | Invitation e-mail job | the next recipients, when the signing order is preserved | attiva | app/jobs/process_submitter_completion_job.rb:220 | Submitters.send_signature_requests(next_submitters) |

### Webhook delivery to the customer's endpoint

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Webhook delivery jobs, Webhook URL, Webhook event, Customer application, Webhook attempt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Webhook delivery jobs | a job of the webhooks queue, queued by WebhookUrls.enqueue_events or by its own retry |

**Effects**

| node | what |
| --- | --- |
| Customer application | the event received |
| Webhook event | the delivery status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook URL | Webhook delivery jobs | address, subscribed events and secret | legge | app/jobs/send_form_completed_webhook_request_job.rb:15 | WebhookUrl.find_by(id: params['webhook_url_id']) |
| 2 | Webhook delivery jobs | Webhook event | the event, pending then success or error | scrive | lib/send_webhook_request.rb:66 | WebhookEvent.create_with( |
| 3 | Webhook delivery jobs | Customer application | signed event payload | chiama | lib/send_webhook_request.rb:31 | Faraday.post(uri) |
| 4 | Webhook delivery jobs | Webhook attempt | response status of the attempt | scrive | lib/send_webhook_request.rb:79 | WebhookAttempt.create!( |

### Submission expiry notice

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Submission expiration job, Submission, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Submission expiration job | the job scheduled with perform_at for the submission's expire_at |

**Effects**

| node | what |
| --- | --- |
| Webhook delivery jobs | the submission.expired events queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submission | Submission expiration job | submission and its state | legge | app/jobs/process_submission_expired_job.rb:7 | Submission.find_by(id: params['submission_id']) |
| 2 | Submission expiration job | Webhook delivery jobs | submission.expired event | attiva | app/jobs/process_submission_expired_job.rb:17 | WebhookUrls.enqueue_events(submission, 'submission.expired') |

### Signature request through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Submissions API, API token authentication, Access token, Submission, Webhook delivery jobs, Invitation e-mail job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Submissions API | POST /api/submissions |

**Effects**

| node | what |
| --- | --- |
| Submission | the submissions created |
| Submissions API | the JSON of the created submitters with their signing links |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Submissions API | template id and submitters | chiama | config/routes.rb:30 | resources :submissions, only: %i[index show create update destroy] |
| 2 | Submissions API | API token authentication | X-Auth-Token header | usa | app/controllers/api/api_base_controller.rb:15 | before_action :authenticate_user! |
| 3 | Access token | API token authentication | hash of the token | legge | app/controllers/api/api_base_controller.rb:93 | User.joins(:access_token) |
| 4 | Submissions API | Submission | new submissions with their recipients | scrive | app/controllers/api/submissions_controller.rb:231 | Submissions.create_from_submitters( |
| 5 | Submissions API | Webhook delivery jobs | submission.created event | attiva | app/controllers/api/submissions_controller.rb:78 | WebhookUrls.enqueue_events(submissions, 'submission.created') |
| 6 | Submissions API | Invitation e-mail job | recipients to invite | attiva | app/controllers/api/submissions_controller.rb:80 | Submissions.send_signature_requests(submissions) |

### Document sending by an AI assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant, MCP server, MCP tools, MCP token authentication, MCP token, Submission, Webhook delivery jobs, Invitation e-mail job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | POST /mcp with method tools/call and the tool send_documents |

**Effects**

| node | what |
| --- | --- |
| Submission | the submission created and its invitations queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | MCP server | tools/call request | chiama | config/routes.rb:223 | match '/mcp', to: 'mcp#call' |
| 2 | MCP server | MCP tools | arguments of the tool | chiama | app/controllers/mcp_controller.rb:31 | tool.dispatch(:call, request, response) |
| 3 | MCP tools | MCP token authentication | Bearer token | usa | app/controllers/mcp/send_documents_controller.rb:4 | class SendDocumentsController < McpBaseController |
| 4 | MCP token | MCP token authentication | hash of the token | legge | app/controllers/mcp/mcp_base_controller.rb:78 | User.joins(:mcp_tokens) |
| 5 | MCP tools | Submission | new submission with its recipients | scrive | app/controllers/mcp/send_documents_controller.rb:101 | Submissions.create_from_submitters( |
| 6 | MCP tools | Webhook delivery jobs | submission.created event | attiva | app/controllers/mcp/send_documents_controller.rb:112 | WebhookUrls.enqueue_events(submissions, 'submission.created') |
| 7 | MCP tools | Invitation e-mail job | recipients to invite | attiva | app/controllers/mcp/send_documents_controller.rb:114 | Submissions.send_signature_requests(submissions) |

### Self-service start from a shared link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Share link start page, Template, Submitter, Webhook delivery jobs, Signing form |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Share link start page | the Start button of the shared link page (PUT /d/:slug) |

**Effects**

| node | what |
| --- | --- |
| Signing form | the form of the new recipient opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Share link start page | name and e-mail | attiva | app/views/start_form/show.html.erb:31 | start_form_path(@template.slug |
| 2 | Template | Share link start page | template by its slug | legge | app/controllers/start_form_controller.rb:147 | Template.find_by!(slug: |
| 3 | Share link start page | Submitter | new recipient with its submission | scrive | app/controllers/start_form_controller.rb:57 | @submitter.save |
| 4 | Share link start page | Webhook delivery jobs | submission.created event | attiva | lib/submitters/start_form.rb:134 | WebhookUrls.enqueue_events(submitter.submission, 'submission.created') |
| 5 | Share link start page | Signing form | redirect to the recipient's form | attiva | app/controllers/start_form_controller.rb:62 | redirect_to submit_form_path(@submitter.slug |

### Signed documents download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Submission page, Signed document generation, File proxy, Document file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submission page | the Download button (GET /submissions/:submission_id/download, then GET /file/:signed_uuid/*filename) |

**Effects**

| node | what |
| --- | --- |
| File proxy | the signed PDF files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Submission page | download request | attiva | app/views/submissions/show.html.erb:62 | <download-button |
| 2 | Submission page | Signed document generation | last recipient of the submission | chiama | app/controllers/submissions_download_controller.rb:11 | Submissions::EnsureResultGenerated.call(last_submitter) |
| 3 | Submission page | File proxy | signed URLs of the documents | usa | app/controllers/submissions_download_controller.rb:22 | Submitters.build_document_urls(last_submitter) |
| 4 | Document file | File proxy | file bytes | legge | app/controllers/api/active_storage_blobs_proxy_controller.rb:24 | ActiveStorage::Blob.find_by!(uuid: blob_uuid) |

### Submissions export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Template page, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the XLSX and CSV buttons of the export modal (GET /templates/:template_id/submissions_export) |

**Effects**

| node | what |
| --- | --- |
| Template page | the XLSX or CSV file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | format of the export | attiva | app/views/submissions_export/new.html.erb:4 | template_submissions_export_index_path(@template) |
| 2 | Submission | Template page | submissions of the template with their values | legge | app/controllers/submissions_export_controller.rb:20 | Submissions::GenerateExportFiles.call |

### Storage service choice

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Account user, Storage settings, Encrypted config, Attachments folder, AWS S3, Cloud Storage (Google), Azure Blob Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Storage settings | the storage form (POST /settings/storage) |

**Effects**

| node | what |
| --- | --- |
| Encrypted config | the storage service saved and loaded into Active Storage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Storage settings | service and its credentials | attiva | app/views/storage_settings/index.html.erb:10 | settings_storage_index_path |
| 2 | Storage settings | Encrypted config | service name and its configuration | scrive | app/controllers/storage_settings_controller.rb:11 | @encrypted_config.update(storage_configs) |
| 3 | Storage settings | Attachments folder | choice of the local disk | usa | config/storage.yml:2 | service: Disk |
| 4 | Storage settings | AWS S3 | bucket, region, keys and endpoint | usa | config/storage.yml:7 | service: S3 |
| 5 | Storage settings | Cloud Storage (Google) | project, bucket and credentials | usa | config/storage.yml:21 | service: GCS |
| 6 | Storage settings | Azure Blob Storage | account, container and key | usa | config/storage.yml:29 | service: AzureBlob |

### SMTP server setup

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Account user, Email settings, Encrypted config, Mailers, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email settings | the SMTP form (POST /settings/email) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the e-mail that confirms the settings work |
| Encrypted config | the SMTP settings saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Email settings | host, port, user, password and sender | attiva | app/views/email_smtp_settings/index.html.erb:7 | settings_email_index_path |
| 2 | Email settings | Encrypted config | SMTP settings | scrive | app/controllers/email_smtp_settings_controller.rb:11 | @encrypted_config.update(email_configs) |
| 3 | Email settings | Mailers | confirmation e-mail | chiama | app/controllers/email_smtp_settings_controller.rb:13 | SettingsMailer.smtp_successful_setup |
| 4 | Encrypted config | Mailers | SMTP settings | legge | lib/action_mailer_configs_interceptor.rb:31 | EncryptedConfig::EMAIL_SMTP_KEY |
| 5 | Mailers | SMTP server | confirmation e-mail | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |

### Webhook setup and test

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Webhooks settings, Webhook URL, Webhook delivery jobs, Customer application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks settings | the webhook form (POST /settings/webhooks) and the Test Webhook button (POST /settings/webhooks/:webhook_id/resend) |

**Effects**

| node | what |
| --- | --- |
| Webhook URL | the webhook saved |
| Customer application | the test event received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Webhooks settings | URL and events | attiva | app/views/webhook_settings/new.html.erb:2 | settings_webhooks_path |
| 2 | Webhooks settings | Webhook URL | the webhook URL with its events | scrive | app/controllers/webhook_settings_controller.rb:40 | @webhook_url.save! |
| 3 | Webhooks settings | Webhook delivery jobs | request of a test event | attiva | app/controllers/webhook_settings_controller.rb:71 | SendTestWebhookRequestJob.perform_async( |
| 4 | Webhook delivery jobs | Customer application | test payload | chiama | app/jobs/send_test_webhook_request_job.rb:39 | Faraday.post(webhook_url.url |

### Verification of a signed PDF

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, E-signature settings, PDF signature verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | E-signature settings | the drop zone of the signature check (POST /verify_pdf_signature) |

**Effects**

| node | what |
| --- | --- |
| E-signature settings | the validity and the trust of each signature shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | E-signature settings | PDF file | attiva | app/views/esign_settings/show.html.erb:14 | verify_pdf_signature_index_path |
| 2 | E-signature settings | PDF signature verification | the file and the trusted certificates | chiama | app/controllers/verify_pdf_signature_controller.rb:11 | VerifyPdfSignature.call(file.open, trusted_certs) |

### Timestamp server setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, E-signature settings, Timestamp authority, Encrypted config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | E-signature settings | the timestamp server form (POST /timestamp_server) |

**Effects**

| node | what |
| --- | --- |
| Encrypted config | the timestamp server saved after it answered the test |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | E-signature settings | URL of the timestamp server | attiva | app/views/esign_settings/show.html.erb:118 | timestamp_server_index_path |
| 2 | E-signature settings | Timestamp authority | test timestamp query | chiama | app/controllers/timestamp_server_controller.rb:34 | Faraday.new(uri.origin) |
| 3 | E-signature settings | Encrypted config | URL of the timestamp server | scrive | app/controllers/timestamp_server_controller.rb:16 | @encrypted_config.save |

### Console sign-on

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Settings, Console redirect, DocuSeal Console |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Console redirect | GET /console_redirect, GET /upgrade and GET /manage |

**Effects**

| node | what |
| --- | --- |
| DocuSeal Console | the user signed in to the vendor's console |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Settings | click on a console link | attiva | app/views/shared/_settings_nav.html.erb:89 | console_redirect_index_path(redir: |
| 2 | Settings | Console redirect | console address to open, in multitenant mode (elsewhere the link goes straight to the console) | chiama | app/views/shared/_settings_nav.html.erb:98 | console_redirect_index_path(redir: |
| 3 | Console redirect | DocuSeal Console | one-minute signed token of the user | trasferisce | app/controllers/console_redirect_controller.rb:23 | Docuseal::CONSOLE_URL |

### Search index update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Account user, Account settings, Search reindex jobs, Search entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings | the Build search index button (POST /settings/search_entries_reindex) |
| messaggio | Search reindex jobs | ReindexSearchEntryJob queued by SearchEntries.enqueue_reindex after a template, a submission or a recipient changes |

**Effects**

| node | what |
| --- | --- |
| Search entry | the index rows rebuilt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Account settings | request to rebuild the index | attiva | app/views/accounts/show.html.erb:290 | settings_search_entries_reindex_index_path |
| 2 | Account settings | Search reindex jobs | reindex of every record | attiva | app/controllers/search_entries_reindex_controller.rb:7 | ReindexAllSearchEntriesJob.perform_async |
| 3 | Search reindex jobs | Search entry | search vectors of the record | scrive | lib/search_entries.rb:169 | entry.save! |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server start-up, AWS Secrets Manager, docuseal.env file, Database, Redis, Background jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server start-up | puma -C config/puma.rb |

**Effects**

| node | what |
| --- | --- |
| Background jobs | Sidekiq running inside the Puma process |
| Database | the schema migrated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS Secrets Manager | Server start-up | environment variables of the secret | legge | config/dotenv.rb:25 | client.get_secret_value(secret_id:) |
| 2 | Server start-up | docuseal.env file | generated secret key base, then the variables read back | scrive | config/dotenv.rb:44 | File.write(dotenv_path, default_env) |
| 3 | Server start-up | Database | pending migrations | scrive | config/initializers/migrate.rb:4 | ActiveRecord::Tasks::DatabaseTasks.migrate |
| 4 | Server start-up | Redis | start of a local redis-server | attiva | lib/puma/plugin/redis_server.rb:56 | exec('redis-server' |
| 5 | Server start-up | Background jobs | start of the embedded Sidekiq | attiva | lib/puma/plugin/sidekiq_embed.rb:54 | Sidekiq::Launcher.new(configs, embedded: true) |

### Browser error report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Public signing pages, Rollbar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | a page loaded with ROLLBAR_CLIENT_TOKEN set, which adds the rollbar pack |
| avvio di un processo | Public signing pages | a signing page loaded with ROLLBAR_CLIENT_TOKEN set |

**Effects**

| node | what |
| --- | --- |
| Rollbar | the error recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Rollbar | uncaught JavaScript errors | trasferisce | app/javascript/rollbar.js:6 | new Rollbar({ |
| 2 | Public signing pages | Rollbar | uncaught JavaScript errors | trasferisce | app/views/layouts/form.html.erb:9 | javascript_pack_tag 'rollbar', 'form' |

### Identity verification of a signer

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signing form, Pro and cloud extensions, eID Easy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the verification step of a form that has a verification field |

**Effects**

| node | what |
| --- | --- |
| eID Easy | the signer sent to the identity check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing form | Pro and cloud extensions | request of a verification session | chiama | app/javascript/submission_form/verification_step.vue:208 | /identity_verification |
| 2 | Signing form | eID Easy | client id, document id, country and language | chiama | app/javascript/submission_form/verification_step.vue:187 | https://id.eideasy.com/sign_contract_external |

### Form view tracking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing form, Submission event, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Signing form | POST /s/:submit_form_slug/view, sent by the form when it opens |

**Effects**

| node | what |
| --- | --- |
| Submission event | the view recorded in the audit log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing form | Submission event | view_form event with IP and user agent | scrive | app/controllers/submit_form_view_controller.rb:12 | 'view_form' |
| 2 | Signing form | Webhook delivery jobs | form.viewed event | attiva | app/controllers/submit_form_view_controller.rb:14 | WebhookUrls.enqueue_events(@submitter, 'form.viewed') |

### Form decline by a recipient

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Signing form, Submitter, Submission event, Mailers, SMTP server, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Decline form (POST /s/:submit_form_slug/decline) |

**Effects**

| node | what |
| --- | --- |
| Submitter | the form declined |
| SMTP server | the e-mail to the sender |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | reason of the decline | attiva | app/views/submit_form/_decline_form.html.erb:1 | submit_form_decline_index_path(submitter.slug) |
| 2 | Signing form | Submitter | declined time | scrive | app/controllers/submit_form_decline_controller.rb:23 | @submitter.update!(declined_at: Time.current |
| 3 | Signing form | Submission event | decline_form event with the reason | scrive | app/controllers/submit_form_decline_controller.rb:25 | 'decline_form' |
| 4 | Signing form | Mailers | declined e-mail to the sender | attiva | app/controllers/submit_form_decline_controller.rb:32 | SubmitterMailer.declined_email(@submitter, user).deliver_later! |
| 5 | Mailers | SMTP server | declined e-mail | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |
| 6 | Signing form | Webhook delivery jobs | form.declined event | attiva | app/controllers/submit_form_decline_controller.rb:35 | WebhookUrls.enqueue_events(@submitter, 'form.declined') |

### E-mail code check before a form

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signer, Signing form, Verification e-mail job, Mailers, SMTP server, OTP challenge, Submission event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Send verification code button of a form protected by an e-mail code (PUT /submit_form_email_2fa) and the form of the code (POST /submit_form_email_2fa) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the e-mail with the code |
| Signing form | the form opened after the code, remembered in a cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | request of a verification code | attiva | app/views/submit_form/email_2fa.html.erb:67 | submit_form_email_2fa_path |
| 2 | Signing form | Verification e-mail job | recipient and language | attiva | app/controllers/submit_form_email_2fas_controller.rb:45 | SendSubmitterVerificationEmailJob.perform_async |
| 3 | Verification e-mail job | Mailers | recipient | chiama | app/jobs/send_submitter_verification_email_job.rb:11 | SubmitterMailer.otp_verification_email |
| 4 | Mailers | OTP challenge | new one-time code of the recipient | scrive | app/mailers/submitter_mailer.rb:184 | OtpChallenges.generate |
| 5 | Mailers | SMTP server | e-mail with the one-time code | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |
| 6 | Verification e-mail job | Submission event | send_2fa_email event | scrive | app/jobs/send_submitter_verification_email_job.rb:14 | send_2fa_email |
| 7 | Signer | Signing form | the code received | attiva | app/views/submit_form/email_2fa.html.erb:34 | submit_form_email_2fa_path, method: :post |
| 8 | OTP challenge | Signing form | code to verify | legge | app/controllers/submit_form_email_2fas_controller.rb:16 | OtpChallenges.verify |
| 9 | Signing form | Submission event | email_verified event | scrive | app/controllers/submit_form_email_2fas_controller.rb:17 | 'email_verified' |

### Form delegation to another person

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Signing form, Submitter version, Submission event, Submitter, Invitation e-mail job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Delegate form, when the account allows it (POST /s/:submit_form_slug/delegate) |

**Effects**

| node | what |
| --- | --- |
| Submitter | the form passed to the other person |
| Invitation e-mail job | the invitation queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | e-mail of the other person | attiva | app/views/submit_form/_delegate_form.html.erb:1 | submit_form_delegate_index_path(submitter.slug) |
| 2 | Signing form | Submitter version | earlier slug, e-mail, name and phone | scrive | app/controllers/submit_form_delegate_controller.rb:30 | submitter_versions.create! |
| 3 | Signing form | Submission event | delegate_form event | scrive | app/controllers/submit_form_delegate_controller.rb:33 | 'delegate_form' |
| 4 | Signing form | Submitter | new e-mail and new slug | scrive | app/controllers/submit_form_delegate_controller.rb:36 | @submitter.update!(email: |
| 5 | Signing form | Invitation e-mail job | recipient to invite | attiva | app/controllers/submit_form_delegate_controller.rb:40 | SendSubmitterInvitationEmailJob.perform_async |

### Invitation of the next parties by a signer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Signing form, Submitter, Submission event, Submission, Submitter completion job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the invite step at the end of the form (POST /s/:submit_form_slug/invite) |

**Effects**

| node | what |
| --- | --- |
| Submitter | the other parties added |
| Submitter completion job | the signer's own completion queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | e-mails of the other parties | attiva | app/javascript/submission_form/invite_form.vue:114 | return fetch(this.url |
| 2 | Signing form | Submitter | the new recipients | scrive | app/controllers/submit_form_invite_controller.rb:24 | submission.submitters.create! |
| 3 | Signing form | Submission event | invite_party events | scrive | app/controllers/submit_form_invite_controller.rb:26 | 'invite_party' |
| 4 | Signing form | Submission | preserved signing order | scrive | app/controllers/submit_form_invite_controller.rb:29 | submitters_order: :preserved |
| 5 | Signing form | Submitter completion job | completed recipient | attiva | lib/submitters/submit_values.rb:41 | ProcessSubmitterCompletionJob.perform_async |

### Signature drawn on a phone

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Draw signature page, Signing form, Document file, Submitter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Draw signature page | the page opened from the QR code of the signature step (GET /p/:slug) |

**Effects**

| node | what |
| --- | --- |
| Signing form | the signature shown on the device where the form is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Draw signature page | drawn signature | attiva | app/views/submit_form_draw_signature/show.html.erb:18 | submit_form_path(params[:slug]) |
| 2 | Draw signature page | Signing form | signature image, then its value | chiama | app/javascript/draw.js:132 | /upload` |
| 3 | Signing form | Document file | signature image | scrive | app/controllers/submit_form_upload_controller.rb:34 | Submitters.create_attachment! |
| 4 | Submitter | Signing form | value of the signature field, read while the first device waits | legge | app/controllers/submit_form_values_controller.rb:17 | @submitter.values[ |

### Form resubmission by a recipient

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signer, Signing form, Share link start page, Submitter, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Resubmit button of the completed page (PUT /resubmit_form) |

**Effects**

| node | what |
| --- | --- |
| Signing form | a new form opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | click on Resubmit | attiva | app/views/submit_form/completed.html.erb:50 | resubmit_form_path |
| 2 | Signing form | Share link start page | slug of the completed recipient | chiama | app/views/submit_form/completed.html.erb:50 | params: { resubmit: |
| 3 | Share link start page | Submitter | new recipient with a new submission | scrive | app/controllers/start_form_resubmit_controller.rb:37 | @submitter.save |
| 4 | Share link start page | Webhook delivery jobs | submission.created event | attiva | lib/submitters/start_form.rb:134 | WebhookUrls.enqueue_events(submitter.submission, 'submission.created') |
| 5 | Share link start page | Signing form | redirect to the new form | attiva | app/controllers/start_form_resubmit_controller.rb:42 | redirect_to submit_form_path(@submitter.slug) |

### Template signed by its own user

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template page, Share link start page, Submitter, Signing form |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the self-sign button (PUT /start_form_self/:id) |

**Effects**

| node | what |
| --- | --- |
| Signing form | the form opened for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | click on Sign it yourself | attiva | app/views/templates/show.html.erb:116 | start_form_self_path(@template) |
| 2 | Template page | Share link start page | template to sign | chiama | app/views/templates/show.html.erb:116 | method: :put |
| 3 | Share link start page | Submitter | the user as recipient of a new submission | scrive | app/controllers/start_form_self_controller.rb:28 | @submitter.save! |
| 4 | Share link start page | Signing form | redirect to the form | attiva | app/controllers/start_form_self_controller.rb:34 | redirect_to submit_form_path |

### Copy of the signed documents by e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Signer, Signing form, Mailers, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing form | the Send copy to email button (POST /send_submission_email) |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the copy sent to the recipient |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signer | Signing form | request of a copy | attiva | app/views/submit_form/completed.html.erb:25 | send_submission_email_index_path |
| 2 | Signing form | Mailers | documents-copy e-mail | attiva | app/controllers/send_submission_email_controller.rb:31 | SubmitterMailer.documents_copy_email |
| 3 | Mailers | SMTP server | e-mail with the signed documents | trasferisce | lib/action_mailer_configs_interceptor.rb:34 | message.delivery_method(:smtp |

### Invitation resend to a recipient

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Account user, Submission page, Invitation e-mail job, Submitter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submission page | the send e-mail button of a recipient (POST /submitters/:submitter_id/send_email) |

**Effects**

| node | what |
| --- | --- |
| Invitation e-mail job | the invitation queued again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Submission page | click on Re-send email | attiva | app/views/submissions/show.html.erb:302 | submitter_send_email_index_path(submitter) |
| 2 | Submission page | Invitation e-mail job | recipient to invite | attiva | app/controllers/submitters_send_email_controller.rb:18 | SendSubmitterInvitationEmailJob.perform_async |
| 3 | Submission page | Submitter | time the invitation was sent | scrive | app/controllers/submitters_send_email_controller.rb:20 | @submitter.sent_at \|\|= Time.current |

### Recipient change by the sender

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Submission page, Submitter version, Submitter, Invitation e-mail job, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submission page | the edit form of a recipient that has not started (PATCH /submitters/:id) |

**Effects**

| node | what |
| --- | --- |
| Submitter | the recipient changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Submission page | new name, e-mail or phone | attiva | app/views/submitters/edit.html.erb:3 | submitter_path(@submitter) |
| 2 | Submission page | Submitter version | earlier slug, e-mail, name and phone | scrive | app/controllers/submitters_controller.rb:85 | submitter.submitter_versions.new |
| 3 | Submission page | Submitter | changed recipient with a new slug | scrive | app/controllers/submitters_controller.rb:40 | @submitter.save |
| 4 | Submission page | Invitation e-mail job | recipient to invite | attiva | app/controllers/submitters_controller.rb:68 | SendSubmitterInvitationEmailJob.perform_async |
| 5 | Submission page | Search reindex jobs | recipient to index | attiva | app/controllers/submitters_controller.rb:43 | SearchEntries.enqueue_reindex(@submitter) |

### Submission archive

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Template page, Submission page, Submission, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the archive button of a submission (DELETE /submissions/:id) |

**Effects**

| node | what |
| --- | --- |
| Submission | the submission archived |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | click on Archive of a submission | attiva | app/views/templates/_submission.html.erb:107 | submission_path(submission) |
| 2 | Template page | Submission page | submission to archive | chiama | app/views/templates/_submission.html.erb:107 | method: :delete |
| 3 | Submission page | Submission | archive time, or the deletion when it is permanent | scrive | app/controllers/submissions_controller.rb:91 | @submission.update!(archived_at: Time.current) |
| 4 | Submission page | Webhook delivery jobs | submission.archived event | attiva | app/controllers/submissions_controller.rb:93 | WebhookUrls.enqueue_events(@submission, 'submission.archived') |

### Submission restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Submission page, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submission page | the Unarchive button (POST /submissions/:submission_id/unarchive) |

**Effects**

| node | what |
| --- | --- |
| Submission | the submission active again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Submission page | click on Unarchive | attiva | app/views/submissions/show.html.erb:26 | submission_unarchive_index_path(@submission) |
| 2 | Submission page | Submission | archive time cleared | scrive | app/controllers/submissions_unarchive_controller.rb:9 | @submission.update!(archived_at: nil) |

### Template clone

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template page, Template, Template document processing, Webhook delivery jobs, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the clone form (POST /templates/:template_id/clone) |

**Effects**

| node | what |
| --- | --- |
| Template | the copy, opened in the builder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | name and folder of the copy | attiva | app/views/templates_clone/_form.html.erb:1 | template_clone_index_path(@base_template) |
| 2 | Template page | Template | the copy | scrive | app/controllers/templates_clone_controller.rb:36 | @template.save |
| 3 | Template page | Template document processing | documents to copy | chiama | app/controllers/templates_clone_controller.rb:37 | Templates::CloneAttachments.call |
| 4 | Template page | Search reindex jobs | template to index | attiva | app/controllers/templates_clone_controller.rb:39 | SearchEntries.enqueue_reindex(@template) |
| 5 | Template page | Webhook delivery jobs | template.created event | attiva | app/controllers/templates_clone_controller.rb:41 | WebhookUrls.enqueue_events(@template, 'template.created') |

### Template archive

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Template page, Template, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the Archive button (DELETE /templates/:id) |

**Effects**

| node | what |
| --- | --- |
| Template | the template archived |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | click on Archive | attiva | app/views/templates/_title.html.erb:133 | template_path(template), method: :delete |
| 2 | Template page | Template | archive time, or the deletion when it is permanent | scrive | app/controllers/templates_controller.rb:79 | @template.update!(archived_at: Time.current) |
| 3 | Template page | Webhook delivery jobs | template.archived event | attiva | app/controllers/templates_controller.rb:81 | WebhookUrls.enqueue_events(@template, 'template.archived') |

### Template restore

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account user, Template page, Template, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the Restore button (POST /templates/:template_id/restore) |

**Effects**

| node | what |
| --- | --- |
| Template | the template active again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | click on Restore | attiva | app/views/templates/_title.html.erb:141 | template_restore_index_path(template) |
| 2 | Template page | Template | archive time cleared | scrive | app/controllers/templates_restore_controller.rb:9 | @template.update!(archived_at: nil) |
| 3 | Template page | Webhook delivery jobs | template.updated event | attiva | app/controllers/templates_restore_controller.rb:11 | WebhookUrls.enqueue_events(@template, 'template.updated') |

### Template preferences and share link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template page, Template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the preferences modal (POST /templates/:template_id/preferences) and the share link form (POST /templates/:template_id/share_link) |

**Effects**

| node | what |
| --- | --- |
| Template | the preferences and the share link saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | preferences of the form and of the e-mails, share link switch | attiva | app/views/templates_preferences/show.html.erb:23 | template_preferences_path(@template) |
| 2 | Template page | Template | preferences | scrive | app/controllers/templates_preferences_controller.rb:26 | @template.save! |
| 3 | Template page | Template | share link switch | scrive | app/controllers/templates_share_link_controller.rb:13 | @template.update!(template_params) |

### Template move to a folder

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Template page, Template folder, Template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template page | the folder form (PUT /templates/:template_id/folder) |

**Effects**

| node | what |
| --- | --- |
| Template | the template in the folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Template page | folder name | attiva | app/views/templates_folders/edit.html.erb:28 | template_folder_path(@template) |
| 2 | Template page | Template folder | folder by name, created when missing | scrive | app/controllers/templates_folders_controller.rb:15 | TemplateFolders.find_or_create_by_name |
| 3 | Template page | Template | its folder | scrive | app/controllers/templates_folders_controller.rb:17 | @template.save |

### Records search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account user, Templates dashboard, Template folder, Template, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Templates dashboard | the search of the pages (GET /search) |

**Effects**

| node | what |
| --- | --- |
| Templates dashboard | the folders, templates and submissions found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Templates dashboard | search words | attiva | app/views/templates_archived/index.html.erb:3 | search_index_path |
| 2 | Template folder | Templates dashboard | folders by name | legge | app/controllers/search_controller.rb:85 | TemplateFolders.search |
| 3 | Template | Templates dashboard | templates that match | legge | app/controllers/search_controller.rb:97 | Templates.search(current_user, templates, query) |
| 4 | Submission | Templates dashboard | submissions that match | legge | app/controllers/search_controller.rb:120 | Submissions.search(current_user, submissions, query |

### Page preview of a document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Browser, File proxy, Document file, Page preview cache, Template document processing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File proxy | GET /preview/:signed_key/:id |

**Effects**

| node | what |
| --- | --- |
| Browser | a redirect to the page image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | File proxy | signed key and page number | chiama | config/routes.rb:122 | path: '/preview/:signed_key' |
| 2 | Document file | File proxy | stored preview image | legge | app/controllers/preview_document_page_controller.rb:30 | attachment.preview_images.joins(:blob) |
| 3 | File proxy | Page preview cache | copy of the document, on a storage other than the disk | scrive | app/controllers/preview_document_page_controller.rb:62 | file.write(attachment.download) |
| 4 | File proxy | Template document processing | page to render when the image is missing | chiama | app/controllers/preview_document_page_controller.rb:40 | Templates::ProcessDocument.generate_pdf_preview_from_io |

### Form completion through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Submitters API, Submitter, Submission event, Submitter completion job, Invitation e-mail job, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Submitters API | PUT /api/submitters/:id |

**Effects**

| node | what |
| --- | --- |
| Submitter | the recipient updated or completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Submitters API | values and the completed flag, or new contacts | chiama | config/routes.rb:29 | resources :submitters, only: %i[index show update] |
| 2 | Submitters API | Submitter | values and completed time | scrive | app/controllers/api/submitters_controller.rb:59 | @submitter.save! |
| 3 | Submitters API | Submission event | api_complete_form event | scrive | app/controllers/api/submitters_controller.rb:65 | 'api_complete_form' |
| 4 | Submitters API | Submitter completion job | completed recipient | attiva | app/controllers/api/submitters_controller.rb:72 | ProcessSubmitterCompletionJob.perform_async |
| 5 | Submitters API | Invitation e-mail job | recipient to invite, when it is not completed and the request asks to send | attiva | app/controllers/api/submitters_controller.rb:74 | Submitters.send_signature_requests([@submitter]) |
| 6 | Submitters API | Search reindex jobs | recipient to index | attiva | app/controllers/api/submitters_controller.rb:77 | SearchEntries.enqueue_reindex(@submitter) |

### Template change through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Templates API, Template, Webhook delivery jobs, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Templates API | PUT /api/templates/:id |

**Effects**

| node | what |
| --- | --- |
| Template | the template changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Templates API | name, folder, roles, fields, archive switch | chiama | config/routes.rb:37 | resources :templates, only: %i[update show index destroy] |
| 2 | Templates API | Template | changed template | scrive | app/controllers/api/templates_controller.rb:57 | @template.update!(template_params) |
| 3 | Templates API | Search reindex jobs | renamed template | attiva | app/controllers/api/templates_controller.rb:59 | SearchEntries.enqueue_reindex(@template) |
| 4 | Templates API | Webhook delivery jobs | template.updated and template.archived events | attiva | app/controllers/api/templates_controller.rb:61 | WebhookUrls.enqueue_events(@template, 'template.updated') |

### Template clone through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Templates API, Template, Template document processing, Webhook delivery jobs, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Templates API | POST /api/templates/:template_id/clone |

**Effects**

| node | what |
| --- | --- |
| Template | the copy created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Templates API | template to copy, name and folder | chiama | config/routes.rb:38 | controller: 'templates_clone' |
| 2 | Templates API | Template document processing | documents to copy | chiama | app/controllers/api/templates_clone_controller.rb:25 | Templates::CloneAttachments.call |
| 3 | Templates API | Template | the copy | scrive | app/controllers/api/templates_clone_controller.rb:31 | cloned_template.save! |
| 4 | Templates API | Webhook delivery jobs | template.created event | attiva | app/controllers/api/templates_clone_controller.rb:33 | WebhookUrls.enqueue_events(cloned_template, 'template.created') |
| 5 | Templates API | Search reindex jobs | template to index | attiva | app/controllers/api/templates_clone_controller.rb:35 | SearchEntries.enqueue_reindex(cloned_template) |

### PDF check through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Tools API, Completed document, PDF signature verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Tools API | POST /api/tools/verify |

**Effects**

| node | what |
| --- | --- |
| Tools API | the JSON with the checksum status and the signatures |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Tools API | PDF in Base64 | chiama | config/routes.rb:43 | post :verify, on: :collection |
| 2 | Completed document | Tools API | SHA-256 of the file | legge | app/controllers/api/tools_controller.rb:22 | CompletedDocument.exists? |
| 3 | Tools API | PDF signature verification | the file and the trusted certificates | chiama | app/controllers/api/tools_controller.rb:26 | VerifyPdfSignature.call |

### Completed events polling

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Customer application, Events API, Submitter, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Events API | GET /api/events/form/:type and GET /api/events/submission/:type; the type of the path is not read, only completed events are answered |

**Effects**

| node | what |
| --- | --- |
| Events API | the JSON list of completed events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer application | Events API | request of the events after a time | chiama | config/routes.rb:46 | path: 'form/:type' |
| 2 | Submitter | Events API | completed recipients | legge | app/controllers/api/form_events_controller.rb:8 | @submitters.where.not(completed_at: nil) |
| 3 | Submission | Events API | completed submissions | legge | app/controllers/api/submission_events_controller.rb:8 | @submissions.active.where.not(completed_at: nil) |

### Template creation by an AI assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant, MCP server, MCP tools, Template, Template document processing, Webhook delivery jobs, Search reindex jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | POST /mcp with method tools/call and the tool create_template |

**Effects**

| node | what |
| --- | --- |
| Template | the template created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | MCP server | tools/call create_template with a name and a file URL | chiama | config/routes.rb:223 | match '/mcp', to: 'mcp#call' |
| 2 | MCP server | MCP tools | arguments of the tool | chiama | app/controllers/mcp_controller.rb:31 | tool.dispatch(:call, request, response) |
| 3 | MCP tools | Template | the new template | scrive | app/controllers/mcp/create_template_controller.rb:66 | @template.save! |
| 4 | MCP tools | Template document processing | file downloaded from the URL | chiama | app/controllers/mcp/create_template_controller.rb:68 | Templates::CreateAttachments.call |
| 5 | MCP tools | Webhook delivery jobs | template.created event | attiva | app/controllers/mcp/create_template_controller.rb:82 | WebhookUrls.enqueue_events(@template, 'template.created') |
| 6 | MCP tools | Search reindex jobs | template to index | attiva | app/controllers/mcp/create_template_controller.rb:84 | SearchEntries.enqueue_reindex(@template) |

### Templates and documents search by an AI assistant

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | AI assistant, MCP server, MCP tools, Template, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | POST /mcp with method tools/call and one of the three reading tools |

**Effects**

| node | what |
| --- | --- |
| MCP server | the JSON-RPC result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI assistant | MCP server | tools/call search_templates, load_template or search_documents | chiama | config/routes.rb:223 | match '/mcp', to: 'mcp#call' |
| 2 | MCP server | MCP tools | arguments of the tool | chiama | app/controllers/mcp_controller.rb:31 | tool.dispatch(:call, request, response) |
| 3 | Template | MCP tools | templates by name, or one with its fields | legge | app/controllers/mcp/search_templates_controller.rb:34 | Templates.search(current_user |
| 4 | Submission | MCP tools | submissions that match | legge | app/controllers/mcp/search_documents_controller.rb:34 | Submissions.search(current_user |

### MCP token issue

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, MCP settings, MCP token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | MCP settings | the new token form (POST /settings/mcp) |

**Effects**

| node | what |
| --- | --- |
| MCP settings | the token shown once |
| MCP token | the token saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | MCP settings | name of the token | attiva | app/views/mcp_settings/new.html.erb:2 | settings_mcp_index_path, method: :post |
| 2 | MCP settings | MCP token | the new token | scrive | app/controllers/mcp_settings_controller.rb:17 | @mcp_token.save |

### API key rotation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, API settings, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API settings | the Rotate button (POST /settings/api) |

**Effects**

| node | what |
| --- | --- |
| Access token | the old key no longer works |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | API settings | click on Rotate | attiva | app/views/api_settings/index.html.erb:31 | settings_api_index_path |
| 2 | API settings | Access token | new random key | scrive | app/controllers/api_settings_controller.rb:13 | current_user.access_token.save! |

### API key reveal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, API settings, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API settings | the reveal form (POST /settings/reveal_access_token) |

**Effects**

| node | what |
| --- | --- |
| API settings | the key shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | API settings | the user's password | attiva | app/views/reveal_access_token/show.html.erb:3 | settings_reveal_access_token_path |
| 2 | Access token | API settings | the key | legge | app/controllers/reveal_access_token_controller.rb:22 | current_user.access_token.token |

### Test mode switch

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Account settings, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings | the test mode toggle (POST and DELETE /testing_account) |

**Effects**

| node | what |
| --- | --- |
| Account settings | the session impersonates the user of the testing account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Account settings | test mode switch | attiva | app/views/shared/_test_mode_toggle.html.erb:2 | testing_account_path |
| 2 | Account settings | User | user of the testing account, created when missing | scrive | app/controllers/testing_accounts_controller.rb:11 | Accounts.find_or_create_testing_user |

### Account preference change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Account settings, Account config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings | a switch of the account, e-signature, personalization or MCP settings (POST /account_configs) |

**Effects**

| node | what |
| --- | --- |
| Account config | the preference saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Account settings | a switch of the account | attiva | app/views/accounts/show.html.erb:52 | account_configs_path |
| 2 | Account settings | Account config | the preference by key | scrive | app/controllers/account_configs_controller.rb:34 | @account_config.update!(account_config_params) |

### E-mail and form personalization

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Account user, Personalization settings, Account config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Personalization settings | the forms of the page (POST /settings/personalization) |

**Effects**

| node | what |
| --- | --- |
| Account config | the texts used by the next e-mails and forms |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Personalization settings | texts of the e-mails and of the form | attiva | app/views/personalization_settings/_signature_request_email_form.html.erb:9 | settings_personalization_path |
| 2 | Personalization settings | Account config | the text by key | scrive | app/controllers/personalization_settings_controller.rb:32 | @account_config.save! |

### Notification preferences

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Account user, Notifications settings, Account config, User config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifications settings | the forms of the page (POST /settings/notifications, POST /user_configs) |

**Effects**

| node | what |
| --- | --- |
| Account config | the addresses saved |
| User config | the switch saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Notifications settings | BCC addresses, reminders and the user's own switches | attiva | app/views/notifications_settings/_bcc_form.html.erb:1 | settings_notifications_path |
| 2 | Notifications settings | Account config | BCC addresses or reminders | scrive | app/controllers/notifications_settings_controller.rb:16 | @account_config.save |
| 3 | Notifications settings | User config | the user's switch | scrive | app/controllers/user_configs_controller.rb:15 | @user_config.update!(user_config_params) |

### Saved signature of a user

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Profile settings, Document file, User config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile settings | the signature form (PUT /user_signature); the initials have their twin (PUT /user_initials) |

**Effects**

| node | what |
| --- | --- |
| User config | the signature offered in the user's next forms |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Profile settings | signature image | attiva | app/views/user_signatures/edit.html.erb:16 | user_signature_path, method: :put |
| 2 | Profile settings | Document file | signature image | scrive | app/controllers/user_signatures_controller.rb:20 | ActiveStorage::Blob.create_and_upload! |
| 3 | Profile settings | User config | id of the stored image | scrive | app/controllers/user_signatures_controller.rb:30 | @user_config.update(value: attachment.uuid) |

### Signing certificate upload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, E-signature settings, Encrypted config |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | E-signature settings | the certificate form (POST /settings/esign) |

**Effects**

| node | what |
| --- | --- |
| Encrypted config | the certificate that signs the next documents |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | E-signature settings | PKCS12 file and its password | attiva | app/views/esign_settings/new.html.erb:2 | settings_esign_path |
| 2 | E-signature settings | Encrypted config | the certificate as the new default | scrive | app/controllers/esign_settings_controller.rb:114 | cert_configs.save! |

### Password reset sent by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Account user, Users settings, Mailers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users settings | the reset password link of the user form, with a twin in the profile (PUT /users/:user_id/send_reset_password) |

**Effects**

| node | what |
| --- | --- |
| Mailers | the reset instructions e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Users settings | request of a reset e-mail | attiva | app/views/users/_form.html.erb:51 | user_send_reset_password_path(user) |
| 2 | Users settings | Mailers | reset instructions | attiva | app/controllers/users_send_reset_password_controller.rb:14 | @user.send_reset_password_instructions |

### Webhook event resend

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account user, Webhooks settings, Webhook event, Webhook delivery jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks settings | the Resend button of an event (POST /settings/webhooks/:webhook_id/events/:id/resend) |

**Effects**

| node | what |
| --- | --- |
| Webhook delivery jobs | the event queued again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account user | Webhooks settings | event to send again | attiva | app/views/webhook_events/_event_row.html.erb:25 | resend_settings_webhook_event_path |
| 2 | Webhook event | Webhooks settings | the event by its uuid | legge | app/controllers/webhook_events_controller.rb:64 | webhook_events.find_by!(uuid: params[:id]) |
| 3 | Webhooks settings | Webhook delivery jobs | manual attempt of the event | attiva | app/controllers/webhook_events_controller.rb:28 | WebhookUrls::EVENT_TYPE_TO_JOB_CLASS |

### E-mail delivery log

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Mailers, Email event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Mailers | an e-mail delivered, seen by the observer of the mailers |

**Effects**

| node | what |
| --- | --- |
| Email event | one send event per address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mailers | Email event | tag, address and message id of each sent e-mail | scrive | lib/action_mailer_events_observer.rb:18 | EmailEvent.create! |

### Template fields copied into each submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Template, Submission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Template | a recipient's first submit of a submission whose template_fields are still blank |

**Effects**

| node | what |
| --- | --- |
| Submission | its own copy of the template's fields, which later edits of the template do not change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Template | Submission | fields, schema, variables schema and submitters of the template | stessa informazione | lib/submissions.rb:98 | submission.template_fields = submission.template.fields |

### Tests and lint on every push

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI workflow, Postgres, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | a push to any branch |

**Effects**

| node | what |
| --- | --- |
| CI workflow | the result of RuboCop, erb_lint, ESLint, Brakeman and RSpec |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI workflow | push event | attiva | .github/workflows/ci.yml:3 | on: [push] |
| 2 | CI workflow | Postgres | test database docuseal_test | usa | .github/workflows/ci.yml:120 | image: postgres:18 |
| 3 | GitHub | CI workflow | PDFium binary | legge | .github/workflows/ci.yml:155 | pdfium-binaries/releases/latest/download |

### Docker image release on a version tag

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Docker image release, GitHub, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Docker image release | the push of a tag *.*.* |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the image docuseal/docuseal with the version tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Docker image release | tag event | attiva | .github/workflows/docker.yml:6 | *.*.* |
| 2 | GitHub | Docker image release | fonts, field detection model and PDFium binary | legge | Dockerfile:11 | fields-detection/releases/download |
| 3 | Docker image release | Docker Hub | image for amd64 and arm64 | trasferisce | .github/workflows/docker.yml:47 | push: true |

### Self-hosted deployment behind Caddy

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Compose deployment, Docker Hub, Postgres, Caddy, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Compose deployment | docker compose up, with HOST set to the domain |

**Effects**

| node | what |
| --- | --- |
| Web app | the application served on the domain over HTTPS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker Hub | Compose deployment | published image | legge | docker-compose.yml:6 | image: docuseal/docuseal:latest |
| 2 | Compose deployment | Postgres | database container | usa | docker-compose.yml:16 | image: postgres:18 |
| 3 | Compose deployment | Caddy | reverse proxy container | usa | docker-compose.yml:30 | image: caddy:latest |
| 4 | Caddy | Web app | proxied HTTPS requests | chiama | docker-compose.yml:31 | --to app:3000 |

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
| bundler-project | . | Gemfile |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | bundler | Gemfile | Gemfile.lock | ruby, markup | `[{"tool": "ruby", "version": "4.0.9", "declared_in": "Gemfile:5"}, {"tool": "ruby", "version": "4.0.9", "declared_in": "Dockerfile:1"}, {"tool": "bundler", "version": "4.0.3", "declared_in": "Gemfile.lock"}]` | rails, sidekiq, puma, devise, cancancan, hexapdf, ruby-vips, onnxruntime, turbo-rails, shakapacker, rspec, capybara, cuprite, rubocop, erb_lint, brakeman, docker | `{"command": "bundle exec puma -C /app/config/puma.rb --dir /app", "declared_in": "Dockerfile:108", "port": 3000}` | `{"command": "bundle exec rspec", "declared_in": ".github/workflows/ci.yml:169"}` | DocuSeal Rails web app for creating, filling and signing PDF documents, with Sidekiq jobs and an API. |
| docuseal | module | library |  | no | . | yarn | package.json | yarn.lock | javascript, vue, css | `[{"tool": "yarn", "version": "1.22.22", "declared_in": "package.json"}, {"tool": "node", "version": "20.19.0", "declared_in": ".github/workflows/ci.yml:65"}]` | vue, hotwire-turbo, github-catalyst, tailwind, daisyui, webpack, shakapacker, babel, sass, tiptap, codemirror, chart.js, eslint | `{"command": "bundle exec ./bin/shakapacker-dev-server", "declared_in": "Procfile.dev:2", "port": 3035}` |  | Vue, Turbo and Catalyst front end of DocuSeal (template builder, signing form, web components), bundled by Shakapacker and served by the Rails app. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| assets | .@bundler | docuseal | app/views/layouts/application.html.erb:14 | javascript_pack_tag of the packs rollbar, application, form and draw, compiled into public/packs |
| build-dependency | .@bundler | docuseal | config/shakapacker.yml:8 | shakapacker_precompile: rake assets:precompile compiles app/javascript |
| http | docuseal | .@bundler | app/javascript/template_builder/builder.vue:3853 | same-origin fetch of the Rails routes; baseUrl is empty in the app and set when embedded |
| dependency | docuseal | .@bundler | tailwind.application.config.js:7 | Tailwind scans the ERB views for class names |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | config/database.yml:2, docker-compose.yml:16, Gemfile:29 | postgresql | app/models/application_record.rb::ApplicationRecord |  |
|  | database | config/database.yml:26, Gemfile:42 | sqlite | app/models/application_record.rb::ApplicationRecord |  |
|  | database | config/database.yml:33, Gemfile:44 | mysql | app/models/application_record.rb::ApplicationRecord |  |
|  | coda | config/dotenv.rb:108, Dockerfile:56 | redis | lib/puma/plugin/redis_server.rb::fork_redis, lib/puma/plugin/sidekiq_embed.rb::wait_for_redis! |  |
|  | gateway | docker-compose.yml:30 | caddy |  |  |
|  | servizio o API | config/storage.yml:6, Gemfile:9 | aws.s3 | lib/load_active_storage_configs.rb::LoadActiveStorageConfigs.reload |  |
|  | servizio o API | config/storage.yml:20, Gemfile:22 | gcp.gcs | lib/load_active_storage_configs.rb::LoadActiveStorageConfigs.reload |  |
|  | servizio o API | config/storage.yml:28, Gemfile:11 | azure.blobstorage | lib/load_active_storage_configs.rb::LoadActiveStorageConfigs.reload |  |
|  | servizio o API | Gemfile:10 | aws.secretsmanager | config/dotenv.rb:21 |  |
| SMTP server | servizio o API | config/environments/production.rb:81 |  | lib/action_mailer_configs_interceptor.rb::ActionMailerConfigsInterceptor.delivering_email |  |
|  | servizio o API | package.json:49 | rollbar | app/javascript/rollbar.js:6 |  |
|  | servizio o API | package.json:11 | eideasy | app/javascript/submission_form/verification_step.vue:155, app/javascript/submission_form/verification_step.vue:187 |  |
| Timestamp authority | servizio o API | lib/docuseal.rb:40 |  | lib/submissions/timestamp_handler.rb::Submissions::TimestampHandler.sign, app/controllers/timestamp_server_controller.rb::TimestampServerController.test_timeserver_url |  |
| Customer application | servizio o API | app/models/webhook_url.rb:26 |  | lib/send_webhook_request.rb::SendWebhookRequest.call, app/jobs/send_test_webhook_request_job.rb::SendTestWebhookRequestJob.perform |  |
| Document address given by a client | servizio o API | lib/download_utils.rb:61 |  | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create_file_params_from_url, app/controllers/mcp/create_template_controller.rb::Mcp::CreateTemplateController.call, lib/submitters/normalize_values.rb:293 |  |
| DocuSeal website | servizio o API | lib/docuseal.rb:6 |  | app/controllers/newsletters_controller.rb::NewslettersController.update | https://www.docuseal.com/newsletters |
| DocuSeal Console | servizio o API | lib/docuseal.rb:24 |  | app/controllers/console_redirect_controller.rb::ConsoleRedirectController.index | https://console.docuseal.com |
|  | servizio o API | .github/workflows/ci.yml, .github/workflows/docker.yml | github.actions |  |  |
|  | servizio o API | .github/workflows/docker.yml:38, docker-compose.yml:6 | docker-hub |  |  |
|  | servizio o API | Dockerfile:11, Dockerfile:12, .github/workflows/ci.yml:155 | github |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | literal | served_by | only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| .@bundler | GET | / | app/controllers/dashboard_controller.rb::DashboardController.index | config/routes.rb:12 | root 'dashboard#index' |  |  |
| .@bundler | GET | /up |  | config/routes.rb:14 | get 'up' | rails/health#show (Rails) |  |
| .@bundler | GET | /manifest | app/controllers/pwa_controller.rb | config/routes.rb:15 | get 'manifest' |  |  |
| .@bundler | ANY | /letter_opener |  | config/routes.rb:4 | at: '/letter_opener' | LetterOpenerWeb::Engine (gem) | development |
| .@bundler | ANY | /jobs |  | config/routes.rb:8 | '/jobs' | Sidekiq::Web (gem) | a signed-in administrator, not multitenant |
| .@bundler | GET | /sign_in | app/controllers/sessions_controller.rb | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | POST | /sign_in | app/controllers/sessions_controller.rb::SessionsController.create | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | DELETE | /sign_out | app/controllers/sessions_controller.rb | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | GET | /password/new | app/controllers/passwords_controller.rb | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | POST | /password | app/controllers/passwords_controller.rb::PasswordsController.create | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | GET | /password/edit | app/controllers/passwords_controller.rb | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | PATCH | /password | app/controllers/passwords_controller.rb::PasswordsController.update | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | PUT | /password | app/controllers/passwords_controller.rb::PasswordsController.update | config/routes.rb:17 | devise_for :users |  |  |
| .@bundler | GET | /invitation | app/controllers/invitations_controller.rb | config/routes.rb:22 | get '' => :edit |  |  |
| .@bundler | PATCH | /invitation | app/controllers/invitations_controller.rb::InvitationsController.update | config/routes.rb:21 | resource :invitation |  |  |
| .@bundler | PUT | /invitation | app/controllers/invitations_controller.rb::InvitationsController.update | config/routes.rb:21 | resource :invitation |  |  |
| .@bundler | GET | /api/user | app/controllers/api/users_controller.rb::Api::UsersController.show | config/routes.rb:27 | resource :user |  |  |
| .@bundler | POST | /api/submitter_form_views | app/controllers/api/submitter_form_views_controller.rb::Api::SubmitterFormViewsController.create | config/routes.rb:28 | resources :submitter_form_views |  |  |
| .@bundler | GET | /api/submitters | app/controllers/api/submitters_controller.rb::Api::SubmittersController.index | config/routes.rb:29 | resources :submitters |  |  |
| .@bundler | GET | /api/submitters/:id | app/controllers/api/submitters_controller.rb::Api::SubmittersController.show | config/routes.rb:29 | resources :submitters |  |  |
| .@bundler | PATCH | /api/submitters/:id | app/controllers/api/submitters_controller.rb::Api::SubmittersController.update | config/routes.rb:29 | resources :submitters |  |  |
| .@bundler | PUT | /api/submitters/:id | app/controllers/api/submitters_controller.rb::Api::SubmittersController.update | config/routes.rb:29 | resources :submitters |  |  |
| .@bundler | GET | /api/submissions | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.index | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | POST | /api/submissions | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.create | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | GET | /api/submissions/:id | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.show | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | PATCH | /api/submissions/:id | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.update | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | PUT | /api/submissions/:id | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.update | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | DELETE | /api/submissions/:id | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.destroy | config/routes.rb:30 | resources :submissions |  |  |
| .@bundler | GET | /api/submissions/:submission_id/documents | app/controllers/api/submission_documents_controller.rb::Api::SubmissionDocumentsController.index | config/routes.rb:31 | resources :documents |  |  |
| .@bundler | POST | /api/submissions/init | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.create | config/routes.rb:33 | resources :init |  |  |
| .@bundler | POST | /api/submissions/emails | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.create | config/routes.rb:34 | resources :emails |  |  |
| .@bundler | GET | /api/templates | app/controllers/api/templates_controller.rb::Api::TemplatesController.index | config/routes.rb:37 | resources :templates |  |  |
| .@bundler | GET | /api/templates/:id | app/controllers/api/templates_controller.rb::Api::TemplatesController.show | config/routes.rb:37 | resources :templates |  |  |
| .@bundler | PATCH | /api/templates/:id | app/controllers/api/templates_controller.rb::Api::TemplatesController.update | config/routes.rb:37 | resources :templates |  |  |
| .@bundler | PUT | /api/templates/:id | app/controllers/api/templates_controller.rb::Api::TemplatesController.update | config/routes.rb:37 | resources :templates |  |  |
| .@bundler | DELETE | /api/templates/:id | app/controllers/api/templates_controller.rb::Api::TemplatesController.destroy | config/routes.rb:37 | resources :templates |  |  |
| .@bundler | POST | /api/templates/:template_id/clone | app/controllers/api/templates_clone_controller.rb::Api::TemplatesCloneController.create | config/routes.rb:38 | resources :clone |  |  |
| .@bundler | GET | /api/templates/:template_id/submissions | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.index | config/routes.rb:39 | resources :submissions |  |  |
| .@bundler | POST | /api/templates/:template_id/submissions | app/controllers/api/submissions_controller.rb::Api::SubmissionsController.create | config/routes.rb:39 | resources :submissions |  |  |
| .@bundler | POST | /api/tools/merge | app/controllers/api/tools_controller.rb::Api::ToolsController.merge | config/routes.rb:42 | post :merge |  |  |
| .@bundler | POST | /api/tools/verify | app/controllers/api/tools_controller.rb::Api::ToolsController.verify | config/routes.rb:43 | post :verify |  |  |
| .@bundler | GET | /api/events/form/:type | app/controllers/api/form_events_controller.rb::Api::FormEventsController.index | config/routes.rb:46 | form/:type |  |  |
| .@bundler | GET | /api/events/submission/:type | app/controllers/api/submission_events_controller.rb::Api::SubmissionEventsController.index | config/routes.rb:47 | submission/:type |  |  |
| .@bundler | POST | /verify_pdf_signature | app/controllers/verify_pdf_signature_controller.rb::VerifyPdfSignatureController.create | config/routes.rb:51 | resources :verify_pdf_signature |  |  |
| .@bundler | GET | /mfa_setup | app/controllers/mfa_setup_controller.rb::MfaSetupController.show | config/routes.rb:52 | resource :mfa_setup |  |  |
| .@bundler | GET | /mfa_setup/new | app/controllers/mfa_setup_controller.rb::MfaSetupController.new | config/routes.rb:52 | resource :mfa_setup |  |  |
| .@bundler | GET | /mfa_setup/edit | app/controllers/mfa_setup_controller.rb::MfaSetupController.edit | config/routes.rb:52 | resource :mfa_setup |  |  |
| .@bundler | POST | /mfa_setup | app/controllers/mfa_setup_controller.rb::MfaSetupController.create | config/routes.rb:52 | resource :mfa_setup |  |  |
| .@bundler | DELETE | /mfa_setup | app/controllers/mfa_setup_controller.rb::MfaSetupController.destroy | config/routes.rb:52 | resource :mfa_setup |  |  |
| .@bundler | POST | /account_configs | app/controllers/account_configs_controller.rb::AccountConfigsController.create | config/routes.rb:53 | resources :account_configs |  |  |
| .@bundler | DELETE | /account_configs/:id | app/controllers/account_configs_controller.rb::AccountConfigsController.destroy | config/routes.rb:53 | resources :account_configs |  |  |
| .@bundler | POST | /account_custom_fields | app/controllers/account_custom_fields_controller.rb::AccountCustomFieldsController.create | config/routes.rb:54 | resources :account_custom_fields |  |  |
| .@bundler | POST | /user_configs | app/controllers/user_configs_controller.rb::UserConfigsController.create | config/routes.rb:55 | resources :user_configs |  |  |
| .@bundler | DELETE | /encrypted_user_configs/:id | app/controllers/encrypted_user_configs_controller.rb::EncryptedUserConfigsController.destroy | config/routes.rb:56 | resources :encrypted_user_configs |  |  |
| .@bundler | POST | /timestamp_server | app/controllers/timestamp_server_controller.rb::TimestampServerController.create | config/routes.rb:57 | resources :timestamp_server |  | not multitenant |
| .@bundler | GET | /dashboard | app/controllers/dashboard_controller.rb::DashboardController.index | config/routes.rb:58 | resources :dashboard |  |  |
| .@bundler | GET | /search | app/controllers/search_controller.rb::SearchController.index | config/routes.rb:59 | resources :search |  |  |
| .@bundler | GET | /setup | app/controllers/setup_controller.rb::SetupController.index | config/routes.rb:60 | resources :setup |  |  |
| .@bundler | POST | /setup | app/controllers/setup_controller.rb::SetupController.create | config/routes.rb:60 | resources :setup |  |  |
| .@bundler | GET | /newsletter | app/controllers/newsletters_controller.rb::NewslettersController.show | config/routes.rb:61 | resource :newsletter |  |  |
| .@bundler | PATCH | /newsletter | app/controllers/newsletters_controller.rb::NewslettersController.update | config/routes.rb:61 | resource :newsletter |  |  |
| .@bundler | PUT | /newsletter | app/controllers/newsletters_controller.rb::NewslettersController.update | config/routes.rb:61 | resource :newsletter |  |  |
| .@bundler | GET | /users/new | app/controllers/users_controller.rb::UsersController.new | config/routes.rb:62 | resources :users |  |  |
| .@bundler | POST | /users | app/controllers/users_controller.rb::UsersController.create | config/routes.rb:62 | resources :users |  |  |
| .@bundler | GET | /users/:id/edit | app/controllers/users_controller.rb::UsersController.edit | config/routes.rb:62 | resources :users |  |  |
| .@bundler | PATCH | /users/:id | app/controllers/users_controller.rb::UsersController.update | config/routes.rb:62 | resources :users |  |  |
| .@bundler | PUT | /users/:id | app/controllers/users_controller.rb::UsersController.update | config/routes.rb:62 | resources :users |  |  |
| .@bundler | DELETE | /users/:id | app/controllers/users_controller.rb::UsersController.destroy | config/routes.rb:62 | resources :users |  |  |
| .@bundler | PATCH | /users/:user_id/send_reset_password | app/controllers/users_send_reset_password_controller.rb::UsersSendResetPasswordController.update | config/routes.rb:63 | resource :send_reset_password |  |  |
| .@bundler | PUT | /users/:user_id/send_reset_password | app/controllers/users_send_reset_password_controller.rb::UsersSendResetPasswordController.update | config/routes.rb:63 | resource :send_reset_password |  |  |
| .@bundler | GET | /user_signature/edit | app/controllers/user_signatures_controller.rb::UserSignaturesController.edit | config/routes.rb:65 | resource :user_signature |  |  |
| .@bundler | PATCH | /user_signature | app/controllers/user_signatures_controller.rb::UserSignaturesController.update | config/routes.rb:65 | resource :user_signature |  |  |
| .@bundler | PUT | /user_signature | app/controllers/user_signatures_controller.rb::UserSignaturesController.update | config/routes.rb:65 | resource :user_signature |  |  |
| .@bundler | DELETE | /user_signature | app/controllers/user_signatures_controller.rb::UserSignaturesController.destroy | config/routes.rb:65 | resource :user_signature |  |  |
| .@bundler | GET | /user_initials/edit | app/controllers/user_initials_controller.rb::UserInitialsController.edit | config/routes.rb:66 | resource :user_initials |  |  |
| .@bundler | PATCH | /user_initials | app/controllers/user_initials_controller.rb::UserInitialsController.update | config/routes.rb:66 | resource :user_initials |  |  |
| .@bundler | PUT | /user_initials | app/controllers/user_initials_controller.rb::UserInitialsController.update | config/routes.rb:66 | resource :user_initials |  |  |
| .@bundler | DELETE | /user_initials | app/controllers/user_initials_controller.rb::UserInitialsController.destroy | config/routes.rb:66 | resource :user_initials |  |  |
| .@bundler | GET | /submissions/archived | app/controllers/submissions_archived_controller.rb::SubmissionsArchivedController.index | config/routes.rb:67 | submissions/archived |  |  |
| .@bundler | GET | /submissions | app/controllers/submissions_dashboard_controller.rb::SubmissionsDashboardController.index | config/routes.rb:68 | resources :submissions |  |  |
| .@bundler | GET | /submissions/:id | app/controllers/submissions_controller.rb::SubmissionsController.show | config/routes.rb:69 | resources :submissions |  |  |
| .@bundler | DELETE | /submissions/:id | app/controllers/submissions_controller.rb::SubmissionsController.destroy | config/routes.rb:69 | resources :submissions |  |  |
| .@bundler | POST | /submissions/:submission_id/unarchive | app/controllers/submissions_unarchive_controller.rb::SubmissionsUnarchiveController.create | config/routes.rb:70 | resources :unarchive |  |  |
| .@bundler | GET | /submissions/:submission_id/events | app/controllers/submission_events_controller.rb::SubmissionEventsController.index | config/routes.rb:71 | resources :events |  |  |
| .@bundler | GET | /submissions/:submission_id/download | app/controllers/submissions_download_controller.rb::SubmissionsDownloadController.index | config/routes.rb:72 | resources :download |  |  |
| .@bundler | POST | /submissions/:submission_id/resend_email | app/controllers/submissions_resend_email_controller.rb::SubmissionsResendEmailController.create | config/routes.rb:73 | resources :resend_email |  |  |
| .@bundler | GET | /submissions/:id/:tab | app/controllers/submissions_controller.rb::SubmissionsController.show | config/routes.rb:74 | :tab |  |  |
| .@bundler | GET | /submitters/:id/edit | app/controllers/submitters_controller.rb::SubmittersController.edit | config/routes.rb:76 | resources :submitters |  |  |
| .@bundler | PATCH | /submitters/:id | app/controllers/submitters_controller.rb::SubmittersController.update | config/routes.rb:76 | resources :submitters |  |  |
| .@bundler | PUT | /submitters/:id | app/controllers/submitters_controller.rb::SubmittersController.update | config/routes.rb:76 | resources :submitters |  |  |
| .@bundler | GET | /console_redirect | app/controllers/console_redirect_controller.rb::ConsoleRedirectController.index | config/routes.rb:77 | resources :console_redirect |  |  |
| .@bundler | GET | /upgrade | app/controllers/console_redirect_controller.rb::ConsoleRedirectController.index | config/routes.rb:78 | resources :upgrade |  |  |
| .@bundler | GET | /manage | app/controllers/console_redirect_controller.rb::ConsoleRedirectController.index | config/routes.rb:79 | resources :manage |  |  |
| .@bundler | POST | /testing_account | app/controllers/testing_accounts_controller.rb::TestingAccountsController.create | config/routes.rb:80 | resource :testing_account |  |  |
| .@bundler | DELETE | /testing_account | app/controllers/testing_accounts_controller.rb::TestingAccountsController.destroy | config/routes.rb:80 | resource :testing_account |  |  |
| .@bundler | GET | /testing_api_settings | app/controllers/testing_api_settings_controller.rb::TestingApiSettingsController.index | config/routes.rb:81 | resources :testing_api_settings |  |  |
| .@bundler | GET | /submitters_autocomplete | app/controllers/submitters_autocomplete_controller.rb::SubmittersAutocompleteController.index | config/routes.rb:82 | resources :submitters_autocomplete |  |  |
| .@bundler | PATCH | /submitters_resubmit/:id | app/controllers/submitters_resubmit_controller.rb::SubmittersResubmitController.update | config/routes.rb:83 | resources :submitters_resubmit |  |  |
| .@bundler | PUT | /submitters_resubmit/:id | app/controllers/submitters_resubmit_controller.rb::SubmittersResubmitController.update | config/routes.rb:83 | resources :submitters_resubmit |  |  |
| .@bundler | GET | /template_folders_autocomplete | app/controllers/template_folders_autocomplete_controller.rb::TemplateFoldersAutocompleteController.index | config/routes.rb:84 | resources :template_folders_autocomplete |  |  |
| .@bundler | GET | /webhook_secret/:id | app/controllers/webhook_secret_controller.rb::WebhookSecretController.show | config/routes.rb:85 | resources :webhook_secret |  |  |
| .@bundler | PATCH | /webhook_secret/:id | app/controllers/webhook_secret_controller.rb::WebhookSecretController.update | config/routes.rb:85 | resources :webhook_secret |  |  |
| .@bundler | PUT | /webhook_secret/:id | app/controllers/webhook_secret_controller.rb::WebhookSecretController.update | config/routes.rb:85 | resources :webhook_secret |  |  |
| .@bundler | GET | /webhook_hmac/:id | app/controllers/webhook_hmac_controller.rb::WebhookHmacController.show | config/routes.rb:86 | resources :webhook_hmac |  |  |
| .@bundler | PATCH | /webhook_preferences/:id | app/controllers/webhook_preferences_controller.rb::WebhookPreferencesController.update | config/routes.rb:87 | resources :webhook_preferences |  |  |
| .@bundler | PUT | /webhook_preferences/:id | app/controllers/webhook_preferences_controller.rb::WebhookPreferencesController.update | config/routes.rb:87 | resources :webhook_preferences |  |  |
| .@bundler | POST | /templates_upload | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create | config/routes.rb:88 | resource :templates_upload |  |  |
| .@bundler | GET | /new | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.show | config/routes.rb:90 | path: 'new' |  | a signed-in user |
| .@bundler | GET | /templates/archived | app/controllers/templates_archived_controller.rb::TemplatesArchivedController.index | config/routes.rb:92 | templates/archived |  |  |
| .@bundler | GET | /templates/shared | app/controllers/templates_shared_controller.rb::TemplatesSharedController.index | config/routes.rb:93 | templates/shared |  |  |
| .@bundler | GET | /folders/:id | app/controllers/template_folders_controller.rb::TemplateFoldersController.show | config/routes.rb:94 | resources :folders |  |  |
| .@bundler | GET | /folders/:id/edit | app/controllers/template_folders_controller.rb::TemplateFoldersController.edit | config/routes.rb:94 | resources :folders |  |  |
| .@bundler | PATCH | /folders/:id | app/controllers/template_folders_controller.rb::TemplateFoldersController.update | config/routes.rb:94 | resources :folders |  |  |
| .@bundler | PUT | /folders/:id | app/controllers/template_folders_controller.rb::TemplateFoldersController.update | config/routes.rb:94 | resources :folders |  |  |
| .@bundler | POST | /template_sharings_testing | app/controllers/template_sharings_testing_controller.rb::TemplateSharingsTestingController.create | config/routes.rb:95 | resources :template_sharings_testing |  |  |
| .@bundler | GET | /templates | app/controllers/templates_dashboard_controller.rb::TemplatesDashboardController.index | config/routes.rb:96 | resources :templates |  |  |
| .@bundler | GET | /submissions_filters/:name | app/controllers/submissions_filters_controller.rb::SubmissionsFiltersController.show | config/routes.rb:97 | resources :submissions_filters |  |  |
| .@bundler | GET | /templates/new | app/controllers/templates_controller.rb::TemplatesController.new | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | POST | /templates | app/controllers/templates_controller.rb::TemplatesController.create | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | GET | /templates/:id/edit | app/controllers/templates_controller.rb::TemplatesController.edit | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | PATCH | /templates/:id | app/controllers/templates_controller.rb::TemplatesController.update | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | PUT | /templates/:id | app/controllers/templates_controller.rb::TemplatesController.update | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | GET | /templates/:id | app/controllers/templates_controller.rb::TemplatesController.show | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | DELETE | /templates/:id | app/controllers/templates_controller.rb::TemplatesController.destroy | config/routes.rb:98 | resources :templates |  |  |
| .@bundler | GET | /templates/:template_id/clone/new | app/controllers/templates_clone_controller.rb::TemplatesCloneController.new | config/routes.rb:99 | resources :clone |  |  |
| .@bundler | POST | /templates/:template_id/clone | app/controllers/templates_clone_controller.rb::TemplatesCloneController.create | config/routes.rb:99 | resources :clone |  |  |
| .@bundler | GET | /templates/:template_id/debug | app/controllers/templates_debug_controller.rb::TemplatesDebugController.show | config/routes.rb:100 | resource :debug |  | development |
| .@bundler | GET | /templates/:template_id/documents | app/controllers/template_documents_controller.rb::TemplateDocumentsController.index | config/routes.rb:101 | resources :documents |  |  |
| .@bundler | POST | /templates/:template_id/documents | app/controllers/template_documents_controller.rb::TemplateDocumentsController.create | config/routes.rb:101 | resources :documents |  |  |
| .@bundler | POST | /templates/:template_id/documents_modify | app/controllers/template_documents_modify_controller.rb::TemplateDocumentsModifyController.create | config/routes.rb:102 | resources :documents_modify |  |  |
| .@bundler | GET | /templates/:template_id/documents_page_objects | app/controllers/template_documents_page_objects_controller.rb::TemplateDocumentsPageObjectsController.index | config/routes.rb:103 | resources :documents_page_objects |  |  |
| .@bundler | GET | /templates/:template_id/documents_crop | app/controllers/template_documents_crop_controller.rb::TemplateDocumentsCropController.index | config/routes.rb:104 | resources :documents_crop |  |  |
| .@bundler | POST | /templates/:template_id/documents_crop | app/controllers/template_documents_crop_controller.rb::TemplateDocumentsCropController.create | config/routes.rb:104 | resources :documents_crop |  |  |
| .@bundler | POST | /templates/:template_id/clone_and_replace | app/controllers/templates_clone_and_replace_controller.rb::TemplatesCloneAndReplaceController.create | config/routes.rb:105 | resources :clone_and_replace |  |  |
| .@bundler | POST | /templates/:template_id/detect_fields | app/controllers/templates_detect_fields_controller.rb::TemplatesDetectFieldsController.create | config/routes.rb:106 | resources :detect_fields |  | not multitenant |
| .@bundler | POST | /templates/:template_id/restore | app/controllers/templates_restore_controller.rb::TemplatesRestoreController.create | config/routes.rb:107 | resources :restore |  |  |
| .@bundler | GET | /templates/:template_id/archived | app/controllers/templates_archived_submissions_controller.rb::TemplatesArchivedSubmissionsController.index | config/routes.rb:108 | resources :archived |  |  |
| .@bundler | GET | /templates/:template_id/submissions/new | app/controllers/submissions_controller.rb::SubmissionsController.new | config/routes.rb:109 | resources :submissions |  |  |
| .@bundler | POST | /templates/:template_id/submissions | app/controllers/submissions_controller.rb::SubmissionsController.create | config/routes.rb:109 | resources :submissions |  |  |
| .@bundler | GET | /templates/:template_id/folder/edit | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.edit | config/routes.rb:110 | resource :folder |  |  |
| .@bundler | PATCH | /templates/:template_id/folder | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.update | config/routes.rb:110 | resource :folder |  |  |
| .@bundler | PUT | /templates/:template_id/folder | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.update | config/routes.rb:110 | resource :folder |  |  |
| .@bundler | GET | /templates/:template_id/preview | app/controllers/templates_preview_controller.rb::TemplatesPreviewController.show | config/routes.rb:111 | resource :preview |  |  |
| .@bundler | GET | /templates/:template_id/form | app/controllers/templates_form_preview_controller.rb::TemplatesFormPreviewController.show | config/routes.rb:112 | resource :form |  |  |
| .@bundler | GET | /templates/:template_id/code_modal | app/controllers/templates_code_modal_controller.rb::TemplatesCodeModalController.show | config/routes.rb:113 | resource :code_modal |  |  |
| .@bundler | GET | /templates/:template_id/preferences | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.show | config/routes.rb:114 | resource :preferences |  |  |
| .@bundler | POST | /templates/:template_id/preferences | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.create | config/routes.rb:114 | resource :preferences |  |  |
| .@bundler | DELETE | /templates/:template_id/preferences | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.destroy | config/routes.rb:114 | resource :preferences |  |  |
| .@bundler | GET | /templates/:template_id/versions | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.index | config/routes.rb:115 | resources :versions |  |  |
| .@bundler | GET | /templates/:template_id/versions/:id | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.show | config/routes.rb:115 | resources :versions |  |  |
| .@bundler | POST | /templates/:template_id/versions | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.create | config/routes.rb:115 | resources :versions |  |  |
| .@bundler | GET | /templates/:template_id/share_link | app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.show | config/routes.rb:116 | resource :share_link |  |  |
| .@bundler | POST | /templates/:template_id/share_link | app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.create | config/routes.rb:116 | resource :share_link |  |  |
| .@bundler | GET | /templates/:template_id/share_link_qr | app/controllers/templates_share_link_qr_controller.rb::TemplatesShareLinkQrController.show | config/routes.rb:117 | resource :share_link_qr |  |  |
| .@bundler | POST | /templates/:template_id/recipients | app/controllers/templates_recipients_controller.rb::TemplatesRecipientsController.create | config/routes.rb:118 | resources :recipients |  |  |
| .@bundler | POST | /templates/:template_id/prefillable_fields | app/controllers/templates_prefillable_fields_controller.rb::TemplatesPrefillableFieldsController.create | config/routes.rb:119 | resources :prefillable_fields |  |  |
| .@bundler | GET | /templates/:template_id/submissions_export | app/controllers/submissions_export_controller.rb::SubmissionsExportController.index | config/routes.rb:120 | resources :submissions_export |  |  |
| .@bundler | GET | /templates/:template_id/submissions_export/new | app/controllers/submissions_export_controller.rb::SubmissionsExportController.new | config/routes.rb:120 | resources :submissions_export |  |  |
| .@bundler | GET | /preview/:signed_key/:id | app/controllers/preview_document_page_controller.rb::PreviewDocumentPageController.show | config/routes.rb:122 | /preview/:signed_key |  |  |
| .@bundler | GET | /file/:signed_uuid/*filename | app/controllers/api/active_storage_blobs_proxy_controller.rb::Api::ActiveStorageBlobsProxyController.show | config/routes.rb:123 |  |  |  |
| .@bundler | GET | /blobs_proxy/:signed_uuid/*filename | app/controllers/api/active_storage_blobs_proxy_controller.rb::Api::ActiveStorageBlobsProxyController.show | config/routes.rb:125 |  |  |  |
| .@bundler | GET | /disk/:encoded_key/*filename |  | config/routes.rb:129 |  | active_storage/disk#show (Active Storage) | not multitenant, or a local environment |
| .@bundler | GET | /d/:slug | app/controllers/start_form_controller.rb::StartFormController.show | config/routes.rb:134 | resources :start_form |  |  |
| .@bundler | PATCH | /d/:slug | app/controllers/start_form_controller.rb::StartFormController.update | config/routes.rb:134 | resources :start_form |  |  |
| .@bundler | PUT | /d/:slug | app/controllers/start_form_controller.rb::StartFormController.update | config/routes.rb:134 | resources :start_form |  |  |
| .@bundler | GET | /d/:start_form_slug/completed | app/controllers/start_form_controller.rb::StartFormController.completed | config/routes.rb:135 | get :completed |  |  |
| .@bundler | PATCH | /resubmit_form | app/controllers/start_form_resubmit_controller.rb::StartFormResubmitController.update | config/routes.rb:138 | resource :resubmit_form |  |  |
| .@bundler | PUT | /resubmit_form | app/controllers/start_form_resubmit_controller.rb::StartFormResubmitController.update | config/routes.rb:138 | resource :resubmit_form |  |  |
| .@bundler | PATCH | /start_form_self/:id | app/controllers/start_form_self_controller.rb::StartFormSelfController.update | config/routes.rb:139 | resources :start_form_self |  |  |
| .@bundler | PUT | /start_form_self/:id | app/controllers/start_form_self_controller.rb::StartFormSelfController.update | config/routes.rb:139 | resources :start_form_self |  |  |
| .@bundler | POST | /submit_form_email_2fa | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.create | config/routes.rb:140 | resource :submit_form_email_2fa |  |  |
| .@bundler | PATCH | /submit_form_email_2fa | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.update | config/routes.rb:140 | resource :submit_form_email_2fa |  |  |
| .@bundler | PUT | /submit_form_email_2fa | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.update | config/routes.rb:140 | resource :submit_form_email_2fa |  |  |
| .@bundler | POST | /start_form_email_2fa_send | app/controllers/start_form_email_2fa_send_controller.rb::StartFormEmail2faSendController.create | config/routes.rb:141 | resources :start_form_email_2fa_send |  |  |
| .@bundler | GET | /success | app/controllers/submit_form_controller.rb::SubmitFormController.success | config/routes.rb:144 | get :success |  |  |
| .@bundler | GET | /s/:slug | app/controllers/submit_form_controller.rb::SubmitFormController.show | config/routes.rb:147 | path: 's', param: 'slug' |  |  |
| .@bundler | PATCH | /s/:slug | app/controllers/submit_form_controller.rb::SubmitFormController.update | config/routes.rb:147 | path: 's', param: 'slug' |  |  |
| .@bundler | PUT | /s/:slug | app/controllers/submit_form_controller.rb::SubmitFormController.update | config/routes.rb:147 | path: 's', param: 'slug' |  |  |
| .@bundler | GET | /s/:submit_form_slug/values | app/controllers/submit_form_values_controller.rb::SubmitFormValuesController.index | config/routes.rb:148 | resources :values |  |  |
| .@bundler | GET | /s/:submit_form_slug/download | app/controllers/submit_form_download_controller.rb::SubmitFormDownloadController.index | config/routes.rb:149 | resources :download |  |  |
| .@bundler | GET | /s/:submit_form_slug/documents | app/controllers/submit_form_completed_download_controller.rb::SubmitFormCompletedDownloadController.index | config/routes.rb:150 | resources :documents |  |  |
| .@bundler | POST | /s/:submit_form_slug/decline | app/controllers/submit_form_decline_controller.rb::SubmitFormDeclineController.create | config/routes.rb:151 | resources :decline |  |  |
| .@bundler | POST | /s/:submit_form_slug/delegate | app/controllers/submit_form_delegate_controller.rb::SubmitFormDelegateController.create | config/routes.rb:152 | resources :delegate |  |  |
| .@bundler | POST | /s/:submit_form_slug/invite | app/controllers/submit_form_invite_controller.rb::SubmitFormInviteController.create | config/routes.rb:153 | resources :invite |  |  |
| .@bundler | GET | /s/:submit_form_slug/metadata | app/controllers/submit_form_metadata_controller.rb::SubmitFormMetadataController.index | config/routes.rb:154 | resources :metadata |  |  |
| .@bundler | POST | /s/:submit_form_slug/click_email | app/controllers/submit_form_click_email_controller.rb::SubmitFormClickEmailController.create | config/routes.rb:155 | resource :click_email |  |  |
| .@bundler | POST | /s/:submit_form_slug/view | app/controllers/submit_form_view_controller.rb::SubmitFormViewController.create | config/routes.rb:156 | resources :view |  |  |
| .@bundler | POST | /s/:submit_form_slug/upload | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create | config/routes.rb:157 | resources :upload |  |  |
| .@bundler | POST | /s/:submit_form_slug/prefill_attachments | app/controllers/submit_form_prefill_attachments_controller.rb::SubmitFormPrefillAttachmentsController.create | config/routes.rb:158 | resources :prefill_attachments |  |  |
| .@bundler | GET | /s/:submit_form_slug/debug | app/controllers/submissions_debug_controller.rb::SubmissionsDebugController.index | config/routes.rb:159 | resources :debug |  | development |
| .@bundler | GET | /s/:submit_form_slug/completed | app/controllers/submit_form_controller.rb::SubmitFormController.completed | config/routes.rb:160 | get :completed |  |  |
| .@bundler | GET | /s/:submit_form_slug/delegated | app/controllers/submit_form_controller.rb::SubmitFormController.delegated | config/routes.rb:161 | get :delegated |  |  |
| .@bundler | GET | /p/:slug | app/controllers/submit_form_draw_signature_controller.rb::SubmitFormDrawSignatureController.show | config/routes.rb:164 | path: 'p' |  |  |
| .@bundler | GET | /e/:slug | app/controllers/submissions_preview_controller.rb::SubmissionsPreviewController.show | config/routes.rb:166 | path: 'e' |  |  |
| .@bundler | GET | /e/:submissions_preview_slug/completed | app/controllers/submissions_preview_controller.rb::SubmissionsPreviewController.completed | config/routes.rb:167 | get :completed |  |  |
| .@bundler | GET | /e/:submissions_preview_slug/download | app/controllers/submissions_preview_download_controller.rb::SubmissionsPreviewDownloadController.index | config/routes.rb:168 | resources :download |  |  |
| .@bundler | POST | /send_submission_email | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create | config/routes.rb:171 | resources :send_submission_email |  |  |
| .@bundler | GET | /submitters/:submitter_id/download | app/controllers/submitters_download_controller.rb::SubmittersDownloadController.index | config/routes.rb:174 | resources :download |  | a numeric id |
| .@bundler | POST | /submitters/:submitter_id/send_email | app/controllers/submitters_send_email_controller.rb::SubmittersSendEmailController.create | config/routes.rb:175 | resources :send_email |  |  |
| .@bundler | GET | /submitters/:submitter_slug/download | app/controllers/submit_form_completed_download_controller.rb::SubmitFormCompletedDownloadController.index | config/routes.rb:179 | resources :download |  |  |
| .@bundler | GET | /settings | app/controllers/settings_controller.rb::SettingsController.index | config/routes.rb:182 | resources :settings |  |  |
| .@bundler | GET | /settings/storage | app/controllers/storage_settings_controller.rb::StorageSettingsController.index | config/routes.rb:186 | resources :storage |  | not multitenant |
| .@bundler | POST | /settings/storage | app/controllers/storage_settings_controller.rb::StorageSettingsController.create | config/routes.rb:186 | resources :storage |  | not multitenant |
| .@bundler | POST | /settings/search_entries_reindex | app/controllers/search_entries_reindex_controller.rb::SearchEntriesReindexController.create | config/routes.rb:187 | resources :search_entries_reindex |  | not multitenant |
| .@bundler | GET | /settings/sms | app/controllers/sms_settings_controller.rb::SmsSettingsController.index | config/routes.rb:188 | resources :sms |  | not multitenant |
| .@bundler | GET | /settings/mcp | app/controllers/mcp_settings_controller.rb::McpSettingsController.index | config/routes.rb:189 | resources :mcp |  | not multitenant |
| .@bundler | GET | /settings/mcp/new | app/controllers/mcp_settings_controller.rb | config/routes.rb:189 | resources :mcp |  | not multitenant |
| .@bundler | POST | /settings/mcp | app/controllers/mcp_settings_controller.rb::McpSettingsController.create | config/routes.rb:189 | resources :mcp |  | not multitenant |
| .@bundler | DELETE | /settings/mcp/:id | app/controllers/mcp_settings_controller.rb::McpSettingsController.destroy | config/routes.rb:189 | resources :mcp |  | not multitenant |
| .@bundler | GET | /settings/api | app/controllers/api_settings_controller.rb::ApiSettingsController.index | config/routes.rb:192 | resources :api |  | demo or not multitenant |
| .@bundler | POST | /settings/api | app/controllers/api_settings_controller.rb::ApiSettingsController.create | config/routes.rb:192 | resources :api |  | demo or not multitenant |
| .@bundler | GET | /settings/reveal_access_token | app/controllers/reveal_access_token_controller.rb::RevealAccessTokenController.show | config/routes.rb:193 | resource :reveal_access_token |  | demo or not multitenant |
| .@bundler | POST | /settings/reveal_access_token | app/controllers/reveal_access_token_controller.rb::RevealAccessTokenController.create | config/routes.rb:193 | resource :reveal_access_token |  | demo or not multitenant |
| .@bundler | GET | /settings/email | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.index | config/routes.rb:195 | resources :email |  |  |
| .@bundler | POST | /settings/email | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.create | config/routes.rb:195 | resources :email |  |  |
| .@bundler | DELETE | /settings/email/:id | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.destroy | config/routes.rb:195 | resources :email |  |  |
| .@bundler | GET | /settings/sso | app/controllers/sso_settings_controller.rb::SsoSettingsController.index | config/routes.rb:196 | resources :sso |  |  |
| .@bundler | GET | /settings/notifications | app/controllers/notifications_settings_controller.rb::NotificationsSettingsController.index | config/routes.rb:197 | resources :notifications |  |  |
| .@bundler | POST | /settings/notifications | app/controllers/notifications_settings_controller.rb::NotificationsSettingsController.create | config/routes.rb:197 | resources :notifications |  |  |
| .@bundler | GET | /settings/esign | app/controllers/esign_settings_controller.rb::EsignSettingsController.show | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | GET | /settings/esign/new | app/controllers/esign_settings_controller.rb::EsignSettingsController.new | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | POST | /settings/esign | app/controllers/esign_settings_controller.rb::EsignSettingsController.create | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | PATCH | /settings/esign | app/controllers/esign_settings_controller.rb::EsignSettingsController.update | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | PUT | /settings/esign | app/controllers/esign_settings_controller.rb::EsignSettingsController.update | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | DELETE | /settings/esign | app/controllers/esign_settings_controller.rb::EsignSettingsController.destroy | config/routes.rb:198 | resource :esign |  |  |
| .@bundler | GET | /settings/users | app/controllers/users_controller.rb::UsersController.index | config/routes.rb:199 | resources :users |  |  |
| .@bundler | GET | /settings/users/:status | app/controllers/users_controller.rb::UsersController.index | config/routes.rb:200 | users/:status |  |  |
| .@bundler | GET | /settings/personalization | app/controllers/personalization_settings_controller.rb::PersonalizationSettingsController.show | config/routes.rb:204 | resource :personalization |  |  |
| .@bundler | POST | /settings/personalization | app/controllers/personalization_settings_controller.rb::PersonalizationSettingsController.create | config/routes.rb:204 | resource :personalization |  |  |
| .@bundler | GET | /settings/webhooks | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.index | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | GET | /settings/webhooks/new | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.new | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | POST | /settings/webhooks | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.create | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | GET | /settings/webhooks/:id | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.show | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | PATCH | /settings/webhooks/:id | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.update | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | PUT | /settings/webhooks/:id | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.update | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | DELETE | /settings/webhooks/:id | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.destroy | config/routes.rb:205 | resources :webhooks |  |  |
| .@bundler | POST | /settings/webhooks/:webhook_id/resend | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.resend | config/routes.rb:206 | post :resend |  |  |
| .@bundler | GET | /settings/webhooks/:webhook_id/events/:id | app/controllers/webhook_events_controller.rb::WebhookEventsController.show | config/routes.rb:208 | resources :events |  |  |
| .@bundler | POST | /settings/webhooks/:webhook_id/events/:id/resend | app/controllers/webhook_events_controller.rb::WebhookEventsController.resend | config/routes.rb:209 | post :resend |  |  |
| .@bundler | POST | /settings/webhooks/:webhook_id/events/:id/refresh | app/controllers/webhook_events_controller.rb::WebhookEventsController.refresh | config/routes.rb:210 | post :refresh |  |  |
| .@bundler | GET | /settings/account | app/controllers/accounts_controller.rb::AccountsController.show | config/routes.rb:213 | resource :account |  |  |
| .@bundler | PATCH | /settings/account | app/controllers/accounts_controller.rb::AccountsController.update | config/routes.rb:213 | resource :account |  |  |
| .@bundler | PUT | /settings/account | app/controllers/accounts_controller.rb::AccountsController.update | config/routes.rb:213 | resource :account |  |  |
| .@bundler | DELETE | /settings/account | app/controllers/accounts_controller.rb::AccountsController.destroy | config/routes.rb:213 | resource :account |  |  |
| .@bundler | GET | /settings/profile | app/controllers/profile_controller.rb::ProfileController.index | config/routes.rb:214 | resources :profile |  |  |
| .@bundler | PATCH | /settings/profile/update_contact | app/controllers/profile_controller.rb::ProfileController.update_contact | config/routes.rb:216 | patch :update_contact |  |  |
| .@bundler | PATCH | /settings/profile/update_password | app/controllers/profile_controller.rb::ProfileController.update_password | config/routes.rb:217 | patch :update_password |  |  |
| .@bundler | GET | /mcp | app/controllers/mcp_controller.rb::McpController.call | config/routes.rb:223 |  |  |  |
| .@bundler | POST | /mcp | app/controllers/mcp_controller.rb::McpController.call | config/routes.rb:223 |  |  |  |
| .@bundler | GET | /js/:filename | app/controllers/embed_scripts_controller.rb::EmbedScriptsController.show | config/routes.rb:225 |  |  |  |

### page

| module | template | rendered_by | route | also | only |
| --- | --- | --- | --- | --- | --- |
| .@bundler | app/views/pages/landing.html.erb | app/controllers/dashboard_controller.rb::DashboardController.maybe_render_landing | / |  |  |
| .@bundler | app/views/templates_dashboard/index.html.erb | app/controllers/templates_dashboard_controller.rb::TemplatesDashboardController.index | /templates | / and /dashboard |  |
| .@bundler | app/views/submissions_dashboard/index.html.erb | app/controllers/submissions_dashboard_controller.rb::SubmissionsDashboardController.index | /submissions | / when the cookie dashboard_view is submissions |  |
| .@bundler | app/views/devise/sessions/new.html.erb | app/controllers/sessions_controller.rb | /sign_in |  |  |
| .@bundler | app/views/devise/sessions/otp.html.erb | app/controllers/sessions_controller.rb::SessionsController.create | /sign_in |  |  |
| .@bundler | app/views/devise/passwords/new.html.erb | app/controllers/passwords_controller.rb | /password/new |  |  |
| .@bundler | app/views/devise/passwords/edit.html.erb | app/controllers/passwords_controller.rb | /password/edit |  |  |
| .@bundler | app/views/invitations/edit.html.erb | app/controllers/invitations_controller.rb | /invitation |  |  |
| .@bundler | app/views/setup/index.html.erb | app/controllers/setup_controller.rb::SetupController.index | /setup |  |  |
| .@bundler | app/views/newsletters/show.html.erb | app/controllers/newsletters_controller.rb::NewslettersController.show | /newsletter |  |  |
| .@bundler | app/views/mfa_setup/show.html.erb | app/controllers/mfa_setup_controller.rb::MfaSetupController.show | /mfa_setup |  |  |
| .@bundler | app/views/mfa_setup/new.html.erb | app/controllers/mfa_setup_controller.rb::MfaSetupController.new | /mfa_setup/new |  |  |
| .@bundler | app/views/mfa_setup/edit.html.erb | app/controllers/mfa_setup_controller.rb::MfaSetupController.edit | /mfa_setup/edit |  |  |
| .@bundler | app/views/search/index.html.erb | app/controllers/search_controller.rb::SearchController.index | /search |  |  |
| .@bundler | app/views/templates/new.html.erb | app/controllers/templates_controller.rb::TemplatesController.new | /templates/new |  |  |
| .@bundler | app/views/templates/show.html.erb | app/controllers/templates_controller.rb::TemplatesController.show | /templates/:id |  |  |
| .@bundler | app/views/templates/edit.html.erb | app/controllers/templates_controller.rb::TemplatesController.edit | /templates/:id/edit |  |  |
| .@bundler | app/views/templates_archived/index.html.erb | app/controllers/templates_archived_controller.rb::TemplatesArchivedController.index | /templates/archived |  |  |
| .@bundler | app/views/templates_shared/index.html.erb | app/controllers/templates_shared_controller.rb::TemplatesSharedController.index | /templates/shared |  |  |
| .@bundler | app/views/templates_archived_submissions/index.html.erb | app/controllers/templates_archived_submissions_controller.rb::TemplatesArchivedSubmissionsController.index | /templates/:template_id/archived |  |  |
| .@bundler | app/views/templates_clone/new.html.erb | app/controllers/templates_clone_controller.rb::TemplatesCloneController.new | /templates/:template_id/clone/new |  |  |
| .@bundler | app/views/templates_code_modal/show.html.erb | app/controllers/templates_code_modal_controller.rb::TemplatesCodeModalController.show | /templates/:template_id/code_modal |  |  |
| .@bundler | app/views/templates_folders/edit.html.erb | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.edit | /templates/:template_id/folder/edit |  |  |
| .@bundler | app/views/templates_form_preview/show.html.erb | app/controllers/templates_form_preview_controller.rb::TemplatesFormPreviewController.show | /templates/:template_id/form |  |  |
| .@bundler | app/views/templates_preferences/show.html.erb | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.show | /templates/:template_id/preferences |  |  |
| .@bundler | app/views/templates_preview/show.html.erb | app/controllers/templates_preview_controller.rb::TemplatesPreviewController.show | /templates/:template_id/preview |  |  |
| .@bundler | app/views/templates_share_link/show.html.erb | app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.show | /templates/:template_id/share_link |  |  |
| .@bundler | app/views/templates_share_link_qr/show.html.erb | app/controllers/templates_share_link_qr_controller.rb::TemplatesShareLinkQrController.show | /templates/:template_id/share_link_qr |  |  |
| .@bundler | app/views/templates_share_link_qr/disabled.html.erb | app/controllers/templates_share_link_qr_controller.rb::TemplatesShareLinkQrController.show | /templates/:template_id/share_link_qr |  |  |
| .@bundler | app/views/templates_uploads/show.html.erb | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.show | /new |  |  |
| .@bundler | app/views/template_folders/show.html.erb | app/controllers/template_folders_controller.rb::TemplateFoldersController.show | /folders/:id |  |  |
| .@bundler | app/views/template_folders/edit.html.erb | app/controllers/template_folders_controller.rb::TemplateFoldersController.edit | /folders/:id/edit |  |  |
| .@bundler | app/views/submissions/new.html.erb | app/controllers/submissions_controller.rb::SubmissionsController.new | /templates/:template_id/submissions/new |  |  |
| .@bundler | app/views/submissions/show.html.erb | app/controllers/submissions_controller.rb::SubmissionsController.show | /submissions/:id | /e/:slug, rendered by SubmissionsPreviewController |  |
| .@bundler | app/views/submissions_archived/index.html.erb | app/controllers/submissions_archived_controller.rb::SubmissionsArchivedController.index | /submissions/archived |  |  |
| .@bundler | app/views/submissions_export/new.html.erb | app/controllers/submissions_export_controller.rb::SubmissionsExportController.new | /templates/:template_id/submissions_export/new |  |  |
| .@bundler | app/views/submissions_filters/status.html.erb | app/controllers/submissions_filters_controller.rb::SubmissionsFiltersController.show | /submissions_filters/:name | author, completed_at, created_at and folder, by the name of the path |  |
| .@bundler | app/views/submission_events/index.html.erb | app/controllers/submission_events_controller.rb::SubmissionEventsController.index | /submissions/:submission_id/events |  |  |
| .@bundler | app/views/submitters/edit.html.erb | app/controllers/submitters_controller.rb::SubmittersController.edit | /submitters/:id/edit |  |  |
| .@bundler | app/views/settings/index.html.erb | app/controllers/settings_controller.rb::SettingsController.index | /settings |  |  |
| .@bundler | app/views/profile/index.html.erb | app/controllers/profile_controller.rb::ProfileController.index | /settings/profile |  |  |
| .@bundler | app/views/accounts/show.html.erb | app/controllers/accounts_controller.rb::AccountsController.show | /settings/account |  |  |
| .@bundler | app/views/email_smtp_settings/index.html.erb | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.index | /settings/email |  |  |
| .@bundler | app/views/storage_settings/index.html.erb | app/controllers/storage_settings_controller.rb::StorageSettingsController.index | /settings/storage |  |  |
| .@bundler | app/views/notifications_settings/index.html.erb | app/controllers/notifications_settings_controller.rb::NotificationsSettingsController.index | /settings/notifications |  |  |
| .@bundler | app/views/esign_settings/show.html.erb | app/controllers/esign_settings_controller.rb::EsignSettingsController.show | /settings/esign |  |  |
| .@bundler | app/views/esign_settings/new.html.erb | app/controllers/esign_settings_controller.rb::EsignSettingsController.new | /settings/esign/new |  |  |
| .@bundler | app/views/personalization_settings/show.html.erb | app/controllers/personalization_settings_controller.rb::PersonalizationSettingsController.show | /settings/personalization |  |  |
| .@bundler | app/views/users/index.html.erb | app/controllers/users_controller.rb::UsersController.index | /settings/users |  |  |
| .@bundler | app/views/users/new.html.erb | app/controllers/users_controller.rb::UsersController.new | /users/new |  |  |
| .@bundler | app/views/users/edit.html.erb | app/controllers/users_controller.rb::UsersController.edit | /users/:id/edit |  |  |
| .@bundler | app/views/user_signatures/edit.html.erb | app/controllers/user_signatures_controller.rb::UserSignaturesController.edit | /user_signature/edit |  |  |
| .@bundler | app/views/user_initials/edit.html.erb | app/controllers/user_initials_controller.rb::UserInitialsController.edit | /user_initials/edit |  |  |
| .@bundler | app/views/api_settings/index.html.erb | app/controllers/api_settings_controller.rb::ApiSettingsController.index | /settings/api |  |  |
| .@bundler | app/views/reveal_access_token/show.html.erb | app/controllers/reveal_access_token_controller.rb::RevealAccessTokenController.show | /settings/reveal_access_token |  |  |
| .@bundler | app/views/testing_api_settings/index.html.erb | app/controllers/testing_api_settings_controller.rb::TestingApiSettingsController.index | /testing_api_settings |  |  |
| .@bundler | app/views/webhook_settings/index.html.erb | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.index | /settings/webhooks |  | with more than one webhook URL |
| .@bundler | app/views/webhook_settings/show.html.erb | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.show | /settings/webhooks/:id | /settings/webhooks with at most one URL |  |
| .@bundler | app/views/webhook_settings/new.html.erb | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.new | /settings/webhooks/new |  |  |
| .@bundler | app/views/webhook_events/show.html.erb | app/controllers/webhook_events_controller.rb::WebhookEventsController.show | /settings/webhooks/:webhook_id/events/:id |  |  |
| .@bundler | app/views/webhook_secret/show.erb | app/controllers/webhook_secret_controller.rb::WebhookSecretController.show | /webhook_secret/:id |  |  |
| .@bundler | app/views/webhook_hmac/show.html.erb | app/controllers/webhook_hmac_controller.rb::WebhookHmacController.show | /webhook_hmac/:id |  |  |
| .@bundler | app/views/sso_settings/index.html.erb | app/controllers/sso_settings_controller.rb::SsoSettingsController.index | /settings/sso |  |  |
| .@bundler | app/views/sms_settings/index.html.erb | app/controllers/sms_settings_controller.rb::SmsSettingsController.index | /settings/sms |  |  |
| .@bundler | app/views/mcp_settings/index.html.erb | app/controllers/mcp_settings_controller.rb::McpSettingsController.index | /settings/mcp |  |  |
| .@bundler | app/views/mcp_settings/new.html.erb | app/controllers/mcp_settings_controller.rb | /settings/mcp/new |  |  |
| .@bundler | app/views/start_form/show.html.erb | app/controllers/start_form_controller.rb::StartFormController.show | /d/:slug | private, email_verification and error, by its state |  |
| .@bundler | app/views/start_form/completed.html.erb | app/controllers/start_form_controller.rb::StartFormController.completed | /d/:start_form_slug/completed |  |  |
| .@bundler | app/views/submit_form/show.html.erb | app/controllers/submit_form_controller.rb::SubmitFormController.show | /s/:slug | email_2fa, awaiting, archived, expired and declined, by its state |  |
| .@bundler | app/views/submit_form/completed.html.erb | app/controllers/submit_form_controller.rb::SubmitFormController.completed | /s/:submit_form_slug/completed |  |  |
| .@bundler | app/views/submit_form/delegated.html.erb | app/controllers/submit_form_controller.rb::SubmitFormController.delegated | /s/:submit_form_slug/delegated |  |  |
| .@bundler | app/views/submit_form/success.html.erb | app/controllers/submit_form_controller.rb::SubmitFormController.success | /success |  |  |
| .@bundler | app/views/send_submission_email/success.html.erb | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create | /send_submission_email |  |  |
| .@bundler | app/views/submit_form_draw_signature/show.html.erb | app/controllers/submit_form_draw_signature_controller.rb::SubmitFormDrawSignatureController.show | /p/:slug |  |  |
| .@bundler | app/views/submissions_preview/completed.html.erb | app/controllers/submissions_preview_controller.rb::SubmissionsPreviewController.completed | /e/:submissions_preview_slug/completed |  |  |
| .@bundler | app/views/pwa/manifest.json.erb | app/controllers/pwa_controller.rb | /manifest |  |  |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Sign in form | app/views/devise/sessions/new.html.erb | app/views/devise/sessions/new.html.erb:5 | POST /sign_in |
| One-time code form | app/views/devise/sessions/otp.html.erb | app/views/devise/sessions/otp.html.erb:11 | POST /sign_in |
| Sign out | app/views/shared/_navbar.html.erb | app/views/shared/_navbar.html.erb:85 | DELETE /sign_out |
| Setup form | app/views/setup/index.html.erb | app/views/setup/index.html.erb:6 | POST /setup |
| Upload button | app/views/templates/_upload_button.html.erb | app/views/templates/_upload_button.html.erb:1 | POST /templates_upload |
| Drop on a template | app/javascript/elements/dashboard_dropzone.js | app/javascript/elements/dashboard_dropzone.js:140 | PUT /templates/:template_id/folder |
| Template editor | app/views/templates/edit.html.erb | app/views/templates/edit.html.erb:14 | mounts the Vue builder, which saves with PUT /templates/:id |
| Detect fields | app/javascript/template_builder/builder.vue | app/javascript/template_builder/builder.vue:3904 | POST /templates/:template_id/detect_fields |
| Add recipients, detailed | app/views/submissions/_detailed_form.html.erb | app/views/submissions/_detailed_form.html.erb:2 | POST /templates/:template_id/submissions |
| Add recipients, by e-mail | app/views/submissions/_email_form.html.erb | app/views/submissions/_email_form.html.erb:1 | POST /templates/:template_id/submissions |
| Add recipients, by phone | app/views/submissions/_phone_form.html.erb | app/views/submissions/_phone_form.html.erb:1 | POST /templates/:template_id/submissions |
| Sign it yourself | app/views/templates/show.html.erb | app/views/templates/show.html.erb:116 | PUT /start_form_self/:id |
| Archive a template | app/views/templates/_title.html.erb | app/views/templates/_title.html.erb:143 | DELETE /templates/:id |
| Restore a template | app/views/templates/_title.html.erb | app/views/templates/_title.html.erb:141 | POST /templates/:template_id/restore |
| Clone form | app/views/templates_clone/_form.html.erb | app/views/templates_clone/_form.html.erb:1 | POST /templates/:template_id/clone |
| Share link switch | app/views/templates_share_link/show.html.erb | app/views/templates_share_link/show.html.erb:11 | POST /templates/:template_id/share_link |
| Template preferences | app/views/templates_preferences/show.html.erb | app/views/templates_preferences/show.html.erb:23 | POST /templates/:template_id/preferences |
| Export as XLSX | app/views/submissions_export/new.html.erb | app/views/submissions_export/new.html.erb:4 | GET /templates/:template_id/submissions_export |
| Export as CSV | app/views/submissions_export/new.html.erb | app/views/submissions_export/new.html.erb:18 | GET /templates/:template_id/submissions_export |
| Download of a submission | app/views/submissions/show.html.erb | app/views/submissions/show.html.erb:62 | GET /submissions/:submission_id/download |
| Re-send the invitation | app/views/submissions/show.html.erb | app/views/submissions/show.html.erb:302 | POST /submitters/:submitter_id/send_email |
| Archive a submission | app/views/templates/_submission.html.erb | app/views/templates/_submission.html.erb:107 | DELETE /submissions/:id |
| Unarchive a submission | app/views/submissions/show.html.erb | app/views/submissions/show.html.erb:26 | POST /submissions/:submission_id/unarchive |
| Edit of a recipient | app/views/submitters/edit.html.erb | app/views/submitters/edit.html.erb:3 | PATCH /submitters/:id |
| Start form | app/views/start_form/show.html.erb | app/views/start_form/show.html.erb:31 | PUT /d/:slug, or PUT /resubmit_form |
| Signing form steps | app/javascript/submission_form/form.vue | app/javascript/submission_form/form.vue:1714 | PUT /s/:slug |
| Decline form | app/views/submit_form/_decline_form.html.erb | app/views/submit_form/_decline_form.html.erb:1 | POST /s/:submit_form_slug/decline |
| Delegate form | app/views/submit_form/_delegate_form.html.erb | app/views/submit_form/_delegate_form.html.erb:1 | POST /s/:submit_form_slug/delegate |
| Send verification code | app/views/submit_form/email_2fa.html.erb | app/views/submit_form/email_2fa.html.erb:67 | PUT /submit_form_email_2fa |
| Code form | app/views/submit_form/email_2fa.html.erb | app/views/submit_form/email_2fa.html.erb:34 | POST /submit_form_email_2fa |
| Send copy to email | app/views/submit_form/completed.html.erb | app/views/submit_form/completed.html.erb:25 | POST /send_submission_email |
| Draw signature form | app/views/submit_form_draw_signature/show.html.erb | app/views/submit_form_draw_signature/show.html.erb:18 | POST /s/:submit_form_slug/upload, then PUT /s/:slug |
| New user form | app/views/users/_form.html.erb | app/views/users/_form.html.erb:1 | POST /users, or PATCH /users/:id |
| Storage form | app/views/storage_settings/index.html.erb | app/views/storage_settings/index.html.erb:10 | POST /settings/storage |
| SMTP form | app/views/email_smtp_settings/index.html.erb | app/views/email_smtp_settings/index.html.erb:7 | POST /settings/email |
| Webhook form | app/views/webhook_settings/show.html.erb | app/views/webhook_settings/show.html.erb:37 | PATCH /settings/webhooks/:id, or POST /settings/webhooks |
| Test Webhook | app/views/webhook_settings/show.html.erb | app/views/webhook_settings/show.html.erb:136 | POST /settings/webhooks/:webhook_id/resend |
| Rotate the API key | app/views/api_settings/index.html.erb | app/views/api_settings/index.html.erb:31 | POST /settings/api |
| Reveal the API key | app/views/reveal_access_token/show.html.erb | app/views/reveal_access_token/show.html.erb:3 | POST /settings/reveal_access_token |
| New MCP token | app/views/mcp_settings/new.html.erb | app/views/mcp_settings/new.html.erb:2 | POST /settings/mcp |
| Verify a signed PDF | app/views/esign_settings/show.html.erb | app/views/esign_settings/show.html.erb:14 | POST /verify_pdf_signature |
| Upload of a certificate | app/views/esign_settings/new.html.erb | app/views/esign_settings/new.html.erb:2 | POST /settings/esign |
| Timestamp server form | app/views/esign_settings/show.html.erb | app/views/esign_settings/show.html.erb:118 | POST /timestamp_server |
| Build search index | app/views/accounts/show.html.erb | app/views/accounts/show.html.erb:290 | POST /settings/search_entries_reindex |
| Test mode switch | app/views/shared/_test_mode_toggle.html.erb | app/views/shared/_test_mode_toggle.html.erb:2 | POST or DELETE /testing_account |

### main

| module | symbol | how |
| --- | --- | --- |
| .@bundler | config.ru | Rack entry: puma -C config/puma.rb, or rails s |
| .@bundler | config/puma.rb | the Puma configuration loads config/dotenv.rb and the redis_server and sidekiq_embed plugins |
| .@bundler | lib/puma/plugin/sidekiq_embed.rb::start_sidekiq! | Sidekiq embedded in the Puma process |
| .@bundler | Rakefile | rake tasks of Rails and shakapacker |
| docuseal | app/javascript/application.js | webpack entry of the signed-in pages |
| docuseal | app/javascript/form.js | webpack entry of the signing pages |
| docuseal | app/javascript/draw.js | webpack entry of the draw signature page |
| docuseal | app/javascript/rollbar.js | webpack entry loaded with ROLLBAR_CLIENT_TOKEN |
| docuseal | app/javascript/native.js | webpack entry by its place (source_entry_path is /); imported by form.js |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| .@bundler | ProcessSubmissionExpiredJob at the submission's expire_at | app/jobs/process_submission_expired_job.rb::ProcessSubmissionExpiredJob.perform | lib/submissions/create_from_submitters.rb:185 | once per submission (perform_at); also from lib/submissions.rb, lib/submitters/start_form.rb and the submissions API |
| .@bundler | retry of a webhook delivery after 2^attempt minutes | app/jobs/send_form_completed_webhook_request_job.rb::SendFormCompletedWebhookRequestJob.perform | app/jobs/send_form_completed_webhook_request_job.rb:35 | perform_in, in each of the 11 webhook jobs |
| .@bundler | check that the forked redis-server is alive | lib/puma/plugin/redis_server.rb::monitor_redis | lib/puma/plugin/redis_server.rb:29 | 5 seconds |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| .@bundler | Sidekiq job of the default queue | app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.perform | lib/submitters/submit_values.rb:41 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/process_submission_expired_job.rb::ProcessSubmissionExpiredJob.perform | lib/submissions.rb:140 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/send_submitter_invitation_email_job.rb::SendSubmitterInvitationEmailJob.perform | lib/submitters.rb:195 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/send_submitter_verification_email_job.rb::SendSubmitterVerificationEmailJob.perform | app/controllers/submit_form_email_2fas_controller.rb:45 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/send_confirmation_instructions_job.rb::SendConfirmationInstructionsJob.perform | app/controllers/profile_controller.rb:13 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/reindex_all_search_entries_job.rb::ReindexAllSearchEntriesJob.perform | app/controllers/search_entries_reindex_controller.rb:7 |  |
| .@bundler | Sidekiq job of the default queue | app/jobs/reindex_search_entry_job.rb::ReindexSearchEntryJob.perform | lib/search_entries.rb:23 |  |
| .@bundler | Sidekiq job of the default queue, without retry | app/jobs/send_test_webhook_request_job.rb::SendTestWebhookRequestJob.perform | app/controllers/webhook_settings_controller.rb:71 |  |
| .@bundler | webhooks queue, form.started | app/jobs/send_form_started_webhook_request_job.rb::SendFormStartedWebhookRequestJob.perform | lib/webhook_urls.rb:5 |  |
| .@bundler | webhooks queue, form.completed | app/jobs/send_form_completed_webhook_request_job.rb::SendFormCompletedWebhookRequestJob.perform | app/jobs/process_submitter_completion_job.rb:105 |  |
| .@bundler | webhooks queue, form.declined | app/jobs/send_form_declined_webhook_request_job.rb::SendFormDeclinedWebhookRequestJob.perform | lib/webhook_urls.rb:7 |  |
| .@bundler | webhooks queue, form.viewed | app/jobs/send_form_viewed_webhook_request_job.rb::SendFormViewedWebhookRequestJob.perform | lib/webhook_urls.rb:8 |  |
| .@bundler | webhooks queue, submission.created | app/jobs/send_submission_created_webhook_request_job.rb::SendSubmissionCreatedWebhookRequestJob.perform | lib/webhook_urls.rb:9 |  |
| .@bundler | webhooks queue, submission.completed | app/jobs/send_submission_completed_webhook_request_job.rb::SendSubmissionCompletedWebhookRequestJob.perform | app/jobs/process_submitter_completion_job.rb:114 |  |
| .@bundler | webhooks queue, submission.expired | app/jobs/send_submission_expired_webhook_request_job.rb::SendSubmissionExpiredWebhookRequestJob.perform | lib/webhook_urls.rb:11 |  |
| .@bundler | webhooks queue, submission.archived | app/jobs/send_submission_archived_webhook_request_job.rb::SendSubmissionArchivedWebhookRequestJob.perform | lib/webhook_urls.rb:12 |  |
| .@bundler | webhooks queue, template.created | app/jobs/send_template_created_webhook_request_job.rb::SendTemplateCreatedWebhookRequestJob.perform | lib/webhook_urls.rb:13 |  |
| .@bundler | webhooks queue, template.updated | app/jobs/send_template_updated_webhook_request_job.rb::SendTemplateUpdatedWebhookRequestJob.perform | lib/webhook_urls.rb:14 |  |
| .@bundler | webhooks queue, template.archived | app/jobs/send_template_archived_webhook_request_job.rb::SendTemplateArchivedWebhookRequestJob.perform | lib/webhook_urls.rb:15 |  |
| .@bundler | deliver_later! of the mailers (queue mailers) | app/mailers/application_mailer.rb::ApplicationMailer | app/jobs/process_submitter_completion_job.rb:139 |  |
| .@bundler | migrations at each production boot, unless RUN_MIGRATIONS is false |  | config/initializers/migrate.rb:4 |  |
|  | CI workflow, on every push |  | .github/workflows/ci.yml:3 | Github Actions |
|  | Docker image workflow, on a tag *.*.* |  | .github/workflows/docker.yml:6 | Github Actions |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| .@bundler | app/controllers/application_controller.rb::ApplicationController.maybe_redirect_to_setup | app/controllers/application_controller.rb:13 | before an action of a visitor who is not signed in: to /setup while no user exists |
| .@bundler | app/controllers/application_controller.rb::ApplicationController | app/controllers/application_controller.rb:14 | Devise authenticate_user! before every action that does not skip it |
| .@bundler | app/controllers/api/api_base_controller.rb::Api::ApiBaseController.authenticate_user! | app/controllers/api/api_base_controller.rb:15 | before every API action that does not skip it |
| .@bundler | app/controllers/mcp/mcp_base_controller.rb::Mcp::McpBaseController.verify_mcp_enabled! | app/controllers/mcp/mcp_base_controller.rb:8 | before every MCP request |
| .@bundler | lib/normalize_client_ip_middleware.rb::NormalizeClientIpMiddleware | config/application.rb:56 | Rack middleware on every request |
| .@bundler | lib/api_path_consider_json_middleware.rb::ApiPathConsiderJsonMiddleware | config/application.rb:57 | Rack middleware on every request |
| .@bundler | app/controllers/errors_controller.rb::ErrorsController.show | config/application.rb:48 | exceptions_app of an unhandled error |
| .@bundler | lib/action_mailer_configs_interceptor.rb::ActionMailerConfigsInterceptor.delivering_email | app/mailers/application_mailer.rb:7 | before every e-mail |
| .@bundler | lib/action_mailer_events_observer.rb::ActionMailerEventsObserver.delivered_email | app/mailers/application_mailer.rb:11 | after every e-mail |
| .@bundler | lib/load_active_storage_configs.rb::LoadActiveStorageConfigs.call | config/initializers/active_storage.rb:70 | at boot: the storage service of the settings |

### test

| module | at | runner | also | drives |
| --- | --- | --- | --- | --- |
| .@bundler | spec/jobs/process_submission_expired_job_spec.rb | rspec |  |  |
| .@bundler | spec/jobs/process_submitter_completion_job_spec.rb | rspec |  |  |
| .@bundler | spec/jobs/send_form_completed_webhook_request_job_spec.rb | rspec | 10 more spec files of the webhook jobs in spec/jobs |  |
| .@bundler | spec/lib/params/base_validator_spec.rb | rspec |  |  |
| .@bundler | spec/requests/forms_spec.rb | rspec |  |  |
| .@bundler | spec/requests/submissions_spec.rb | rspec |  |  |
| .@bundler | spec/requests/submitters_spec.rb | rspec |  |  |
| .@bundler | spec/requests/templates_spec.rb | rspec |  |  |
| .@bundler | spec/requests/tools_spec.rb | rspec |  |  |
| .@bundler | spec/system/sign_in_spec.rb | rspec |  | the pages, with Capybara and Cuprite; 21 more spec files in spec/system |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address |
| --- | --- | --- | --- | --- | --- | --- |
| . | PUT | /s/:slug | docuseal | app/javascript/draw.js:50 | app/controllers/submit_form_controller.rb::SubmitFormController.update | the action of the form (app/views/submit_form_draw_signature/show.html.erb:18) |
| . | POST | /s/:submit_form_slug/upload | docuseal | app/javascript/draw.js:132 | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create |  |
| . | POST | /user_configs | docuseal | app/javascript/elements/app_tour.js:329 | app/controllers/user_configs_controller.rb::UserConfigsController.create |  |
| . | PUT | /templates/:template_id/folder | docuseal | app/javascript/elements/dashboard_dropzone.js:140 | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.update |  |
| . | POST | /templates/:template_id/clone_and_replace | docuseal | app/javascript/elements/dashboard_dropzone.js:168 | app/controllers/templates_clone_and_replace_controller.rb::TemplatesCloneAndReplaceController.create |  |
| . | GET | /template_folders_autocomplete | docuseal | app/javascript/elements/folder_autocomplete.js:29 | app/controllers/template_folders_autocomplete_controller.rb::TemplateFoldersAutocompleteController.index |  |
| . | GET | /submitters_autocomplete | docuseal | app/javascript/elements/submitter_autocomplete.js:46 | app/controllers/submitters_autocomplete_controller.rb::SubmittersAutocompleteController.index |  |
| . | GET | /s/:submit_form_slug/metadata | docuseal | app/javascript/submission_form/accessibility_areas.vue:286 | app/controllers/submit_form_metadata_controller.rb::SubmitFormMetadataController.index |  |
| . | POST | /send_submission_email | docuseal | app/javascript/submission_form/completed.vue:230 | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create |  |
| . | GET | /s/:submit_form_slug/documents | docuseal | app/javascript/submission_form/completed.vue:247 | app/controllers/submit_form_completed_download_controller.rb::SubmitFormCompletedDownloadController.index |  |
| . | POST | /s/:submit_form_slug/upload | docuseal | app/javascript/submission_form/dropzone.vue:200 | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create |  |
| . | POST | /s/:submit_form_slug/click_email | docuseal | app/javascript/submission_form/form.vue:1614 | app/controllers/submit_form_click_email_controller.rb::SubmitFormClickEmailController.create |  |
| . | POST | /s/:submit_form_slug/view | docuseal | app/javascript/submission_form/form.vue:1643 | app/controllers/submit_form_view_controller.rb::SubmitFormViewController.create |  |
| . | POST | /api/submitter_form_views | docuseal | app/javascript/submission_form/form.vue:1649 | app/controllers/api/submitter_form_views_controller.rb::Api::SubmitterFormViewsController.create |  |
| . | PUT | /s/:slug | docuseal | app/javascript/submission_form/form.vue:1714 | app/controllers/submit_form_controller.rb::SubmitFormController.update | submitPath, app/javascript/submission_form/form.vue:1340 |
| . | POST | /s/:submit_form_slug/invite | docuseal | app/javascript/submission_form/invite_form.vue:114 | app/controllers/submit_form_invite_controller.rb::SubmitFormInviteController.create | submitPath + '/invite', app/javascript/submission_form/form.vue:642 |
| . | POST | /s/:submit_form_slug/prefill_attachments | docuseal | app/javascript/submission_form/initials_step.vue:443 | app/controllers/submit_form_prefill_attachments_controller.rb::SubmitFormPrefillAttachmentsController.create |  |
| . | POST | /s/:submit_form_slug/upload | docuseal | app/javascript/submission_form/initials_step.vue:504 | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create |  |
| . | GET | /s/:submit_form_slug/values | docuseal | app/javascript/submission_form/signature_step.vue:692 | app/controllers/submit_form_values_controller.rb::SubmitFormValuesController.index |  |
| . | POST | /s/:submit_form_slug/prefill_attachments | docuseal | app/javascript/submission_form/signature_step.vue:914 | app/controllers/submit_form_prefill_attachments_controller.rb::SubmitFormPrefillAttachmentsController.create |  |
| . | POST | /s/:submit_form_slug/upload | docuseal | app/javascript/submission_form/signature_step.vue:994 | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create |  |
| . | GET | /p/:slug | docuseal | app/javascript/submission_form/signature_step.vue:662 | app/controllers/submit_form_draw_signature_controller.rb::SubmitFormDrawSignatureController.show | a QR code |
| . | GET | /templates/:template_id/documents | docuseal | app/javascript/template_builder/builder.vue:1983 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.index |  |
| . | GET | /templates/:template_id/versions | docuseal | app/javascript/template_builder/builder.vue:2291 | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.index |  |
| . | GET | /templates/:template_id/versions | docuseal | app/javascript/template_builder/builder.vue:2300 | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.index |  |
| . | GET | /templates/:template_id/form | docuseal | app/javascript/template_builder/builder.vue:2269 | app/controllers/templates_form_preview_controller.rb::TemplatesFormPreviewController.show | Turbo visit |
| . | POST | /templates/:template_id/documents | docuseal | app/javascript/template_builder/builder.vue:3565 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.create |  |
| . | GET | /templates/:id/edit | docuseal | app/javascript/template_builder/builder.vue:3754 | app/controllers/templates_controller.rb::TemplatesController.edit | Turbo visit |
| . | GET | /templates/:id | docuseal | app/javascript/template_builder/builder.vue:3835 | app/controllers/templates_controller.rb::TemplatesController.show | Turbo visit |
| . | POST | /templates/:template_id/detect_fields | docuseal | app/javascript/template_builder/builder.vue:3904 | app/controllers/templates_detect_fields_controller.rb::TemplatesDetectFieldsController.create |  |
| . | PUT | /templates/:id | docuseal | app/javascript/template_builder/builder.vue:4093 | app/controllers/templates_controller.rb::TemplatesController.update |  |
| . | POST | /templates/:template_id/versions | docuseal | app/javascript/template_builder/builder.vue:4114 | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.create |  |
| . | GET | /preview/:signed_key/:id | docuseal | app/javascript/template_builder/document.vue:188 | app/controllers/preview_document_page_controller.rb::PreviewDocumentPageController.show | an image source |
| . | GET | /templates/:template_id/documents_crop | docuseal | app/javascript/template_builder/documents_editor_crop.vue:209 | app/controllers/template_documents_crop_controller.rb::TemplateDocumentsCropController.index |  |
| . | POST | /templates/:template_id/documents_crop | docuseal | app/javascript/template_builder/documents_editor_crop.vue:328 | app/controllers/template_documents_crop_controller.rb::TemplateDocumentsCropController.create |  |
| . | GET | /preview/:signed_key/:id | docuseal | app/javascript/template_builder/documents_editor_modal.vue:655 | app/controllers/preview_document_page_controller.rb::PreviewDocumentPageController.show | an image source |
| . | POST | /templates/:template_id/documents | docuseal | app/javascript/template_builder/documents_editor_modal.vue:1078 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.create |  |
| . | POST | /templates/:template_id/documents_modify | docuseal | app/javascript/template_builder/documents_editor_modal.vue:1177 | app/controllers/template_documents_modify_controller.rb::TemplateDocumentsModifyController.create |  |
| . | GET | /templates/:template_id/documents_page_objects | docuseal | app/javascript/template_builder/documents_editor_redact.vue:240 | app/controllers/template_documents_page_objects_controller.rb::TemplateDocumentsPageObjectsController.index |  |
| . | POST | /account_custom_fields | docuseal | app/javascript/template_builder/fields.vue:739 | app/controllers/account_custom_fields_controller.rb::AccountCustomFieldsController.create |  |
| . | POST | /templates/:template_id/detect_fields | docuseal | app/javascript/template_builder/fields.vue:832 | app/controllers/templates_detect_fields_controller.rb::TemplatesDetectFieldsController.create |  |
| . | POST | /account_custom_fields | docuseal | app/javascript/template_builder/native_modals.vue:218 | app/controllers/account_custom_fields_controller.rb::AccountCustomFieldsController.create |  |
| . | GET | /templates/:template_id/versions | docuseal | app/javascript/template_builder/native_modals.vue:235 | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.index |  |
| . | GET | /templates/:template_id/versions/:id | docuseal | app/javascript/template_builder/revisions_modal.vue:98 | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.show |  |
| . | POST | /templates/:template_id/documents | docuseal | app/javascript/template_builder/upload.vue:255 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.create | uploadUrl of upload.vue:215, replace.vue:129 or dropzone.vue:144 (there also clone_and_replace) |
| . | POST | /templates/:template_id/documents | docuseal | app/javascript/template_builder/upload.vue:277 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.create | the same, again with the password of an encrypted PDF |
| . | POST | /sign_in | . | app/views/devise/sessions/new.html.erb:5 | app/controllers/sessions_controller.rb::SessionsController.create |  |
| . | POST | /sign_in | . | app/views/devise/sessions/otp.html.erb:11 | app/controllers/sessions_controller.rb::SessionsController.create |  |
| . | DELETE | /sign_out | . | app/views/shared/_navbar.html.erb:85 | app/controllers/sessions_controller.rb |  |
| . | POST | /password | . | app/views/devise/passwords/new.html.erb:8 | app/controllers/passwords_controller.rb::PasswordsController.create |  |
| . | PUT | /password | . | app/views/devise/passwords/edit.html.erb:5 | app/controllers/passwords_controller.rb::PasswordsController.update |  |
| . | PUT | /invitation | . | app/views/invitations/edit.html.erb:6 | app/controllers/invitations_controller.rb::InvitationsController.update |  |
| . | POST | /setup | . | app/views/setup/index.html.erb:6 | app/controllers/setup_controller.rb::SetupController.create |  |
| . | PATCH | /newsletter | . | app/views/newsletters/show.html.erb:3 | app/controllers/newsletters_controller.rb::NewslettersController.update |  |
| . | POST | /mfa_setup | . | app/views/mfa_setup/_form.html.erb:1 | app/controllers/mfa_setup_controller.rb::MfaSetupController.create |  |
| . | DELETE | /mfa_setup | . | app/views/mfa_setup/edit.html.erb:2 | app/controllers/mfa_setup_controller.rb::MfaSetupController.destroy |  |
| . | POST | /templates_upload | . | app/views/templates/_upload_button.html.erb:1 | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create |  |
| . | POST | /templates_upload | . | app/views/templates/_dropzone.html.erb:1 | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create |  |
| . | POST | /templates_upload | . | app/views/templates_uploads/show.html.erb:39 | app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create |  |
| . | PUT | /templates/:id | . | app/views/templates/_title.html.erb:10 | app/controllers/templates_controller.rb::TemplatesController.update |  |
| . | DELETE | /templates/:id | . | app/views/templates/_title.html.erb:133 | app/controllers/templates_controller.rb::TemplatesController.destroy |  |
| . | POST | /templates/:template_id/restore | . | app/views/templates/_title.html.erb:141 | app/controllers/templates_restore_controller.rb::TemplatesRestoreController.create |  |
| . | PUT | /start_form_self/:id | . | app/views/templates/show.html.erb:116 | app/controllers/start_form_self_controller.rb::StartFormSelfController.update |  |
| . | DELETE | /submissions/:id | . | app/views/templates/_submission.html.erb:107 | app/controllers/submissions_controller.rb::SubmissionsController.destroy |  |
| . | GET | /submissions/:submission_id/download | . | app/views/templates/_submission.html.erb:70 | app/controllers/submissions_download_controller.rb::SubmissionsDownloadController.index | data-src, fetched by app/javascript/elements/download_button.js:36 |
| . | GET | /submitters/:submitter_id/download | . | app/views/templates/_submission.html.erb:161 | app/controllers/submitters_download_controller.rb::SubmittersDownloadController.index | data-src, fetched by app/javascript/elements/download_button.js:36 |
| . | POST | /templates/:template_id/clone | . | app/views/templates_clone/_form.html.erb:1 | app/controllers/templates_clone_controller.rb::TemplatesCloneController.create |  |
| . | PUT | /templates/:template_id/folder | . | app/views/templates_folders/edit.html.erb:4 | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.update |  |
| . | PUT | /templates/:template_id/folder | . | app/views/templates_folders/edit.html.erb:28 | app/controllers/templates_folders_controller.rb::TemplatesFoldersController.update |  |
| . | POST | /templates/:template_id/share_link | . | app/views/templates_share_link/show.html.erb:11 | app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.create |  |
| . | POST | /templates/:template_id/preferences | . | app/views/templates_share_link/show.html.erb:65 | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.create |  |
| . | POST | /templates/:template_id/preferences | . | app/views/templates_preferences/show.html.erb:23 | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.create |  |
| . | POST | /template_sharings_testing | . | app/views/templates_preferences/show.html.erb:190 | app/controllers/template_sharings_testing_controller.rb::TemplateSharingsTestingController.create |  |
| . | POST | /templates/:template_id/recipients | . | app/views/templates_preferences/_recipients.html.erb:4 | app/controllers/templates_recipients_controller.rb::TemplatesRecipientsController.create |  |
| . | DELETE | /templates/:template_id/preferences | . | app/views/templates_preferences/_submitter_completed_email_form.html.erb:6 | app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.destroy |  |
| . | POST | /templates/:template_id/prefillable_fields | . | app/views/templates_prefillable_fields/_form.html.erb:4 | app/controllers/templates_prefillable_fields_controller.rb::TemplatesPrefillableFieldsController.create |  |
| . | POST | /templates/:template_id/submissions | . | app/views/submissions/_detailed_form.html.erb:2 | app/controllers/submissions_controller.rb::SubmissionsController.create |  |
| . | POST | /templates/:template_id/submissions | . | app/views/submissions/_email_form.html.erb:1 | app/controllers/submissions_controller.rb::SubmissionsController.create |  |
| . | POST | /templates/:template_id/submissions | . | app/views/submissions/_phone_form.html.erb:1 | app/controllers/submissions_controller.rb::SubmissionsController.create |  |
| . | GET | /submissions/:submission_id/download | . | app/views/submissions/show.html.erb:62 | app/controllers/submissions_download_controller.rb::SubmissionsDownloadController.index | data-src; in the preview GET /s/:submit_form_slug/documents or GET /e/:submissions_preview_slug/download |
| . | POST | /submissions/:submission_id/unarchive | . | app/views/submissions/show.html.erb:26 | app/controllers/submissions_unarchive_controller.rb::SubmissionsUnarchiveController.create |  |
| . | POST | /submitters/:submitter_id/send_email | . | app/views/submissions/show.html.erb:302 | app/controllers/submitters_send_email_controller.rb::SubmittersSendEmailController.create |  |
| . | PUT | /submitters_resubmit/:id | . | app/views/submissions/show.html.erb:317 | app/controllers/submitters_resubmit_controller.rb::SubmittersResubmitController.update |  |
| . | PATCH | /submitters/:id | . | app/views/submitters/edit.html.erb:3 | app/controllers/submitters_controller.rb::SubmittersController.update |  |
| . | GET | /templates/:template_id/submissions_export | . | app/views/submissions_export/new.html.erb:4 | app/controllers/submissions_export_controller.rb::SubmissionsExportController.index |  |
| . | GET | /templates/:template_id/submissions_export | . | app/views/submissions_export/new.html.erb:18 | app/controllers/submissions_export_controller.rb::SubmissionsExportController.index |  |
| . | PUT | /d/:slug | . | app/views/start_form/show.html.erb:31 | app/controllers/start_form_controller.rb::StartFormController.update |  |
| . | PUT | /d/:slug | . | app/views/start_form/email_verification.html.erb:26 | app/controllers/start_form_controller.rb::StartFormController.update | PUT /resubmit_form when the recipient resubmits |
| . | PUT | /resubmit_form | . | app/views/start_form/email_verification.html.erb:53 | app/controllers/start_form_resubmit_controller.rb::StartFormResubmitController.update |  |
| . | POST | /start_form_email_2fa_send | . | app/views/start_form/email_verification.html.erb:55 | app/controllers/start_form_email_2fa_send_controller.rb::StartFormEmail2faSendController.create |  |
| . | POST | /send_submission_email | . | app/views/start_form/completed.html.erb:26 | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create |  |
| . | POST | /templates/:template_id/share_link | . | app/views/start_form/private.html.erb:27 | app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.create |  |
| . | POST | /send_submission_email | . | app/views/submit_form/completed.html.erb:25 | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create |  |
| . | GET | /s/:submit_form_slug/documents | . | app/views/submit_form/completed.html.erb:34 | app/controllers/submit_form_completed_download_controller.rb::SubmitFormCompletedDownloadController.index | data-src, fetched by app/javascript/elements/download_button.js:36 |
| . | PUT | /resubmit_form | . | app/views/submit_form/completed.html.erb:50 | app/controllers/start_form_resubmit_controller.rb::StartFormResubmitController.update |  |
| . | GET | /s/:submit_form_slug/download | . | app/views/submit_form/show.html.erb:51 | app/controllers/submit_form_download_controller.rb::SubmitFormDownloadController.index | data-src, fetched by app/javascript/elements/download_button.js:36 |
| . | POST | /submit_form_email_2fa | . | app/views/submit_form/email_2fa.html.erb:34 | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.create |  |
| . | PUT | /submit_form_email_2fa | . | app/views/submit_form/email_2fa.html.erb:59 | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.update |  |
| . | POST | /s/:submit_form_slug/click_email | . | app/views/submit_form/email_2fa.html.erb:63 | app/controllers/submit_form_click_email_controller.rb::SubmitFormClickEmailController.create |  |
| . | PUT | /submit_form_email_2fa | . | app/views/submit_form/email_2fa.html.erb:67 | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.update |  |
| . | POST | /s/:submit_form_slug/decline | . | app/views/submit_form/_decline_form.html.erb:1 | app/controllers/submit_form_decline_controller.rb::SubmitFormDeclineController.create |  |
| . | POST | /s/:submit_form_slug/delegate | . | app/views/submit_form/_delegate_form.html.erb:1 | app/controllers/submit_form_delegate_controller.rb::SubmitFormDelegateController.create |  |
| . | POST | /send_submission_email | . | app/views/submissions_preview/completed.html.erb:26 | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.create |  |
| . | PATCH | /settings/account | . | app/views/accounts/show.html.erb:8 | app/controllers/accounts_controller.rb::AccountsController.update |  |
| . | POST | /account_configs | . | app/views/accounts/show.html.erb:52 | app/controllers/account_configs_controller.rb::AccountConfigsController.create |  |
| . | POST | /settings/search_entries_reindex | . | app/views/accounts/show.html.erb:290 | app/controllers/search_entries_reindex_controller.rb::SearchEntriesReindexController.create |  |
| . | PATCH | /settings/profile/update_contact | . | app/views/profile/index.html.erb:8 | app/controllers/profile_controller.rb::ProfileController.update_contact |  |
| . | PATCH | /settings/profile/update_password | . | app/views/profile/index.html.erb:63 | app/controllers/profile_controller.rb::ProfileController.update_password |  |
| . | DELETE | /user_signature | . | app/views/profile/index.html.erb:39 | app/controllers/user_signatures_controller.rb::UserSignaturesController.destroy |  |
| . | DELETE | /user_initials | . | app/views/profile/index.html.erb:52 | app/controllers/user_initials_controller.rb::UserInitialsController.destroy |  |
| . | PUT | /users/:user_id/send_reset_password | . | app/views/profile/index.html.erb:85 | app/controllers/users_send_reset_password_controller.rb::UsersSendResetPasswordController.update |  |
| . | PUT | /users/:user_id/send_reset_password | . | app/views/users/_form.html.erb:51 | app/controllers/users_send_reset_password_controller.rb::UsersSendResetPasswordController.update |  |
| . | DELETE | /users/:id | . | app/views/users/index.html.erb:158 | app/controllers/users_controller.rb::UsersController.destroy |  |
| . | PUT | /users/:id | . | app/views/users/index.html.erb:163 | app/controllers/users_controller.rb::UsersController.update |  |
| . | PUT | /user_signature | . | app/views/user_signatures/edit.html.erb:16 | app/controllers/user_signatures_controller.rb::UserSignaturesController.update |  |
| . | PUT | /user_initials | . | app/views/user_initials/edit.html.erb:16 | app/controllers/user_initials_controller.rb::UserInitialsController.update |  |
| . | POST | /settings/api | . | app/views/api_settings/index.html.erb:31 | app/controllers/api_settings_controller.rb::ApiSettingsController.create |  |
| . | POST | /settings/reveal_access_token | . | app/views/reveal_access_token/show.html.erb:3 | app/controllers/reveal_access_token_controller.rb::RevealAccessTokenController.create |  |
| . | POST | /settings/mcp | . | app/views/mcp_settings/new.html.erb:2 | app/controllers/mcp_settings_controller.rb::McpSettingsController.create |  |
| . | DELETE | /settings/mcp/:id | . | app/views/mcp_settings/index.html.erb:85 | app/controllers/mcp_settings_controller.rb::McpSettingsController.destroy |  |
| . | POST | /settings/email | . | app/views/email_smtp_settings/index.html.erb:7 | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.create |  |
| . | DELETE | /settings/email/:id | . | app/views/email_smtp_settings/index.html.erb:63 | app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.destroy |  |
| . | POST | /settings/storage | . | app/views/storage_settings/index.html.erb:10 | app/controllers/storage_settings_controller.rb::StorageSettingsController.create |  |
| . | POST | /user_configs | . | app/views/notifications_settings/index.html.erb:11 | app/controllers/user_configs_controller.rb::UserConfigsController.create |  |
| . | POST | /settings/notifications | . | app/views/notifications_settings/_bcc_form.html.erb:1 | app/controllers/notifications_settings_controller.rb::NotificationsSettingsController.create |  |
| . | POST | /settings/personalization | . | app/views/personalization_settings/_signature_request_email_form.html.erb:9 | app/controllers/personalization_settings_controller.rb::PersonalizationSettingsController.create |  |
| . | POST | /verify_pdf_signature | . | app/views/esign_settings/show.html.erb:14 | app/controllers/verify_pdf_signature_controller.rb::VerifyPdfSignatureController.create |  |
| . | PUT | /settings/esign | . | app/views/esign_settings/show.html.erb:90 | app/controllers/esign_settings_controller.rb::EsignSettingsController.update |  |
| . | DELETE | /settings/esign | . | app/views/esign_settings/show.html.erb:97 | app/controllers/esign_settings_controller.rb::EsignSettingsController.destroy |  |
| . | POST | /timestamp_server | . | app/views/esign_settings/show.html.erb:118 | app/controllers/timestamp_server_controller.rb::TimestampServerController.create |  |
| . | POST | /settings/esign | . | app/views/esign_settings/new.html.erb:2 | app/controllers/esign_settings_controller.rb::EsignSettingsController.create |  |
| . | POST | /settings/webhooks | . | app/views/webhook_settings/new.html.erb:2 | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.create |  |
| . | DELETE | /settings/webhooks/:id | . | app/views/webhook_settings/show.html.erb:30 | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.destroy |  |
| . | PUT | /webhook_preferences/:id | . | app/views/webhook_settings/show.html.erb:62 | app/controllers/webhook_preferences_controller.rb::WebhookPreferencesController.update |  |
| . | POST | /settings/webhooks/:webhook_id/resend | . | app/views/webhook_settings/show.html.erb:136 | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.resend |  |
| . | PATCH | /webhook_secret/:id | . | app/views/webhook_secret/show.erb:8 | app/controllers/webhook_secret_controller.rb::WebhookSecretController.update |  |
| . | POST | /settings/webhooks/:webhook_id/events/:id/resend | . | app/views/webhook_events/_event_row.html.erb:25 | app/controllers/webhook_events_controller.rb::WebhookEventsController.resend |  |
| . | POST | /settings/webhooks/:webhook_id/events/:id/refresh | . | app/controllers/webhook_events_controller.rb:40 | app/controllers/webhook_events_controller.rb::WebhookEventsController.refresh | a form appended by Turbo and submitted every 3 seconds |
| . | POST | /testing_account | . | app/views/shared/_test_mode_toggle.html.erb:2 | app/controllers/testing_accounts_controller.rb::TestingAccountsController.create | DELETE when the test mode is on |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Customer application | POST of a signed event payload to the webhook URL | lib/send_webhook_request.rb:31 |
| Customer application | POST of a test form.completed payload | app/jobs/send_test_webhook_request_job.rb:39 |
| Timestamp authority | RFC 3161 timestamp query of a signature digest | lib/submissions/timestamp_handler.rb:41 |
| Timestamp authority | the same to the fallback URL | lib/submissions/timestamp_handler.rb:49 |
| Timestamp authority | test query before the URL is saved | app/controllers/timestamp_server_controller.rb:38 |
| DocuSeal website | POST of the e-mail address to /newsletters | app/controllers/newsletters_controller.rb:9 |
| Document address given by a client | GET of a document to upload, through DownloadUtils | app/controllers/templates_uploads_controller.rb:63 |
| Document address given by a client | GET of a document to upload, through DownloadUtils | app/controllers/mcp/create_template_controller.rb:54 |
| Document address given by a client | GET of a file given as a field value | lib/submitters/normalize_values.rb:293 |
| aws.secretsmanager | get_secret_value at boot, when AWS_SECRET_MANAGER_ID is set | config/dotenv.rb:25 |
| rollbar | uncaught errors of the page | app/javascript/rollbar.js:6 |
| eideasy | the widget of the identity verification | app/javascript/submission_form/verification_step.vue:155 |
| eideasy | link to id.eideasy.com/sign_contract_external (itsme) | app/javascript/submission_form/verification_step.vue:187 |
| DocuSeal Console | browser redirect with a one-minute token | app/controllers/console_redirect_controller.rb:23 |
| SMTP server | delivery through the saved SMTP settings; with SMTP_ADDRESS the delivery method of the environment is used | lib/action_mailer_configs_interceptor.rb:34 |
| redis | connection check before Sidekiq starts | lib/puma/plugin/sidekiq_embed.rb:68 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/accounts | table | db/schema.rb:57, app/models/account.rb:21 | entità | app/controllers/setup_controller.rb::SetupController.create, app/controllers/accounts_controller.rb::AccountsController.update, app/controllers/application_controller.rb::ApplicationController.sign_in_for_demo | app/controllers/application_controller.rb::ApplicationController.current_account |
| database/users | table | db/schema.rb:524, app/models/user.rb:49 | entità | app/controllers/setup_controller.rb::SetupController.create, app/controllers/users_controller.rb::UsersController.create, app/controllers/users_controller.rb::UsersController.update, app/controllers/profile_controller.rb::ProfileController.update_contact, app/controllers/mfa_setup_controller.rb::MfaSetupController.create, app/controllers/invitations_controller.rb::InvitationsController.update | app/controllers/sessions_controller.rb::SessionsController.create, app/controllers/api/api_base_controller.rb::Api::ApiBaseController.current_user, app/controllers/mcp/mcp_base_controller.rb::Mcp::McpBaseController.user_from_api_key |
| database/access_tokens | table | db/schema.rb:18, app/models/access_token.rb:23 | entità | app/controllers/api_settings_controller.rb::ApiSettingsController.create | app/controllers/api/api_base_controller.rb::Api::ApiBaseController.current_user, app/controllers/reveal_access_token_controller.rb::RevealAccessTokenController.create |
| database/mcp_tokens | table | db/schema.rb:270, app/models/mcp_token.rb:25 | entità | app/controllers/mcp_settings_controller.rb::McpSettingsController.create, app/controllers/mcp_settings_controller.rb::McpSettingsController.destroy | app/controllers/mcp/mcp_base_controller.rb::Mcp::McpBaseController.user_from_api_key |
| database/account_configs | table | db/schema.rb:36, app/models/account_config.rb:23 | entità | app/controllers/account_configs_controller.rb::AccountConfigsController.create, app/controllers/personalization_settings_controller.rb::PersonalizationSettingsController.create, app/controllers/notifications_settings_controller.rb::NotificationsSettingsController.create, app/controllers/account_custom_fields_controller.rb::AccountCustomFieldsController.create, app/controllers/setup_controller.rb::SetupController.create | lib/submitters/form_configs.rb::Submitters::FormConfigs.call, app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.perform |
| database/encrypted_configs | table, value encrypted | db/schema.rb:241, app/models/encrypted_config.rb:23 | entità | app/controllers/setup_controller.rb::SetupController.create, app/controllers/email_smtp_settings_controller.rb::EmailSmtpSettingsController.create, app/controllers/storage_settings_controller.rb::StorageSettingsController.create, app/controllers/esign_settings_controller.rb::EsignSettingsController.save_new_cert!, app/controllers/timestamp_server_controller.rb::TimestampServerController.create, app/controllers/accounts_controller.rb::AccountsController.update | lib/docuseal.rb::Docuseal.default_url_options, lib/load_active_storage_configs.rb::LoadActiveStorageConfigs.reload, lib/action_mailer_configs_interceptor.rb::ActionMailerConfigsInterceptor.delivering_email, lib/accounts.rb::Accounts.load_signing_pkcs, lib/accounts.rb::Accounts.load_timeserver_url |
| database/user_configs | table | db/schema.rb:514, app/models/user_config.rb:23 | entità | app/controllers/user_configs_controller.rb::UserConfigsController.create, app/controllers/user_signatures_controller.rb::UserSignaturesController.update, app/controllers/user_initials_controller.rb::UserInitialsController.update | lib/user_configs.rb::UserConfigs.load_signature, app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.enqueue_completed_emails |
| database/encrypted_user_configs | table, value encrypted | db/schema.rb:251, app/models/encrypted_user_config.rb:23 | entità | app/controllers/encrypted_user_configs_controller.rb::EncryptedUserConfigsController.destroy |  |
| database/account_accesses | table | db/schema.rb:28, app/models/account_access.rb:21 | entità |  | app/controllers/users_controller.rb::UsersController.index |
| database/account_linked_accounts | table | db/schema.rb:46, app/models/account_linked_account.rb:25 | entità | lib/accounts.rb::Accounts.find_or_create_testing_user | lib/webhook_urls.rb::WebhookUrls.for_account_id |
| database/templates | table | db/schema.rb:488, app/models/template.rb:41 | entità | app/controllers/templates_controller.rb::TemplatesController.create, app/controllers/templates_controller.rb::TemplatesController.update, app/controllers/templates_controller.rb::TemplatesController.destroy, app/controllers/templates_uploads_controller.rb::TemplatesUploadsController.create, app/controllers/templates_clone_controller.rb::TemplatesCloneController.create, app/controllers/templates_preferences_controller.rb::TemplatesPreferencesController.create, app/controllers/templates_share_link_controller.rb::TemplatesShareLinkController.create, app/controllers/api/templates_controller.rb::Api::TemplatesController.update, app/controllers/api/templates_clone_controller.rb::Api::TemplatesCloneController.create, app/controllers/mcp/create_template_controller.rb::Mcp::CreateTemplateController.call | app/controllers/start_form_controller.rb::StartFormController.load_template, app/controllers/templates_dashboard_controller.rb::TemplatesDashboardController.index, app/controllers/search_controller.rb::SearchController.filter_templates, app/controllers/api/templates_controller.rb::Api::TemplatesController.index, app/controllers/mcp/search_templates_controller.rb::Mcp::SearchTemplatesController.call |
| database/template_folders | table | db/schema.rb:452, app/models/template_folder.rb:28 | entità | lib/template_folders.rb::TemplateFolders.find_or_create_by_name, app/controllers/template_folders_controller.rb::TemplateFoldersController.update | app/controllers/template_folders_controller.rb::TemplateFoldersController.show, app/controllers/template_folders_autocomplete_controller.rb::TemplateFoldersAutocompleteController.index |
| database/template_versions | table | db/schema.rb:475, app/models/template_version.rb:28 | entità | lib/template_versions.rb::TemplateVersions.find_or_create_for | app/controllers/templates_versions_controller.rb::TemplatesVersionsController.index, app/controllers/templates_versions_controller.rb::TemplatesVersionsController.show |
| database/template_accesses | table | db/schema.rb:444, app/models/template_access.rb:21 | entità | lib/templates/clone.rb:38 | lib/templates.rb:58, lib/templates/clone.rb:37 |
| database/template_sharings | table | db/schema.rb:465, app/models/template_sharing.rb:23 | entità | app/controllers/template_sharings_testing_controller.rb::TemplateSharingsTestingController.create | lib/abilities/template_conditions.rb:15, lib/templates.rb:61 |
| database/dynamic_documents | table | db/schema.rb:189, app/models/dynamic_document.rb:24 | entità | lib/templates/clone_attachments.rb:62 | app/controllers/template_documents_controller.rb::TemplateDocumentsController.index, app/controllers/api/templates_controller.rb::Api::TemplatesController.preload_relations |
| database/dynamic_document_versions | table | db/schema.rb:180, app/models/dynamic_document_version.rb:22 | entità |  | app/controllers/api/templates_controller.rb::Api::TemplatesController.preload_relations |
| database/document_metadata | table | db/schema.rb:172, app/models/document_metadata.rb:21 | entità | lib/document_metadatas.rb::DocumentMetadatas.find_or_create_for_document | app/controllers/submit_form_metadata_controller.rb::SubmitFormMetadataController.index |
| database/submissions | table | db/schema.rb:371, app/models/submission.rb:44 | entità | lib/submissions.rb::Submissions.create_from_emails, lib/submissions.rb::Submissions.update_template_fields!, lib/submissions/create_from_submitters.rb::Submissions::CreateFromSubmitters.call, lib/submitters/start_form.rb::Submitters::StartForm.assign_submission_attributes, app/controllers/submissions_controller.rb::SubmissionsController.destroy, app/controllers/submissions_unarchive_controller.rb::SubmissionsUnarchiveController.create, app/controllers/api/submissions_controller.rb::Api::SubmissionsController.update, app/controllers/submitters_resubmit_controller.rb::SubmittersResubmitController.update | app/controllers/submissions_dashboard_controller.rb::SubmissionsDashboardController.index, app/controllers/api/submissions_controller.rb::Api::SubmissionsController.index, app/jobs/process_submission_expired_job.rb::ProcessSubmissionExpiredJob.perform, app/controllers/submissions_preview_controller.rb::SubmissionsPreviewController.show |
| database/submitters | table | db/schema.rb:413, app/models/submitter.rb:44 | entità | lib/submitters/submit_values.rb::Submitters::SubmitValues.update_submitter!, app/controllers/start_form_controller.rb::StartFormController.update, app/controllers/submit_form_decline_controller.rb::SubmitFormDeclineController.create, app/controllers/submit_form_delegate_controller.rb::SubmitFormDelegateController.create, app/controllers/submit_form_invite_controller.rb::SubmitFormInviteController.create, app/controllers/submit_form_view_controller.rb::SubmitFormViewController.create, app/controllers/submitters_controller.rb::SubmittersController.update, app/controllers/api/submitters_controller.rb::Api::SubmittersController.update, app/jobs/send_submitter_invitation_email_job.rb::SendSubmitterInvitationEmailJob.perform | app/controllers/submit_form_controller.rb::SubmitFormController.load_submitter, app/controllers/submitters_autocomplete_controller.rb::SubmittersAutocompleteController.index, app/controllers/api/submitters_controller.rb::Api::SubmittersController.index, app/controllers/api/form_events_controller.rb::Api::FormEventsController.index |
| database/submitter_versions | table | db/schema.rb:401, app/models/submitter_version.rb:25 | entità | app/controllers/submit_form_delegate_controller.rb::SubmitFormDelegateController.create, app/controllers/submitters_controller.rb::SubmittersController.assign_submitter_attrs | app/controllers/submit_form_controller.rb::SubmitFormController.maybe_redirect_delegated |
| database/submission_events | table | db/schema.rb:354, app/models/submission_event.rb:31 | entità | lib/submission_events.rb::SubmissionEvents.create_with_tracking_data, app/jobs/send_submitter_invitation_email_job.rb::SendSubmitterInvitationEmailJob.perform, app/jobs/send_submitter_verification_email_job.rb::SendSubmitterVerificationEmailJob.perform | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.update, app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.create_completed_submitter! |
| database/completed_submitters | table | db/schema.rb:111, app/models/completed_submitter.rb:27 | entità | app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.create_completed_submitter! | app/views/shared/_powered_by.html.erb:3 |
| database/completed_documents | table | db/schema.rb:102, app/models/completed_document.rb:18 | entità | app/jobs/process_submitter_completion_job.rb::ProcessSubmitterCompletionJob.create_completed_documents! | app/controllers/api/tools_controller.rb::Api::ToolsController.verify |
| database/lock_events | table used as a lock | db/schema.rb:261, app/models/lock_event.rb:18 | entità | lib/submissions/ensure_result_generated.rb::Submissions::EnsureResultGenerated.call, lib/submissions/ensure_audit_generated.rb::Submissions::EnsureAuditGenerated.call, lib/submissions/ensure_combined_generated.rb::Submissions::EnsureCombinedGenerated.call | lib/submissions/ensure_result_generated.rb::Submissions::EnsureResultGenerated.wait_for_complete_or_fail |
| database/otp_challenges | table | db/schema.rb:326, app/models/otp_challenge.rb:20 | entità | lib/otp_challenges.rb::OtpChallenges.generate, lib/otp_challenges.rb::OtpChallenges.verify | lib/otp_challenges.rb::OtpChallenges.verify |
| database/email_messages | table | db/schema.rb:227, app/models/email_message.rb:28 | entità | lib/email_messages.rb::EmailMessages.find_or_create_for_account_user | app/mailers/submitter_mailer.rb::SubmitterMailer.invitation_email |
| database/email_message_assets | table | db/schema.rb:218, app/models/email_message_asset.rb:22 | entità | lib/email_messages.rb::EmailMessages.save_new_assets! | lib/email_messages.rb::EmailMessages.rebuild_body_with_assets |
| database/email_events | table | db/schema.rb:200, app/models/email_event.rb:31 | entità | lib/action_mailer_events_observer.rb::ActionMailerEventsObserver.delivered_email | app/controllers/send_submission_email_controller.rb::SendSubmissionEmailController.can_send?, lib/submitters.rb::Submitters.email_bounced_recently? |
| database/search_entries | table, full-text index | db/schema.rb:337, app/models/search_entry.rb:26 | entità | lib/search_entries.rb::SearchEntries.index_submitter, lib/search_entries.rb::SearchEntries.index_template, lib/search_entries.rb::SearchEntries.index_submission | lib/submitters.rb::Submitters.fulltext_search, lib/submissions.rb::Submissions |
| database/webhook_urls | table, url and secrets encrypted | db/schema.rb:585, app/models/webhook_url.rb:26 | entità | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.create, app/controllers/webhook_settings_controller.rb::WebhookSettingsController.update, app/controllers/webhook_secret_controller.rb::WebhookSecretController.update, app/controllers/webhook_preferences_controller.rb::WebhookPreferencesController.update | lib/webhook_urls.rb::WebhookUrls.for_account_id, app/jobs/send_form_completed_webhook_request_job.rb::SendFormCompletedWebhookRequestJob.perform |
| database/webhook_events | table | db/schema.rb:570, app/models/webhook_event.rb:24 | entità | lib/send_webhook_request.rb::SendWebhookRequest.create_webhook_event, lib/send_webhook_request.rb::SendWebhookRequest.handle_response | app/controllers/webhook_settings_controller.rb::WebhookSettingsController.show, app/controllers/webhook_events_controller.rb::WebhookEventsController.load_webhook_event |
| database/webhook_attempts | table | db/schema.rb:560, app/models/webhook_attempt.rb:19 | entità | lib/send_webhook_request.rb::SendWebhookRequest.handle_response, lib/send_webhook_request.rb::SendWebhookRequest.handle_error | app/controllers/webhook_events_controller.rb::WebhookEventsController.resend |
| database/active_storage_blobs | table of Active Storage, with the bytes on the storage service | db/schema.rb:81, config/initializers/active_storage.rb:26 | entità | lib/templates/create_attachments.rb::Templates::CreateAttachments.create_document, lib/templates/process_document.rb:62, lib/submitters.rb::Submitters.create_attachment!, lib/submissions/generate_result_attachments.rb:819, lib/submissions/generate_audit_trail.rb:63, lib/submissions/generate_combined_attachment.rb:39, app/controllers/user_signatures_controller.rb::UserSignaturesController.update | app/controllers/api/active_storage_blobs_proxy_controller.rb::Api::ActiveStorageBlobsProxyController.show, app/controllers/preview_document_page_controller.rb::PreviewDocumentPageController.show |
| redis/sidekiq queues | Redis lists of Sidekiq: default, webhooks, sms, images, mailers, recurrent, rollbar | config/sidekiq.yml:1 | coda | lib/webhook_urls.rb::WebhookUrls.enqueue_events, lib/submitters.rb::Submitters.send_signature_requests, lib/search_entries.rb::SearchEntries.enqueue_reindex | lib/puma/plugin/sidekiq_embed.rb::start_sidekiq! |
| cookies/start_form_slug | encrypted browser cookie, 7 days | lib/submitters/start_form.rb:36 | entità | lib/submitters/start_form.rb::Submitters::StartForm.assign_start_form_cookie | app/controllers/start_form_controller.rb::StartFormController.require_link_2fa?, lib/submitters/start_form.rb::Submitters::StartForm.can_reopen? |
| cookies/email_2fa_slug | encrypted browser cookie, 12 hours | app/controllers/submit_form_email_2fas_controller.rb:19 | entità | app/controllers/submit_form_email_2fas_controller.rb::SubmitFormEmail2fasController.create, lib/submitters/start_form.rb::Submitters::StartForm.verify_2fa_and_save_submitter | lib/submitters/start_form.rb::Submitters::StartForm.can_reopen? |
| cookies/signature_uuids | encrypted permanent cookie with the remembered signatures by e-mail | app/controllers/submit_form_upload_controller.rb:37 | entità | app/controllers/submit_form_upload_controller.rb::SubmitFormUploadController.create | lib/submitters/find_remembered_signature.rb:40 |
| cookies/dashboard_view | browser cookie | app/controllers/dashboard_controller.rb:13 | entità | app/javascript/elements/toggle_cookies.js:10 | app/controllers/dashboard_controller.rb::DashboardController.index |
| localStorage/docuseal_clipboard | browser local storage | app/javascript/template_builder/builder.vue:2864 | entità | app/javascript/template_builder/builder.vue:2864, app/javascript/template_builder/builder.vue:2902 | app/javascript/template_builder/builder.vue:2908, app/javascript/template_builder/page_context_menu.vue:88 |
| localStorage/docuseal_builder_tab | browser local storage | app/javascript/template_builder/fields.vue:731 | entità | app/javascript/template_builder/fields.vue:731 | app/javascript/template_builder/fields.vue:661 |
| localStorage/signed_signature_uuids | browser local storage | app/javascript/submission_form/signature_step.vue:894 | entità | app/javascript/submission_form/signature_step.vue:894 | app/javascript/submission_form/signature_step.vue:882 |
| memory/rate limits | in-process memory store | lib/rate_limit.rb:6 | entità | lib/rate_limit.rb::RateLimit.call | lib/rate_limit.rb::RateLimit.call |
| files/docuseal.env | file of the working directory, production only | config/dotenv.rb:36 | filesystem | config/dotenv.rb:44 | config/dotenv.rb:58 |
| files/attachments | Active Storage Disk service | config/storage.yml:3 | filesystem | lib/templates/create_attachments.rb:78 | app/controllers/preview_document_page_controller.rb:47 |
| files/tmp attachment previews | temporary copies of documents | app/controllers/preview_document_page_controller.rb:51 | filesystem | app/controllers/preview_document_page_controller.rb:62 | app/controllers/preview_document_page_controller.rb::PreviewDocumentPageController.open_attachment_io |
| files/model.onnx | field detection model, downloaded at the image build | lib/templates/image_to_fields.rb:17, Dockerfile:11 | filesystem | Dockerfile:91 | lib/templates/image_to_fields.rb:522 |
| database/document_generation_events | table | app/models/document_generation_event.rb:22 | entità |  |  |
| database/active_storage_attachments | table | db/schema.rb:81 | entità |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | docker-compose.yml:13, .github/workflows/ci.yml:164 | DATABASE_URL | config/database.yml:25, config/dotenv.rb:89 |
|  | config/dotenv.rb:94 | DATABASE_HOST, DATABASE_PORT, DATABASE_USER, DATABASE_PASSWORD, DATABASE_NAME | config/database.yml:15 |
|  | config/dotenv.rb:108 | REDIS_URL | config/dotenv.rb:103, lib/puma/plugin/sidekiq_embed.rb:68 |
|  | config/dotenv.rb:41 | SECRET_KEY_BASE | config/dotenv.rb:32, config/environments/production.rb:131 |
|  | docker-compose.yml:12 | FORCE_SSL | config/environments/production.rb:60, lib/docuseal.rb:46 |
|  |  | MULTITENANT | lib/docuseal.rb:61, config/puma.rb:52 |
|  |  | DEMO | lib/docuseal.rb:69, config/puma.rb:52 |
|  |  | APP_URL | lib/docuseal.rb:8, lib/docuseal.rb:112 |
|  |  | S3_ATTACHMENTS_BUCKET | config/environments/production.rb:41, config/storage.yml:11, lib/load_active_storage_configs.rb:6 |
|  |  | GCS_BUCKET | config/environments/production.rb:43, config/storage.yml:24 |
|  |  | AZURE_CONTAINER | config/environments/production.rb:45, config/storage.yml:32 |
|  |  | SMTP_ADDRESS | config/environments/production.rb:80, lib/accounts.rb:151 |
|  |  | AWS_SECRET_MANAGER_ID | config/dotenv.rb:18 |
|  | Dockerfile:101 | WORKDIR | config/dotenv.rb:36, config/storage.yml:3, config/database.yml:27, lib/puma/plugin/redis_server.rb:54 |
|  |  | ROLLBAR_CLIENT_TOKEN | app/views/layouts/application.html.erb:12, app/views/layouts/form.html.erb:7 |
|  |  | TIMESERVER_URL | lib/docuseal.rb:40 |
| settings kept in the database, not environment keys | app/models/encrypted_config.rb:24 | EncryptedConfig active_storage, action_mailer_smtp, esign_certs, timestamp_server_url, app_url | lib/action_mailer_configs_interceptor.rb:31, lib/load_active_storage_configs.rb:24, lib/docuseal.rb:112 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | before | note | in_daodan | surface | port | evidence | port_in | from_docs | configured_in | whole_system | ports | targets | also_in | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | .@bundler |  |  | . | bundle, exec, rspec | ci | dichiarato | .github/workflows/ci.yml:169 | bundle exec rspec | Runs the whole RSpec suite: job, request and library specs, and the system specs that drive a browser. | `{"RAILS_ENV": "test", "NODE_ENV": "test", "COVERAGE": "true"}` | rspec | integration | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:119"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:164"}], "tools": [{"name": "ruby 4.0.9 (Alpine image)", "at": ".github/workflows/ci.yml:116"}, {"name": "vips, leptonica, chromium, nodejs, yarn (apk)", "at": ".github/workflows/ci.yml:133"}, {"name": "libpdfium.so", "at": ".github/workflows/ci.yml:157"}]}` | `[{"root": ".", "argv": ["bundle", "install", "--jobs", "4", "--retry", "4"], "declared_in": ".github/workflows/ci.yml:153"}, {"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/ci.yml:154"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:create"], "declared_in": ".github/workflows/ci.yml:166"}, {"root": ".", "argv": ["bundle", "exec", "rake", "db:migrate"], "declared_in": ".github/workflows/ci.yml:167"}, {"root": ".", "argv": ["bundle", "exec", "rake", "assets:precompile"], "declared_in": ".github/workflows/ci.yml:168"}]` | One command runs 41 spec files: 22 of spec/system, 5 of spec/requests, 13 of spec/jobs, 1 of spec/lib; jobs are faked and the network is closed, so no Redis and no external service is needed. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | .@bundler | Web app |  | . | bundle, exec, rspec | ci | dichiarato | .github/workflows/ci.yml:169 | bundle exec rspec | The system specs of the suite drive the signed-in pages with Capybara and Cuprite on a headless Chromium. | `{"RAILS_ENV": "test", "NODE_ENV": "test", "COVERAGE": "true"}` | rspec | ui | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:119"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:164"}], "tools": [{"name": "chromium (apk)", "at": ".github/workflows/ci.yml:133"}]}` | `[{"root": ".", "argv": ["bundle", "exec", "rake", "assets:precompile"], "declared_in": ".github/workflows/ci.yml:168"}]` | Part of the same command; Capybara starts Puma itself on a free port (spec/rails_helper.rb:20). HEADLESS=false opens the browser's window. | not measured | web |  |  |  |  |  |  |  |  |  |  |
| tests | .@bundler | Public signing pages |  | . | bundle, exec, rspec | ci | dichiarato | .github/workflows/ci.yml:169 | bundle exec rspec | The system specs of the signing form and of the share link drive the public pages with Capybara and Cuprite. | `{"RAILS_ENV": "test", "NODE_ENV": "test", "COVERAGE": "true"}` | rspec | ui | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:119"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:164"}], "tools": [{"name": "chromium (apk)", "at": ".github/workflows/ci.yml:133"}]}` | `[{"root": ".", "argv": ["bundle", "exec", "rake", "assets:precompile"], "declared_in": ".github/workflows/ci.yml:168"}]` | Part of the same command. | not measured | web |  | spec/system/signing_form_spec.rb:12 |  |  |  |  |  |  |  |  |
| starts | .@bundler | Web app |  | . | bundle, exec, rails, s, -p, 3000 | project | dichiarato | Procfile.dev:1 | bundle exec rails s -p 3000 | Starts the Rails server for development; the Puma plugins fork a local Redis and embed Sidekiq. | `{"PORT": "3000"}` |  |  | `{"services": [{"name": "PostgreSQL with the database docuseal_dev", "at": "config/database.yml:8"}], "tools": [{"name": "redis-server", "at": "lib/puma/plugin/redis_server.rb:56"}, {"name": "libvips", "at": ".github/workflows/ci.yml:107"}, {"name": "leptonica", "at": ".github/workflows/ci.yml:107"}], "commands": [{"name": "bundle exec ./bin/shakapacker-dev-server", "at": "Procfile.dev:2"}]}` |  |  | not measured | web | 3000 |  | Procfile.dev:1 |  |  |  |  |  |  |  |
| starts | .@bundler | Public signing pages |  | . | bundle, exec, rails, s, -p, 3000 | project | dichiarato | Procfile.dev:1 | bundle exec rails s -p 3000 | The same server offers the signing pages (/d, /s, /p, /e). | `{"PORT": "3000"}` |  |  | `{"services": [{"name": "PostgreSQL with the database docuseal_dev", "at": "config/database.yml:8"}], "tools": [{"name": "redis-server", "at": "lib/puma/plugin/redis_server.rb:56"}]}` |  |  | not measured | web | 3000 |  | Procfile.dev:1 |  |  |  |  |  |  |  |
| starts | docuseal |  |  | . | bundle, exec, ./bin/shakapacker-dev-server | project | dichiarato | Procfile.dev:2 | bundle exec ./bin/shakapacker-dev-server | Starts the webpack dev server that serves the JavaScript and CSS packs. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:65"}], "commands": [{"name": "yarn install", "at": ".github/workflows/ci.yml:154"}]}` |  |  | not measured |  | 3035 |  | config/shakapacker.yml:24 |  |  |  |  |  |  |  |
| starts | .@bundler |  |  | . | puma, -p, $PORT, -C, ./config/puma.rb | project | dichiarato | Procfile:1 | puma -p $PORT | The web process of a platform that reads a Procfile. |  |  |  | `{"env": [{"name": "PORT", "at": "Procfile:1"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | .@bundler | Web app |  | . | /app/bin/bundle, exec, puma, -C, /app/config/puma.rb, --dir, /app | project | dichiarato | Dockerfile:108 | /app/bin/bundle | The command of the image: Puma in production with the embedded Sidekiq and a local Redis; SQLite when DATABASE_URL is empty. |  |  |  |  |  | The image runs in /data/docuseal, where docuseal.env, db.sqlite3 and attachments are written; migrations run at boot. | not measured | web | 3000 |  | Dockerfile:107 |  |  |  |  |  |  |  |
| starts | .@bundler | Web app |  | . | docker, run, --name, docuseal, -p, 3000:3000, -v.:/data, docuseal/docuseal | project | dichiarato | README.md:75 | docker run --name docuseal | Runs the published image alone, with SQLite. |  |  |  |  |  | It starts the image of Docker Hub, not this checkout. | not measured | web | 3000 |  | README.md:75 | yes | Dockerfile:108 |  |  |  |  |  |
| starts |  |  |  | . | sudo, HOST=your-domain-name.com, docker, compose, up | project | dichiarato | README.md:89 | docker compose up | Starts the published image, a Postgres and a Caddy reverse proxy on a domain. |  |  |  | `{"env": [{"name": "HOST", "at": "docker-compose.yml:31"}], "tools": [{"name": "docker compose", "at": "README.md:87"}]}` |  | It starts the image of Docker Hub, not this checkout. The caddy service has its own command, caddy reverse-proxy --from $HOST --to app:3000 (docker-compose.yml:31). | not measured |  |  |  |  | yes | docker-compose.yml:1 | yes | `[{"service": "app", "port": 3000, "port_in": "docker-compose.yml:8"}, {"service": "caddy", "port": 80, "port_in": "docker-compose.yml:33"}, {"service": "caddy", "port": 443, "port_in": "docker-compose.yml:34"}]` |  |  |  |
| builds | docuseal |  |  | . | ./bin/shakapacker | project | dichiarato | Dockerfile:45 | ./bin/shakapacker | Compiles the packs into public/packs in the webpack stage of the image. |  |  |  | `{"env": [{"name": "RAILS_ENV", "at": "Dockerfile:22"}, {"name": "NODE_ENV", "at": "Dockerfile:23"}]}` | `[{"root": ".", "argv": ["gem", "install", "shakapacker"], "declared_in": "Dockerfile:28"}, {"root": ".", "argv": ["yarn", "install", "--network-timeout", "1000000"], "declared_in": "Dockerfile:32"}]` | The stage first writes a Gemfile that holds only shakapacker. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | bundle, exec, rake, assets:precompile | ci | dichiarato | .github/workflows/ci.yml:168 | bundle exec rake assets:precompile | Compiles the packs of the module docuseal into public/packs-test before the specs. | `{"RAILS_ENV": "test", "NODE_ENV": "test"}` |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@bundler |  |  | . | bundle, exec, bootsnap, precompile, -j, 1, --gemfile, app/, lib/ | project | dichiarato | Dockerfile:96 | bootsnap precompile | Precompiles the Bootsnap cache in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docuseal |  |  | . | apk, add, --no-cache, build-base, git, libpq-dev, yaml-dev, nodejs, yarn, tar, zstd, gzip, wget, unzip, vips, leptonica, chromium | ci | dichiarato | .github/workflows/ci.yml:133 | apk add --no-cache build-base | Installs the system packages of the specs on Alpine. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | docuseal |  |  |
| prepares | .@bundler |  |  | . | gem, install, bundler | ci | dichiarato | .github/workflows/ci.yml:151 | gem install bundler | Installs Bundler. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | .github/workflows/ci.yml:25, .github/workflows/ci.yml:50, .github/workflows/ci.yml:102 |  |
| prepares | .@bundler |  |  | . | bundle, config, path, vendor/bundle | ci | dichiarato | .github/workflows/ci.yml:152 | bundle config path vendor/bundle | Puts the gems in vendor/bundle, which the workflow caches. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | .github/workflows/ci.yml:26, .github/workflows/ci.yml:51, .github/workflows/ci.yml:103 |  |
| prepares | .@bundler |  |  | . | bundle, install, --jobs, 4, --retry, 4 | ci | dichiarato | .github/workflows/ci.yml:153 | bundle install --jobs 4 --retry 4 | Installs the gems. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | .github/workflows/ci.yml:27, .github/workflows/ci.yml:52, .github/workflows/ci.yml:104 |  |
| prepares | docuseal |  |  | . | yarn, install | ci | dichiarato | .github/workflows/ci.yml:154 | yarn install | Installs the JavaScript packages. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | .github/workflows/ci.yml:78, .github/workflows/ci.yml:105 |  |
| prepares | .@bundler |  |  | . | wget, -O, pdfium-linux.zip, https://github.com/docusealco/pdfium-binaries/releases/latest/download/pdfium-musl-$(uname -m).zip | ci | dichiarato | .github/workflows/ci.yml:155 | pdfium-binaries/releases/latest/download | Downloads the PDFium library; the next lines unzip it and copy libpdfium.so to /usr/lib. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |
| prepares | .@bundler |  |  | . | unzip, -q, pdfium-linux.zip, -d, /tmp/pdfium-linux | ci | dichiarato | .github/workflows/ci.yml:156 | unzip -q pdfium-linux.zip | Unpacks the PDFium library. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | cp, /tmp/pdfium-linux/lib/libpdfium.so, /usr/lib/libpdfium.so | ci | dichiarato | .github/workflows/ci.yml:157 | cp /tmp/pdfium-linux/lib/libpdfium.so | Installs the PDFium library. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bundle, exec, rake, db:create | ci | dichiarato | .github/workflows/ci.yml:166 | bundle exec rake db:create | Creates the test database. | `{"RAILS_ENV": "test"}` |  |  | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:119"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:164"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bundle, exec, rake, db:migrate | ci | dichiarato | .github/workflows/ci.yml:167 | bundle exec rake db:migrate | Runs the migrations on the test database. | `{"RAILS_ENV": "test"}` |  |  | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:119"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/ci.yml:164"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | bin/setup | project | dichiarato | bin/setup:1 | #!/usr/bin/env ruby | The setup script of the development environment: gems, database, logs, restart. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bundle, check | project | dichiarato | bin/setup:17 | bundle check | Checks whether the gems are installed; bundle install runs when it fails. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bundle, install | project | dichiarato | bin/setup:17 | bundle install | Installs the gems. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | Dockerfile:75 |  |
| prepares | .@bundler |  | bin/setup | . | bin/rails, db:prepare | project | dichiarato | bin/setup:25 | bin/rails db:prepare | Creates the development database and loads its schema. |  |  |  | `{"services": [{"name": "PostgreSQL", "at": "config/database.yml:2"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bin/rails, log:clear, tmp:clear | project | dichiarato | bin/setup:28 | bin/rails log:clear tmp:clear | Removes old logs and temporary files. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  | bin/setup | . | bin/rails, restart | project | dichiarato | bin/setup:31 | bin/rails restart | Asks a running server to restart. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | gem, install, shakapacker | project | dichiarato | Dockerfile:28 | gem install shakapacker | Installs shakapacker in the webpack stage of the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | docuseal |  |  |
| prepares | .@bundler |  |  | . | apk, --no-cache, add, wget, unzip | project | dichiarato | Dockerfile:5 | apk --no-cache add wget unzip | First command of the download stage of the image; the same RUN then fetches the fonts, the field detection model and PDFium with wget. |  |  |  |  |  | The wget lines are Dockerfile:6 to :12; :11 is the ONNX model and :12 PDFium, checked by SHA-256. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@bundler |  |  | . | apk, add, --no-cache, libpq, vips, redis, onnxruntime, leptonica, jemalloc, font-liberation, font-carlito | project | dichiarato | Dockerfile:56 | apk add --no-cache libpq vips redis onnxruntime | Installs the system libraries of the image, redis-server among them. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docuseal |  |  | . | apk, add, --no-cache, nodejs, yarn, git, build-base | project | dichiarato | Dockerfile:27 | apk add --no-cache nodejs yarn git build-base | Installs Node.js and Yarn in the webpack stage of the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | docuseal |  |  | . | yarn, install, --network-timeout, 1000000 | project | dichiarato | Dockerfile:32 | yarn install --network-timeout 1000000 | Installs the JavaScript packages in the webpack stage of the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | whole_system | ports | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | . | bundle, exec, foreman, start, -f, Procfile.dev | proposal | proposto | Starts the Rails server and the webpack dev server together from the checkout. | The development group holds foreman and Procfile.dev lists the two processes, but no file writes the command that starts them. | yes | `[{"service": "web", "port": 3000, "port_in": "Procfile.dev:1"}, {"service": "webpacker", "port": 3035, "port_in": "config/shakapacker.yml:24"}]` | `[{"root": ".", "argv": ["bin/setup"], "declared_in": "bin/setup:1"}, {"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/ci.yml:154"}]` | `{"services": [{"name": "PostgreSQL with the database docuseal_dev", "at": "config/database.yml:8"}], "tools": [{"name": "redis-server", "at": "lib/puma/plugin/redis_server.rb:56"}]}` | Gemfile:70, Procfile.dev:1, Procfile.dev:2 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RAILS_ENV | The Rails environment; production also loads docuseal.env or the AWS secret. | no | .@bundler | tests, starts, builds, prepares | config/puma.rb:26 | no | config/puma.rb:26 | `[{"where": "dockerfile", "at": "Dockerfile:49", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:161", "how": "literal"}, {"where": "script", "at": "spec/rails_helper.rb:4", "how": "literal"}]` |  |
| NODE_ENV | The mode of the webpack build, read by shakapacker. | no | docuseal | builds, tests | Dockerfile:23 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:23", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:162", "how": "literal"}]` |  |
| DATABASE_URL | The address of the database, with its password; empty in production means SQLite. | yes | .@bundler | tests, starts, prepares | config/database.yml:25 | no | config/database.yml:27 | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:164", "how": "literal"}, {"where": "script", "at": "config/dotenv.rb:40", "how": "empty"}]` | PostgreSQL or MySQL instead of SQLite in production |
| DATABASE_HOST | The host of the PostgreSQL server; it has precedence over DATABASE_URL. | no | .@bundler | starts | config/database.yml:15 | no |  | `[{"where": "script", "at": "config/dotenv.rb:94", "how": "reference"}]` | PostgreSQL by separate variables |
| DATABASE_PORT | The port of the PostgreSQL server. | no | .@bundler | starts | config/database.yml:18 | no | config/dotenv.rb:95 | `[{"where": "script", "at": "config/dotenv.rb:95", "how": "reference"}]` | PostgreSQL by separate variables |
| DATABASE_USER | The user of the PostgreSQL server. | no | .@bundler | starts | config/database.yml:19 | no |  | `[{"where": "script", "at": "config/dotenv.rb:96", "how": "reference"}]` | PostgreSQL by separate variables |
| DATABASE_PASSWORD | The password of the PostgreSQL user. | yes | .@bundler | starts | config/database.yml:20 | no |  | `[{"where": "script", "at": "config/dotenv.rb:97", "how": "reference"}]` | PostgreSQL by separate variables |
| DATABASE_NAME | The name of the PostgreSQL database. | no | .@bundler | starts | config/database.yml:21 | no |  | `[{"where": "script", "at": "config/dotenv.rb:98", "how": "reference"}]` | PostgreSQL by separate variables |
| DATABASE_SEARCH_PATH | The schema search path of PostgreSQL. | no | .@bundler | starts | config/database.yml:22 | no |  |  | a PostgreSQL schema search path |
| SECRET_KEY_BASE | The Rails secret; generated into docuseal.env at the first production start when it is empty and no AWS secret is used. | yes | .@bundler | starts | config/dotenv.rb:32 | no | config/dotenv.rb:41 | `[{"where": "script", "at": "config/dotenv.rb:41", "how": "reference"}]` |  |
| ENCRYPTION_SECRET | The key material of the encrypted columns; derived from SECRET_KEY_BASE when absent. | yes | .@bundler | starts | config/environments/production.rb:131 | no | config/environments/production.rb:131 |  |  |
| AWS_SECRET_MANAGER_ID | The id of the AWS secret that holds the environment variables. | no | .@bundler | starts | config/dotenv.rb:18 | no |  |  | environment variables read from AWS Secrets Manager |
| RUBY_YJIT_ENABLE | Turns YJIT on after the AWS secret is loaded. | no | .@bundler | starts | config/dotenv.rb:31 | no |  |  | YJIT, when the AWS secret is used |
| WORKDIR | The folder of docuseal.env, db.sqlite3, attachments and the Redis data. | no | .@bundler | starts | config/dotenv.rb:36 | no | config/dotenv.rb:36 | `[{"where": "dockerfile", "at": "Dockerfile:101", "how": "literal"}]` |  |
| REDIS_URL | The address of Redis; a local redis-server is forked when it is empty. | yes | .@bundler | starts | config/dotenv.rb:103 | no | config/dotenv.rb:108 | `[{"where": "script", "at": "config/dotenv.rb:108", "how": "reference"}]` |  |
| LOCAL_REDIS_URL | Set by the code itself when Redis is local: the Puma plugin forks redis-server. | yes | .@bundler | starts | lib/puma/plugin/redis_server.rb:8 | no | config/dotenv.rb:109 | `[{"where": "script", "at": "config/dotenv.rb:109", "how": "reference"}]` |  |
| PORT | The port of Puma; the Procfile takes it from the platform. | no | .@bundler | starts | config/puma.rb:22 | no | config/puma.rb:22 | `[{"where": "script", "at": "Procfile.dev:1", "how": "literal"}]` |  |
| RAILS_MAX_THREADS | The maximum of Puma threads; also part of the size of the database pool. | no | .@bundler | starts | config/puma.rb:11 | no | config/puma.rb:11 |  |  |
| RAILS_MIN_THREADS | The minimum of Puma threads. | no | .@bundler | starts | config/puma.rb:12 | no | config/puma.rb:12 |  |  |
| WEB_CONCURRENCY | The number of Puma workers. | no | .@bundler | starts | config/puma.rb:42 | no | config/puma.rb:42 |  |  |
| WEB_CONCURRENCY_AUTO | Uses as many Puma workers as processors. | no | .@bundler | starts | config/puma.rb:37 | no |  |  | one Puma worker per processor |
| SIDEKIQ_THREADS | The concurrency of the embedded Sidekiq. | no | .@bundler | starts | lib/puma/plugin/sidekiq_embed.rb:45 | no | lib/puma/plugin/sidekiq_embed.rb:45 |  |  |
| SIDEKIQ_BASIC_AUTH_PASSWORD | The password of the Sidekiq dashboard. | yes | .@bundler | starts | config/initializers/sidekiq.rb:5 | no |  |  | basic authentication of the Sidekiq dashboard |
| MULTITENANT | Turns on the cloud mode, whose code is outside the repository. | no | .@bundler | starts | lib/docuseal.rb:61 | no |  |  | the multitenant (cloud) mode |
| DEMO | Turns on the demo mode. | no | .@bundler | starts | lib/docuseal.rb:69 | no |  |  | the demo mode, with an account created for each visitor |
| HOST | The domain: compose gives it to Caddy and to FORCE_SSL and has no default for it; the application uses it for its URLs in multitenant mode. | no | .@bundler | starts | lib/docuseal.rb:17 | no | lib/docuseal.rb:17 | `[{"where": "compose", "at": "docker-compose.yml:39", "how": "variable"}, {"where": "docs", "at": "README.md:89", "how": "literal"}]` | the domain of the compose deployment |
| FORCE_SSL | Any value except false forces HTTPS. | no | .@bundler | starts | config/environments/production.rb:63 | no |  | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "reference"}]` | redirect to HTTPS |
| APP_URL | The public address of the installation, instead of the one saved in the settings. | no | .@bundler | starts | lib/docuseal.rb:8 | no | lib/docuseal.rb:8 |  |  |
| PRODUCT_EMAIL_URL | The product address written in the e-mails. | no | .@bundler | starts | lib/docuseal.rb:5 | no | lib/docuseal.rb:5 |  |  |
| EMAIL_HOST | The host of the links in the e-mails. | no | .@bundler | starts | app/mailers/application_mailer.rb:21 | no | app/mailers/application_mailer.rb:21 |  |  |
| CERTS | The signing certificates as JSON. | yes | .@bundler | starts | lib/docuseal.rb:39 | no | lib/docuseal.rb:39 |  |  |
| TRUSTED_CERTS | The certificates trusted by the signature check. | no | .@bundler | starts | lib/docuseal.rb:103 | no |  |  | more trusted certificates of the signature check |
| TIMESERVER_URL | The address of the timestamp server, which can hold a user and a password. | yes | .@bundler | starts | lib/docuseal.rb:40 | no |  |  | trusted timestamps in multitenant mode |
| PDF_FORMAT | The format of the generated PDFs. | no | .@bundler | starts | lib/docuseal.rb:98 | no |  |  | another PDF format of the result |
| ACTIVE_STORAGE_PUBLIC | Serves the files from public URLs of the storage. | no | .@bundler | starts | config/storage.yml:4 | no |  |  | public file URLs |
| AWS_ACCESS_KEY_ID | The key id of AWS S3. | yes | .@bundler | starts | config/storage.yml:8 | no |  |  | storage on AWS S3 |
| AWS_SECRET_ACCESS_KEY | The secret key of AWS S3. | yes | .@bundler | starts | config/storage.yml:9 | no |  |  | storage on AWS S3 |
| AWS_REGION | The region of AWS S3. | no | .@bundler | starts | config/storage.yml:10 | no | config/storage.yml:10 |  |  |
| S3_ATTACHMENTS_BUCKET | The S3 bucket; when set, S3 is the storage. | no | .@bundler | starts | config/environments/production.rb:41 | no |  |  | storage on AWS S3 |
| S3_ENDPOINT | The address of an S3-compatible service. | no | .@bundler | starts | config/storage.yml:12 | no |  |  | an S3-compatible storage |
| GCS_CREDENTIALS | The service account of Google Cloud Storage, as JSON. | yes | .@bundler | starts | config/storage.yml:22 | no | config/storage.yml:22 |  | storage on Google Cloud Storage |
| GCS_PROJECT | The Google Cloud project. | no | .@bundler | starts | config/storage.yml:23 | no |  |  | storage on Google Cloud Storage |
| GCS_BUCKET | The Google Cloud bucket; when set and S3 is not, it is the storage. | no | .@bundler | starts | config/environments/production.rb:43 | no |  |  | storage on Google Cloud Storage |
| AZURE_STORAGE_ACCOUNT_NAME | The Azure storage account. | no | .@bundler | starts | config/storage.yml:30 | no |  |  | storage on Azure |
| AZURE_STORAGE_ACCESS_KEY | The key of the Azure storage account. | yes | .@bundler | starts | config/storage.yml:31 | no |  |  | storage on Azure |
| AZURE_CONTAINER | The Azure container; when set and the others are not, it is the storage. | no | .@bundler | starts | config/environments/production.rb:45 | no |  |  | storage on Azure |
| PRESIGNED_URLS_EXPIRE_MINUTES | The life of the storage URLs. | no | .@bundler | starts | config/environments/production.rb:52 | no | config/environments/production.rb:52 |  |  |
| FILE_URLS_EXPIRE_MINUTES | The life of the file links of the API. | no | .@bundler | starts | lib/accounts.rb:4 | no | lib/accounts.rb:4 |  |  |
| SMTP_ADDRESS | The SMTP server; when absent the server saved in the settings is used. | no | .@bundler | starts | config/environments/production.rb:80 | no |  |  | outgoing e-mail from the environment |
| SMTP_PORT | The SMTP port. | no | .@bundler | starts | config/environments/production.rb:84 | no | config/environments/production.rb:84 |  |  |
| SMTP_DOMAIN | The HELO domain. | no | .@bundler | starts | config/environments/production.rb:85 | no |  |  | outgoing e-mail from the environment |
| SMTP_USERNAME | The SMTP user. | no | .@bundler | starts | config/environments/production.rb:86 | no |  |  | outgoing e-mail from the environment |
| SMTP_PASSWORD | The SMTP password. | yes | .@bundler | starts | config/environments/production.rb:87 | no |  |  | outgoing e-mail from the environment |
| SMTP_SSL_VERIFY | Set to false it skips the check of the SMTP certificate. | no | .@bundler | starts | config/environments/production.rb:88 | no | config/environments/production.rb:88 |  |  |
| SMTP_AUTHENTICATION | The SMTP authentication method. | no | .@bundler | starts | config/environments/production.rb:89 | no | config/environments/production.rb:89 |  |  |
| SMTP_ENABLE_STARTTLS | Set to false it turns STARTTLS off. | no | .@bundler | starts | config/environments/production.rb:90 | no | config/environments/production.rb:90 |  |  |
| SMTP_ENABLE_SSL | Turns SSL on. | no | .@bundler | starts | config/environments/production.rb:91 | no | config/environments/production.rb:91 |  |  |
| SMTP_ENABLE_TLS | Turns TLS on. | no | .@bundler | starts | config/environments/production.rb:92 | no | config/environments/production.rb:92 |  |  |
| SMTP_OPEN_TIMEOUT | The SMTP connection timeout. | no | .@bundler | starts | config/environments/production.rb:93 | no | config/environments/production.rb:93 |  |  |
| SMTP_READ_TIMEOUT | The SMTP read timeout. | no | .@bundler | starts | config/environments/production.rb:94 | no | config/environments/production.rb:94 |  |  |
| SMTP_FROM | The sender addresses, read without a default when the environment configures SMTP. | no | .@bundler | starts | lib/action_mailer_configs_interceptor.rb:19 | no |  |  | outgoing e-mail from the environment: with SMTP_ADDRESS every e-mail fails without it |
| LOG_FORMATTER | json turns the JSON log format on. | no | .@bundler | starts | config/environments/production.rb:121 | no | config/environments/production.rb:121 |  | JSON logs |
| ROLLBAR_CLIENT_TOKEN | The Rollbar client token, written in a meta tag of the pages. | yes | .@bundler | starts | app/views/layouts/application.html.erb:12 | no |  |  | browser error reporting |
| SESSION_REMEMBER_DAYS | How long a session is remembered. | no | .@bundler | starts | config/initializers/devise.rb:194 | no | config/initializers/devise.rb:194 |  |  |
| RUN_MIGRATIONS | Set to false it skips the migrations at boot. | no | .@bundler | starts | config/initializers/migrate.rb:4 | no | config/initializers/migrate.rb:4 |  |  |
| VIPS_MAX_COORD | The largest image side accepted. | no | .@bundler | starts | lib/load_bmp.rb:6 | no | lib/load_bmp.rb:6 | `[{"where": "dockerfile", "at": "Dockerfile:102", "how": "literal"}]` |  |
| VIPS_BLOCK_UNTRUSTED | Read by libvips: blocks its untrusted loaders. | no |  | starts | Dockerfile:103 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:103", "how": "literal"}]` |  |
| PAGE_QUALITY | The JPEG quality of the page previews. | no | .@bundler | starts | lib/templates/process_document.rb:13 | no | lib/templates/process_document.rb:13 |  |  |
| OPENSSL_CONF | Read by OpenSSL: the configuration with the legacy provider. | no |  | starts | Dockerfile:51 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:51", "how": "literal"}]` |  |
| MALLOC_CONF | Read by jemalloc. | no |  | starts | Dockerfile:105 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:105", "how": "literal"}]` |  |
| HOME | The home folder in the image. | no |  | starts | Dockerfile:100 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:100", "how": "literal"}]` |  |
| BUNDLE_WITHOUT | Read by Bundler: the gem groups left out of the image. | no |  | builds | Dockerfile:50 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:50", "how": "literal"}]` |  |
| BUNDLE_GEMFILE | The Gemfile Bundler uses. | no | .@bundler | starts, tests, builds | config/boot.rb:3 | no | config/boot.rb:3 |  |  |
| BUNDLER_VERSION | The Bundler version the binstub runs. | no | .@bundler | starts | bin/bundle:21 | no |  |  |  |
| BUNDLE_ANALYZE | Adds the bundle analyzer to webpack. | no | docuseal | builds | config/webpack/webpack.config.js:37 | no |  |  | the report of the bundle sizes |
| ANNOTATERB_SKIP_ON_DB_TASKS | Any value skips the model annotations after the database tasks. | no | .@bundler | prepares | lib/tasks/annotate_rb.rake:6 | no |  |  |  |
| TZ | The time zone of the specs. | no | .@bundler | tests | spec/rails_helper.rb:5 | no | spec/rails_helper.rb:5 |  |  |
| COVERAGE | Loads SimpleCov. | no | .@bundler | tests | spec/rails_helper.rb:18 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:163", "how": "literal"}]` | coverage report |
| HEADLESS | Set to false it opens the browser's window in the system specs. | no | .@bundler | tests | spec/rails_helper.rb:61 | no | spec/rails_helper.rb:64 |  |  |
| POSTGRES_USER | The user the Postgres image creates. | no |  | starts, tests | docker-compose.yml:20 | no |  | `[{"where": "compose", "at": "docker-compose.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:122", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | The password the Postgres image sets; the image does not start without it. | yes |  | starts, tests | docker-compose.yml:21 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:21", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:123", "how": "literal"}]` |  |
| POSTGRES_DB | The database the Postgres image creates. | no |  | starts, tests | docker-compose.yml:22 | no |  | `[{"where": "compose", "at": "docker-compose.yml:22", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:124", "how": "literal"}]` |  |
| REF_NAME | The tag written into .version before the image is built. | no |  | release | .github/workflows/docker.yml:35 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:34", "how": "variable"}]` |  |
| DOCKERHUB_USERNAME | The Docker Hub user of the release. | yes |  | release | .github/workflows/docker.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:40", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | The Docker Hub token of the release. | yes |  | release | .github/workflows/docker.yml:41 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker.yml:41", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| .@bundler | Web app | form | session_path(resource_name) | E-mail and password, then a one-time code when two-factor authentication is on; the first account is made by a person in the setup form shown while no user exists, the others by an invitation. With DEMO an account is created and signed in without a form (app/controllers/application_controller.rb:130). | app/views/devise/sessions/new.html.erb:5 | config/initializers/devise.rb:40 | `{"from": "registration", "env": [], "at": "app/controllers/setup_controller.rb:31"}` | starts of ., Template creation from an uploaded document, Signature request to recipients, Storage service choice, API key rotation |
| .@bundler | Web app | form | session_path(resource_name) | The specs create a user with a factory and sign in with Devise's test helper, or through the form in sign_in_spec.rb. | app/views/devise/sessions/new.html.erb:5 | config/initializers/devise.rb:40 | `{"from": "fixture", "env": [], "at": "spec/factories/users.rb:4"}` | tests of . |
| .@bundler | Public signing pages | form | submit_form_email_2fa_path | A one-time code sent by e-mail, asked only when the form requires it; otherwise the secret link is enough. | app/views/submit_form/email_2fa.html.erb:34 | app/controllers/submit_form_email_2fas_controller.rb:16 | `{"from": "none", "env": [], "at": "app/mailers/submitter_mailer.rb:184"}` | E-mail code check before a form |
| .@bundler |  | api key | X-Auth-Token | The API key of a user in the X-Auth-Token header; the key is shown in the API settings. | app/controllers/api/api_base_controller.rb:90 | app/controllers/api/api_base_controller.rb:93 | `{"from": "registration", "env": [], "at": "app/models/user.rb:85"}` | Signature request through the API, Form completion through the API, Template change through the API, Template clone through the API |
| .@bundler |  | token | Bearer | A Bearer token made in the MCP settings, with the MCP switch of the account on. | app/controllers/mcp/mcp_base_controller.rb:72 | app/controllers/mcp/mcp_base_controller.rb:78 | `{"from": "registration", "env": [], "at": "app/controllers/mcp_settings_controller.rb:17"}` | Document sending by an AI assistant, Template creation by an AI assistant, Templates and documents search by an AI assistant |
| .@bundler |  | basic | Rack::Auth::Basic | The Sidekiq dashboard at /jobs asks a password when the variable is set, besides the session of an administrator (config/routes.rb:7). | config/initializers/sidekiq.rb:6 | config/initializers/sidekiq.rb:7 | `{"from": "none", "env": ["SIDEKIQ_BASIC_AUTH_PASSWORD"], "at": "config/initializers/sidekiq.rb:9"}` |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the area payments and subscriptions is declared absent: the front end has a payment step and payment settings (app/javascript/submission_form/payment_step.vue, app/javascript/template_builder/payment_settings.vue call /stripe_connect, /paypal_connect and a payment endpoint) | no route, controller or job of this repository serves those calls; they belong to the unseen extensions |
| the routes the front end calls and config/routes.rb does not declare: /api/attachments, /api/send_phone_verification_code, /s/:slug/click_sms, /s/:slug/send_phone_verification_code, /s/:slug/kba, /s/:slug/identity_verification, /upload_spreadsheet, /stripe_connect, /paypal_connect, /templates/:id/dynamic_documents, /template_google_drive, /templates/:id/google_drive_documents | they are added outside the repository through ActiveSupport.run_load_hooks(:routes, self) and :multitenant_routes (config/routes.rb:132, :227); only the calls can be cited |
| what the Pro and cloud extensions hold (their routes, jobs, settings, the server side of eID Easy, SMS, SSO, payments, roles other than admin) | their code is not in the checkout; the node is unseen and only the hooks and the calls that reach it are cited |
| the constants the code names and no file of the repository defines: SendSubmitterInvitationSmsJob (app/controllers/submitters_controller.rb:74), DynamicDocuments::EnsureVersionGenerated (app/controllers/template_documents_controller.rb:13) | not in the checkout; no node and no arrow were drawn for them |
| the e-mail of the password reset a person asks from the sign-in page | Devise's own controller sends it: PasswordsController#create only calls super (app/controllers/passwords_controller.rb:14); the reset an administrator sends has its line in the project (app/controllers/users_send_reset_password_controller.rb:14) and is a flow |
| the confirmation of a changed e-mail address (Confirmation instructions job) | User does not include Devise's confirmable module (app/models/user.rb:74), so send_confirmation_instructions, skip_reconfirmation! and pending_reconfirmation? have no method here: the callers check with try, the job and app/controllers/accounts_controller.rb:55 do not; they work only with the unseen extensions |
| the deletion of the account (DELETE /settings/account): not drawn as a flow | the button is shown only in multitenant mode (app/views/accounts/show.html.erb:297) and the action first calls skip_reconfirmation! (app/controllers/accounts_controller.rb:55), a method of Devise's confirmable module that User does not include here |
| PATCH /settings/profile/update_app_url and DELETE /folders/:id | config/routes.rb:218 and :94 declare them, ProfileController and TemplateFoldersController have no such action and no view of that name |
| the arrow from Background jobs to Redis (jobs pushed and fetched) | the push and the fetch are inside Sidekiq; the repository only checks the connection (lib/puma/plugin/sidekiq_embed.rb:68) and gives the address (config/dotenv.rb:108) |
| the write and the read of the file bytes on AWS S3, Google Cloud Storage, Azure and the attachments folder | Active Storage does them from ActiveStorage::Blob.create_and_upload! and blob.download; the project only chooses the service (config/environments/production.rb:40-49, lib/load_active_storage_configs.rb:44), so the storage services are drawn as what the Document file is on and as the targets of the storage settings |
| what the Mobile app does beyond opening the web app | its code is outside the repository; the web side only detects the Hotwire Native user agent (app/controllers/application_controller.rb:83) and posts to its bridge (app/javascript/native.js) |
| the pages of the gems mounted in the routes: Sidekiq::Web at /jobs (config/routes.rb:8) and LetterOpenerWeb at /letter_opener in development (config/routes.rb:4) | they are dependencies, not parts of the project: no node |
| the tables of db/schema.rb that no model of the repository maps: oauth_access_grants, oauth_access_tokens, oauth_applications, console1984_commands, console1984_sensitive_accesses, console1984_sessions, console1984_users, active_storage_variant_records | no model, no reader and no writer in the checkout: no entity was drawn |
| small flows that were not drawn: the list, read and delete routes of the API, the folder rename, the submission filters, the prefillable fields and the QR page of a share link, the profile's contact and password forms, the app tour, the PWA manifest | each only reads or writes the entity its node names; the node and its routes are in the map |
| who writes the Document generation event | the model and its table exist and the repository names them only in the association of app/models/submitter.rb:66; Lock event holds the state of the generation instead |
| the modes MULTITENANT and DEMO | environment variables that add or remove routes and behaviours (config/routes.rb:6, :57, :106, :185, :191; config/puma.rb:52): they are not parts and were not drawn as variants |
| folder docs | documentation of the API, of the embedding and of the webhooks (docs/openapi.json, docs/api, docs/embedding, docs/webhooks): owned by no node |
| folder spec | the RSpec tests, factories and fixtures: tests are not a node |
| folders log and tmp | placeholders tracked with a .keep file (log/.keep, tmp/.keep, tmp/pids/.keep) |
| folder config, apart from routes.rb, locales, database.yml, storage.yml, sidekiq.yml, puma.rb, dotenv.rb and the initializers named as members | framework configuration (application.rb, environments, webpack, shakapacker.yml, the other initializers): owned by no node |
| the helper modules at the top of lib (accounts.rb, submissions.rb, submitters.rb, templates.rb, template_folders.rb, users.rb, user_configs.rb, account_configs.rb, submission_events.rb, otp_challenges.rb, email_messages.rb, download_utils.rb, rate_limit.rb and the other utilities) and lib/tasks | shared code that several nodes call: not assigned to one node; lib/tasks/annotate_rb.rake is tooling |
| the root files of the tooling: tailwind.*.config.js, postcss.config.js, .eslintrc, .rubocop.yml, .erb_lint.yml, .annotaterb.yml, Rakefile, Procfile.dev | build and lint configuration: owned by no node |

### Of the graph

| what | class |
| --- | --- |
| no line of config/routes.rb holds the path of a route: resources, resource and devise_for expand to it; each route carries the literal of its line, and the complete list comes from Rails' own rails routes, which runs the project and so only in the container | framework_routing |
| routes of environments and editions: the entries with only are declared under a condition (development, multitenant, demo, signed-in); routes added by run_load_hooks(:routes) and (:multitenant_routes) are outside the repository | conditional_routes |
| PATCH /settings/profile/update_app_url (config/routes.rb:218) and DELETE /folders/:id (config/routes.rb:94) are declared and have no action and no view: not listed as routes | dead_route |
| 14 addresses the front end fetches and no route of the repository serves: /api/attachments, /api/send_phone_verification_code, /s/:slug/click_sms, /s/:slug/send_phone_verification_code, /s/:slug/kba, /s/:slug/identity_verification, /s/:slug/stripe_payments and /s/:slug/paypal_payments, /upload_spreadsheet, /stripe_connect, /paypal_connect, /templates/:id/dynamic_documents, /templates/:id/google_drive_documents, /template_google_drive | caller_without_route |
| SendSubmitterInvitationSmsJob (app/controllers/submitters_controller.rb:74) and DynamicDocuments::EnsureVersionGenerated (app/controllers/template_documents_controller.rb:13, lib/submissions/create_from_submitters.rb:154) are named and defined nowhere in the repository | undefined_constant |
| callers not enumerated: the 159 links of the views (link_to and href with a path helper), which are GET navigations; 17 more account_configs forms, the 7 other personalization and reminder forms, 17 more template_preferences forms, the other upload forms and test mode switches and the native menu actions, which post to routes listed with one caller each | callers_not_enumerated |
| controls not enumerated: the 170 form and button helpers of the views (form_for, form_tag, button_to; 92 callers of routes are in the views, most of them these) and about 570 lines of app/javascript that bind a handler (@click, @submit, addEventListener); the action list holds the forms and buttons that start a flow of the system map | actions_not_enumerated |
| the addresses a custom element fetches come from the markup (data-src, data-url, form.action): elements/download_button.js, fetch_form.js, infinite_scroll.js and native_event.js have no path of their own, so the caller is the line of the view | address_from_markup |
| the titles of the pages are translation keys (config/locales/i18n.yml): no title was written | page_title |
| writes and reads of the tables are the principal ones read in the source; CanCanCan's load_and_authorize_resource loads records in most controllers without a line that names the model | implicit_reads |
| document_generation_events: the model and the table exist, no writer and no reader was found; the store is not listed | unused_table |
| 8 tables of db/schema.rb with no model (oauth_*, console1984_*, active_storage_variant_records) are not listed | unmapped_table |
| the mailer previews of spec/mailers/previews (5 files) are development helpers, not tests | not_tests |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| docuseal | the JavaScript module has no test file and no test script | package.json declares only eslint; the Vue code is covered by the RSpec system specs of the other module | no_tests |
| .@bundler | no debug command | the gems debug and pry-rails are in the development group (Gemfile:54, Gemfile:58) and no file declares a debug start | no_debug |
| docuseal | no debug command | nothing declares one and its code runs in the browser | no_debug |
| .@bundler | bundle exec rubocop, bundle exec erb_lint ./app, bundle exec brakeman -q --exit-on-warn (.github/workflows/ci.yml:29, :54, :109); the build and push of the image (.github/workflows/docker.yml:44); the cleanup rm -rf of the CI (:158) | lint, security scan, release and cleanup | other_kind |
| docuseal | the eslint script (package.json:73) and the ESLint step of the CI (.github/workflows/ci.yml:81) | lint | other_kind |
| .@bundler | the port of the page under test in the system specs, and the port of the Procfile | Capybara picks a free port (spec/rails_helper.rb:20) and the Procfile takes $PORT from the platform | port_not_declared |
| .@bundler | the database password written in DATABASE_URL and POSTGRES_PASSWORD: docker-compose.yml:13, docker-compose.yml:21, .github/workflows/ci.yml:123, .github/workflows/ci.yml:164 | a literal of a local or test database | secret_in_source |
| .@bundler | the Active Record encryption keys of development and test: config/environments/development.rb:81, config/environments/test.rb:65 | literals of the two environments; production derives them from ENCRYPTION_SECRET | secret_in_source |
| .@bundler | no account exists for a local start of the Web app before a person fills the setup form | the project seeds no user; app/controllers/setup_controller.rb:31 makes the first one, and only DEMO=true signs a visitor in without a form (app/controllers/application_controller.rb:128), in the specs a factory does | no_test_account |
| .@bundler | the specs, routes and jobs of the Pro and multitenant editions, and the published image the documented docker commands run | load hooks (spec/rails_helper.rb:86, config/routes.rb:132, config/routes.rb:227) and docker-compose.yml:6 | outside_repository |
| .@bundler | a Docker Hub account to release the image | .github/workflows/docker.yml:40 takes the user and the token from the secrets of the repository | external_account_required |
| .@bundler | how libpdfium, the ONNX model (tmp/model.onnx) and the fonts of /fonts are installed for a local start | only the Dockerfile (:5 to :12) and, for PDFium, the CI (:155) download them; no file of the project says it for development | not_established |
| .@bundler | a start and a ui test per screen | the 29 screens of system.json are pages of the two applications Web app and Public signing pages, which have their entries; the screens have no command of their own | not_established |
