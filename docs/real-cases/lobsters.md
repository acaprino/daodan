# Lobsters (`lobsters`)

Written by `python tests/references/case_pages.py` from the references in `examples/lobsters/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/lobsters/lobsters |
| commit | 28bc8d6b53f405cf0d7b18e16f4c5b2f7448e470 |
| licence | BSD-3-Clause |
| why | Rails app on SQLite with the Solid gems, where every external service is a class in extras/ or a Rails credential, and the compose file holds only the app |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 146 |
| flows | 97 |
| flow steps | 332 |
| modules | 1 |
| entry points | 426 |
| routes joined to callers | 187 |
| external calls | 50 |
| stores | 55 |
| declared commands | 33 |
| proposed commands | 0 |
| environment variables | 58 |
| of which secret | 13 |
| logins | 8 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lobsters | altro |  |  |  | A computing-focused link aggregation and discussion site, with its jobs, databases, mail and server configuration. | app, config, db, lib | `[{"at": "config/application.rb:115", "has": "\"Lobsters\""}]` |  |  |  |  |  |  |  |
| Website | applicazione |  | Lobsters | Browser, Hatchbox | The Rails site that people open. | app/controllers, app/views, app/javascript, app/assets, app/helpers, vendor/javascript, vendor/assets, extras, app/models, public, config/routes.rb | `[{"at": "config/routes.rb:5", "has": "home#index"}]` |  |  |  |  |  |  |  |
| Story lists | schermata |  | Website | Browser | The front page and the lists of stories by activity, age, score, tag, category, domain, origin or submitter. | app/controllers/home_controller.rb, app/views/home, app/views/stories/_listdetail.html.erb, app/models/stories_paginator.rb | `[{"at": "config/routes.rb:20", "has": "home#active"}]` | GET /, GET /page/:page, GET /active, GET /newest, GET /recent, GET /top, GET /t/:tag, GET /domains/:id, GET /origins/:identifier, GET /categories/:category, GET /~:user/stories |  |  |  |  |  |  |
| Saved | schermata |  | Website | Browser | The member's saved, upvoted and hidden stories. | app/controllers/home_controller.rb::saved, app/views/saved | `[{"at": "config/routes.rb:29", "has": "home#saved"}]` | GET /saved, GET /hidden, GET /upvoted/stories, GET /upvoted/comments |  |  |  |  |  |  |
| Story page | schermata |  | Website | Browser | One story with its comment threads. | app/controllers/stories_controller.rb::show, app/views/stories/show.html.erb, app/views/comments | `[{"at": "config/routes.rb:152", "has": "stories#show"}]` | GET /s/:id/(:title), GET /stories/:id |  |  |  |  |  |  |
| Submit Story | schermata |  | Website | Browser | The form that submits, previews and edits a story. | app/views/stories/new.html.erb, app/views/stories/edit.html.erb, app/views/stories/_form.html.erb, app/controllers/stories_controller.rb::new | `[{"at": "config/routes.rb:96", "has": "stories#new"}]` | GET /stories/new, GET /stories/:id/edit, POST /stories, POST /stories/preview |  |  |  |  |  |  |
| Suggest Story Changes | schermata |  | Website | Browser | The form where a member suggests another title or other tags for a story. | app/controllers/suggestions_controller.rb, app/views/suggestions | `[{"at": "config/routes.rb:110", "has": "resources :suggestions"}]` | GET /stories/:story_id/suggestions/new, POST /stories/:story_id/suggestions |  |  |  |  |  |  |
| Newest Comments | schermata |  | Website | Browser | The newest comments of the site. | app/controllers/comments_controller.rb::index, app/views/comments/index.html.erb | `[{"at": "config/routes.rb:117", "has": "comments#index"}]` | GET /comments |  |  |  |  |  |  |
| Your Threads | schermata |  | Website | Browser | The threads where one member commented. | app/controllers/comments_controller.rb::user_threads, app/views/comments/user_threads.html.erb | `[{"at": "config/routes.rb:42", "has": "comments#user_threads"}]` | GET /threads, GET /~:user/threads |  |  |  |  |  |  |
| Search | schermata |  | Website | Browser | Full-text search of stories and comments. | app/controllers/search_controller.rb, app/views/search, app/models/search.rb, app/models/search_parser.rb | `[{"at": "config/routes.rb:90", "has": "search#index"}]` | GET /search |  |  |  |  |  |  |
| Inbox | schermata |  | Website | Browser | The member's notifications: replies, mentions, messages and mod mail. | app/controllers/inbox_controller.rb, app/views/inbox | `[{"at": "config/routes.rb:142", "has": "inbox#index"}]` | GET /inbox, GET /inbox/all, GET /inbox/unread |  |  |  |  |  |  |
| Messages | schermata |  | Website | Browser | Private messages between members. | app/controllers/messages_controller.rb, app/views/messages | `[{"at": "config/routes.rb:134", "has": "messages#index"}]` | GET /messages, GET /messages/sent, POST /messages, GET /messages/:id, DELETE /messages/:id, POST /messages/batch_delete |  |  |  |  |  |  |
| ModMail | schermata |  | Website | Browser | The conversations a member has with the moderators. | app/controllers/mod_mails_controller.rb, app/controllers/mod_mail_messages_controller.rb, app/views/mod_mails, app/views/mod_mail_messages | `[{"at": "config/routes.rb:247", "has": "resources :mod_mails"}]` | GET /mod_mails, GET /mod_mails/:id, POST /mod_mail_messages |  |  |  |  |  |  |
| Login | schermata |  | Website | Browser | The login form with the two-factor step and the password reset. | app/controllers/login_controller.rb, app/views/login | `[{"at": "config/routes.rb:53", "has": "login#index"}]` | GET /login, POST /login, POST /logout, GET /login/2fa, POST /login/2fa_verify, GET /login/forgot_password, POST /login/reset_password, GET /login/set_new_password |  |  |  |  |  |  |
| Signup | schermata |  | Website | Browser | Creating an account from an invitation. | app/controllers/signup_controller.rb, app/views/signup | `[{"at": "config/routes.rb:59", "has": "signup#index"}]` | GET /signup, POST /signup, GET /signup/invite, GET /invitations/:invitation_code |  |  |  |  |  |  |
| Requested Invitations | schermata |  | Website | Browser | Requesting, confirming and answering invitations. | app/controllers/invitations_controller.rb, app/views/invitations | `[{"at": "config/routes.rb:217", "has": "invitations#index"}]` | GET /invitations, POST /invitations, GET /invitations/request, POST /invitations/create_by_request, GET /invitations/confirm/:code, POST /invitations/send_for_request, POST /invitations/delete_request |  |  |  |  |  |  |
| Settings | schermata |  | Website | Browser | The member's account, notification, appearance, two-factor and external account settings. | app/controllers/settings_controller.rb, app/views/settings | `[{"at": "config/routes.rb:183", "has": "settings#index"}]` | GET /settings, POST /settings, POST /settings/deactivate, GET /settings/2fa, POST /settings/2fa_auth, POST /settings/2fa_update |  |  |  |  |  |  |
| Filtered Tags | schermata |  | Website | Browser | The tags a member or a visitor hides from the lists. | app/controllers/filters_controller.rb, app/views/filters | `[{"at": "config/routes.rb:205", "has": "filters#index"}]` | GET /filters, POST /filters |  |  |  |  |  |  |
| Tags | schermata |  | Website | Browser | The categories and tags of the site, with the forms that create and edit categories. | app/controllers/tags_controller.rb, app/views/tags, app/controllers/categories_controller.rb, app/views/categories | `[{"at": "config/routes.rb:208", "has": "tags#index"}]` | GET /tags, GET /categories/new, POST /categories, GET /categories/:category_name/edit, POST /categories/:category_name |  |  |  |  |  |  |
| Users | schermata |  | Website | Browser | The user tree, the profiles and the standing of each member. | app/controllers/users_controller.rb, app/views/users | `[{"at": "config/routes.rb:154", "has": "users#tree"}]` | GET /users, GET /moderators, GET /~:username, GET /~:username/standing, POST /~:username/ban, POST /~:username/unban, POST /~:username/disable_invitation, POST /~:username/enable_invitation |  |  |  |  |  |  |
| Hats | schermata |  | Website | Browser | Hats, the marks that a member speaks for a project, and the requests to wear one. | app/controllers/hats_controller.rb, app/views/hats, app/controllers/hat_requests_controller.rb, app/views/hat_requests | `[{"at": "config/routes.rb:234", "has": "resources :hats"}]` | GET /hats, GET /hat_requests, GET /hat_requests/new, POST /hat_requests, POST /hat_requests/:id/approve, POST /hat_requests/:id/reject, POST /hats/:id/doff_by_user |  |  |  |  |  |  |
| Moderation Log | schermata |  | Website | Browser | The public log of moderator actions. | app/controllers/moderations_controller.rb, app/views/moderations | `[{"at": "config/routes.rb:243", "has": "moderations#index"}]` | GET /moderations |  |  |  |  |  |  |
| About | schermata |  | Website | Browser | The static and statistics pages: about, chat, privacy, stats, banned addresses, the component cabinet and the 404 page. | app/controllers/about_controller.rb, app/views/about, app/controllers/stats_controller.rb, app/views/stats, app/controllers/banned_ips_controller.rb, app/views/banned_ips, app/controllers/cabinet_controller.rb, app/views/cabinet | `[{"at": "config/routes.rb:285", "has": "about#about"}]` | GET /about, GET /chat, GET /privacy, GET /stats, GET /banned-ips, GET /cabinet, GET /404 |  |  |  |  |  |  |
| Mod dashboard | schermata |  | Website | Browser | The pages under /mod, for moderators only. | app/controllers/mod, app/views/mod | `[{"at": "config/routes.rb:250", "has": "namespace :mod"}]` | GET /mod |  |  |  |  |  |  |
| Mod Activity | schermata |  | Mod dashboard | Browser | The moderator actions, notes and mails of the last three months. | app/controllers/mod/activities_controller.rb, app/views/mod/activities, app/controllers/mod/notes_controller.rb | `[{"at": "config/routes.rb:252", "has": "activities#index"}]` | GET /mod, POST /mod/notes |  |  |  |  |  |  |
| Flagged | schermata |  | Mod dashboard | Browser | Flagged stories, flagged comments, flagged commenters and hotspots by period. | app/controllers/mod/flagged_controller.rb, app/views/mod/flagged, app/controllers/mod/hotspots_controller.rb, app/views/mod/hotspots, app/models/flagged_commenters.rb | `[{"at": "config/routes.rb:253", "has": "flagged#flagged_stories"}]` | GET /mod/flagged_stories/:period, GET /mod/flagged_comments/:period, GET /mod/commenters/:period, GET /mod/hotspots/:period |  |  |  |  |  |  |
| Mod mails | schermata |  | Mod dashboard | Browser | The moderators' side of mod mail. | app/controllers/mod/mails_controller.rb, app/views/mod/mails, app/controllers/mod/mail_messages_controller.rb, app/views/mod/mail_messages | `[{"at": "config/routes.rb:274", "has": "resources :mails"}]` | GET /mod/mails, POST /mod/mails, GET /mod/mails/:id, PATCH /mod/mails/:id, POST /mod/mail_messages |  |  |  |  |  |  |
| Domains and origins | schermata |  | Mod dashboard | Browser | Editing and banning the domains and origins of stories. | app/controllers/mod/domains_controller.rb, app/controllers/mod/domains_ban_controller.rb, app/controllers/mod/origins_controller.rb, app/controllers/mod/origins_ban_controller.rb, app/views/mod/domains, app/views/mod/origins | `[{"at": "config/routes.rb:265", "has": "resources :domains"}]` | GET /mod/domains/:id/edit, PATCH /mod/domains/:id, PATCH /mod/domains_ban/:id, POST /mod/domains_ban/:id, GET /mod/origins/:identifier/edit, PATCH /mod/origins_ban/:identifier, POST /mod/origins_ban/:identifier |  |  |  |  |  |  |
| Story and tag editing | schermata |  | Mod dashboard | Browser | Moderator editing of stories and tags, deletion of comments and reparenting of users. | app/controllers/mod/stories_controller.rb, app/views/mod/stories, app/controllers/mod/tags_controller.rb, app/views/mod/tags, app/controllers/mod/reparents_controller.rb, app/views/mod/reparents, app/controllers/mod/comments_controller.rb | `[{"at": "config/routes.rb:277", "has": "resources :stories"}]` | GET /mod/stories/:id/edit, PATCH /mod/stories/:id, PATCH /mod/stories/:story_id/destroy, PATCH /mod/stories/:story_id/undelete, GET /mod/tags/new, POST /mod/tags, GET /mod/reparents/new, POST /mod/reparents, DELETE /mod/comments/:id |  |  |  |  |  |  |
| Jobs dashboard | schermata |  | Website | Browser | The Mission Control pages that show the job queues, for moderators. | app/controllers/jobs_mod_controller.rb | `[{"at": "config/routes.rb:295", "has": "MissionControl::Jobs::Engine"}]` | GET /jobs |  |  |  |  |  |  |
| Story actions | servizio o API |  | Website |  | The routes that vote, flag, hide, save, disown, check and fetch stories. | app/controllers/stories_controller.rb, app/controllers/concerns/story_finder.rb | `[{"at": "config/routes.rb:100", "has": "post \"upvote\""}]` | POST /stories/:story_id/upvote, POST /stories/:story_id/flag, POST /stories/:story_id/unvote, POST /stories/:story_id/hide, POST /stories/:story_id/unhide, POST /stories/:story_id/save, POST /stories/:story_id/unsave, POST /stories/:story_id/disown, POST /stories/fetch_url_attributes, POST /stories/check_url_dupe |  |  |  |  |  |  |
| Comment actions | servizio o API |  | Website |  | The routes that post, edit, vote, flag, delete and disown comments. | app/controllers/comments_controller.rb | `[{"at": "config/routes.rb:118", "has": "resources :comments"}]` | POST /comments, PATCH /comments/:id, POST /comments/:id/upvote, POST /comments/:id/flag, POST /comments/:id/unvote, POST /comments/:id/delete, POST /comments/:id/undelete, POST /comments/:id/disown, GET /c/:id |  |  |  |  |  |  |
| Feeds | servizio o API |  | Website |  | The RSS feeds of stories and comments, private with a member's token. | app/views/home/stories.rss.builder, app/views/comments/index.rss.builder, app/views/comments/user_comments.rss.builder, app/controllers/application_controller.rb::find_user_from_rss_token | `[{"at": "config/routes.rb:15", "has": "\"/rss\""}]` | GET /rss, GET /comments.rss, GET /~:user/comments.rss |  |  |  |  |  |  |
| Story URL lookup | servizio o API |  | Website |  | The stories that were submitted with one address. | app/controllers/story_urls_controller.rb | `[{"at": "config/routes.rb:93", "has": "story_urls#all"}]` | GET /stories/url/all, GET /stories/url/latest |  |  |  |  |  |  |
| Avatars | servizio o API |  | Website |  | The avatar of each member, fetched once and kept on disk. | app/controllers/avatars_controller.rb, app/models/user.rb::fetched_avatar | `[{"at": "config/routes.rb:178", "has": "avatars#show"}]` | GET /avatars/:username_size.png, POST /avatars/expire |  |  |  |  |  |  |
| Story images | servizio o API |  | Website |  | The card image of each story. | app/controllers/story_image_controller.rb, app/models/story_image.rb | `[{"at": "config/routes.rb:181", "has": "story_image#show"}]` | GET /story_image/:short_id.png |  |  |  |  |  |  |
| Account linking | servizio o API |  | Website |  | Linking a member's account with GitHub, Mastodon or Pushover, and the clients that post to Mastodon and push through Pushover. | extras/github.rb, extras/mastodon.rb, extras/pushover.rb, app/models/mastodon_app.rb, app/controllers/settings_controller.rb::github_auth, app/controllers/settings_controller.rb::mastodon_auth, app/controllers/settings_controller.rb::pushover_auth | `[{"at": "config/routes.rb:201", "has": "settings#github_auth"}]` | GET /settings/github_auth, GET /settings/github_callback, POST /settings/github_disconnect, GET /settings/mastodon_auth, GET /settings/mastodon_callback, POST /settings/mastodon_disconnect, POST /settings/pushover_auth, GET /settings/pushover_callback |  |  |  |  |  |  |
| Session | autenticazione |  | Website |  | The signed cookie session and the checks for members, moderators and administrators. | app/controllers/concerns/authenticatable.rb, config/initializers/session_store.rb, config/initializers/cookie_rotator.rb | `[{"at": "app/controllers/concerns/authenticatable.rb:17", "has": "session_token"}]` |  |  |  |  |  |  |  |
| Rate limiter | gateway |  | Website |  | Throttles requests by address and by path before they reach a controller. | config/initializers/rack_attack.rb, config/initializers/reject_spoofed_ips.rb | `[{"at": "config/initializers/rack_attack.rb:30", "has": "rate 1 second"}]` |  |  |  |  |  |  |  |
| Link fetcher | funzionalità |  | Website |  | The HTTP client for outside addresses, with time limits and a refusal of local addresses. | extras/sponge.rb | `[{"at": "extras/sponge.rb:129", "has": "def fetch"}]` |  |  |  |  |  |  |  |
| Mailers | funzionalità |  | Website |  | The e-mails of the site: replies, messages, invitations, password resets and bans. | app/mailers, app/views/email_reply_mailer, config/initializers/email.rb | `[{"at": "app/mailers/application_mailer.rb:2", "has": "nobody@"}]` |  |  |  |  |  |  |  |
| Error reporter | funzionalità |  | Website |  | Sends exceptions and notable messages to Telebugs when its credential is there. | config/initializers/telebugs.rb | `[{"at": "config/initializers/telebugs.rb:21", "has": "Sentry.init"}]` |  |  |  |  |  |  |  |
| Page cache | filesystem |  | Website |  | The whole pages kept on disk for visitors without a login, under public/cache. | config/initializers/page_caching_monkeypatch.rb | `[{"at": "config/environments/production.rb:109", "has": "page_cache_directory"}]` |  |  |  |  |  |  |  |
| Comment redirect cache | filesystem |  | Website |  | One file per comment with the address its short link redirects to. | app/models/comment_redirect_cache.rb | `[{"at": "config/environments/production.rb:111", "has": "comment_redirect_cache_dir"}]` |  |  |  |  |  |  |  |
| Avatar folder | filesystem |  | Website |  | The avatar images kept under public/avatars. | app/controllers/avatars_controller.rb::CACHE_DIR | `[{"at": "app/controllers/avatars_controller.rb:6", "has": "avatars/"}]` |  |  |  |  |  |  |  |
| Story image folder | filesystem |  | Website |  | The story card images kept under public/story_image. | app/models/story_image.rb::CACHE_DIR | `[{"at": "app/models/story_image.rb:2", "has": "story_image"}]` |  |  |  |  |  |  |  |
| Log files | filesystem |  | Website |  | The Rails, action, slow query and job logs under log. | config/initializers/lograge.rb, config/initializers/slow_query_log.rb | `[{"at": "config/initializers/lograge.rb:6", "has": "log/action.log"}]` |  |  |  |  |  |  |  |
| Job worker | servizio o API |  | Lobsters | Hatchbox | The Solid Queue process that runs the queued and the scheduled jobs. | bin/jobs, app/jobs, config/queue.yml, config/recurring.yml | `[{"at": "bin/jobs:6", "has": "SolidQueue::Cli.start"}]` |  |  |  |  |  |  |  |
| Comment notifications | coda |  | Job worker |  | Notifies the people a comment answers or mentions. | app/jobs/notify_comment_job.rb | `[{"at": "app/jobs/notify_comment_job.rb:4", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Message notifications | coda |  | Job worker |  | Notifies the recipient of a private message. | app/jobs/notify_message_job.rb | `[{"at": "app/jobs/notify_message_job.rb:4", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Mod mail notifications | coda |  | Job worker |  | Notifies the recipients of a mod mail message. | app/jobs/notify_mod_mail_message_job.rb | `[{"at": "app/jobs/notify_mod_mail_message_job.rb:4", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Webmentions | coda |  | Job worker |  | Tells the linked site that it was submitted. | app/jobs/send_webmention_job.rb | `[{"at": "app/jobs/send_webmention_job.rb:61", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Story cards | coda |  | Job worker |  | Makes the card image of a submitted story. | app/jobs/create_story_card_job.rb | `[{"at": "app/jobs/create_story_card_job.rb:5", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Page caching | coda |  | Job worker |  | Renders one page as a visitor and writes it in the page cache. | app/jobs/cache_page_job.rb | `[{"at": "app/jobs/cache_page_job.rb:5", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Story page refill | coda |  | Job worker |  | Queues the caching of every story page after a deploy. | app/jobs/refill_story_page_cache_job.rb | `[{"at": "app/jobs/refill_story_page_cache_job.rb:5", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Hotspot indexing | coda |  | Job worker |  | Scores one comment by the terms of comments that moderators removed. | app/jobs/hotspot_index_job.rb | `[{"at": "app/jobs/hotspot_index_job.rb:6", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Page cache prefill | lavoro a orario |  | Job worker |  | Every two minutes, queues the caching of the most read pages. | app/jobs/prefill_page_cache_job.rb | `[{"at": "config/recurring.yml:6", "has": "PrefillPageCacheJob"}]` |  |  |  |  |  |  |  |
| Hotspot refresh | lavoro a orario |  | Job worker |  | Every hour, recomputes the hotspot terms and drops old scores. | app/jobs/hotspot_refresh_job.rb | `[{"at": "config/recurring.yml:51", "has": "HotspotRefreshJob"}]` |  |  |  |  |  |  |  |
| Email blocklist fetch | lavoro a orario |  | Job worker |  | Every seven days, downloads the list of disposable e-mail domains. | app/jobs/fetch_email_blocklist_job.rb | `[{"at": "config/recurring.yml:42", "has": "FetchEmailBlocklistJob"}]` |  |  |  |  |  |  |  |
| Top-level domain fetch | lavoro a orario |  | Job worker |  | Every month, downloads the list of top-level domains. | app/jobs/fetch_iana_tlds_job.rb | `[{"at": "config/recurring.yml:45", "has": "FetchIanaTldsJob"}]` |  |  |  |  |  |  |  |
| Backup | lavoro a orario |  | Job worker |  | Every day, copies the primary database and sends the server's files to the backup repository. | app/jobs/restic_job.rb | `[{"at": "config/recurring.yml:18", "has": "ResticJob"}]` |  |  |  |  |  |  |  |
| WAL checkpoint | lavoro a orario |  | Job worker |  | Every minute, truncates the write-ahead log of the primary database when it grew too large. | app/jobs/wal_checkpoint_job.rb | `[{"at": "config/recurring.yml:48", "has": "WalCheckpointJob"}]` |  |  |  |  |  |  |  |
| Traffic measure | lavoro a orario |  | Job worker |  | Every five minutes, stores the intensity of the site's activity. | app/helpers/traffic_helper.rb | `[{"at": "config/recurring.yml:39", "has": "TrafficHelper.cache_traffic!"}]` |  |  |  |  |  |  |  |
| Statistics graphs | lavoro a orario |  | Job worker |  | Every day, draws the five graphs of the statistics page. | app/models/stats.rb, lib/time_series.rb | `[{"at": "config/recurring.yml:24", "has": "Stats.fill_users_graph_cache"}]` |  |  |  |  |  |  |  |
| Comment statistics | lavoro a orario |  | Job worker |  | Every day, fills the average comment score of the last thirty days. | app/models/comment_stat.rb | `[{"at": "config/recurring.yml:15", "has": "CommentStat.daily_fill!"}]` |  |  |  |  |  |  |  |
| Flagged commenters cache | lavoro a orario |  | Job worker |  | Every fifteen minutes, caches the list of the most flagged commenters. | app/models/flagged_commenters.rb | `[{"at": "config/recurring.yml:12", "has": "FlaggedCommenters"}]` |  |  |  |  |  |  |  |
| Read ribbon expiry | lavoro a orario |  | Job worker |  | Every day, deletes the reading marks older than a year. | app/models/read_ribbon.rb | `[{"at": "config/recurring.yml:9", "has": "ReadRibbon.expire_old_ribbons!"}]` |  |  |  |  |  |  |  |
| Finished job cleanup | lavoro a orario |  | Job worker |  | Every day, clears the finished jobs from the queue database. | config/recurring.yml | `[{"at": "config/recurring.yml:3", "has": "clear_finished_in_batches"}]` |  |  |  |  |  |  |  |
| Sitemap | lavoro a orario |  | Job worker |  | Every day, writes the sitemap of the site. | config/sitemap.rb | `[{"at": "config/recurring.yml:21", "has": "SitemapGenerator"}]` |  |  |  |  |  |  |  |
| Storage lists | filesystem |  | Job worker |  | The disposable e-mail blocklist and the list of top-level domains under storage. | app/jobs/fetch_email_blocklist_job.rb::STORAGE_PATH, app/jobs/fetch_iana_tlds_job.rb::STORAGE_PATH | `[{"at": "app/jobs/fetch_email_blocklist_job.rb:8", "has": "disposable_email_blocklist.conf"}]` |  |  |  |  |  |  |  |
| Database backups | filesystem |  | Job worker |  | The folder of the copies of the primary database. | app/jobs/restic_job.rb | `[{"at": "app/jobs/restic_job.rb:12", "has": "database-backups"}]` |  |  |  |  |  |  |  |
| Mail server | servizio o API |  | Lobsters | Hatchbox | The Postfix and OpenDKIM configuration of the server that receives mail and relays the outgoing mail. | hatchbox/main.cf, hatchbox/master.cf, hatchbox/transport, hatchbox/virtual_aliases, hatchbox/aliases, hatchbox/opendkim.conf, hatchbox/opendkim.m4, hatchbox/opendkim.service | `[{"at": "hatchbox/master.cf:127", "has": "lobsters-ingress"}]` |  |  |  |  |  |  |  |
| Mail ingress | servizio o API |  | Lobsters | Hatchbox | Hands a received e-mail to the site, which turns a reply into a comment. | script/lobsters-ingress, app/mailboxes, config/storage.yml | `[{"at": "script/lobsters-ingress:14", "has": "action_mailbox:ingress:postfix"}]` |  |  |  |  |  |  |  |
| Server scripts | altro |  | Lobsters | Hatchbox | The proxy, the deployment hooks and the maintenance scripts of the production server. | hatchbox, .hatchbox/pre-build, .hatchbox/post-deploy, script | `[{"at": "hatchbox/root-deploy:4", "has": "/home/deploy/lobsters/current/hatchbox"}]` |  |  |  |  |  |  |  |
| Reverse proxy | gateway |  | Server scripts |  | The Caddy rules that serve the cached pages, redirect short links and refuse abusive clients. | hatchbox/Caddyfile, hatchbox/Caddyfile.pre, hatchbox/Caddyfile.post | `[{"at": "hatchbox/Caddyfile.pre:80", "has": "rewrite @use_cached_file"}]` |  |  |  |  |  |  |  |
| Bot gate | gateway |  | Server scripts |  | The Anubis rules that challenge unknown clients of the search. | hatchbox/lobsters.botPolicies.yaml | `[{"at": "hatchbox/root-deploy:36", "has": "TecharoHQ/anubis"}]` |  |  |  |  |  |  |  |
| Mastodon poster | lavoro a orario |  | Server scripts |  | Posts new stories on the Mastodon account of the site. | script/lobsters-cron, script/mastodon_post.rb | `[{"at": "script/lobsters-cron:21", "has": "script/mastodon_post.rb"}]` |  |  |  |  |  |  |  |
| Page cache expiry | lavoro a orario |  | Server scripts |  | Deletes the cached pages older than three minutes, except the story pages. | script/expire_page_cache | `[{"at": "script/expire_page_cache:4", "has": "public/cache/"}]` |  |  |  |  |  |  |  |
| Deploy hooks | funzionalità |  | Server scripts |  | What Hatchbox runs before a release is built and after it is deployed. | .hatchbox/pre-build, .hatchbox/post-deploy | `[{"at": ".hatchbox/post-deploy:12", "has": "RefillStoryPageCacheJob"}]` |  |  |  |  |  |  |  |
| Root deploy | funzionalità |  | Server scripts |  | Provisions the system services of the server after each deploy, as root. | hatchbox/root-deploy, hatchbox/root-deploy.path, hatchbox/root-deploy.service | `[{"at": "hatchbox/root-deploy.path:5", "has": "PathModified"}]` |  |  |  |  |  |  |  |
| ASN ban | funzionalità |  | Server scripts |  | Writes firewall rules for every prefix an autonomous system announces. | script/ban-asn | `[{"at": "script/ban-asn:41", "has": "def announced"}]` |  |  |  |  |  |  |  |
| Firewall rules | filesystem |  | Server scripts |  | The iptables rules that ban addresses; a sample stands in for them in development. | fixtures/iptables | `[{"at": "script/ban-asn:17", "has": "/etc/iptables"}]` |  |  |  |  |  |  |  |
| Primary database | database |  | Lobsters | SQLite | The site's data. | db/schema.rb, db/seeds.rb, db/migrate, db/old_migrations, config/database.yml.sample | `[{"at": "config/database.yml.sample:43", "has": "storage/primary.sqlite3"}]` |  |  |  |  |  |  |  |
| Cache database | database |  | Lobsters | SQLite | The application cache of Solid Cache. | db/cache_schema.rb, config/cache.yml | `[{"at": "config/environments/production.rb:82", "has": "solid_cache_store"}]` |  |  |  |  |  |  |  |
| Queue database | database |  | Lobsters | SQLite | The jobs of Solid Queue. | db/queue_schema.rb | `[{"at": "config/environments/production.rb:85", "has": "writing: :queue"}]` |  |  |  |  |  |  |  |
| Rate limit database | database |  | Lobsters | SQLite | The request counters of the rate limiter. | db/rack_attack_schema.rb | `[{"at": "config/initializers/rack_attack.rb:81", "has": "rack_attack"}]` |  |  |  |  |  |  |  |
| Cache entry | entità |  | Cache database | Cache database | One cached value. | store:cache/solid_cache_entries, db/cache_schema.rb | `[{"at": "db/cache_schema.rb:14", "has": "solid_cache_entries"}]` |  |  |  |  |  |  |  |
| Job | entità |  | Queue database | Queue database | One queued job with its executions. | store:queue/solid_queue_jobs, db/queue_schema.rb | `[{"at": "db/queue_schema.rb:41", "has": "solid_queue_jobs"}]` |  |  |  |  |  |  |  |
| Request counter | entità |  | Rate limit database | Rate limit database | The requests of one address in one period. | store:rack_attack/solid_cache_entries, db/rack_attack_schema.rb | `[{"at": "db/rack_attack_schema.rb:14", "has": "solid_cache_entries"}]` |  |  |  |  |  |  |  |
| Story | entità |  | Primary database | Primary database | A submitted link or text, with its tags. | app/models/story.rb, app/models/tagging.rb, store:primary/stories, store:primary/taggings | `[{"at": "db/schema.rb:392", "has": "\"stories\""}]` |  |  |  |  |  |  |  |
| Story text | entità |  | Primary database | Primary database | The extracted text of a linked page, for search. | app/models/story_text.rb, store:primary/story_texts | `[{"at": "db/schema.rb:436", "has": "\"story_texts\""}]` |  |  |  |  |  |  |  |
| Search index | entità |  | Primary database | Primary database | The full-text indexes of comments and story texts. | app/models/full_text_search.rb, store:primary/comments_fts, store:primary/story_texts_fts | `[{"at": "db/schema.rb:626", "has": "comments_fts"}]` |  |  |  |  |  |  |  |
| Comment | entità |  | Primary database | Primary database | A comment in a story's threads. | app/models/comment.rb, store:primary/comments | `[{"at": "db/schema.rb:66", "has": "\"comments\""}]` |  |  |  |  |  |  |  |
| Vote | entità |  | Primary database | Primary database | An upvote or a flag of one member on a story or a comment. | app/models/vote.rb, store:primary/votes | `[{"at": "db/schema.rb:545", "has": "\"votes\""}]` |  |  |  |  |  |  |  |
| User | entità |  | Primary database | Primary database | A member's account. | app/models/user.rb, app/models/inactive_user.rb, store:primary/users | `[{"at": "db/schema.rb:504", "has": "\"users\""}]` |  |  |  |  |  |  |  |
| Username | entità |  | Primary database | Primary database | The names an account has had. | app/models/username.rb, store:primary/usernames | `[{"at": "db/schema.rb:496", "has": "\"usernames\""}]` |  |  |  |  |  |  |  |
| Invitation | entità |  | Primary database | Primary database | An invitation a member sent. | app/models/invitation.rb, store:primary/invitations | `[{"at": "db/schema.rb:190", "has": "\"invitations\""}]` |  |  |  |  |  |  |  |
| Invitation request | entità |  | Primary database | Primary database | A stranger's request for an invitation. | app/models/invitation_request.rb, store:primary/invitation_requests | `[{"at": "db/schema.rb:177", "has": "\"invitation_requests\""}]` |  |  |  |  |  |  |  |
| Category | entità |  | Primary database | Primary database | A group of tags. | app/models/category.rb, store:primary/categories | `[{"at": "db/schema.rb:51", "has": "\"categories\""}]` |  |  |  |  |  |  |  |
| Tag | entità |  | Primary database | Primary database | A topic of stories. | app/models/tag.rb, store:primary/tags | `[{"at": "db/schema.rb:478", "has": "\"tags\""}]` |  |  |  |  |  |  |  |
| Tag filter | entità |  | Primary database | Primary database | A tag one member hides. | app/models/tag_filter.rb, store:primary/tag_filters | `[{"at": "db/schema.rb:462", "has": "\"tag_filters\""}]` |  |  |  |  |  |  |  |
| Domain | entità |  | Primary database | Primary database | The site a story links to, possibly banned. | app/models/domain.rb, store:primary/domains | `[{"at": "db/schema.rb:100", "has": "\"domains\""}]` |  |  |  |  |  |  |  |
| Origin | entità |  | Primary database | Primary database | An author or project on a shared domain, possibly banned. | app/models/origin.rb, store:primary/origins | `[{"at": "db/schema.rb:355", "has": "\"origins\""}]` |  |  |  |  |  |  |  |
| Link | entità |  | Primary database | Primary database | An address found in a story or a comment. | app/models/link.rb, store:primary/links | `[{"at": "db/schema.rb:211", "has": "\"links\""}]` |  |  |  |  |  |  |  |
| Hidden story | entità |  | Primary database | Primary database | A story one member hides. | app/models/hidden_story.rb, store:primary/hidden_stories | `[{"at": "db/schema.rb:144", "has": "\"hidden_stories\""}]` |  |  |  |  |  |  |  |
| Saved story | entità |  | Primary database | Primary database | A story one member saved. | app/models/saved_story.rb, store:primary/saved_stories | `[{"at": "db/schema.rb:381", "has": "\"saved_stories\""}]` |  |  |  |  |  |  |  |
| Read ribbon | entità |  | Primary database | Primary database | When a member last read a story's comments. | app/models/read_ribbon.rb, store:primary/read_ribbons | `[{"at": "db/schema.rb:371", "has": "\"read_ribbons\""}]` |  |  |  |  |  |  |  |
| Suggestion | entità |  | Primary database | Primary database | A title or a tag a member suggested for a story. | app/models/suggested_title.rb, app/models/suggested_tagging.rb, store:primary/suggested_titles, store:primary/suggested_taggings | `[{"at": "db/schema.rb:454", "has": "\"suggested_titles\""}]` |  |  |  |  |  |  |  |
| Notification | entità |  | Primary database | Primary database | An entry of a member's inbox. | app/models/notification.rb, store:primary/notifications | `[{"at": "db/schema.rb:342", "has": "\"notifications\""}]` |  |  |  |  |  |  |  |
| Message | entità |  | Primary database | Primary database | A private message. | app/models/message.rb, store:primary/messages | `[{"at": "db/schema.rb:236", "has": "\"messages\""}]` |  |  |  |  |  |  |  |
| Mod mail | entità |  | Primary database | Primary database | A conversation with moderators: messages, recipients and references. | app/models/mod_mail.rb, app/models/mod_mail_message.rb, app/models/mod_mail_recipient.rb, app/models/mod_mail_reference.rb, store:primary/mod_mails, store:primary/mod_mail_messages | `[{"at": "db/schema.rb:293", "has": "\"mod_mails\""}]` |  |  |  |  |  |  |  |
| Hat | entità |  | Primary database | Primary database | A hat a member may wear. | app/models/hat.rb, store:primary/hats | `[{"at": "db/schema.rb:128", "has": "\"hats\""}]` |  |  |  |  |  |  |  |
| Hat request | entità |  | Primary database | Primary database | A request for a hat. | app/models/hat_request.rb, store:primary/hat_requests | `[{"at": "db/schema.rb:116", "has": "\"hat_requests\""}]` |  |  |  |  |  |  |  |
| Moderation | entità |  | Primary database | Primary database | An entry of the moderation log. | app/models/moderation.rb, store:primary/moderations | `[{"at": "db/schema.rb:315", "has": "\"moderations\""}]` |  |  |  |  |  |  |  |
| Mod note | entità |  | Primary database | Primary database | A moderators' note on a member. | app/models/mod_note.rb, store:primary/mod_notes | `[{"at": "db/schema.rb:302", "has": "\"mod_notes\""}]` |  |  |  |  |  |  |  |
| Mod activity entry | entità |  | Primary database | Primary database | One line of the moderators' activity page. | app/models/mod_activity.rb, store:primary/mod_activities | `[{"at": "db/schema.rb:254", "has": "\"mod_activities\""}]` |  |  |  |  |  |  |  |
| Hotspot score | entità |  | Primary database | Primary database | The terms and the score that mark a comment as heated. | app/models/hotspot_doc.rb, app/models/hotspot_term.rb, app/models/hotspot_term_count.rb, store:primary/hotspot_docs, store:primary/hotspot_terms, store:primary/hotspot_term_counts | `[{"at": "db/schema.rb:154", "has": "\"hotspot_docs\""}]` |  |  |  |  |  |  |  |
| Comment average | entità |  | Primary database | Primary database | The average comment score of a day. | app/models/comment_stat.rb, store:primary/comment_stats | `[{"at": "db/schema.rb:60", "has": "\"comment_stats\""}]` |  |  |  |  |  |  |  |
| Counter | entità |  | Primary database | Primary database | A named number: posts per member, traffic intensity, the last thread. | app/models/keystore.rb, store:primary/keystores | `[{"at": "db/schema.rb:205", "has": "\"keystores\""}]` |  |  |  |  |  |  |  |
| Mastodon app | entità |  | Primary database | Primary database | The registration of the site on one Mastodon instance. | app/models/mastodon_app.rb, store:primary/mastodon_apps | `[{"at": "db/schema.rb:227", "has": "\"mastodon_apps\""}]` |  |  |  |  |  |  |  |
| Inbound email | entità |  | Primary database | Primary database | A received e-mail and the record of its raw file. | store:primary/action_mailbox_inbound_emails, store:primary/active_storage_blobs, db/schema.rb | `[{"at": "db/schema.rb:14", "has": "action_mailbox_inbound_emails"}]` |  |  |  |  |  |  |  |
| Continuous integration | funzionalità |  | Lobsters | Github Actions | The checks of each change: specs, linters, security, database consistency and the Ruby version. | .github/workflows/check.yml, .github/workflows/check-docker-ruby-version.yml, .github/workflows/stale.yml, script/check_dockerfile_ruby_version.sh, spec, test | `[{"at": ".github/workflows/check.yml:49", "has": "bundle exec rspec"}]` |  |  |  |  |  |  |  |
| Development environment | funzionalità |  | Lobsters |  | What sets up and starts the site on a contributor's machine, with fake data. | bin/setup, bin/dev, Procfile.dev, Dockerfile.dev, docker-compose.yaml, .devcontainer/devcontainer.json, lib/tasks | `[{"at": "bin/dev:13", "has": "foreman start"}]` |  |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who reads the site without a login. |  | `[{"at": "app/views/layouts/application.html.erb:105", "has": "'Login'"}]` |  | app/controllers/application_controller.rb:16 |  |  |  |  |  |
| Member | attore | external |  |  | A person with an account. |  | `[{"at": "app/controllers/concerns/authenticatable.rb:39", "has": "require_logged_in_user"}]` |  | app/controllers/concerns/authenticatable.rb:39 |  |  |  |  |  |
| Moderator | attore | external |  |  | A member who moderates. |  | `[{"at": "app/controllers/mod/mod_controller.rb:4", "has": "require_logged_in_moderator"}]` |  | app/controllers/mod/mod_controller.rb:4 |  |  |  |  |  |
| Administrator | attore | external |  |  | A moderator who also manages accounts, tags and categories. |  | `[{"at": "app/controllers/users_controller.rb:3", "has": "require_logged_in_admin"}]` |  | app/controllers/users_controller.rb:3 |  |  |  |  |  |
| Server operator | attore | external |  |  | The person who runs the server. |  | `[{"at": "script/ban-asn:16", "has": "Usage:"}]` |  | script/ban-asn:16 |  |  |  |  |  |
| Contributor | attore | external |  |  | A developer who proposes changes. |  | `[{"at": ".github/workflows/check.yml:8", "has": "pull_request"}]` |  | .github/workflows/check.yml:8 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the site. |  | `[{"at": "app/views/layouts/application.html.erb:12", "has": "viewport"}]` |  | app/views/layouts/application.html.erb:12 |  |  |  |  |  |
| SQLite | database | external |  |  | The engine of the four databases. |  | `[{"at": "config/database.yml.sample:3", "has": "adapter: sqlite3"}]` |  | config/database.yml.sample:3 | sqlite | provider | database engine | embedded library on local files |  |
| GitHub | servizio o API | external |  |  | Links members' accounts, serves avatars and the disposable e-mail list. |  | `[{"at": "extras/github.rb:13", "has": "github.com/login/oauth/access_token"}]` |  | extras/github.rb:13, app/jobs/fetch_email_blocklist_job.rb:7 | github | piattaforma di integrazione | linked account, avatars and source of lists | OAuth and API calls |  |
| Mastodon | servizio o API | external |  |  | The instances of the members and the one of the site's account. |  | `[{"at": "extras/mastodon.rb:111", "has": "/api/v1/statuses"}]` |  | extras/mastodon.rb:111, app/models/mastodon_app.rb:10 |  | piattaforma di integrazione | linked account and destination of new stories | OAuth and API calls |  |
| Pushover | servizio o API | external |  |  | Sends push notifications to members. |  | `[{"at": "extras/pushover.rb:19", "has": "api.pushover.net"}]` |  | extras/pushover.rb:19 | pushover | provider | push notifications | API calls and a subscription page |  |
| Diffbot | servizio o API | external |  |  | Extracts the text of a story's page for the search index. |  | `[{"at": "extras/diff_bot.rb:4", "has": "diffbot.com"}]` |  | extras/diff_bot.rb:4 |  | provider | text extraction of linked pages | API calls |  |
| Internet Archive | servizio o API | external |  |  | Keeps copies of the linked pages. |  | `[{"at": "app/models/story.rb:537", "has": "web.archive.org"}]` |  | app/models/story.rb:537 | internet-archive | piattaforma di integrazione | archived copies of linked pages | links and page requests |  |
| Gravatar | servizio o API | external |  |  | Gives the avatar of an e-mail address. |  | `[{"at": "app/models/user.rb:393", "has": "gravatar.com"}]` |  | app/models/user.rb:393 | gravatar | provider | avatar images | image requests |  |
| Telebugs | servizio o API | external |  |  | Receives the site's exceptions and messages. |  | `[{"at": "config/initializers/telebugs.rb:22", "has": "telebugs.dsn"}]` |  | config/initializers/telebugs.rb:22 |  | provider | error reports | Sentry protocol through the sentry-rails gem |  |
| SMTP | servizio o API | external |  |  | The mail server that takes the outgoing e-mails. |  | `[{"at": "config/initializers/email.rb:3", "has": "SMTP_HOST"}]` |  | config/initializers/email.rb:3, hatchbox/main.cf:74 |  | provider | outgoing e-mail | mail protocol |  |
| IANA | servizio o API | external |  |  | Publishes the list of top-level domains. |  | `[{"at": "app/jobs/fetch_iana_tlds_job.rb:6", "has": "data.iana.org"}]` |  | app/jobs/fetch_iana_tlds_job.rb:6 |  | provider | list of top-level domains | file download |  |
| Linked site | servizio o API | external |  |  | Any site a story links to. |  | `[{"at": "app/jobs/send_webmention_job.rb:71", "has": "story.url"}]` |  | app/models/story.rb:1388, app/jobs/send_webmention_job.rb:55 |  | piattaforma di integrazione | pages that stories link to | page requests and webmentions |  |
| Email correspondent | servizio o API | external |  |  | The outside mail server that delivers a member's reply. |  | `[{"at": "hatchbox/transport:1", "has": "lobsters-ingress"}]` |  | hatchbox/transport:1 |  | piattaforma di integrazione | source of replies by e-mail | mail protocol |  |
| RIPEstat | servizio o API | external |  |  | Gives the prefixes an autonomous system announces. |  | `[{"at": "script/ban-asn:42", "has": "stat.ripe.net"}]` |  | script/ban-asn:42 |  | provider | announced network prefixes | API calls |  |
| Hatchbox | servizio o API | external |  |  | The paid service that deploys the site on its server. |  | `[{"at": "config/puma.rb:26", "has": "Hatchbox"}]` |  | .hatchbox/post-deploy:14, config/puma.rb:26 |  | provider | deployment of the server | deploy hooks and process supervision |  |
| Github Actions | servizio o API | external |  |  | Runs the checks of each change. |  | `[{"at": ".github/workflows/check.yml:20", "has": "ubuntu-latest"}]` |  | .github/workflows/check.yml:20 | github.actions | provider | continuous integration | workflows on push and pull request |  |
| Backup repository | servizio o API | unseen |  |  | Where restic sends the backups. |  | `[{"at": "app/jobs/restic_job.rb:14", "has": "restic backup"}]` |  |  |  |  |  |  | named by shared/etc/restic-env on the production server |

## 4. Flows

### Login with password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Browser, Login, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login button |

**Effects**

| node | what |
| --- | --- |
| Session | the member is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Browser | credentials | usa | app/views/login/index.html.erb:16 | Login |
| 2 | Browser | Login | credentials | chiama | app/views/login/index.html.erb:8 | login_path |
| 3 | User | Login | account by e-mail or username | legge | app/controllers/login_controller.rb:39 | User.where(username |
| 4 | Login | Session | session token | scrive | app/controllers/login_controller.rb:80 | session[:u] |

### Two-factor login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Login, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | two-factor form |

**Effects**

| node | what |
| --- | --- |
| Session | the member is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | time-based code | legge | app/controllers/login_controller.rb:211 | authenticate_totp |
| 2 | Login | Session | session token | scrive | app/controllers/login_controller.rb:212 | session[:u] |

### Banned login notice

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Login, Mod note, Mod activity entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | login of a banned account |

**Effects**

| node | what |
| --- | --- |
| Mod activity entry | moderators see the attempt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login | Mod note | attempt of a banned account | scrive | app/controllers/login_controller.rb:105 | tattle_on_banned_login |
| 2 | Mod note | Mod activity entry | note | scrive | app/models/mod_note.rb:20 | ModActivity.create_for! |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Login, User, Mailers, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | reset password form |

**Effects**

| node | what |
| --- | --- |
| SMTP | the reset link is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | account by e-mail or username | legge | app/controllers/login_controller.rb:124 | User.where |
| 2 | Login | User | reset token | scrive | app/controllers/login_controller.rb:144 | initiate_password_reset_for_ip |
| 3 | User | Mailers | reset link | attiva | app/models/user.rb:486 | password_reset_link |
| 4 | Mailers | SMTP | reset e-mail | trasferisce | config/initializers/email.rb:3 | SMTP_HOST |

### New password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Login, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login | GET /login/set_new_password |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login | account of the reset token | legge | app/controllers/login_controller.rb:159 | User.where |
| 2 | Login | User | password | scrive | app/controllers/login_controller.rb:175 | @reset_user.save |
| 3 | Login | Session | session token | scrive | app/controllers/login_controller.rb:187 | session[:u] |

### Signup by invitation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signup, Invitation, User, Username, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signup | Signup button |

**Effects**

| node | what |
| --- | --- |
| User | an account exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Invitation | Signup | unused invitation | legge | app/controllers/signup_controller.rb:48 | Invitation.unused |
| 2 | Signup | User | new account | scrive | app/controllers/signup_controller.rb:62 | @new_user.save |
| 3 | User | Username | first username | scrive | app/models/user.rb:172 | Username.create! |
| 4 | Signup | Invitation | use of the invitation | scrive | app/controllers/signup_controller.rb:63 | @invitation&.update! |
| 5 | Signup | Session | session token | scrive | app/controllers/signup_controller.rb:64 | session[:u] |

### Invitation by e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member, Settings, Requested Invitations, Invitation, Mailers, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Send Invitation button |

**Effects**

| node | what |
| --- | --- |
| SMTP | the invitation is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Settings | e-mail address and note | usa | app/views/users/_invitationform.html.erb:28 | Send Invitation |
| 2 | Settings | Requested Invitations | e-mail address and note | chiama | app/views/users/_invitationform.html.erb:15 | invitations_path |
| 3 | Requested Invitations | Invitation | invitation | scrive | app/controllers/invitations_controller.rb:54 | i.save! |
| 4 | Invitation | Mailers | invitation | attiva | app/models/invitation.rb:31 | InvitationMailer |
| 5 | Mailers | SMTP | invitation e-mail | trasferisce | app/mailers/invitation_mailer.rb:5 | mail( |

### Two-factor enrolment

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Settings, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Enroll link |

**Effects**

| node | what |
| --- | --- |
| User | two-factor authentication is on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Session | new secret | scrive | app/controllers/settings_controller.rb:99 | session[:totp_secret] |
| 2 | Settings | User | confirmed secret | scrive | app/controllers/settings_controller.rb:137 | @user.save! |
| 3 | Settings | Session | session token | scrive | app/controllers/settings_controller.rb:139 | session[:u] |

### Story list reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Browser, Story lists, Story, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Story lists | GET / |

**Effects**

| node | what |
| --- | --- |
| Browser | the stories are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Browser | page request | usa | app/views/layouts/application.html.erb:75 | href="/" |
| 2 | Browser | Story lists | page request | chiama | config/routes.rb:5 | home#index |
| 3 | Story | Story lists | page of stories | legge | app/controllers/home_controller.rb:39 | Story.hottest |
| 4 | Story lists | Cache entry | page of stories | scrive | app/controllers/home_controller.rb:374 | Rails.cache.fetch |

### Story reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Browser, Story page, Story, Comment, Vote, Read ribbon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Story page | GET /s/:id/(:title) |

**Effects**

| node | what |
| --- | --- |
| Browser | the story and its threads are shown |
| Read ribbon | the reading is marked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Browser | page request | usa | app/views/stories/_listdetail.html.erb:117 | Routes.title_path |
| 2 | Browser | Story page | page request | chiama | config/routes.rb:152 | stories#show |
| 3 | Story | Story page | story | legge | app/controllers/stories_controller.rb:513 | Story.where |
| 4 | Comment | Story page | threads | legge | app/controllers/stories_controller.rb:192 | Comment.story_threads |
| 5 | Vote | Story page | the member's vote | legge | app/controllers/stories_controller.rb:495 | Vote.find_by |
| 6 | Story page | Read ribbon | time of the reading | scrive | app/controllers/stories_controller.rb:516 | @ribbon.bump |

### Story submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Submit Story, Story, Vote, Counter, Link, Story cards, Webmentions, Page caching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | Submit button |

**Effects**

| node | what |
| --- | --- |
| Story | the story is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Submit Story | address, title, text and tags | usa | app/views/stories/new.html.erb:10 | Submit |
| 2 | Submit Story | Story | story | scrive | app/controllers/stories_controller.rb:37 | @story.save |
| 3 | Story | Vote | first upvote | scrive | app/models/story.rb:906 | vote_thusly_on_story_or_comment_for_user_because |
| 4 | Story | Counter | stories of the member | scrive | app/models/story.rb:885 | stories_submitted |
| 5 | Story | Link | links of the story | scrive | app/models/story.rb:1167 | recreate_from_story! |
| 6 | Submit Story | Webmentions | story | attiva | app/controllers/stories_controller.rb:41 | SendWebmentionJob |
| 7 | Submit Story | Story cards | story | attiva | app/controllers/stories_controller.rb:44 | CreateStoryCardJob |
| 8 | Submit Story | Page caching | path of the story | attiva | app/controllers/application_controller.rb:134 | CachePageJob |

### Title fetch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Submit Story, Story actions, Story, Link fetcher, Linked site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | Fetch Title button |

**Effects**

| node | what |
| --- | --- |
| Submit Story | the title and the canonical address are filled in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Submit Story | address | usa | app/javascript/user.js:740 | story_fetch_title |
| 2 | Submit Story | Story actions | address | chiama | app/javascript/user.js:264 | /stories/fetch_url_attributes |
| 3 | Story actions | Story | address | chiama | app/controllers/stories_controller.rb:89 | fetched_attributes |
| 4 | Story | Link fetcher | address | chiama | app/models/story.rb:1388 | try_fetch |
| 5 | Link fetcher | Linked site | page request | chiama | extras/sponge.rb:233 | host.get |

### Duplicate address check

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Submit Story, Story actions, Story, Link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | leaving the address field |

**Effects**

| node | what |
| --- | --- |
| Submit Story | earlier stories are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit Story | Story actions | address | chiama | app/javascript/user.js:195 | /stories/check_url_dupe |
| 2 | Story | Story actions | recent stories with the address | legge | app/controllers/stories_controller.rb:424 | check_already_posted_recently? |
| 3 | Link | Story actions | comments that link to the address | legge | app/controllers/stories_controller.rb:427 | recently_linked_from_comments |

### New submitter discussion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Submit Story, Story, Mod mail, ModMail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | Submit button of a new member |

**Effects**

| node | what |
| --- | --- |
| Mod mail | the member and the inviter share a conversation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit Story | Story | story of a new member | chiama | app/controllers/stories_controller.rb:32 | @story.valid? |
| 2 | Story | Mod mail | conversation with the inviter | scrive | app/models/story.rb:363 | create_inviter_discussion! |
| 3 | Submit Story | ModMail | conversation | attiva | app/controllers/stories_controller.rb:51 | mod_mail_path |

### Story edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Submit Story, Story, Comment redirect cache, Story cards, Page caching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | edit form |

**Effects**

| node | what |
| --- | --- |
| Story | the story is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit Story | Story | changed story | scrive | app/controllers/stories_controller.rb:233 | @story.save |
| 2 | Story | Comment redirect cache | redirects to drop | scrive | app/models/story.rb:345 | CommentRedirectCache.delete |
| 3 | Submit Story | Story cards | story with a new address | attiva | app/controllers/stories_controller.rb:235 | CreateStoryCardJob |
| 4 | Submit Story | Page caching | path of the story | attiva | app/controllers/stories_controller.rb:20 | refill_story_page_cache |

### Story deletion by its author

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Submit Story, Story, Counter, Account linking, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | Delete button |

**Effects**

| node | what |
| --- | --- |
| Story | the story is hidden |
| Mastodon | its post is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit Story | Story | deleted mark | scrive | app/controllers/stories_controller.rb:67 | @story.save |
| 2 | Submit Story | Counter | deleted stories of the member | scrive | app/controllers/stories_controller.rb:68 | Keystore.increment_value_for |
| 3 | Submit Story | Account linking | story | chiama | app/controllers/stories_controller.rb:69 | Mastodon.delete_post |
| 4 | Account linking | Mastodon | post to delete | chiama | extras/mastodon.rb:40 | /api/v1/statuses/ |

### Story suggestion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Suggest Story Changes, Story, Suggestion, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Suggest Story Changes | suggestion form |

**Effects**

| node | what |
| --- | --- |
| Suggestion | the suggestion is kept, and applied at the quorum |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Suggest Story Changes | title and tags | usa | app/views/suggestions/new.html.erb:3 | story_suggestions_path |
| 2 | Suggest Story Changes | Story | suggested title | chiama | app/controllers/suggestions_controller.rb:44 | save_suggested_title_for_user! |
| 3 | Story | Suggestion | suggested title | scrive | app/models/story.rb:980 | st.save! |
| 4 | Story | Moderation | change that reached the quorum | scrive | app/models/story.rb:847 | Moderation.new |

### Story voting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Story lists, Story actions, Vote, Story, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story lists | upvote arrow |

**Effects**

| node | what |
| --- | --- |
| Story | the score changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Story lists | upvote | usa | app/javascript/user.js:744 | a.upvoter |
| 2 | Story lists | Story actions | upvote | chiama | app/javascript/user.js:571 | /stories/ |
| 3 | Story actions | Vote | vote | scrive | app/controllers/stories_controller.rb:265 | Vote.vote_thusly_on_story_or_comment_for_user_because |
| 4 | Vote | User | karma of the author | scrive | app/models/vote.rb:161 | User.update_counters |
| 5 | Vote | Story | score | scrive | app/models/vote.rb:163 | update_score_and_recalculate! |

### Story flag

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Story lists, Story actions, Vote, Hidden story |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story lists | flag menu of a story |

**Effects**

| node | what |
| --- | --- |
| Vote | the flag is counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story lists | Story actions | flag and reason | chiama | app/javascript/user.js:732 | flag_dropdown |
| 2 | Story actions | Vote | flag and reason | scrive | app/controllers/stories_controller.rb:285 | Vote.vote_thusly_on_story_or_comment_for_user_because |
| 3 | Story actions | Hidden story | story | scrive | app/controllers/stories_controller.rb:288 | HiddenStory.hide_story_for_user |

### Story hiding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Story lists, Story actions, Hidden story, Read ribbon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story lists | hide button |

**Effects**

| node | what |
| --- | --- |
| Hidden story | the story leaves the member's lists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story lists | Story actions | story | chiama | app/views/stories/_hide.html.erb:3 | story_hide_path |
| 2 | Story actions | Hidden story | story | scrive | app/controllers/stories_controller.rb:314 | HiddenStory.hide_story_for_user |
| 3 | Hidden story | Read ribbon | end of the following | scrive | app/models/hidden_story.rb:14 | ReadRibbon.hide_replies_for |

### Story saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Story lists, Story actions, Saved story |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story lists | save button |

**Effects**

| node | what |
| --- | --- |
| Saved story | the story is in the saved list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story lists | Story actions | story | chiama | app/views/stories/_save.html.erb:3 | story_save_path |
| 2 | Story actions | Saved story | story | scrive | app/controllers/stories_controller.rb:377 | SavedStory.save_story_for_user |

### Saved list reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Saved, Story |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Saved | GET /saved |

**Effects**

| node | what |
| --- | --- |
| Saved | the saved stories are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Saved | page request | usa | app/views/layouts/application.html.erb:102 | saved_path |
| 2 | Story | Saved | saved stories | legge | app/controllers/home_controller.rb:152 | Story.saved |

### Comment posting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Story page, Comment actions, Comment, Counter, Link, Search index, Comment notifications, Hotspot indexing, Page caching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story page | Post button |

**Effects**

| node | what |
| --- | --- |
| Comment | the comment is in the thread |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Story page | text of the comment | usa | app/views/comments/_commentbox.html.erb:37 | comment-post |
| 2 | Story page | Comment actions | text of the comment | chiama | app/javascript/user.js:911 | .comment_form_container form |
| 3 | Comment actions | Comment | comment | scrive | app/controllers/comments_controller.rb:52 | @comment.save |
| 4 | Comment | Counter | comments of the member | scrive | app/models/comment.rb:480 | comments_posted |
| 5 | Comment | Link | links of the comment | scrive | app/models/comment.rb:543 | recreate_from_comment! |
| 6 | Comment | Search index | text of the comment | scrive | app/models/full_text_search.rb:15 | INSERT INTO |
| 7 | Comment actions | Comment notifications | comment | attiva | app/controllers/comments_controller.rb:58 | NotifyCommentJob |
| 8 | Comment | Hotspot indexing | comment | attiva | app/models/comment.rb:547 | HotspotIndexJob |
| 9 | Comment actions | Page caching | path of the story | attiva | app/controllers/comments_controller.rb:12 | refill_story_page_cache |

### Comment by e-mail

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Email correspondent, Mail server, Mail ingress, Website, User, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mail ingress | an e-mail to the lobsters- address |

**Effects**

| node | what |
| --- | --- |
| Comment | the reply is a comment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email correspondent | Mail server | e-mail reply | trasferisce | hatchbox/transport:1 | lobste.rs |
| 2 | Mail server | Mail ingress | e-mail | attiva | hatchbox/master.cf:128 | script/lobsters-ingress |
| 3 | Mail ingress | Website | e-mail | chiama | script/lobsters-ingress:14 | /rails/action_mailbox/relay/inbound_emails |
| 4 | Website | Mail ingress | received e-mail | attiva | app/mailboxes/application_mailbox.rb:3 | => :inbox |
| 5 | User | Mail ingress | account of the list address | legge | app/mailboxes/inbox_mailbox.rb:83 | mailing_list_token |
| 6 | Mail ingress | Comment | comment | scrive | app/mailboxes/inbox_mailbox.rb:14 | c.save! |

### Comment edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Story page, Comment actions, Comment, Comment notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story page | edit link of a comment |

**Effects**

| node | what |
| --- | --- |
| Comment | the text is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story page | Comment actions | comment to edit | chiama | app/javascript/user.js:941 | /edit |
| 2 | Comment actions | Comment | changed text | scrive | app/controllers/comments_controller.rb:210 | @comment.save |
| 3 | Comment actions | Comment notifications | comment | attiva | app/controllers/comments_controller.rb:219 | NotifyCommentJob |

### Comment voting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Story page, Comment actions, Vote, Comment, Hotspot indexing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story page | upvote arrow or flag menu of a comment |

**Effects**

| node | what |
| --- | --- |
| Comment | the score changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story page | Comment actions | upvote or flag | chiama | app/javascript/user.js:641 | /comments/ |
| 2 | Comment actions | Vote | vote | scrive | app/controllers/comments_controller.rb:258 | Vote.vote_thusly_on_story_or_comment_for_user_because |
| 3 | Vote | Comment | score | scrive | app/models/vote.rb:163 | update_score_and_recalculate! |
| 4 | Comment | Hotspot indexing | flagged comment | attiva | app/models/comment.rb:401 | HotspotIndexJob |

### Comment short link

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Reverse proxy, Comment actions, Story, Comment redirect cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Comment actions | GET /c/:id |

**Effects**

| node | what |
| --- | --- |
| Comment redirect cache | the next request is answered by the proxy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Comment redirect cache | Reverse proxy | address of the comment | legge | hatchbox/Caddyfile.pre:130 | comment_redirects |
| 2 | Story | Comment actions | story of the comment | legge | app/controllers/comments_controller.rb:98 | Story.joins |
| 3 | Comment actions | Comment redirect cache | address of the comment | scrive | app/controllers/comments_controller.rb:105 | CommentRedirectCache.write |

### Full-text search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Search, Search index, Story, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search | search form |

**Effects**

| node | what |
| --- | --- |
| Search | the results are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Search | query | usa | app/views/search/index.html.erb:2 | '/search' |
| 2 | Story | Search | query | legge | app/models/search.rb:226 | Story.base |
| 3 | Comment | Search | query | legge | app/models/search.rb:121 | Comment.accessible_to_user |
| 4 | Search index | Story | matching stories | legge | app/models/story.rb:222 | story_texts_fts match |
| 5 | Search index | Comment | matching comments | legge | app/models/comment.rb:104 | comments_fts match |

### Tag filter change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Member, Filtered Tags, Tag, Tag filter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Filtered Tags | filter form |

**Effects**

| node | what |
| --- | --- |
| Tag filter | the tags are hidden from the lists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Filtered Tags | tags to hide | usa | app/views/filters/index.html.erb:21 | '/filters' |
| 2 | Tag | Filtered Tags | active tags | legge | app/controllers/filters_controller.rb:23 | Tag.active |
| 3 | Filtered Tags | Tag filter | tags to hide | scrive | app/controllers/filters_controller.rb:27 | tag_filter_tags |

### Visitor tag filter

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Filtered Tags, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Filtered Tags | filter form without a login |

**Effects**

| node | what |
| --- | --- |
| Browser | the tags are kept in a cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Filtered Tags | tags to hide | usa | app/views/filters/index.html.erb:21 | '/filters' |
| 2 | Filtered Tags | Browser | cookie with the tags | scrive | app/controllers/filters_controller.rb:29 | cookies.permanent |

### Settings change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Member, Settings, User, Username, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Save Account Settings button |

**Effects**

| node | what |
| --- | --- |
| User | the settings are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Settings | settings | usa | app/views/settings/index.html.erb:57 | Save Account Settings |
| 2 | Settings | User | settings | scrive | app/controllers/settings_controller.rb:48 | @edit_user.update |
| 3 | Settings | Username | new username | scrive | app/controllers/settings_controller.rb:50 | Username.rename! |
| 4 | Username | Moderation | change of the username | scrive | app/models/username.rb:12 | Moderation.create! |

### Account deactivation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Member, Settings, User, Moderation, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Yes, Deactivate My Account button |

**Effects**

| node | what |
| --- | --- |
| User | the account is deactivated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Settings | confirmation | usa | app/views/settings/index.html.erb:322 | Deactivate My Account |
| 2 | Settings | User | deletion | scrive | app/controllers/settings_controller.rb:22 | @user.delete! |
| 3 | Settings | Moderation | entry of the log | scrive | app/controllers/settings_controller.rb:25 | Moderation.create! |
| 4 | Settings | Session | end of the session | scrive | app/controllers/settings_controller.rb:30 | reset_session |

### Avatar display

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Browser, Avatars, User, Link fetcher, Gravatar, GitHub, Avatar folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Avatars | GET /avatars/:username_size.png |

**Effects**

| node | what |
| --- | --- |
| Avatar folder | the image is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Avatars | image request | chiama | config/routes.rb:178 | avatars#show |
| 2 | User | Avatars | account | legge | app/controllers/avatars_controller.rb:26 | User.where |
| 3 | Avatars | Link fetcher | address of the image | chiama | app/models/user.rb:402 | try_fetch |
| 4 | Link fetcher | Gravatar | image request | chiama | app/models/user.rb:393 | gravatar.com |
| 5 | Link fetcher | GitHub | image request | chiama | app/models/user.rb:397 | github.com |
| 6 | Avatars | Avatar folder | image | scrive | app/controllers/avatars_controller.rb:42 | File.rename |

### Avatar cache purge

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Settings, Avatars, Avatar folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Expire cache button |

**Effects**

| node | what |
| --- | --- |
| Avatar folder | the images are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Avatars | request | chiama | app/views/settings/index.html.erb:229 | /avatars/expire |
| 2 | Avatars | Avatar folder | images to delete | scrive | app/models/user.rb:386 | File.unlink |

### GitHub account link

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, Account linking, Link fetcher, GitHub, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Connect link of GitHub |

**Effects**

| node | what |
| --- | --- |
| User | the GitHub account is linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Account linking | request | chiama | app/views/settings/index.html.erb:263 | /settings/github_auth |
| 2 | Account linking | GitHub | authorisation request | chiama | app/controllers/settings_controller.rb:249 | Github.oauth_auth_url |
| 3 | GitHub | Account linking | authorisation code | chiama | app/controllers/settings_controller.rb:262 | token_and_user_from_code |
| 4 | Account linking | Link fetcher | authorisation code | chiama | extras/github.rb:12 | s.fetch |
| 5 | Link fetcher | GitHub | code and account request | chiama | extras/github.rb:24 | api.github.com/user |
| 6 | Account linking | User | GitHub username and token | scrive | app/controllers/settings_controller.rb:266 | @user.save! |

### GitHub account unlink

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, Account linking, GitHub, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Disconnect button of GitHub |

**Effects**

| node | what |
| --- | --- |
| User | the link is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Account linking | request | chiama | app/views/settings/index.html.erb:261 | /settings/github_disconnect |
| 2 | Account linking | GitHub | token to revoke | chiama | app/controllers/settings_controller.rb:276 | Github.revoke_token |
| 3 | Account linking | User | removal of the link | scrive | app/controllers/settings_controller.rb:281 | @user.save! |

### Mastodon account link

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, Account linking, Mastodon app, Mastodon, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Mastodon instance form |

**Effects**

| node | what |
| --- | --- |
| User | the Mastodon account is linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Account linking | name of the instance | chiama | app/views/settings/mastodon_authentication.html.erb:7 | /settings/mastodon_auth |
| 2 | Mastodon app | Account linking | registration on the instance | legge | app/controllers/settings_controller.rb:199 | MastodonApp.find_or_register |
| 3 | Account linking | Mastodon | registration request | chiama | app/models/mastodon_app.rb:24 | /api/v1/apps |
| 4 | Account linking | Mastodon | authorisation request | chiama | app/controllers/settings_controller.rb:202 | oauth_auth_url |
| 5 | Account linking | Mastodon | authorisation code | chiama | app/models/mastodon_app.rb:62 | /oauth/token |
| 6 | Account linking | User | Mastodon username, instance and token | scrive | app/controllers/settings_controller.rb:222 | @user.save! |

### Mastodon account unlink

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, Account linking, Mastodon, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Disconnect button of Mastodon |

**Effects**

| node | what |
| --- | --- |
| User | the link is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Account linking | request | chiama | app/views/settings/index.html.erb:275 | /settings/mastodon_disconnect |
| 2 | Account linking | Mastodon | token to revoke | chiama | app/models/mastodon_app.rb:112 | /oauth/revoke |
| 3 | Account linking | User | removal of the link | scrive | app/controllers/settings_controller.rb:241 | @user.save! |

### Pushover subscription

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, Account linking, Pushover, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Pushover button |

**Effects**

| node | what |
| --- | --- |
| User | push notifications are set up |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Account linking | request | chiama | app/views/settings/index.html.erb:247 | /settings/pushover_auth |
| 2 | Account linking | Pushover | subscription request | chiama | app/controllers/settings_controller.rb:161 | Pushover.subscription_url |
| 3 | Pushover | Account linking | key of the member | chiama | app/controllers/settings_controller.rb:162 | settings/pushover_callback |
| 4 | Account linking | User | key of the member | scrive | app/controllers/settings_controller.rb:184 | @user.save! |

### Webmention to the linked site

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Webmentions, Link fetcher, Linked site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Webmentions | a story submitted five minutes ago |

**Effects**

| node | what |
| --- | --- |
| Linked site | it knows that it was submitted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webmentions | Link fetcher | address of the story | chiama | app/jobs/send_webmention_job.rb:71 | try_fetch |
| 2 | Link fetcher | Linked site | page request | chiama | extras/sponge.rb:233 | host.get |
| 3 | Webmentions | Linked site | source and target addresses | chiama | app/jobs/send_webmention_job.rb:55 | try_fetch |

### Story card creation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Story cards, Story images, Link fetcher, Linked site, Story image folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Story cards | a submitted story |

**Effects**

| node | what |
| --- | --- |
| Story image folder | the card is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story cards | Story images | story | chiama | app/jobs/create_story_card_job.rb:6 | StoryImage.new |
| 2 | Story images | Link fetcher | address of the image | chiama | app/models/story_image.rb:119 | try_fetch |
| 3 | Link fetcher | Linked site | image request | chiama | extras/sponge.rb:233 | host.get |
| 4 | Story images | Story image folder | card image | scrive | app/models/story_image.rb:41 | File.rename |

### Story card display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Story images, Story, Story image folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Story images | GET /story_image/:short_id.png |

**Effects**

| node | what |
| --- | --- |
| Story images | the card or the logo is returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story | Story images | story | legge | app/controllers/story_image_controller.rb:4 | Story.where |
| 2 | Story image folder | Story images | card image | legge | app/controllers/story_image_controller.rb:9 | send_file |

### Story post on Mastodon

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Mastodon poster, Account linking, Story, Mastodon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Mastodon poster | the cron line of the README, every five minutes |

**Effects**

| node | what |
| --- | --- |
| Mastodon | the story is posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story | Mastodon poster | stories to post | legge | script/mastodon_post.rb:9 | Story.to_mastodon |
| 2 | Mastodon poster | Account linking | text of the post | chiama | script/mastodon_post.rb:50 | Mastodon.post |
| 3 | Account linking | Mastodon | text of the post | chiama | extras/mastodon.rb:111 | /api/v1/statuses |
| 4 | Mastodon poster | Story | id of the post | scrive | script/mastodon_post.rb:52 | mastodon_id |

### Story feed

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Feeds, User, Story, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Feeds | GET /rss |

**Effects**

| node | what |
| --- | --- |
| Feeds | the feed is returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Feeds | feed token | legge | app/controllers/application_controller.rb:91 | rss_token |
| 2 | Story | Feeds | stories | legge | app/controllers/home_controller.rb:39 | Story.hottest |
| 3 | Feeds | Cache entry | rendered feed | scrive | app/controllers/home_controller.rb:69 | Rails.cache.fetch |

### Story lookup by address

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Story URL lookup, Story |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Story URL lookup | GET /stories/url/all |

**Effects**

| node | what |
| --- | --- |
| Story URL lookup | the stories are returned as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story | Story URL lookup | address | legge | app/controllers/story_urls_controller.rb:7 | find_similar_by_url |

### Reply and mention notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Comment notifications, Notification, User, Mailers, SMTP, Account linking, Pushover |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Comment notifications | a posted or edited comment |

**Effects**

| node | what |
| --- | --- |
| Notification | the inbox counts the reply |
| SMTP | an e-mail is sent |
| Pushover | a push message is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Comment notifications | mentioned members | legge | app/jobs/notify_comment_job.rb:23 | User.active |
| 2 | Comment notifications | Notification | notification | scrive | app/jobs/notify_comment_job.rb:16 | notifications.create |
| 3 | Comment notifications | Mailers | reply | attiva | app/jobs/notify_comment_job.rb:74 | EmailReplyMailer.reply |
| 4 | Mailers | SMTP | reply e-mail | trasferisce | app/mailers/email_reply_mailer.rb:16 | mail( |
| 5 | Comment notifications | Account linking | push message | chiama | app/jobs/notify_comment_job.rb:81 | u.pushover! |
| 6 | Account linking | Pushover | push message | chiama | extras/pushover.rb:19 | messages.json |

### Private message

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Member, Messages, Message, Message notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Messages | Send Message button |

**Effects**

| node | what |
| --- | --- |
| Message | the message is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Messages | message | usa | app/views/messages/_form.html.erb:31 | Send Message |
| 2 | Messages | Message | message | scrive | app/controllers/messages_controller.rb:57 | @new_message.save |
| 3 | Messages | Message notifications | message | attiva | app/controllers/messages_controller.rb:62 | NotifyMessageJob |

### Message notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Message notifications, Notification, Mailers, SMTP, Account linking, Pushover |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Message notifications | a sent message |

**Effects**

| node | what |
| --- | --- |
| Notification | the inbox counts the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Message notifications | Notification | notification | scrive | app/jobs/notify_message_job.rb:12 | notifications.create |
| 2 | Message notifications | Mailers | message | attiva | app/jobs/notify_message_job.rb:15 | EmailMessageMailer |
| 3 | Mailers | SMTP | message e-mail | trasferisce | app/mailers/email_message_mailer.rb:6 | mail( |
| 4 | Message notifications | Account linking | push message | chiama | app/jobs/notify_message_job.rb:21 | pushover! |
| 5 | Account linking | Pushover | push message | chiama | extras/pushover.rb:19 | messages.json |

### Mod mail reply

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Member, ModMail, Mod mail, Mod mail notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | ModMail | message form |

**Effects**

| node | what |
| --- | --- |
| Mod mail | the message is in the conversation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | ModMail | message | usa | app/views/mod_mail_messages/_form.html.erb:1 | mod_mail_message |
| 2 | ModMail | Mod mail | message | scrive | app/controllers/mod_mail_messages_controller.rb:9 | @mod_mail_message.save |
| 3 | ModMail | Mod mail notifications | message | attiva | app/controllers/mod_mail_messages_controller.rb:10 | NotifyModMailMessageJob |

### Mod mail notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Mod mail notifications, Mod mail, Notification, Mailers, SMTP, Account linking, Pushover |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mod mail notifications | a mod mail message |

**Effects**

| node | what |
| --- | --- |
| Notification | the inbox counts the message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mod mail | Mod mail notifications | recipients | legge | app/jobs/notify_mod_mail_message_job.rb:6 | recipients |
| 2 | Mod mail notifications | Notification | notification | scrive | app/jobs/notify_mod_mail_message_job.rb:15 | notifications.create |
| 3 | Mod mail notifications | Mailers | message | attiva | app/jobs/notify_mod_mail_message_job.rb:18 | EmailModMailMessageMailer |
| 4 | Mailers | SMTP | message e-mail | trasferisce | app/mailers/email_mod_mail_message_mailer.rb:7 | mail( |
| 5 | Mod mail notifications | Account linking | push message | chiama | app/jobs/notify_mod_mail_message_job.rb:26 | pushover! |
| 6 | Account linking | Pushover | push message | chiama | extras/pushover.rb:19 | messages.json |

### Inbox reading

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Member, Inbox, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Inbox | GET /inbox/all |

**Effects**

| node | what |
| --- | --- |
| Notification | the notifications are marked as read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Inbox | page request | usa | app/views/layouts/application.html.erb:96 | inbox_path |
| 2 | Notification | Inbox | notifications | legge | app/controllers/inbox_controller.rb:18 | @user |
| 3 | Inbox | Notification | time of the reading | scrive | app/controllers/inbox_controller.rb:53 | touch_all(:read_at) |

### User ban

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, User, Moderation, Mod activity entry, Mailers, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | ban form |

**Effects**

| node | what |
| --- | --- |
| User | the account is banned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | reason | usa | app/views/users/show.html.erb:261 | user_ban_path |
| 2 | Users | User | ban | scrive | app/controllers/users_controller.rb:115 | ban_by_user_for_reason! |
| 3 | User | Moderation | ban | scrive | app/models/user.rb:304 | Moderation.new |
| 4 | Moderation | Mod activity entry | ban | scrive | app/models/moderation.rb:70 | ModActivity.create_for! |
| 5 | User | Mailers | reason | attiva | app/models/user.rb:311 | BanNotificationMailer |
| 6 | Mailers | SMTP | ban e-mail | trasferisce | app/mailers/ban_notification_mailer.rb:6 | mail( |

### User unban

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, User, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | unban form |

**Effects**

| node | what |
| --- | --- |
| User | the account works again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | reason | usa | app/views/users/show.html.erb:240 | user_unban_path |
| 2 | Users | User | end of the ban | scrive | app/controllers/users_controller.rb:128 | unban_by_user! |
| 3 | User | Moderation | end of the ban | scrive | app/models/user.rb:601 | Moderation.new |

### Invitation privilege change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users, User, Message, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | Disable Invites button |

**Effects**

| node | what |
| --- | --- |
| User | the member cannot invite |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | reason | usa | app/views/users/show.html.erb:271 | user_disable_invite_path |
| 2 | Users | User | loss of the privilege | scrive | app/controllers/users_controller.rb:83 | disable_invite_by_user_for_reason! |
| 3 | User | Message | reason | scrive | app/models/user.rb:271 | Message.new |
| 4 | User | Moderation | entry of the log | scrive | app/models/user.rb:283 | Moderation.new |

### User reparenting

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Story and tag editing, Mod note, User, Moderation, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story and tag editing | reparent form |

**Effects**

| node | what |
| --- | --- |
| User | the inviter is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Story and tag editing | reason | usa | app/views/mod/reparents/new.html.erb:3 | mod_reparents_path |
| 2 | Story and tag editing | Mod note | reason | scrive | app/controllers/mod/reparents_controller.rb:16 | ModNote.record_reparent! |
| 3 | Story and tag editing | User | new inviter | scrive | app/controllers/mod/reparents_controller.rb:18 | @reparent_user.save! |
| 4 | Story and tag editing | Moderation | entry of the log | scrive | app/controllers/mod/reparents_controller.rb:19 | Moderation.create! |
| 5 | Story and tag editing | Cache entry | user tree to drop | scrive | app/controllers/mod/reparents_controller.rb:26 | Rails.cache.delete |

### Domain ban

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Domains and origins, Domain, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Domains and origins | domain ban form |

**Effects**

| node | what |
| --- | --- |
| Domain | its stories are refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Domains and origins | reason | usa | app/views/mod/domains/edit.html.erb:52 | mod_ban_domain_path |
| 2 | Domains and origins | Domain | ban | scrive | app/controllers/mod/domains_ban_controller.rb:18 | ban_by_user_for_reason! |
| 3 | Domain | Moderation | ban | scrive | app/models/domain.rb:125 | Moderation.new |

### Origin ban

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Domains and origins, Origin, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Domains and origins | origin ban form |

**Effects**

| node | what |
| --- | --- |
| Origin | its stories are refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Domains and origins | reason | usa | app/views/mod/origins/edit.html.erb:31 | mod_create_and_ban_origin_path |
| 2 | Domains and origins | Origin | ban | scrive | app/controllers/mod/origins_ban_controller.rb:21 | ban_by_user_for_reason! |
| 3 | Origin | Moderation | ban | scrive | app/models/origin.rb:43 | Moderation.new |

### Banned address attempt notice

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Submit Story, Story, Mod note |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit Story | Submit button with a banned address |

**Effects**

| node | what |
| --- | --- |
| Mod note | moderators see the attempt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit Story | Story | story with a banned address | chiama | app/controllers/stories_controller.rb:32 | @story.valid? |
| 2 | Story | Mod note | attempt | scrive | app/models/story.rb:382 | tattle_on_story_domain! |

### Story deletion by a moderator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Story and tag editing, Story, Moderation, Message, Account linking, Mastodon, Page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story and tag editing | Mod Delete button |

**Effects**

| node | what |
| --- | --- |
| Story | the story is hidden |
| Message | the author is told |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Story and tag editing | reason | usa | app/views/mod/stories/edit.html.erb:38 | Mod Delete |
| 2 | Story and tag editing | Story | deleted mark | scrive | app/controllers/mod/stories_controller.rb:55 | @story.save |
| 3 | Story | Moderation | entry of the log | scrive | app/models/story.rb:847 | Moderation.new |
| 4 | Moderation | Message | notice to the author | scrive | app/models/moderation.rb:73 | Message.new |
| 5 | Story and tag editing | Account linking | story | chiama | app/controllers/mod/stories_controller.rb:57 | Mastodon.delete_post |
| 6 | Account linking | Mastodon | post to delete | chiama | extras/mastodon.rb:40 | /api/v1/statuses/ |
| 7 | Story and tag editing | Page cache | pages to delete | scrive | app/controllers/application_controller.rb:129 | FileUtils.rm_rf |

### Story merge

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Story and tag editing, Story, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story and tag editing | moderator edit form |

**Effects**

| node | what |
| --- | --- |
| Story | the stories share one page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Story and tag editing | short id of the other story | usa | app/views/mod/stories/edit.html.erb:3 | form_with |
| 2 | Story and tag editing | Story | story to merge into | scrive | app/controllers/mod/stories_controller.rb:25 | @story.save |
| 3 | Story | Moderation | entry of the log | scrive | app/models/story.rb:847 | Moderation.new |

### Comment removal by a moderator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Story page, Story and tag editing, Comment, Moderation, Message, Page caching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story page | moderator delete link of a comment |

**Effects**

| node | what |
| --- | --- |
| Comment | the comment is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Story page | reason | usa | app/javascript/user.js:975 | comment_moderator |
| 2 | Story page | Story and tag editing | comment and reason | chiama | app/javascript/user.js:985 | /mod/comments/ |
| 3 | Story and tag editing | Comment | removal | scrive | app/controllers/mod/comments_controller.rb:12 | delete_by_moderator |
| 4 | Comment | Moderation | entry of the log | scrive | app/models/comment.rb:335 | Moderation.new |
| 5 | Moderation | Message | notice to the author | scrive | app/models/moderation.rb:73 | Message.new |
| 6 | Story and tag editing | Page caching | path of the story | attiva | app/controllers/mod/comments_controller.rb:3 | refill_story_page_cache |

### Request of a hat

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Member, Hats, Hat request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Hats | Request a Hat form |

**Effects**

| node | what |
| --- | --- |
| Hat request | moderators see the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Hats | name and proof of the hat | usa | app/views/hat_requests/new.html.erb:27 | hat_requests_path |
| 2 | Hats | Hat request | request | scrive | app/controllers/hat_requests_controller.rb:19 | @hat_request.save |

### Hat approval

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Hats, Hat request, Hat, Message, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Hats | Approve Hat Request button |

**Effects**

| node | what |
| --- | --- |
| Hat | the member may wear the hat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Hats | reason | usa | app/views/hat_requests/index.html.erb:40 | Approve Hat Request |
| 2 | Hats | Hat request | approval | chiama | app/controllers/hat_requests_controller.rb:36 | approve_by_user_for_reason! |
| 3 | Hat request | Hat | hat | scrive | app/models/hat_request.rb:14 | Hat.new |
| 4 | Hat request | Message | notice to the member | scrive | app/models/hat_request.rb:21 | Message.new |
| 5 | Hat | Moderation | entry of the log | scrive | app/models/hat.rb:38 | Moderation.new |

### Tag change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Story and tag editing, Tag, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story and tag editing | tag form |

**Effects**

| node | what |
| --- | --- |
| Tag | the tag exists or is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Story and tag editing | tag | usa | app/views/mod/tags/_form.html.erb:2 | [:mod, tag] |
| 2 | Story and tag editing | Tag | tag | scrive | app/controllers/mod/tags_controller.rb:13 | Tag.create |
| 3 | Tag | Moderation | entry of the log | scrive | app/models/tag.rb:89 | Moderation.create |

### Category change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Tags, Category, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tags | category form |

**Effects**

| node | what |
| --- | --- |
| Category | the category exists or is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Tags | category | usa | app/views/categories/_form.html.erb:2 | categories_path |
| 2 | Tags | Category | category | scrive | app/controllers/categories_controller.rb:11 | Category.create! |
| 3 | Category | Moderation | entry of the log | scrive | app/models/category.rb:27 | Moderation.create |

### Note on a member

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Users, Mod Activity, Mod note, Mod activity entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | mod note form of a profile |

**Effects**

| node | what |
| --- | --- |
| Mod note | the note is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Users | note | usa | app/views/users/show.html.erb:206 | @mod_note |
| 2 | Users | Mod Activity | note | chiama | app/views/users/show.html.erb:206 | form_with model: @mod_note |
| 3 | Mod Activity | Mod note | note | scrive | app/controllers/mod/notes_controller.rb:6 | @mod_note.save |
| 4 | Mod note | Mod activity entry | note | scrive | app/models/mod_note.rb:20 | ModActivity.create_for! |

### Mod mail start

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Mod mails, Mod mail, Mod activity entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Mod mails | mod mail form |

**Effects**

| node | what |
| --- | --- |
| Mod mail | the conversation exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Mod mails | subject, recipients and references | usa | app/views/mod/mails/_form.html.erb:1 | [:mod, mod_mail] |
| 2 | Mod mails | Mod mail | conversation | scrive | app/controllers/mod/mails_controller.rb:23 | @mod_mail.save |
| 3 | Mod mail | Mod activity entry | conversation | scrive | app/models/mod_mail.rb:16 | ModActivity.create_for! |

### Flagged content review

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Flagged, Story, Comment, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Flagged | GET /mod/flagged_stories/:period |

**Effects**

| node | what |
| --- | --- |
| Flagged | the flagged content is listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Flagged | period | usa | app/views/mod/_subnav.html.erb:6 | flagged_stories |
| 2 | Story | Flagged | flagged stories | legge | app/controllers/mod/flagged_controller.rb:9 | Story.base |
| 3 | Comment | Flagged | flagged comments | legge | app/controllers/mod/flagged_controller.rb:17 | Comment |
| 4 | Cache entry | Flagged | flagged commenters | legge | app/models/flagged_commenters.rb:54 | Rails.cache.fetch |

### Hotspot scoring

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Hotspot indexing, Hotspot refresh, Hotspot score, Flagged |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Hotspot indexing | a changed or flagged comment |
| orario | Hotspot refresh | every hour |

**Effects**

| node | what |
| --- | --- |
| Hotspot score | heated comments are ranked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hotspot indexing | Hotspot score | score of the comment | scrive | app/jobs/hotspot_index_job.rb:7 | HotspotDoc.sync! |
| 2 | Hotspot refresh | Hotspot score | terms and scores | scrive | app/jobs/hotspot_refresh_job.rb:8 | HotspotTerm.refresh! |
| 3 | Hotspot score | Flagged | terms and scores | legge | app/controllers/mod/hotspots_controller.rb:7 | HotspotTerm.order |

### Moderation log reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Visitor, Moderation Log, Moderation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Moderation Log | GET /moderations |

**Effects**

| node | what |
| --- | --- |
| Moderation Log | the entries are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Moderation Log | filters | usa | app/views/layouts/application.html.erb:156 | Moderation Log |
| 2 | Moderation | Moderation Log | entries | legge | app/controllers/moderations_controller.rb:22 | Moderation.all |

### Job execution

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Website, Job, Job worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Website | a queued job |

**Effects**

| node | what |
| --- | --- |
| Job worker | the job runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website | Job | job | scrive | config/environments/production.rb:84 | solid_queue |
| 2 | Job | Job worker | job | legge | config/queue.yml:5 | workers |

### Popular page caching

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Page cache prefill, Story, Page caching, Website, Page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Page cache prefill | every 2 minutes |

**Effects**

| node | what |
| --- | --- |
| Page cache | the popular pages are ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story | Page cache prefill | hottest and active stories | legge | app/jobs/prefill_page_cache_job.rb:13 | Story.hottest |
| 2 | Page cache prefill | Page caching | paths | attiva | app/jobs/prefill_page_cache_job.rb:9 | perform_all_later |
| 3 | Page caching | Website | path | chiama | app/jobs/cache_page_job.rb:10 | session.get |
| 4 | Page caching | Page cache | page | scrive | app/jobs/cache_page_job.rb:14 | cache_page |

### Cached page serving

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Reverse proxy, Page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Reverse proxy | a page request without a login cookie |

**Effects**

| node | what |
| --- | --- |
| Browser | the page comes from disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Reverse proxy | page request | chiama | hatchbox/Caddyfile.pre:67 | lobste.rs |
| 2 | Page cache | Reverse proxy | page | legge | hatchbox/Caddyfile.pre:80 | rewrite @use_cached_file |

### Old cached page removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Page cache expiry, Page cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Page cache expiry | the cron line of the README, every minute |

**Effects**

| node | what |
| --- | --- |
| Page cache | pages older than three minutes are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page cache expiry | Page cache | old pages to delete | scrive | script/expire_page_cache:4 | rm -f |

### Email blocklist update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Email blocklist fetch, Link fetcher, GitHub, Storage lists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Email blocklist fetch | every 7 days |

**Effects**

| node | what |
| --- | --- |
| Storage lists | the list is fresh |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email blocklist fetch | Link fetcher | address of the list | chiama | app/jobs/fetch_email_blocklist_job.rb:25 | s.fetch |
| 2 | Link fetcher | GitHub | file request | chiama | app/jobs/fetch_email_blocklist_job.rb:7 | api.github.com |
| 3 | Email blocklist fetch | Storage lists | list | scrive | app/jobs/fetch_email_blocklist_job.rb:55 | File.write |

### Disposable e-mail refusal

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Mailers, Storage lists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mailers | an e-mail to send |

**Effects**

| node | what |
| --- | --- |
| Mailers | no e-mail goes to a disposable address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Storage lists | Mailers | domain of the recipient | legge | app/mailers/application_mailer.rb:12 | email_on_blocklist? |

### Top-level domain update

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Top-level domain fetch, Link fetcher, IANA, Storage lists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Top-level domain fetch | every month |

**Effects**

| node | what |
| --- | --- |
| Storage lists | the list is fresh |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Top-level domain fetch | Link fetcher | address of the list | chiama | app/jobs/fetch_iana_tlds_job.rb:10 | Sponge.new.fetch |
| 2 | Link fetcher | IANA | file request | chiama | app/jobs/fetch_iana_tlds_job.rb:6 | data.iana.org |
| 3 | Top-level domain fetch | Storage lists | list | scrive | app/jobs/fetch_iana_tlds_job.rb:38 | File.write |

### Daily backup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Backup, Primary database, Database backups, Backup repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Backup | every day at 1 am |

**Effects**

| node | what |
| --- | --- |
| Backup repository | a backup exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Primary database | Backup | database | legge | app/jobs/restic_job.rb:10 | storage/primary.sqlite3 |
| 2 | Backup | Database backups | copy of the database | scrive | app/jobs/restic_job.rb:12 | .backup |
| 3 | Backup | Backup repository | copies, logs and configuration | trasferisce | app/jobs/restic_job.rb:14 | restic backup |

### Write-ahead log truncation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | WAL checkpoint, Primary database, Error reporter, Telebugs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | WAL checkpoint | every minute |

**Effects**

| node | what |
| --- | --- |
| Primary database | the write-ahead log stays small |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WAL checkpoint | Primary database | truncation | scrive | app/jobs/wal_checkpoint_job.rb:19 | wal_checkpoint(TRUNCATE) |
| 2 | WAL checkpoint | Error reporter | statistics | chiama | app/jobs/wal_checkpoint_job.rb:18 | Telebugs.message |
| 3 | Error reporter | Telebugs | message | trasferisce | config/initializers/telebugs.rb:50 | Sentry.capture_message |

### Traffic measurement

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Traffic measure, Primary database, Counter, Website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Traffic measure | every 5 minutes |

**Effects**

| node | what |
| --- | --- |
| Website | the logo shows the traffic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Primary database | Traffic measure | votes, comments and stories | legge | app/helpers/traffic_helper.rb:11 | select_all |
| 2 | Traffic measure | Counter | intensity | scrive | app/helpers/traffic_helper.rb:35 | traffic:intensity |
| 3 | Counter | Website | intensity | legge | app/controllers/application_controller.rb:151 | cached_current_intensity |

### Statistics graph drawing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Statistics graphs, User, Story, Comment, Vote, Cache entry, About |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Statistics graphs | every day, from 12:00am |

**Effects**

| node | what |
| --- | --- |
| About | the statistics page shows the graphs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Statistics graphs | dates of the accounts | legge | app/models/stats.rb:10 | User.pluck |
| 2 | Story | Statistics graphs | dates of the stories | legge | app/models/stats.rb:33 | Story.pluck |
| 3 | Comment | Statistics graphs | dates of the comments | legge | app/models/stats.rb:42 | Comment.pluck |
| 4 | Vote | Statistics graphs | dates of the votes | legge | app/models/stats.rb:51 | Vote.pluck |
| 5 | Statistics graphs | Cache entry | graph | scrive | app/models/stats.rb:101 | Rails.cache.write |
| 6 | Cache entry | About | graph | legge | app/views/stats/index.html.erb:18 | get_cached_graph |

### Comment average filling

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Comment statistics, Comment, Comment average |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Comment statistics | every day at 4:00am |

**Effects**

| node | what |
| --- | --- |
| Comment average | the averages are filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Comment | Comment statistics | scores | legge | app/models/comment_stat.rb:17 | from comments |
| 2 | Comment statistics | Comment average | average of the day | scrive | app/models/comment_stat.rb:13 | insert or replace into comment_stats |

### Flagged commenters caching

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Flagged commenters cache, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Flagged commenters cache | every 15 minutes |

**Effects**

| node | what |
| --- | --- |
| Cache entry | the list is ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flagged commenters cache | Cache entry | flagged commenters | scrive | app/models/flagged_commenters.rb:54 | Rails.cache.fetch |

### Old reading mark removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Read ribbon expiry, Read ribbon |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Read ribbon expiry | every day at 4:00am |

**Effects**

| node | what |
| --- | --- |
| Read ribbon | old marks are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Read ribbon expiry | Read ribbon | marks older than a year | scrive | app/models/read_ribbon.rb:31 | delete_all |

### Finished job removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Finished job cleanup, Job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Finished job cleanup | every day at 3:00am |

**Effects**

| node | what |
| --- | --- |
| Job | finished jobs are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Finished job cleanup | Job | finished jobs | scrive | config/recurring.yml:3 | SolidQueue::Job.clear_finished_in_batches |

### Sitemap writing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Sitemap, Story |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sitemap | every day at 2 am |

**Effects**

| node | what |
| --- | --- |
| Sitemap | the sitemap lists the stories |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Story | Sitemap | stories | legge | config/sitemap.rb:19 | Story.order |

### Request throttling

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Rate limiter, Request counter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Rate limiter | any request |

**Effects**

| node | what |
| --- | --- |
| Browser | too many requests get a 429 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Rate limiter | request | chiama | config/initializers/rack_attack.rb:30 | rate 1 second |
| 2 | Rate limiter | Request counter | count of the address | scrive | config/initializers/rack_attack.rb:80 | Rack::Attack.cache.store |

### Error report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Job worker, Error reporter, Telebugs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Job worker | a job that fails |

**Effects**

| node | what |
| --- | --- |
| Telebugs | the exception is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job worker | Error reporter | exception | chiama | app/jobs/application_job.rb:11 | Telebugs.capture |
| 2 | Error reporter | Telebugs | exception | trasferisce | config/initializers/telebugs.rb:39 | Sentry.capture_exception |

### Request log

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Website, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Website | any request |

**Effects**

| node | what |
| --- | --- |
| Log files | the request is logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website | Log files | one line per request | scrive | config/initializers/lograge.rb:6 | log/action.log |

### Outgoing mail relay

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Mail server, SMTP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Mail server | an e-mail from the site's domain |

**Effects**

| node | what |
| --- | --- |
| SMTP | the e-mail is relayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mail server | SMTP | outgoing e-mail | trasferisce | hatchbox/main.cf:74 | smtp.postshiba.com |

### Page cache rebuild after a deploy

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Deploy hooks, Page cache, Story page refill, Story, Page caching |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Deploy hooks | the post-deploy hook of Hatchbox |

**Effects**

| node | what |
| --- | --- |
| Page caching | every story page is cached again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Deploy hooks | Page cache | pages to delete | scrive | .hatchbox/post-deploy:8 | public/cache/ |
| 2 | Deploy hooks | Story page refill | request | attiva | .hatchbox/post-deploy:12 | RefillStoryPageCacheJob |
| 3 | Story | Story page refill | stories | legge | app/jobs/refill_story_page_cache_job.rb:11 | Story.unmerged |
| 4 | Story page refill | Page caching | paths | attiva | app/jobs/refill_story_page_cache_job.rb:13 | perform_all_later |

### Server provisioning after a deploy

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Deploy hooks, Root deploy, Mail server, Bot gate, Firewall rules, Backup repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Root deploy | the release folder is changed |

**Effects**

| node | what |
| --- | --- |
| Mail server | the services run the new configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Deploy hooks | Root deploy | touched release folder | attiva | .hatchbox/post-deploy:20 | touch /home/deploy/lobsters/current |
| 2 | Root deploy | Mail server | mail configuration | scrive | hatchbox/root-deploy:66 | main.cf master.cf |
| 3 | Root deploy | Bot gate | bot rules | scrive | hatchbox/root-deploy:97 | lobsters.botPolicies.yaml |
| 4 | Root deploy | Firewall rules | current rules | scrive | hatchbox/root-deploy:128 | netfilter-persistent save |
| 5 | Root deploy | Backup repository | system configuration | trasferisce | hatchbox/root-deploy:138 | restic backup |

### Network ban

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server operator, ASN ban, RIPEstat, Firewall rules |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | ASN ban | script/ban-asn |

**Effects**

| node | what |
| --- | --- |
| Firewall rules | the prefixes are banned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server operator | ASN ban | comment and network numbers | usa | script/ban-asn:16 | Usage: |
| 2 | ASN ban | RIPEstat | network number | chiama | script/ban-asn:43 | Net::HTTP.get_response |
| 3 | ASN ban | Firewall rules | rules | scrive | script/ban-asn:139 | File.write(path |

### Banned address list

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | About, Firewall rules |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | About | GET /banned-ips |

**Effects**

| node | what |
| --- | --- |
| About | the banned addresses are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Firewall rules | About | banned addresses | legge | app/controllers/banned_ips_controller.rb:7 | rules.v4 |

### Change check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Github Actions, Continuous integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a push to main or a pull request |

**Effects**

| node | what |
| --- | --- |
| Continuous integration | the change passes or fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | change | attiva | .github/workflows/check.yml:8 | pull_request |
| 2 | Github Actions | Continuous integration | checkout of the change | attiva | .github/workflows/check.yml:49 | bundle exec rspec |

### Stale pull request closing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Continuous integration | 18 10 * * * |

**Effects**

| node | what |
| --- | --- |
| Github Actions | old pull requests are closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | old pull requests | attiva | .github/workflows/stale.yml:10 | cron |

### Fake data generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Development environment, Primary database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development environment | rails fake_data |

**Effects**

| node | what |
| --- | --- |
| Primary database | the development site has content |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Development environment | request | usa | lib/tasks/fake_data.rake:370 | task fake_data |
| 2 | Development environment | Primary database | users, stories and comments | scrive | lib/tasks/fake_data.rake:148 | Story.create! |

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
| ruby-bundle | . | Gemfile |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | bundler | Gemfile | Gemfile.lock | ruby, erb, javascript, css, shell | `[{"tool": "ruby", "version": "4.0.9", "declared_in": ".ruby-version"}, {"tool": "ruby", "version": "4.0.9", "declared_in": "Dockerfile.dev"}]` | rails, solid-queue, solid_cache, mission_control-jobs, rspec, capybara, puma, propshaft, importmap-rails, tom-select, sentry-rails, rack-attack, docker | `{"command": "bundle exec foreman start -f Procfile.dev", "declared_in": "bin/dev", "port": 3000}` | `{"command": "bundle exec rspec", "declared_in": "Makefile"}` | Lobsters, the Rails link-aggregation and discussion site, on SQLite with Solid Queue jobs. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
|  | database | config/database.yml.sample:3, Gemfile:10 | sqlite | app/models/application_record.rb::ApplicationRecord, config/initializers/sqlite_functions.rb |  |
|  | servizio o API | extras/github.rb:13, app/jobs/fetch_email_blocklist_job.rb:7 | github | extras/github.rb::Github, app/jobs/fetch_email_blocklist_job.rb::FetchEmailBlocklistJob, app/models/user.rb::User.fetched_avatar, lib/tasks/update_banned_url_shorteners.rake |  |
| Mastodon | servizio o API | extras/mastodon.rb:111, app/models/mastodon_app.rb:24 |  | extras/mastodon.rb::Mastodon, app/models/mastodon_app.rb::MastodonApp |  |
|  | servizio o API | extras/pushover.rb:19 | pushover | extras/pushover.rb::Pushover |  |
| Diffbot | servizio o API | extras/diff_bot.rb:4 |  | extras/diff_bot.rb::DiffBot |  |
|  | servizio o API | app/models/story.rb:537 | internet-archive | extras/diff_bot.rb::DiffBot, app/models/story.rb::Story.archiveorg_url |  |
|  | servizio o API | app/models/user.rb:393 | gravatar | app/models/user.rb::User.fetched_avatar |  |
| Telebugs | servizio o API | config/initializers/telebugs.rb:22 |  | config/initializers/telebugs.rb::Telebugs |  |
| SMTP | servizio o API | config/initializers/email.rb:3, hatchbox/main.cf:74 |  | app/mailers/application_mailer.rb::ApplicationMailer |  |
| IANA | servizio o API | app/jobs/fetch_iana_tlds_job.rb:6 |  | app/jobs/fetch_iana_tlds_job.rb::FetchIanaTldsJob |  |
| RIPEstat | servizio o API | script/ban-asn:42 |  | script/ban-asn::announced |  |
| Hatchbox | servizio o API | config/puma.rb:26, .hatchbox/post-deploy:14 |  |  |  |
|  | servizio o API | .github/workflows/check.yml:20 | github.actions |  |  |
|  | database | config/cable.yml:8 | redis |  | declared only: the Action Cable engine is not loaded (config/application.rb:14) |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | when | also_method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | / | home#index | app/controllers/home_controller.rb::HomeController.index | config/routes.rb:5 |  |  |
|  | . | GET | /404 |  | app/controllers/about_controller.rb::AboutController.four_oh_four | config/routes.rb:13 |  |  |
|  | . | GET | /rss |  | app/controllers/home_controller.rb::HomeController.index | config/routes.rb:15 |  |  |
|  | . | GET | /hottest |  | app/controllers/home_controller.rb::HomeController.index | config/routes.rb:16 |  |  |
|  | . | GET | /page/:page |  | app/controllers/home_controller.rb::HomeController.index | config/routes.rb:18 |  |  |
|  | . | GET | /active |  | app/controllers/home_controller.rb::HomeController.active | config/routes.rb:20 |  |  |
|  | . | GET | /active/page/:page |  | app/controllers/home_controller.rb::HomeController.active | config/routes.rb:21 |  |  |
|  | . | GET | /newest |  | app/controllers/home_controller.rb::HomeController.newest | config/routes.rb:22 |  |  |
|  | . | GET | /newest/page/:page |  | app/controllers/home_controller.rb::HomeController.newest | config/routes.rb:23 |  |  |
|  | . | GET | /recent |  | app/controllers/home_controller.rb::HomeController.recent | config/routes.rb:24 |  |  |
|  | . | GET | /recent/page/:page |  | app/controllers/home_controller.rb::HomeController.recent | config/routes.rb:25 |  |  |
|  | . | GET | /hidden |  | app/controllers/home_controller.rb::HomeController.hidden | config/routes.rb:26 |  |  |
|  | . | GET | /hidden/page/:page |  | app/controllers/home_controller.rb::HomeController.hidden | config/routes.rb:27 |  |  |
|  | . | GET | /saved |  | app/controllers/home_controller.rb::HomeController.saved | config/routes.rb:29 |  |  |
|  | . | GET | /saved/page/:page |  | app/controllers/home_controller.rb::HomeController.saved | config/routes.rb:30 |  |  |
|  | . | GET | /upvoted/stories |  | app/controllers/home_controller.rb::HomeController.upvoted | config/routes.rb:31 |  |  |
|  | . | GET | /upvoted/stories/page/:page |  | app/controllers/home_controller.rb::HomeController.upvoted | config/routes.rb:32 |  |  |
|  | . | GET | /upvoted/comments |  | app/controllers/comments_controller.rb::CommentsController.upvoted | config/routes.rb:33 |  |  |
|  | . | GET | /upvoted/comments/page/:page |  | app/controllers/comments_controller.rb::CommentsController.upvoted | config/routes.rb:34 |  |  |
| redirect | . | GET | /upvoted |  | config/routes.rb:35 | config/routes.rb:35 |  |  |
| redirect | . | GET | /upvoted/page/:page |  | config/routes.rb:36 | config/routes.rb:36 |  |  |
| redirect | . | GET | /top/rss |  | config/routes.rb:38 | config/routes.rb:38 |  |  |
| redirect | . | GET | /top/:length/rss |  | config/routes.rb:39 | config/routes.rb:39 |  |  |
|  | . | GET | /top(/:length(/page/:page)) |  | app/controllers/home_controller.rb::HomeController.top | config/routes.rb:40 |  |  |
|  | . | GET | /threads |  | app/controllers/comments_controller.rb::CommentsController.user_threads | config/routes.rb:42 |  |  |
| redirect | . | GET | /replies |  | config/routes.rb:44 | config/routes.rb:44 |  |  |
| redirect | . | GET | /replies/page/:page |  | config/routes.rb:45 | config/routes.rb:45 |  |  |
| redirect | . | GET | /replies/comments |  | config/routes.rb:46 | config/routes.rb:46 |  |  |
| redirect | . | GET | /replies/comments/page/:page |  | config/routes.rb:47 | config/routes.rb:47 |  |  |
| redirect | . | GET | /replies/stories |  | config/routes.rb:48 | config/routes.rb:48 |  |  |
| redirect | . | GET | /replies/stories/page/:page |  | config/routes.rb:49 | config/routes.rb:49 |  |  |
| redirect | . | GET | /replies/unread |  | config/routes.rb:50 | config/routes.rb:50 |  |  |
| redirect | . | GET | /replies/unread/page/:page |  | config/routes.rb:51 | config/routes.rb:51 |  |  |
|  | . | GET | /login |  | app/controllers/login_controller.rb::LoginController.index | config/routes.rb:53 |  |  |
|  | . | POST | /login |  | app/controllers/login_controller.rb::LoginController.login | config/routes.rb:54 |  |  |
|  | . | POST | /logout |  | app/controllers/login_controller.rb::LoginController.logout | config/routes.rb:55 |  |  |
|  | . | GET | /login/2fa |  | app/controllers/login_controller.rb::LoginController.twofa | config/routes.rb:56 |  |  |
|  | . | POST | /login/2fa_verify |  | app/controllers/login_controller.rb::LoginController.twofa_verify | config/routes.rb:57 |  |  |
|  | . | GET | /signup |  | app/controllers/signup_controller.rb::SignupController.index | config/routes.rb:59 |  |  |
|  | . | POST | /signup |  | app/controllers/signup_controller.rb::SignupController.signup | config/routes.rb:60 |  |  |
|  | . | GET | /signup/invite |  | app/controllers/signup_controller.rb::SignupController.invite | config/routes.rb:61 |  |  |
|  | . | GET | /login/forgot_password |  | app/controllers/login_controller.rb::LoginController.forgot_password | config/routes.rb:63 |  |  |
|  | . | POST | /login/reset_password |  | app/controllers/login_controller.rb::LoginController.reset_password | config/routes.rb:65 |  |  |
|  | . | GET | /login/set_new_password |  | app/controllers/login_controller.rb::LoginController.set_new_password | config/routes.rb:67 |  |  |
|  | . | POST | /login/set_new_password |  | app/controllers/login_controller.rb::LoginController.set_new_password | config/routes.rb:67 |  |  |
|  | . | GET | /t/:tag |  | app/controllers/home_controller.rb::HomeController.single_tag | config/routes.rb:70 |  |  |
|  | . | GET | /t/:tag/page/:page |  | app/controllers/home_controller.rb::HomeController.single_tag | config/routes.rb:71 |  |  |
|  | . | GET | /t/:tag |  | app/controllers/home_controller.rb::HomeController.multi_tag | config/routes.rb:72 | the tag holds a comma, a dot or a slash, so the constraint of line 70 does not match |  |
|  | . | GET | /t/:tag/page/:page |  | app/controllers/home_controller.rb::HomeController.multi_tag | config/routes.rb:73 | the constraint of line 71 does not match |  |
| redirect | . | GET | /domain/:id(.:format) |  | config/routes.rb:76 | config/routes.rb:76 |  |  |
| redirect | . | GET | /domain/:id/page/:page |  | config/routes.rb:77 | config/routes.rb:77 |  |  |
|  | . | GET | /domains/:id(.:format) |  | app/controllers/home_controller.rb::HomeController.for_domain | config/routes.rb:78 |  |  |
|  | . | GET | /domains/:id/page/:page |  | app/controllers/home_controller.rb::HomeController.for_domain | config/routes.rb:79 |  |  |
|  | . | GET | /domains/:id/origins |  | app/controllers/origins_controller.rb::OriginsController.for_domain | config/routes.rb:80 |  |  |
| redirect | . | GET | /domains/:id/:author |  | config/routes.rb:81 | config/routes.rb:81 |  |  |
| redirect | . | GET | /domain/:domain/:identifier(.:format) |  | config/routes.rb:82 | config/routes.rb:82 |  |  |
| redirect | . | GET | /domain/:domain/:identifier/page/:page |  | config/routes.rb:83 | config/routes.rb:83 |  |  |
|  | . | GET | /origins/:identifier(.:format) |  | app/controllers/home_controller.rb::HomeController.for_origin | config/routes.rb:87 |  |  |
|  | . | GET | /search |  | app/controllers/search_controller.rb::SearchController.index | config/routes.rb:90 |  |  |
|  | . | GET | /search/:q |  | app/controllers/search_controller.rb::SearchController.index | config/routes.rb:91 |  |  |
|  | . | GET | /stories/url/all |  | app/controllers/story_urls_controller.rb::StoryUrlsController.all | config/routes.rb:93 |  |  |
|  | . | GET | /stories/url/latest |  | app/controllers/story_urls_controller.rb::StoryUrlsController.latest | config/routes.rb:94 |  |  |
|  | . | GET | /stories/new |  | app/controllers/stories_controller.rb::StoriesController.new | config/routes.rb:96 |  |  |
|  | . | GET | /stories/:id |  | app/controllers/stories_controller.rb::StoriesController.show | config/routes.rb:97 |  |  |
|  | . | POST | /stories | resources :stories | app/controllers/stories_controller.rb::StoriesController.create | config/routes.rb:98 |  |  |
|  | . | GET | /stories/:id/edit | resources :stories | app/controllers/stories_controller.rb::StoriesController.edit | config/routes.rb:98 |  |  |
|  | . | PATCH | /stories/:id | resources :stories | app/controllers/stories_controller.rb::StoriesController.update | config/routes.rb:98 |  | PUT |
|  | . | DELETE | /stories/:id | resources :stories | app/controllers/stories_controller.rb::StoriesController.destroy | config/routes.rb:98 |  |  |
| redirect | . | GET | /stories/:story_id/stories/:short_id | /stories/:short_id | config/routes.rb:99 | config/routes.rb:99 |  |  |
|  | . | POST | /stories/:story_id/upvote | post "upvote" | app/controllers/stories_controller.rb::StoriesController.upvote | config/routes.rb:100 |  |  |
|  | . | POST | /stories/:story_id/flag | post "flag" | app/controllers/stories_controller.rb::StoriesController.flag | config/routes.rb:101 |  |  |
|  | . | POST | /stories/:story_id/unvote | post "unvote" | app/controllers/stories_controller.rb::StoriesController.unvote | config/routes.rb:102 |  |  |
|  | . | PATCH | /stories/:story_id/destroy | patch "destroy" | app/controllers/stories_controller.rb::StoriesController.destroy | config/routes.rb:103 |  |  |
|  | . | PATCH | /stories/:story_id/undelete | patch "undelete" | app/controllers/stories_controller.rb::StoriesController.undelete | config/routes.rb:104 |  |  |
|  | . | POST | /stories/:story_id/hide | post "hide" | app/controllers/stories_controller.rb::StoriesController.hide | config/routes.rb:105 |  |  |
|  | . | POST | /stories/:story_id/unhide | post "unhide" | app/controllers/stories_controller.rb::StoriesController.unhide | config/routes.rb:106 |  |  |
|  | . | POST | /stories/:story_id/save | post "save" | app/controllers/stories_controller.rb::StoriesController.save | config/routes.rb:107 |  |  |
|  | . | POST | /stories/:story_id/unsave | post "unsave" | app/controllers/stories_controller.rb::StoriesController.unsave | config/routes.rb:108 |  |  |
|  | . | POST | /stories/:story_id/disown | post "disown" | app/controllers/stories_controller.rb::StoriesController.disown | config/routes.rb:109 |  |  |
|  | . | GET | /stories/:story_id/suggestions/new | resources :suggestions | app/controllers/suggestions_controller.rb::SuggestionsController.new | config/routes.rb:110 |  |  |
|  | . | POST | /stories/:story_id/suggestions | resources :suggestions | app/controllers/suggestions_controller.rb::SuggestionsController.create | config/routes.rb:110 |  |  |
|  | . | POST | /stories/fetch_url_attributes |  | app/controllers/stories_controller.rb::StoriesController.fetch_url_attributes | config/routes.rb:112 |  |  |
|  | . | POST | /stories/preview |  | app/controllers/stories_controller.rb::StoriesController.preview | config/routes.rb:113 |  |  |
|  | . | POST | /stories/check_url_dupe |  | app/controllers/stories_controller.rb::StoriesController.check_url_dupe | config/routes.rb:114 |  |  |
| redirect | . | GET | /comments/rss |  | config/routes.rb:116 | config/routes.rb:116 |  |  |
|  | . | GET | /comments |  | app/controllers/comments_controller.rb::CommentsController.index | config/routes.rb:117 |  |  |
|  | . | POST | /comments | resources :comments | app/controllers/comments_controller.rb::CommentsController.create | config/routes.rb:118 |  |  |
|  | . | GET | /comments/:id | resources :comments | app/controllers/comments_controller.rb::CommentsController.show | config/routes.rb:118 |  |  |
|  | . | GET | /comments/:id/edit | resources :comments | app/controllers/comments_controller.rb::CommentsController.edit | config/routes.rb:118 |  |  |
|  | . | PATCH | /comments/:id | resources :comments | app/controllers/comments_controller.rb::CommentsController.update | config/routes.rb:118 |  | PUT |
|  | . | GET | /comments/:id/comments/:id | /comments/:id | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id | config/routes.rb:120 |  |  |
|  | . | GET | /comments/:id/reply | get "reply" | app/controllers/comments_controller.rb::CommentsController.reply | config/routes.rb:121 |  |  |
|  | . | POST | /comments/:id/upvote | post "upvote" | app/controllers/comments_controller.rb::CommentsController.upvote | config/routes.rb:122 |  |  |
|  | . | POST | /comments/:id/flag | post "flag" | app/controllers/comments_controller.rb::CommentsController.flag | config/routes.rb:123 |  |  |
|  | . | POST | /comments/:id/unvote | post "unvote" | app/controllers/comments_controller.rb::CommentsController.unvote | config/routes.rb:124 |  |  |
|  | . | POST | /comments/:id/delete | post "delete" | app/controllers/comments_controller.rb::CommentsController.delete | config/routes.rb:126 |  |  |
|  | . | POST | /comments/:id/undelete | post "undelete" | app/controllers/comments_controller.rb::CommentsController.undelete | config/routes.rb:127 |  |  |
|  | . | POST | /comments/:id/disown | post "disown" | app/controllers/comments_controller.rb::CommentsController.disown | config/routes.rb:128 |  |  |
|  | . | GET | /comments/page/:page |  | app/controllers/comments_controller.rb::CommentsController.index | config/routes.rb:131 |  |  |
|  | . | GET | /messages/sent |  | app/controllers/messages_controller.rb::MessagesController.sent | config/routes.rb:133 |  |  |
|  | . | GET | /messages |  | app/controllers/messages_controller.rb::MessagesController.index | config/routes.rb:134 |  |  |
|  | . | POST | /messages/batch_delete |  | app/controllers/messages_controller.rb::MessagesController.batch_delete | config/routes.rb:135 |  |  |
|  | . | POST | /messages | resources :messages | app/controllers/messages_controller.rb::MessagesController.create | config/routes.rb:137 |  |  |
|  | . | GET | /messages/:id | resources :messages | app/controllers/messages_controller.rb::MessagesController.show | config/routes.rb:137 |  |  |
|  | . | DELETE | /messages/:id | resources :messages | app/controllers/messages_controller.rb::MessagesController.destroy | config/routes.rb:137 |  |  |
|  | . | POST | /messages/:message_id/keep_as_new | post "keep_as_new" | app/controllers/messages_controller.rb::MessagesController.keep_as_new | config/routes.rb:138 |  |  |
|  | . | POST | /messages/:message_id/mod_note | post "mod_note" | app/controllers/messages_controller.rb::MessagesController.mod_note | config/routes.rb:139 |  |  |
|  | . | GET | /inbox |  | app/controllers/inbox_controller.rb::InboxController.index | config/routes.rb:142 |  |  |
|  | . | GET | /inbox/all(/page/:page) |  | app/controllers/inbox_controller.rb::InboxController.all | config/routes.rb:143 |  |  |
|  | . | GET | /inbox/unread |  | app/controllers/inbox_controller.rb::InboxController.unread | config/routes.rb:144 |  |  |
|  | . | GET | /c/:id.json |  | app/controllers/comments_controller.rb::CommentsController.show_short_id | config/routes.rb:146 |  |  |
|  | . | GET | /c/:id |  | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id | config/routes.rb:147 |  |  |
|  | . | GET | /s/:story_id/:title/comments/:id |  | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id | config/routes.rb:150 |  |  |
|  | . | GET | /s/:id/(:title) |  | app/controllers/stories_controller.rb::StoriesController.show | config/routes.rb:152 |  |  |
|  | . | GET | /users |  | app/controllers/users_controller.rb::UsersController.tree | config/routes.rb:154 |  |  |
|  | . | GET | /~:username |  | app/controllers/users_controller.rb::UsersController.show | config/routes.rb:155 |  |  |
|  | . | GET | /~:username/standing |  | app/controllers/users_controller.rb::UsersController.standing | config/routes.rb:156 |  |  |
|  | . | GET | /~:user/stories(/page/:page) |  | app/controllers/home_controller.rb::HomeController.newest_by_user | config/routes.rb:157 |  |  |
|  | . | GET | /~:user/threads |  | app/controllers/comments_controller.rb::CommentsController.user_threads | config/routes.rb:158 |  |  |
|  | . | GET | /~:user/comments.rss |  | app/controllers/comments_controller.rb::CommentsController.user_comments | config/routes.rb:159 |  |  |
|  | . | POST | /~:username/ban |  | app/controllers/users_controller.rb::UsersController.ban | config/routes.rb:161 |  |  |
|  | . | POST | /~:username/unban |  | app/controllers/users_controller.rb::UsersController.unban | config/routes.rb:162 |  |  |
|  | . | POST | /~:username/disable_invitation |  | app/controllers/users_controller.rb::UsersController.disable_invitation | config/routes.rb:163 |  |  |
|  | . | POST | /~:username/enable_invitation |  | app/controllers/users_controller.rb::UsersController.enable_invitation | config/routes.rb:165 |  |  |
| redirect | . | GET | /u |  | config/routes.rb:169 | config/routes.rb:169 |  |  |
| redirect | . | GET | /u/:username |  | config/routes.rb:170 | config/routes.rb:170 |  |  |
| redirect | . | GET | /@:username |  | config/routes.rb:172 | config/routes.rb:172 |  |  |
| redirect | . | GET | /u/:username/standing |  | config/routes.rb:173 | config/routes.rb:173 |  |  |
| redirect | . | GET | /newest/:user |  | config/routes.rb:174 | config/routes.rb:174 |  |  |
| redirect | . | GET | /newest/:user(/page/:page) |  | config/routes.rb:175 | config/routes.rb:175 |  |  |
| redirect | . | GET | /threads/:user |  | config/routes.rb:176 | config/routes.rb:176 |  |  |
|  | . | GET | /avatars/:username_size.png |  | app/controllers/avatars_controller.rb::AvatarsController.show | config/routes.rb:178 |  |  |
|  | . | POST | /avatars/expire |  | app/controllers/avatars_controller.rb::AvatarsController.expire | config/routes.rb:179 |  |  |
|  | . | GET | /story_image/:short_id.png |  | app/controllers/story_image_controller.rb::StoryImageController.show | config/routes.rb:181 |  |  |
|  | . | GET | /settings |  | app/controllers/settings_controller.rb::SettingsController.index | config/routes.rb:183 |  |  |
|  | . | POST | /settings |  | app/controllers/settings_controller.rb::SettingsController.update | config/routes.rb:184 |  |  |
|  | . | POST | /settings/update_avatar_source |  | app/controllers/settings_controller.rb::SettingsController.update_avatar_source | config/routes.rb:185 |  |  |
|  | . | POST | /settings/deactivate |  | app/controllers/settings_controller.rb::SettingsController.deactivate | config/routes.rb:186 |  |  |
|  | . | GET | /settings/2fa |  | app/controllers/settings_controller.rb::SettingsController.twofa | config/routes.rb:187 |  |  |
|  | . | POST | /settings/2fa_auth |  | app/controllers/settings_controller.rb::SettingsController.twofa_auth | config/routes.rb:188 |  |  |
|  | . | GET | /settings/2fa_enroll |  | app/controllers/settings_controller.rb::SettingsController.twofa_enroll | config/routes.rb:189 |  |  |
|  | . | GET | /settings/2fa_verify |  | app/controllers/settings_controller.rb::SettingsController.twofa_verify | config/routes.rb:191 |  |  |
|  | . | POST | /settings/2fa_update |  | app/controllers/settings_controller.rb::SettingsController.twofa_update | config/routes.rb:193 |  |  |
|  | . | POST | /settings/pushover_auth |  | app/controllers/settings_controller.rb::SettingsController.pushover_auth | config/routes.rb:195 |  |  |
|  | . | GET | /settings/pushover_callback |  | app/controllers/settings_controller.rb::SettingsController.pushover_callback | config/routes.rb:196 |  |  |
|  | . | GET | /settings/mastodon_authentication |  | app/controllers/settings_controller.rb::SettingsController.mastodon_authentication | config/routes.rb:197 |  |  |
|  | . | GET | /settings/mastodon_auth |  | app/controllers/settings_controller.rb::SettingsController.mastodon_auth | config/routes.rb:198 |  |  |
|  | . | GET | /settings/mastodon_callback |  | app/controllers/settings_controller.rb::SettingsController.mastodon_callback | config/routes.rb:199 |  |  |
|  | . | POST | /settings/mastodon_disconnect |  | app/controllers/settings_controller.rb::SettingsController.mastodon_disconnect | config/routes.rb:200 |  |  |
|  | . | GET | /settings/github_auth |  | app/controllers/settings_controller.rb::SettingsController.github_auth | config/routes.rb:201 |  |  |
|  | . | GET | /settings/github_callback |  | app/controllers/settings_controller.rb::SettingsController.github_callback | config/routes.rb:202 |  |  |
|  | . | POST | /settings/github_disconnect |  | app/controllers/settings_controller.rb::SettingsController.github_disconnect | config/routes.rb:203 |  |  |
|  | . | GET | /filters |  | app/controllers/filters_controller.rb::FiltersController.index | config/routes.rb:205 |  |  |
|  | . | POST | /filters |  | app/controllers/filters_controller.rb::FiltersController.update | config/routes.rb:206 |  |  |
|  | . | GET | /tags |  | app/controllers/tags_controller.rb::TagsController.index | config/routes.rb:208 |  |  |
|  | . | GET | /categories/new |  | app/controllers/categories_controller.rb::CategoriesController.new | config/routes.rb:210 |  |  |
|  | . | GET | /categories/:category_name/edit |  | app/controllers/categories_controller.rb::CategoriesController.edit | config/routes.rb:211 |  |  |
|  | . | GET | /categories/:category |  | app/controllers/home_controller.rb::HomeController.category | config/routes.rb:212 |  |  |
|  | . | POST | /categories |  | app/controllers/categories_controller.rb::CategoriesController.create | config/routes.rb:213 |  |  |
|  | . | POST | /categories/:category_name |  | app/controllers/categories_controller.rb::CategoriesController.update | config/routes.rb:214 |  |  |
|  | . | POST | /invitations |  | app/controllers/invitations_controller.rb::InvitationsController.create | config/routes.rb:216 |  |  |
|  | . | GET | /invitations |  | app/controllers/invitations_controller.rb::InvitationsController.index | config/routes.rb:217 |  |  |
|  | . | GET | /invitations/request |  | app/controllers/invitations_controller.rb::InvitationsController.build | config/routes.rb:218 |  |  |
|  | . | POST | /invitations/create_by_request |  | app/controllers/invitations_controller.rb::InvitationsController.create_by_request | config/routes.rb:219 |  |  |
|  | . | GET | /invitations/confirm/:code |  | app/controllers/invitations_controller.rb::InvitationsController.confirm_email | config/routes.rb:221 |  |  |
|  | . | POST | /invitations/send_for_request |  | app/controllers/invitations_controller.rb::InvitationsController.send_for_request | config/routes.rb:222 |  |  |
|  | . | GET | /invitations/:invitation_code |  | app/controllers/signup_controller.rb::SignupController.invited | config/routes.rb:224 |  |  |
|  | . | POST | /invitations/delete_request |  | app/controllers/invitations_controller.rb::InvitationsController.delete_request | config/routes.rb:225 |  |  |
|  | . | GET | /hat_requests | resources :hat_requests | app/controllers/hat_requests_controller.rb::HatRequestsController.index | config/routes.rb:228 |  |  |
|  | . | GET | /hat_requests/new | resources :hat_requests | app/controllers/hat_requests_controller.rb::HatRequestsController.new | config/routes.rb:228 |  |  |
|  | . | POST | /hat_requests | resources :hat_requests | app/controllers/hat_requests_controller.rb::HatRequestsController.create | config/routes.rb:228 |  |  |
|  | . | POST | /hat_requests/:id/approve | post :approve | app/controllers/hat_requests_controller.rb::HatRequestsController.approve | config/routes.rb:230 |  |  |
|  | . | POST | /hat_requests/:id/reject | post :reject | app/controllers/hat_requests_controller.rb::HatRequestsController.reject | config/routes.rb:231 |  |  |
|  | . | GET | /hats | resources :hats | app/controllers/hats_controller.rb::HatsController.index | config/routes.rb:234 |  |  |
|  | . | GET | /hats/:id/edit | resources :hats | app/controllers/hats_controller.rb::HatsController.edit | config/routes.rb:234 |  |  |
|  | . | GET | /hats/:id/doff | get :doff | app/controllers/hats_controller.rb::HatsController.doff | config/routes.rb:236 |  |  |
|  | . | POST | /hats/:id/doff_by_user | post :doff_by_user | app/controllers/hats_controller.rb::HatsController.doff_by_user | config/routes.rb:237 |  |  |
|  | . | POST | /hats/:id/update_in_place | post :update_in_place | app/controllers/hats_controller.rb::HatsController.update_in_place | config/routes.rb:238 |  |  |
|  | . | POST | /hats/:id/update_by_recreating | post :update_by_recreating | app/controllers/hats_controller.rb::HatsController.update_by_recreating | config/routes.rb:239 |  |  |
|  | . | GET | /moderations |  | app/controllers/moderations_controller.rb::ModerationsController.index | config/routes.rb:243 |  |  |
|  | . | GET | /moderations/page/:page |  | app/controllers/moderations_controller.rb::ModerationsController.index | config/routes.rb:244 |  |  |
|  | . | GET | /moderators |  | app/controllers/users_controller.rb::UsersController.tree | config/routes.rb:245 |  |  |
|  | . | GET | /mod_mails | resources :mod_mails | app/controllers/mod_mails_controller.rb::ModMailsController.index | config/routes.rb:247 |  |  |
|  | . | GET | /mod_mails/:id | resources :mod_mails | app/controllers/mod_mails_controller.rb::ModMailsController.show | config/routes.rb:247 |  |  |
|  | . | POST | /mod_mail_messages | resources :mod_mail_messages | app/controllers/mod_mail_messages_controller.rb::ModMailMessagesController.create | config/routes.rb:248 |  |  |
|  | . | GET | /mod | activities#index | app/controllers/mod/activities_controller.rb::Mod::ActivitiesController.index | config/routes.rb:252 |  |  |
|  | . | GET | /mod/flagged_stories/:period | flagged_stories/:period | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_stories | config/routes.rb:253 |  |  |
|  | . | GET | /mod/flagged_comments/:period | flagged_comments/:period | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_comments | config/routes.rb:254 |  |  |
|  | . | GET | /mod/commenters/:period | commenters/:period | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.commenters | config/routes.rb:255 |  |  |
|  | . | GET | /mod/hotspots/:period | hotspots/:period | app/controllers/mod/hotspots_controller.rb::Mod::HotspotsController.index | config/routes.rb:256 |  |  |
| redirect | . | GET | /mod/notes(/:period) | notes(/:period) | config/routes.rb:259 | config/routes.rb:259 |  |  |
|  | . | POST | /mod/notes | notes#create | app/controllers/mod/notes_controller.rb::Mod::NotesController.create | config/routes.rb:260 |  |  |
|  | . | DELETE | /mod/comments/:id | resources :comments | app/controllers/mod/comments_controller.rb::Mod::CommentsController.destroy | config/routes.rb:263 |  |  |
|  | . | POST | /mod/domains | resources :domains | app/controllers/mod/domains_controller.rb::Mod::DomainsController.create | config/routes.rb:265 |  |  |
|  | . | GET | /mod/domains/:id/edit | resources :domains | app/controllers/mod/domains_controller.rb::Mod::DomainsController.edit | config/routes.rb:265 |  |  |
|  | . | PATCH | /mod/domains/:id | resources :domains | app/controllers/mod/domains_controller.rb::Mod::DomainsController.update | config/routes.rb:265 |  | PUT |
|  | . | PATCH | /mod/domains_ban/:id | /domains_ban/:id | app/controllers/mod/domains_ban_controller.rb::Mod::DomainsBanController.update | config/routes.rb:266 |  |  |
|  | . | POST | /mod/domains_ban/:id | /domains_ban/:id | app/controllers/mod/domains_ban_controller.rb::Mod::DomainsBanController.create_and_ban | config/routes.rb:267 |  |  |
|  | . | GET | /mod/origins/:identifier/edit | resources :origins | app/controllers/mod/origins_controller.rb::Mod::OriginsController.edit | config/routes.rb:270 |  |  |
|  | . | PATCH | /mod/origins_ban/:identifier | /origins_ban/:identifier | app/controllers/mod/origins_ban_controller.rb::Mod::OriginsBanController.update | config/routes.rb:271 |  |  |
|  | . | POST | /mod/origins_ban/:identifier | /origins_ban/:identifier | app/controllers/mod/origins_ban_controller.rb::Mod::OriginsBanController.create_and_ban | config/routes.rb:272 |  |  |
|  | . | GET | /mod/mails | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.index | config/routes.rb:274 |  |  |
|  | . | GET | /mod/mails/new | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.new | config/routes.rb:274 |  |  |
|  | . | POST | /mod/mails | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.create | config/routes.rb:274 |  |  |
|  | . | GET | /mod/mails/:id | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.show | config/routes.rb:274 |  |  |
|  | . | GET | /mod/mails/:id/edit | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.edit | config/routes.rb:274 |  |  |
|  | . | PATCH | /mod/mails/:id | resources :mails | app/controllers/mod/mails_controller.rb::Mod::MailsController.update | config/routes.rb:274 |  | PUT |
|  | . | POST | /mod/mail_messages | resources :mail_messages | app/controllers/mod/mail_messages_controller.rb::Mod::MailMessagesController.create | config/routes.rb:275 |  |  |
|  | . | GET | /mod/reparents/new | resources :reparents | app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.new | config/routes.rb:276 |  |  |
|  | . | POST | /mod/reparents | resources :reparents | app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.create | config/routes.rb:276 |  |  |
|  | . | GET | /mod/stories/:id/edit | resources :stories | app/controllers/mod/stories_controller.rb::Mod::StoriesController.edit | config/routes.rb:277 |  |  |
|  | . | PATCH | /mod/stories/:id | resources :stories | app/controllers/mod/stories_controller.rb::Mod::StoriesController.update | config/routes.rb:277 |  | PUT |
|  | . | PATCH | /mod/stories/:story_id/undelete | patch "undelete" | app/controllers/mod/stories_controller.rb::Mod::StoriesController.undelete | config/routes.rb:278 |  |  |
|  | . | PATCH | /mod/stories/:story_id/destroy | patch "destroy" | app/controllers/mod/stories_controller.rb::Mod::StoriesController.destroy | config/routes.rb:279 |  |  |
|  | . | POST | /mod/tags | resources :tags | app/controllers/mod/tags_controller.rb::Mod::TagsController.create | config/routes.rb:281 |  |  |
|  | . | GET | /mod/tags/new | resources :tags | app/controllers/mod/tags_controller.rb::Mod::TagsController.new | config/routes.rb:281 |  |  |
|  | . | GET | /mod/tags/:id/edit | resources :tags | app/controllers/mod/tags_controller.rb::Mod::TagsController.edit | config/routes.rb:281 |  |  |
|  | . | PATCH | /mod/tags/:id | resources :tags | app/controllers/mod/tags_controller.rb::Mod::TagsController.update | config/routes.rb:281 |  | PUT |
|  | . | GET | /privacy |  | app/controllers/about_controller.rb::AboutController.privacy | config/routes.rb:284 |  |  |
|  | . | GET | /about |  | app/controllers/about_controller.rb::AboutController.about | config/routes.rb:285 |  |  |
|  | . | GET | /chat |  | app/controllers/about_controller.rb::AboutController.chat | config/routes.rb:286 |  |  |
|  | . | GET | /stats |  | app/controllers/stats_controller.rb::StatsController.index | config/routes.rb:288 |  |  |
|  | . | GET | /banned-ips |  | app/controllers/banned_ips_controller.rb::BannedIpsController.index | config/routes.rb:290 |  |  |
|  | . | GET | /cabinet |  | app/controllers/cabinet_controller.rb::CabinetController.index | config/routes.rb:292 |  |  |
| mounted engine | . | * | /jobs |  | app/controllers/jobs_mod_controller.rb::JobsModController | config/routes.rb:295 |  |  |
| framework | . | POST | /rails/action_mailbox/relay/inbound_emails |  | app/mailboxes/application_mailbox.rb::ApplicationMailbox | script/lobsters-ingress:14 |  |  |

### page

| module | template | rendered_by | route | title | also |
| --- | --- | --- | --- | --- | --- |
| . | app/views/home/index.html.erb | app/controllers/home_controller.rb::HomeController.index | / | Lobsters | every list of HomeController renders it |
| . | app/views/stories/show.html.erb | app/controllers/stories_controller.rb::StoriesController.show | /s/:id/(:title) | {story title} |  |
| . | app/views/stories/new.html.erb | app/controllers/stories_controller.rb::StoriesController.new | /stories/new | Submit Story |  |
| . | app/views/stories/edit.html.erb | app/controllers/stories_controller.rb::StoriesController.edit | /stories/:id/edit | Edit Story |  |
| . | app/views/suggestions/new.html.erb | app/controllers/suggestions_controller.rb::SuggestionsController.new | /stories/:story_id/suggestions/new | Suggest Story Changes |  |
| . | app/views/comments/index.html.erb | app/controllers/comments_controller.rb::CommentsController.index | /comments | Newest Comments | /upvoted/comments |
| . | app/views/comments/user_threads.html.erb | app/controllers/comments_controller.rb::CommentsController.user_threads | /threads | Your Threads |  |
| . | app/views/search/index.html.erb | app/controllers/search_controller.rb::SearchController.index | /search | Search |  |
| . | app/views/inbox/all.html.erb | app/controllers/inbox_controller.rb::InboxController.all | /inbox/all | Inbox | /inbox/unread |
| . | app/views/messages/index.html.erb | app/controllers/messages_controller.rb::MessagesController.index | /messages | Messages | /messages/sent |
| . | app/views/messages/show.html.erb | app/controllers/messages_controller.rb::MessagesController.show | /messages/:id | {message subject} |  |
| . | app/views/mod_mails/index.html.erb | app/controllers/mod_mails_controller.rb::ModMailsController.index | /mod_mails | ModMail |  |
| . | app/views/mod_mails/show.html.erb | app/controllers/mod_mails_controller.rb::ModMailsController.show | /mod_mails/:id |  |  |
| . | app/views/login/index.html.erb | app/controllers/login_controller.rb::LoginController.index | /login | Login |  |
| . | app/views/login/twofa.html.erb | app/controllers/login_controller.rb::LoginController.twofa | /login/2fa | Login - Two Factor Authentication |  |
| . | app/views/login/forgot_password.html.erb | app/controllers/login_controller.rb::LoginController.forgot_password | /login/forgot_password | Reset Password |  |
| . | app/views/login/set_new_password.html.erb | app/controllers/login_controller.rb::LoginController.set_new_password | /login/set_new_password | Set New Password |  |
| . | app/views/signup/index.html.erb | app/controllers/signup_controller.rb::SignupController.index | /signup | Create an Account |  |
| . | app/views/signup/invited.html.erb | app/controllers/signup_controller.rb::SignupController.invited | /invitations/:invitation_code | Signup |  |
| . | app/views/signup/invite.html.erb | app/controllers/signup_controller.rb::SignupController.invite | /signup/invite | Pass Along an Invitation |  |
| . | app/views/invitations/build.html.erb | app/controllers/invitations_controller.rb::InvitationsController.build | /invitations/request | Request an Invitation |  |
| . | app/views/invitations/index.html.erb | app/controllers/invitations_controller.rb::InvitationsController.index | /invitations | Requested Invitations |  |
| . | app/views/settings/index.html.erb | app/controllers/settings_controller.rb::SettingsController.index | /settings | Settings |  |
| . | app/views/settings/mastodon_authentication.html.erb | app/controllers/settings_controller.rb::SettingsController.mastodon_authentication | /settings/mastodon_authentication |  |  |
| . | app/views/settings/twofa.html.erb | app/controllers/settings_controller.rb::SettingsController.twofa | /settings/2fa | Two-Factor Authentication |  |
| . | app/views/settings/twofa_enroll.html.erb | app/controllers/settings_controller.rb::SettingsController.twofa_enroll | /settings/2fa_enroll | Two-Factor Authentication |  |
| . | app/views/settings/twofa_verify.html.erb | app/controllers/settings_controller.rb::SettingsController.twofa_verify | /settings/2fa_verify | Two-Factor Authentication |  |
| . | app/views/filters/index.html.erb | app/controllers/filters_controller.rb::FiltersController.index | /filters | Filtered Tags |  |
| . | app/views/tags/index.html.erb | app/controllers/tags_controller.rb::TagsController.index | /tags | Tags |  |
| . | app/views/categories/new.html.erb | app/controllers/categories_controller.rb::CategoriesController.new | /categories/new | Create Category |  |
| . | app/views/categories/edit.html.erb | app/controllers/categories_controller.rb::CategoriesController.edit | /categories/:category_name/edit | Edit Category |  |
| . | app/views/users/tree.html.erb | app/controllers/users_controller.rb::UsersController.tree | /users | Users |  |
| . | app/views/users/list.html.erb | app/controllers/users_controller.rb::UsersController.tree | /moderators | Moderators and Administrators |  |
| . | app/views/users/show.html.erb | app/controllers/users_controller.rb::UsersController.show | /~:username | {username} |  |
| . | app/views/users/standing.html.erb | app/controllers/users_controller.rb::UsersController.standing | /~:username/standing |  |  |
| . | app/views/users/not_found.html.erb | app/controllers/users_controller.rb::UsersController.load_showing_user | /~:username | User not found |  |
| . | app/views/hats/index.html.erb | app/controllers/hats_controller.rb::HatsController.index | /hats | Hats |  |
| . | app/views/hats/doff.html.erb | app/controllers/hats_controller.rb::HatsController.doff | /hats/:id/doff | Doffing a Hat |  |
| . | app/views/hats/edit.html.erb | app/controllers/hats_controller.rb::HatsController.edit | /hats/:id/edit | Edit a Hat |  |
| . | app/views/hat_requests/index.html.erb | app/controllers/hat_requests_controller.rb::HatRequestsController.index | /hat_requests | Hat Requests |  |
| . | app/views/hat_requests/new.html.erb | app/controllers/hat_requests_controller.rb::HatRequestsController.new | /hat_requests/new | Request a Hat |  |
| . | app/views/moderations/index.html.erb | app/controllers/moderations_controller.rb::ModerationsController.index | /moderations | Moderation Log |  |
| . | app/views/origins/for_domain.html.erb | app/controllers/origins_controller.rb::OriginsController.for_domain | /domains/:id/origins |  |  |
| . | app/views/about/about.html.erb | app/controllers/about_controller.rb::AboutController.about | /about | About |  |
| . | app/views/about/chat.html.erb | app/controllers/about_controller.rb::AboutController.chat | /chat | Chat |  |
| . | app/views/about/privacy.html.erb | app/controllers/about_controller.rb::AboutController.privacy | /privacy | Privacy Policy |  |
| . | app/views/about/404.html.erb | app/controllers/about_controller.rb::AboutController.four_oh_four | /404 | Resource Not Found |  |
| . | app/views/stats/index.html.erb | app/controllers/stats_controller.rb::StatsController.index | /stats | Stats |  |
| . | app/views/banned_ips/index.html.erb | app/controllers/banned_ips_controller.rb::BannedIpsController.index | /banned-ips |  |  |
| . | app/views/cabinet/index.html.erb | app/controllers/cabinet_controller.rb::CabinetController.index | /cabinet |  |  |
| . | app/views/mod/activities/index.html.erb | app/controllers/mod/activities_controller.rb::Mod::ActivitiesController.index | /mod | Mod Activity last 3 months |  |
| . | app/views/mod/flagged/flagged_stories.html.erb | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_stories | /mod/flagged_stories/:period | Flagged Stories |  |
| . | app/views/mod/flagged/flagged_comments.html.erb | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_comments | /mod/flagged_comments/:period | Flagged Comments |  |
| . | app/views/mod/flagged/commenters.html.erb | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.commenters | /mod/commenters/:period | Flagged Commenters |  |
| . | app/views/mod/hotspots/index.html.erb | app/controllers/mod/hotspots_controller.rb::Mod::HotspotsController.index | /mod/hotspots/:period | Hotspots |  |
| . | app/views/mod/mails/index.html.erb | app/controllers/mod/mails_controller.rb::Mod::MailsController.index | /mod/mails |  |  |
| . | app/views/mod/mails/new.html.erb | app/controllers/mod/mails_controller.rb::Mod::MailsController.new | /mod/mails/new |  |  |
| . | app/views/mod/mails/show.html.erb | app/controllers/mod/mails_controller.rb::Mod::MailsController.show | /mod/mails/:id |  |  |
| . | app/views/mod/mails/edit.html.erb | app/controllers/mod/mails_controller.rb::Mod::MailsController.edit | /mod/mails/:id/edit |  |  |
| . | app/views/mod/domains/edit.html.erb | app/controllers/mod/domains_controller.rb::Mod::DomainsController.edit | /mod/domains/:id/edit | Edit Domain {id} |  |
| . | app/views/mod/origins/edit.html.erb | app/controllers/mod/origins_controller.rb::Mod::OriginsController.edit | /mod/origins/:identifier/edit | Edit Origin {identifier} |  |
| . | app/views/mod/reparents/new.html.erb | app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.new | /mod/reparents/new | Reparent {username} |  |
| . | app/views/mod/stories/edit.html.erb | app/controllers/mod/stories_controller.rb::Mod::StoriesController.edit | /mod/stories/:id/edit | Edit Story |  |
| . | app/views/mod/tags/new.html.erb | app/controllers/mod/tags_controller.rb::Mod::TagsController.new | /mod/tags/new | Create Tag |  |
| . | app/views/mod/tags/edit.html.erb | app/controllers/mod/tags_controller.rb::Mod::TagsController.edit | /mod/tags/:id/edit | Edit Tag |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Login | app/views/login/index.html.erb | app/views/login/index.html.erb:16 | POST /login |  |
| Signup | app/views/signup/invited.html.erb | app/views/signup/invited.html.erb:54 | POST /signup |  |
| Skip | app/views/signup/invite.html.erb | app/views/signup/invite.html.erb:11 | GET / |  |
| Send Invitation | app/views/users/_invitationform.html.erb | app/views/users/_invitationform.html.erb:28 | POST /invitations |  |
| Submit | app/views/stories/new.html.erb | app/views/stories/new.html.erb:10 | POST /stories |  |
| Preview | app/views/stories/new.html.erb | app/views/stories/new.html.erb:13 | POST /stories/preview | app/javascript/user.js:759 |
| Fetch Title | app/views/stories/_form.html.erb | app/views/stories/_form.html.erb:15 | POST /stories/fetch_url_attributes | app/javascript/user.js:740 |
| leaving the address field | app/views/stories/_form.html.erb | app/javascript/user.js:763 | POST /stories/check_url_dupe |  |
| Delete | app/views/stories/edit.html.erb | app/views/stories/edit.html.erb:16 | PATCH /stories/:story_id/destroy |  |
| Undelete | app/views/stories/edit.html.erb | app/views/stories/edit.html.erb:12 | PATCH /stories/:story_id/undelete |  |
| upvote arrow of a story | app/views/stories/_listdetail.html.erb | app/javascript/user.js:744 | POST /stories/:story_id/upvote or /unvote |  |
| flag reason of a story | app/views/stories/_listdetail.html.erb | app/javascript/user.js:732 | POST /stories/:story_id/flag |  |
| hide | app/views/stories/_hide.html.erb | app/views/stories/_hide.html.erb:3 | POST /stories/:story_id/hide or /unhide | app/javascript/user.js:755 |
| save | app/views/stories/_save.html.erb | app/views/stories/_save.html.erb:3 | POST /stories/:story_id/save or /unsave | app/javascript/user.js:757 |
| disown (story) | app/views/stories/_singledetail.html.erb | app/views/stories/_singledetail.html.erb:90 | POST /stories/:story_id/disown |  |
| Post or Update | app/views/comments/_commentbox.html.erb | app/views/comments/_commentbox.html.erb:37 | POST /comments or PATCH /comments/:id | app/javascript/user.js:911 |
| Preview (comment) | app/views/comments/_commentbox.html.erb | app/views/comments/_commentbox.html.erb:39 | posts the form with preview | app/javascript/user.js:907 |
| Cancel (comment) | app/views/comments/_commentbox.html.erb | app/views/comments/_commentbox.html.erb:42 | GET /comments/:id | app/javascript/user.js:922 |
| reply | app/views/comments/_comment.html.erb | app/views/comments/_comment.html.erb:134 | GET /comments/:id/reply | app/javascript/user.js:837 |
| edit (comment) | app/views/comments/_comment.html.erb | app/views/comments/_comment.html.erb:95 | GET /comments/:id/edit | app/javascript/user.js:935 |
| delete (comment) | app/views/comments/_comment.html.erb | app/javascript/user.js:951 | POST /comments/:id/delete |  |
| undelete (comment) | app/views/comments/_comment.html.erb | app/javascript/user.js:963 | POST /comments/:id/undelete |  |
| moderator delete (comment) | app/views/comments/_comment.html.erb | app/javascript/user.js:975 | DELETE /mod/comments/:id |  |
| disown (comment) | app/views/comments/_comment.html.erb | app/views/comments/_comment.html.erb:107 | POST /comments/:id/disown | app/javascript/user.js:791 |
| upvote arrow of a comment | app/views/comments/_comment.html.erb | app/views/comments/_comment.html.erb:48 | POST /comments/:id/upvote or /unvote | app/javascript/user.js:902 |
| flag reason of a comment | app/views/comments/_comment.html.erb | app/javascript/user.js:894 | POST /comments/:id/flag |  |
| search form | app/views/search/index.html.erb | app/views/search/index.html.erb:2 | GET /search |  |
| Send Message or Reply | app/views/messages/_form.html.erb | app/views/messages/_form.html.erb:31 | POST /messages |  |
| delete (message) | app/views/messages/show.html.erb | app/views/messages/show.html.erb:21 | DELETE /messages/:id |  |
| keep as new | app/views/messages/show.html.erb | app/views/messages/show.html.erb:25 | POST /messages/:message_id/keep_as_new |  |
| mod note (message) | app/views/messages/show.html.erb | app/views/messages/show.html.erb:30 | POST /messages/:message_id/mod_note |  |
| delete checked messages | app/views/messages/index.html.erb | app/views/messages/index.html.erb:4 | POST /messages/batch_delete |  |
| Save Account Settings | app/views/settings/index.html.erb | app/views/settings/index.html.erb:57 | POST /settings |  |
| Save Avatar Settings | app/views/settings/index.html.erb | app/views/settings/index.html.erb:239 | POST /settings/update_avatar_source |  |
| Expire cache | app/views/settings/index.html.erb | app/views/settings/index.html.erb:229 | POST /avatars/expire |  |
| Yes, Deactivate My Account | app/views/settings/index.html.erb | app/views/settings/index.html.erb:322 | POST /settings/deactivate |  |
| Connect (GitHub) | app/views/settings/index.html.erb | app/views/settings/index.html.erb:263 | GET /settings/github_auth |  |
| Disconnect (GitHub) | app/views/settings/index.html.erb | app/views/settings/index.html.erb:261 | POST /settings/github_disconnect |  |
| Connect (Mastodon) | app/views/settings/index.html.erb | app/views/settings/index.html.erb:277 | GET /settings/mastodon_authentication |  |
| Disconnect (Mastodon) | app/views/settings/index.html.erb | app/views/settings/index.html.erb:275 | POST /settings/mastodon_disconnect |  |
| Pushover button | app/views/settings/index.html.erb | app/views/settings/index.html.erb:247 | POST /settings/pushover_auth |  |
| Verify and Enable | app/views/settings/twofa_enroll.html.erb | app/views/settings/twofa_enroll.html.erb:33 | GET /settings/2fa_verify |  |
| Approve Hat Request | app/views/hat_requests/index.html.erb | app/views/hat_requests/index.html.erb:40 | POST /hat_requests/:id/approve |  |
| Reject Hat Request | app/views/hat_requests/index.html.erb | app/views/hat_requests/index.html.erb:41 | POST /hat_requests/:id/reject |  |
| Edit In-Place | app/views/hats/edit.html.erb | app/views/hats/edit.html.erb:14 | POST /hats/:id/update_in_place |  |
| Doff & Create | app/views/hats/edit.html.erb | app/views/hats/edit.html.erb:15 | POST /hats/:id/update_by_recreating |  |
| ban form | app/views/users/show.html.erb | app/views/users/show.html.erb:261 | POST /~:username/ban |  |
| unban form | app/views/users/show.html.erb | app/views/users/show.html.erb:240 | POST /~:username/unban |  |
| Disable Invites | app/views/users/show.html.erb | app/views/users/show.html.erb:271 | POST /~:username/disable_invitation |  |
| Enable Invites | app/views/users/show.html.erb | app/views/users/show.html.erb:250 | POST /~:username/enable_invitation |  |
| Mod Delete | app/views/mod/stories/edit.html.erb | app/views/mod/stories/edit.html.erb:38 | PATCH /mod/stories/:story_id/destroy |  |
| Undelete (moderator) | app/views/mod/stories/edit.html.erb | app/views/mod/stories/edit.html.erb:34 | PATCH /mod/stories/:story_id/undelete |  |

### main

| module | symbol | how |
| --- | --- | --- |
| . | config.ru | bundle exec rails server runs the Rack application in Puma |
| . | bin/jobs | Solid Queue supervisor: workers, dispatchers and the scheduler |
| . | script/mastodon_post.rb | ruby script/mastodon_post.rb, started by script/lobsters-cron |
| . | script/mail_new_activity.rb | ruby script/mail_new_activity.rb, commented out in script/lobsters-cron |
| . | script/lobsters-ingress | the Postfix pipe of hatchbox/master.cf |
| . | script/lobsters-cron | a cron line of the README |
| . | script/expire_page_cache | a cron line of the README |
| . | script/ban-asn | by hand, as the server operator |
| . | script/detect_metasearch.rb | by hand, on log files |
| . | hatchbox/root-deploy | the systemd service hatchbox/root-deploy.service |
| . | .hatchbox/pre-build | Hatchbox, before a release is built |
| . | .hatchbox/post-deploy | Hatchbox, after a release is deployed |

### scheduled

| module | what | at | every | symbol | note |
| --- | --- | --- | --- | --- | --- |
| . | clears finished jobs | config/recurring.yml:2 | every day at 3:00am, production and development |  |  |
| . | prefills the page cache | config/recurring.yml:5 | every 2 minutes, production | app/jobs/prefill_page_cache_job.rb::PrefillPageCacheJob.perform |  |
| . | expires old read ribbons | config/recurring.yml:8 | every day at 4:00am, production and development | app/models/read_ribbon.rb::ReadRibbon.expire_old_ribbons |  |
| . | caches the flagged commenters | config/recurring.yml:11 | every 15 minutes, production | app/models/flagged_commenters.rb::FlaggedCommenters.commenters |  |
| . | fills the comment averages | config/recurring.yml:14 | every day at 4:00am, production and development | app/models/comment_stat.rb::CommentStat.daily_fill |  |
| . | backs up with restic | config/recurring.yml:17 | every day at 1 am, production | app/jobs/restic_job.rb::ResticJob.perform |  |
| . | writes the sitemap | config/recurring.yml:20 | every day at 2 am, production | config/sitemap.rb |  |
| . | draws the users graph | config/recurring.yml:23 | every day at 12:00am, production and development | app/models/stats.rb::Stats.fill_users_graph_cache |  |
| . | draws the active users graph | config/recurring.yml:26 | every day at 12:03am, production and development | app/models/stats.rb::Stats.fill_active_users_graph_cache |  |
| . | draws the stories graph | config/recurring.yml:29 | every day at 12:06am, production and development | app/models/stats.rb::Stats.fill_stories_graph_cache |  |
| . | draws the comments graph | config/recurring.yml:32 | every day at 12:09am, production and development | app/models/stats.rb::Stats.fill_comments_graph_cache |  |
| . | draws the votes graph | config/recurring.yml:35 | every day at 12:12am, production and development | app/models/stats.rb::Stats.fill_votes_graph_cache |  |
| . | measures the traffic | config/recurring.yml:38 | every 5 minutes, production | app/helpers/traffic_helper.rb::TrafficHelper.cache_traffic |  |
| . | fetches the e-mail blocklist | config/recurring.yml:41 | every 7 days, production | app/jobs/fetch_email_blocklist_job.rb::FetchEmailBlocklistJob.perform | the development entry (line 80) writes command: with the class name instead of class:, so it names the class and does not enqueue the job |
| . | fetches the top-level domains | config/recurring.yml:44 | every 1 month, production and development | app/jobs/fetch_iana_tlds_job.rb::FetchIanaTldsJob.perform |  |
| . | truncates the write-ahead log | config/recurring.yml:47 | every minute, production | app/jobs/wal_checkpoint_job.rb::WalCheckpointJob.perform |  |
| . | refreshes the hotspots | config/recurring.yml:50 | every hour, production and development | app/jobs/hotspot_refresh_job.rb::HotspotRefreshJob.perform |  |
| . | expires the page cache | README.md:106 | * * * * *, a cron line of the documentation | script/expire_page_cache |  |
| . | posts new stories on Mastodon | README.md:107 | */5 * * * *, a cron line of the documentation | script/lobsters-cron |  |

### job

| kind | module | what | symbol | at | queue | enqueued |
| --- | --- | --- | --- | --- | --- | --- |
|  | . |  | app/jobs/notify_comment_job.rb::NotifyCommentJob.perform | app/jobs/notify_comment_job.rb:4 | default | `[{"at": "app/controllers/comments_controller.rb:58"}, {"at": "app/controllers/comments_controller.rb:219"}]` |
|  | . |  | app/jobs/notify_message_job.rb::NotifyMessageJob.perform | app/jobs/notify_message_job.rb:4 | default | `[{"at": "app/controllers/messages_controller.rb:62"}]` |
|  | . |  | app/jobs/notify_mod_mail_message_job.rb::NotifyModMailMessageJob.perform | app/jobs/notify_mod_mail_message_job.rb:4 | default | `[{"at": "app/controllers/mod_mail_messages_controller.rb:10"}, {"at": "app/controllers/mod/mail_messages_controller.rb:6"}]` |
|  | . |  | app/jobs/send_webmention_job.rb::SendWebmentionJob.perform | app/jobs/send_webmention_job.rb:61 | default | `[{"at": "app/controllers/stories_controller.rb:41"}]` |
|  | . |  | app/jobs/create_story_card_job.rb::CreateStoryCardJob.perform | app/jobs/create_story_card_job.rb:5 | default | `[{"at": "app/controllers/stories_controller.rb:44"}, {"at": "app/controllers/stories_controller.rb:235"}]` |
|  | . |  | app/jobs/cache_page_job.rb::CachePageJob.perform | app/jobs/cache_page_job.rb:5 | default or refill_story_pages | `[{"at": "app/controllers/application_controller.rb:134"}, {"at": "app/jobs/prefill_page_cache_job.rb:9"}, {"at": "app/jobs/refill_story_page_cache_job.rb:13"}]` |
|  | . |  | app/jobs/refill_story_page_cache_job.rb::RefillStoryPageCacheJob.perform | app/jobs/refill_story_page_cache_job.rb:5 | default | `[{"at": ".hatchbox/post-deploy:12"}]` |
|  | . |  | app/jobs/hotspot_index_job.rb::HotspotIndexJob.perform | app/jobs/hotspot_index_job.rb:6 | default | `[{"at": "app/models/comment.rb:401"}, {"at": "app/models/comment.rb:547"}]` |
|  | . |  | app/jobs/mastodon_sync_list_job.rb::MastodonSyncListJob.perform | app/jobs/mastodon_sync_list_job.rb:14 | default |  |
| task | . | build |  | lib/tasks/build.rake:42 |  |  |
| task | . | fake_data |  | lib/tasks/fake_data.rake:370 |  |  |
| task | . | bulk_create_users |  | lib/tasks/bulk_create_test_data.rake:2 |  |  |
| task | . | bulk_create_categories |  | lib/tasks/bulk_create_test_data.rake:22 |  |  |
| task | . | bulk_create_tags |  | lib/tasks/bulk_create_test_data.rake:33 |  |  |
| task | . | bulk_create_stories |  | lib/tasks/bulk_create_test_data.rake:70 |  |  |
| task | . | bulk_create_story_texts |  | lib/tasks/bulk_create_test_data.rake:87 |  |  |
| task | . | bulk_create_comments |  | lib/tasks/bulk_create_test_data.rake:99 |  |  |
| task | . | bulk_create_votes |  | lib/tasks/bulk_create_test_data.rake:132 |  |  |
| task | . | data_stats |  | lib/tasks/data_stats.rake:2 |  |  |
| task | . | dump_db |  | lib/tasks/migrate.rake:35 |  |  |
| task | . | load_db |  | lib/tasks/migrate.rake:39 |  |  |
| task | . | backfill_notifications |  | lib/tasks/backfill_notifications.rake:2 |  |  |
| task | . | privacy_wipe, which refuses to run |  | lib/tasks/privacy_wipe.rake:2 |  |  |
| task | . | update_banned_url_shorteners |  | lib/tasks/update_banned_url_shorteners.rake:5 |  |  |

### event

| what | at | runs_in |
| --- | --- | --- |
| an e-mail to the lobsters- address, routed to InboxMailbox | app/mailboxes/application_mailbox.rb:3 |  |
| any other e-mail, routed to BackstopMailbox, which bounces it | app/mailboxes/application_mailbox.rb:5 |  |
| CI on a push to main or a pull request | .github/workflows/check.yml:6 | Github Actions |
| Check Dockerfile Ruby version on a change of .ruby-version or Dockerfile.dev | .github/workflows/check-docker-ruby-version.yml:5 | Github Actions |
| Mark and close stale pull requests, every day | .github/workflows/stale.yml:10 | Github Actions |
| a change of the release folder starts the root deploy | hatchbox/root-deploy.path:5 | systemd |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | config/initializers/rack_attack.rb | config/initializers/rack_attack.rb:30 | Rack middleware, on every request |
| . | config/initializers/reject_spoofed_ips.rb::RejectSpoofedIps.call | config/initializers/reject_spoofed_ips.rb:18 | Rack middleware, on every request |
| . | config/initializers/x_request_token.rb::XRequestToken | config/initializers/x_request_token.rb:37 | Rack middleware, on every request |
| . | app/controllers/concerns/authenticatable.rb::Authenticatable.authenticate_user | app/controllers/concerns/authenticatable.rb:5 | before every action |
| . | app/controllers/application_controller.rb::ApplicationController.set_traffic_style | app/controllers/application_controller.rb:9 | before every action |
| . | app/controllers/application_controller.rb::ApplicationController.clear_session_cookie | app/controllers/application_controller.rb:11 | after every action |
| . | app/controllers/mod/mod_controller.rb::Mod::ModController | app/controllers/mod/mod_controller.rb:4 | before every action under /mod |

### test

| module | at | runner | files | note |
| --- | --- | --- | --- | --- |
| . | spec/controllers | rspec | 6 |  |
| . | spec/css_widely_available_spec.rb:185 | rspec | 1 |  |
| . | spec/extras | rspec | 9 |  |
| . | spec/features | rspec | 18 | Capybara on rack_test, no browser |
| . | spec/helpers | rspec | 3 |  |
| . | spec/jobs | rspec | 8 |  |
| . | spec/mailboxes | rspec | 1 |  |
| . | spec/mailers | rspec | 2 |  |
| . | spec/models | rspec | 29 |  |
| . | spec/requests | rspec | 30 |  |
| . | spec/routing | rspec | 7 |  |
| . | spec/scripts | rspec | 1 |  |
| . | spec/sqlite3_cli_spec.rb:3 | rspec | 1 |  |
| . | spec/tasks | rspec | 1 |  |
| . | test/run_specs_test.rb:2 | rspec | 1 | runs the spec folder from rails test |

## 10. Routes and their callers

| module | method | path | caller | handler | format | inferred | called_by | address |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | GET | / | app/views/layouts/application.html.erb:75 | app/controllers/home_controller.rb::HomeController.index |  |  |  |  |
| . | GET | /active | app/views/layouts/application.html.erb:83 | app/controllers/home_controller.rb::HomeController.active |  |  |  |  |
| . | GET | /recent | app/views/layouts/application.html.erb:84 | app/controllers/home_controller.rb::HomeController.recent |  |  |  |  |
| . | GET | /comments | app/views/layouts/application.html.erb:85 | app/controllers/comments_controller.rb::CommentsController.index |  |  |  |  |
| . | GET | /stories/new | app/views/layouts/application.html.erb:88 | app/controllers/stories_controller.rb::StoriesController.new |  |  |  |  |
| . | GET | /search | app/views/layouts/application.html.erb:91 | app/controllers/search_controller.rb::SearchController.index |  |  |  |  |
| . | GET | /inbox | app/views/layouts/application.html.erb:96 | app/controllers/inbox_controller.rb::InboxController.index |  |  |  |  |
| . | GET | /threads | app/views/layouts/application.html.erb:101 | app/controllers/comments_controller.rb::CommentsController.user_threads |  |  |  |  |
| . | GET | /saved | app/views/layouts/application.html.erb:102 | app/controllers/home_controller.rb::HomeController.saved |  |  |  |  |
| . | GET | /settings | app/views/layouts/application.html.erb:103 | app/controllers/settings_controller.rb::SettingsController.index |  |  |  |  |
| . | GET | /login | app/views/layouts/application.html.erb:105 | app/controllers/login_controller.rb::LoginController.index |  |  |  |  |
| . | GET | /about | app/views/layouts/application.html.erb:143 | app/controllers/about_controller.rb::AboutController.about |  |  |  |  |
| . | GET | /invitations/:invitation_code | app/views/layouts/application.html.erb:145 | app/controllers/signup_controller.rb::SignupController.invited |  |  |  |  |
| . | GET | /invitations | app/views/layouts/application.html.erb:149 | app/controllers/invitations_controller.rb::InvitationsController.index |  |  |  |  |
| . | GET | /tags | app/views/layouts/application.html.erb:151 | app/controllers/tags_controller.rb::TagsController.index |  |  |  |  |
| . | GET | /hat_requests | app/views/layouts/application.html.erb:153 | app/controllers/hat_requests_controller.rb::HatRequestsController.index |  |  |  |  |
| . | GET | /filters | app/views/layouts/application.html.erb:155 | app/controllers/filters_controller.rb::FiltersController.index |  |  |  |  |
| . | GET | /moderations | app/views/layouts/application.html.erb:156 | app/controllers/moderations_controller.rb::ModerationsController.index |  |  |  |  |
| . | GET | /banned-ips | app/views/about/about.html.erb:235 | app/controllers/banned_ips_controller.rb::BannedIpsController.index |  |  |  |  |
| . | GET | /chat | app/views/about/_subnav.html.erb:4 | app/controllers/about_controller.rb::AboutController.chat |  |  |  |  |
| . | GET | /stats | app/views/about/_subnav.html.erb:5 | app/controllers/stats_controller.rb::StatsController.index |  |  |  |  |
| . | GET | /hats | app/views/about/_subnav.html.erb:6 | app/controllers/hats_controller.rb::HatsController.index |  |  |  |  |
| . | GET | /newest | app/views/stories/_subnav.html.erb:3 | app/controllers/home_controller.rb::HomeController.newest |  |  |  |  |
| . | GET | /top(/:length(/page/:page)) | app/views/stories/_subnav.html.erb:4 | app/controllers/home_controller.rb::HomeController.top |  |  |  |  |
| . | GET | /upvoted/stories | app/views/saved/_subnav.html.erb:4 | app/controllers/home_controller.rb::HomeController.upvoted |  |  |  |  |
| . | GET | /upvoted/comments | app/views/saved/_subnav.html.erb:5 | app/controllers/comments_controller.rb::CommentsController.upvoted |  |  |  |  |
| . | GET | /hidden | app/views/saved/_subnav.html.erb:6 | app/controllers/home_controller.rb::HomeController.hidden |  |  |  |  |
| . | GET | /page/:page | app/views/home/index.html.erb:29 | app/controllers/home_controller.rb::HomeController.index |  |  |  |  |
| . | GET | /t/:tag | app/helpers/application_helper.rb:192 | app/controllers/home_controller.rb::HomeController.single_tag |  |  |  |  |
| . | GET | /domains/:id(.:format) | app/views/stories/_listdetail.html.erb:50 | app/controllers/home_controller.rb::HomeController.for_domain |  |  |  |  |
| . | GET | /origins/:identifier(.:format) | app/views/stories/_listdetail.html.erb:48 | app/controllers/home_controller.rb::HomeController.for_origin |  |  |  |  |
| . | GET | /domains/:id/origins | app/views/home/_for_domain.html.erb:7 | app/controllers/origins_controller.rb::OriginsController.for_domain |  |  |  |  |
| . | GET | /categories/:category | app/views/tags/index.html.erb:10 | app/controllers/home_controller.rb::HomeController.category |  |  |  |  |
| . | GET | /rss | app/views/filters/index.html.erb:9 | app/controllers/home_controller.rb::HomeController.index |  |  |  |  |
| . | GET | /comments | app/views/filters/index.html.erb:10 | app/controllers/comments_controller.rb::CommentsController.index | rss |  |  |  |
| . | GET | /~:user/stories(/page/:page) | app/helpers/users_helper.rb:14 | app/controllers/home_controller.rb::HomeController.newest_by_user |  |  |  |  |
| . | GET | /~:user/threads | app/helpers/users_helper.rb:29 | app/controllers/comments_controller.rb::CommentsController.user_threads |  |  |  |  |
| . | GET | /~:username | app/helpers/users_helper.rb:62 | app/controllers/users_controller.rb::UsersController.show |  |  |  |  |
| . | GET | /~:username/standing | app/views/users/_flag_warning.html.erb:4 | app/controllers/users_controller.rb::UsersController.standing |  |  |  |  |
| . | GET | /users | app/views/login/index.html.erb:35 | app/controllers/users_controller.rb::UsersController.tree |  |  |  |  |
| . | GET | /moderators | app/views/messages/show.html.erb:46 | app/controllers/users_controller.rb::UsersController.tree |  |  |  |  |
| . | GET | /avatars/:username_size.png | app/models/user.rb:252 | app/controllers/avatars_controller.rb::AvatarsController.show |  |  |  |  |
| . | GET | /story_image/:short_id.png | app/controllers/stories_controller.rb:186 | app/controllers/story_image_controller.rb::StoryImageController.show |  |  |  |  |
| . | GET | /s/:id/(:title) | app/views/stories/_listdetail.html.erb:117 | app/controllers/stories_controller.rb::StoriesController.show |  |  |  |  |
| . | GET | /stories/:id | app/views/suggestions/new.html.erb:11 | app/controllers/stories_controller.rb::StoriesController.show |  |  |  |  |
| . | GET | /stories/:id/edit | app/views/stories/_listdetail.html.erb:85 | app/controllers/stories_controller.rb::StoriesController.edit |  |  |  |  |
| . | GET | /mod/stories/:id/edit | app/views/stories/_listdetail.html.erb:89 | app/controllers/mod/stories_controller.rb::Mod::StoriesController.edit |  |  |  |  |
| . | GET | /stories/:story_id/suggestions/new | app/views/stories/_listdetail.html.erb:92 | app/controllers/suggestions_controller.rb::SuggestionsController.new |  |  |  |  |
| . | POST | /stories/:story_id/suggestions | app/views/suggestions/new.html.erb:3 | app/controllers/suggestions_controller.rb::SuggestionsController.create |  |  |  |  |
| . | POST | /stories | app/views/stories/new.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.create |  | form_with model: a new Story |  |  |
| . | PATCH | /stories/:id | app/views/stories/edit.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.update |  | form_with model: a saved Story |  |  |
| . | PATCH | /stories/:story_id/undelete | app/views/stories/edit.html.erb:12 | app/controllers/stories_controller.rb::StoriesController.undelete |  |  |  |  |
| . | PATCH | /stories/:story_id/destroy | app/views/stories/edit.html.erb:16 | app/controllers/stories_controller.rb::StoriesController.destroy |  |  |  |  |
| . | POST | /stories/fetch_url_attributes | app/javascript/user.js:264 | app/controllers/stories_controller.rb::StoriesController.fetch_url_attributes |  |  |  |  |
| . | POST | /stories/check_url_dupe | app/javascript/user.js:195 | app/controllers/stories_controller.rb::StoriesController.check_url_dupe |  |  |  |  |
| . | POST | /stories/preview | app/javascript/user.js:358 | app/controllers/stories_controller.rb::StoriesController.preview |  |  |  |  |
| . | POST | /stories/:story_id/upvote | app/javascript/user.js:571 | app/controllers/stories_controller.rb::StoriesController.upvote |  |  |  |  |
| . | POST | /stories/:story_id/unvote | app/javascript/user.js:571 | app/controllers/stories_controller.rb::StoriesController.unvote |  |  |  |  |
| . | POST | /stories/:story_id/flag | app/javascript/user.js:571 | app/controllers/stories_controller.rb::StoriesController.flag |  |  |  |  |
| . | POST | /stories/:story_id/hide | app/views/stories/_hide.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.hide |  |  |  |  |
| . | POST | /stories/:story_id/unhide | app/views/stories/_hide.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.unhide |  |  |  |  |
| . | POST | /stories/:story_id/unhide | app/views/stories/show.html.erb:45 | app/controllers/stories_controller.rb::StoriesController.unhide |  |  |  |  |
| . | POST | /stories/:story_id/save | app/views/stories/_save.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.save |  |  |  |  |
| . | POST | /stories/:story_id/unsave | app/views/stories/_save.html.erb:3 | app/controllers/stories_controller.rb::StoriesController.unsave |  |  |  |  |
| . | POST | /stories/:story_id/disown | app/views/stories/_singledetail.html.erb:90 | app/controllers/stories_controller.rb::StoriesController.disown |  |  |  |  |
| . | POST | /comments | app/views/comments/_commentbox.html.erb:4 | app/controllers/comments_controller.rb::CommentsController.create |  | form_with url: a new Comment |  |  |
| . | PATCH | /comments/:id | app/views/comments/_commentbox.html.erb:4 | app/controllers/comments_controller.rb::CommentsController.update |  | form_with url: a saved Comment, with a hidden method field |  |  |
| . | GET | /comments/:id | app/javascript/user.js:926 | app/controllers/comments_controller.rb::CommentsController.show |  |  |  |  |
| . | GET | /comments/:id/edit | app/javascript/user.js:941 | app/controllers/comments_controller.rb::CommentsController.edit |  |  |  |  |
| . | GET | /comments/:id/edit | app/views/comments/_comment.html.erb:95 | app/controllers/comments_controller.rb::CommentsController.edit |  |  |  |  |
| . | GET | /comments/:id/reply | app/javascript/user.js:869 | app/controllers/comments_controller.rb::CommentsController.reply |  |  |  |  |
| . | GET | /comments/:id/reply | app/views/comments/_comment.html.erb:134 | app/controllers/comments_controller.rb::CommentsController.reply |  |  |  |  |
| . | POST | /comments/:id/upvote | app/views/comments/_comment.html.erb:48 | app/controllers/comments_controller.rb::CommentsController.upvote |  |  |  |  |
| . | POST | /comments/:id/unvote | app/views/comments/_comment.html.erb:48 | app/controllers/comments_controller.rb::CommentsController.unvote |  |  |  |  |
| . | POST | /comments/:id/flag | app/javascript/user.js:641 | app/controllers/comments_controller.rb::CommentsController.flag |  |  |  |  |
| . | POST | /comments/:id/delete | app/javascript/user.js:956 | app/controllers/comments_controller.rb::CommentsController.delete |  |  |  |  |
| . | POST | /comments/:id/undelete | app/javascript/user.js:968 | app/controllers/comments_controller.rb::CommentsController.undelete |  |  |  |  |
| . | DELETE | /mod/comments/:id | app/javascript/user.js:985 | app/controllers/mod/comments_controller.rb::Mod::CommentsController.destroy |  |  |  |  |
| . | POST | /comments/:id/disown | app/views/comments/_comment.html.erb:107 | app/controllers/comments_controller.rb::CommentsController.disown |  |  |  |  |
| . | POST | /comments/:id/disown | app/views/comments/_comment.html.erb:117 | app/controllers/comments_controller.rb::CommentsController.disown |  |  |  |  |
| . | GET | /c/:id | app/views/comments/_comment.html.erb:86 | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id |  |  |  |  |
| . | GET | /c/:id | app/views/email_reply_mailer/reply.text.erb:5 | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id |  |  |  |  |
| . | GET | /c/:id | app/views/email_reply_mailer/mention.text.erb:5 | app/controllers/comments_controller.rb::CommentsController.redirect_from_short_id |  |  |  |  |
| . | GET | /search | app/views/search/index.html.erb:2 | app/controllers/search_controller.rb::SearchController.index |  |  |  |  |
| . | GET | /search | app/views/search/index.html.erb:162 | app/controllers/search_controller.rb::SearchController.index |  |  |  |  |
| . | GET | /inbox/all(/page/:page) | app/views/messages/_subnav.html.erb:3 | app/controllers/inbox_controller.rb::InboxController.all |  |  |  |  |
| . | GET | /inbox/unread | app/views/messages/_subnav.html.erb:4 | app/controllers/inbox_controller.rb::InboxController.unread |  |  |  |  |
| . | GET | /messages | app/views/messages/_subnav.html.erb:5 | app/controllers/messages_controller.rb::MessagesController.index |  |  |  |  |
| . | GET | /messages/sent | app/views/messages/_subnav.html.erb:6 | app/controllers/messages_controller.rb::MessagesController.sent |  |  |  |  |
| . | GET | /mod_mails | app/views/messages/_subnav.html.erb:7 | app/controllers/mod_mails_controller.rb::ModMailsController.index |  |  |  |  |
| . | GET | /messages | app/views/users/show.html.erb:6 | app/controllers/messages_controller.rb::MessagesController.index |  |  |  |  |
| . | GET | /messages/:id | app/views/messages/index.html.erb:30 | app/controllers/messages_controller.rb::MessagesController.show |  |  |  |  |
| . | GET | /messages/:id | app/views/email_message_mailer/notify.text.erb:3 | app/controllers/messages_controller.rb::MessagesController.show |  |  |  |  |
| . | POST | /messages | app/views/messages/_form.html.erb:2 | app/controllers/messages_controller.rb::MessagesController.create |  | form_with model: a new Message |  |  |
| . | POST | /messages/batch_delete | app/views/messages/index.html.erb:4 | app/controllers/messages_controller.rb::MessagesController.batch_delete |  |  |  |  |
| . | DELETE | /messages/:id | app/views/messages/show.html.erb:21 | app/controllers/messages_controller.rb::MessagesController.destroy |  |  |  |  |
| . | POST | /messages/:message_id/keep_as_new | app/views/messages/show.html.erb:25 | app/controllers/messages_controller.rb::MessagesController.keep_as_new |  |  |  |  |
| . | POST | /messages/:message_id/mod_note | app/views/messages/show.html.erb:30 | app/controllers/messages_controller.rb::MessagesController.mod_note |  |  |  |  |
| . | GET | /mod_mails/:id | app/views/mod_mails/index.html.erb:17 | app/controllers/mod_mails_controller.rb::ModMailsController.show |  |  |  |  |
| . | GET | /mod_mails/:id | app/views/email_mod_mail_message_mailer/notify.text.erb:3 | app/controllers/mod_mails_controller.rb::ModMailsController.show |  |  |  |  |
| . | POST | /mod_mail_messages | app/views/mod_mail_messages/_form.html.erb:1 | app/controllers/mod_mail_messages_controller.rb::ModMailMessagesController.create |  | form_with model: a new ModMailMessage |  |  |
| . | POST | /login | app/views/login/index.html.erb:8 | app/controllers/login_controller.rb::LoginController.login |  |  |  |  |
| . | GET | /login/forgot_password | app/views/login/index.html.erb:20 | app/controllers/login_controller.rb::LoginController.forgot_password |  |  |  |  |
| . | GET | /invitations/request | app/views/login/index.html.erb:29 | app/controllers/invitations_controller.rb::InvitationsController.build |  |  |  |  |
| . | POST | /login/2fa_verify | app/views/login/twofa.html.erb:1 | app/controllers/login_controller.rb::LoginController.twofa_verify |  |  |  |  |
| . | POST | /login/reset_password | app/views/login/forgot_password.html.erb:6 | app/controllers/login_controller.rb::LoginController.reset_password |  |  |  |  |
| . | POST | /login/set_new_password | app/views/login/set_new_password.html.erb:1 | app/controllers/login_controller.rb::LoginController.set_new_password |  |  |  |  |
| . | GET | /login/set_new_password | app/views/password_reset_mailer/password_reset_link.text.erb:7 | app/controllers/login_controller.rb::LoginController.set_new_password |  |  |  |  |
| . | GET | /login/2fa | app/controllers/login_controller.rb:77 | app/controllers/login_controller.rb::LoginController.twofa |  |  |  |  |
| . | POST | /logout | app/views/settings/index.html.erb:5 | app/controllers/login_controller.rb::LoginController.logout |  |  |  |  |
| . | POST | /signup | app/views/signup/invited.html.erb:1 | app/controllers/signup_controller.rb::SignupController.signup |  |  |  |  |
| . | GET | /signup | app/controllers/signup_controller.rb:33 | app/controllers/signup_controller.rb::SignupController.index |  |  |  |  |
| . | GET | /signup/invite | app/controllers/signup_controller.rb:69 | app/controllers/signup_controller.rb::SignupController.invite |  |  |  |  |
| . | GET | /invitations/:invitation_code | app/views/invitation_mailer/invitation.text.erb:7 | app/controllers/signup_controller.rb::SignupController.invited |  |  |  |  |
| . | POST | /invitations | app/views/users/_invitationform.html.erb:15 | app/controllers/invitations_controller.rb::InvitationsController.create |  |  |  |  |
| . | POST | /invitations/create_by_request | app/views/invitations/build.html.erb:14 | app/controllers/invitations_controller.rb::InvitationsController.create_by_request |  |  |  |  |
| . | GET | /invitations/confirm/:code | app/views/invitation_request_mailer/invitation_request.text.erb:13 | app/controllers/invitations_controller.rb::InvitationsController.confirm_email |  |  |  |  |
| . | POST | /invitations/send_for_request | app/views/invitations/index.html.erb:24 | app/controllers/invitations_controller.rb::InvitationsController.send_for_request |  |  |  |  |
| . | POST | /invitations/delete_request | app/views/invitations/index.html.erb:28 | app/controllers/invitations_controller.rb::InvitationsController.delete_request |  |  |  |  |
| . | POST | /settings | app/views/settings/index.html.erb:11 | app/controllers/settings_controller.rb::SettingsController.update |  |  |  |  |
| . | GET | /settings/2fa | app/views/settings/index.html.erb:80 | app/controllers/settings_controller.rb::SettingsController.twofa |  |  |  |  |
| . | POST | /avatars/expire | app/views/settings/index.html.erb:229 | app/controllers/avatars_controller.rb::AvatarsController.expire |  |  |  |  |
| . | POST | /settings/update_avatar_source | app/views/settings/index.html.erb:232 | app/controllers/settings_controller.rb::SettingsController.update_avatar_source |  |  |  |  |
| . | POST | /settings/pushover_auth | app/views/settings/index.html.erb:247 | app/controllers/settings_controller.rb::SettingsController.pushover_auth |  |  |  |  |
| . | GET | /settings/pushover_callback | app/controllers/settings_controller.rb:162 | app/controllers/settings_controller.rb::SettingsController.pushover_callback |  |  | Pushover |  |
| . | POST | /settings/github_disconnect | app/views/settings/index.html.erb:261 | app/controllers/settings_controller.rb::SettingsController.github_disconnect |  |  |  |  |
| . | GET | /settings/github_auth | app/views/settings/index.html.erb:263 | app/controllers/settings_controller.rb::SettingsController.github_auth |  |  |  |  |
| . | POST | /settings/mastodon_disconnect | app/views/settings/index.html.erb:275 | app/controllers/settings_controller.rb::SettingsController.mastodon_disconnect |  |  |  |  |
| . | GET | /settings/mastodon_authentication | app/views/settings/index.html.erb:277 | app/controllers/settings_controller.rb::SettingsController.mastodon_authentication |  |  |  |  |
| . | GET | /settings/mastodon_auth | app/views/settings/mastodon_authentication.html.erb:7 | app/controllers/settings_controller.rb::SettingsController.mastodon_auth |  |  |  |  |
| . | GET | /settings/mastodon_callback | app/models/mastodon_app.rb:15 | app/controllers/settings_controller.rb::SettingsController.mastodon_callback |  |  | Mastodon |  |
| . | POST | /settings/deactivate | app/views/settings/index.html.erb:295 | app/controllers/settings_controller.rb::SettingsController.deactivate |  |  |  |  |
| . | POST | /settings/2fa_auth | app/views/settings/twofa.html.erb:7 | app/controllers/settings_controller.rb::SettingsController.twofa_auth |  |  |  |  |
| . | GET | /settings/2fa_enroll | app/controllers/settings_controller.rb:82 | app/controllers/settings_controller.rb::SettingsController.twofa_enroll |  |  |  |  |
| . | GET | /settings/2fa_verify | app/views/settings/twofa_enroll.html.erb:33 | app/controllers/settings_controller.rb::SettingsController.twofa_verify |  |  |  |  |
| . | POST | /settings/2fa_update | app/views/settings/twofa_verify.html.erb:7 | app/controllers/settings_controller.rb::SettingsController.twofa_update |  |  |  |  |
| . | POST | /filters | app/views/filters/index.html.erb:21 | app/controllers/filters_controller.rb::FiltersController.update |  |  |  |  |
| . | GET | /categories/:category_name/edit | app/views/tags/index.html.erb:13 | app/controllers/categories_controller.rb::CategoriesController.edit |  |  |  |  |
| . | GET | /mod/tags/:id/edit | app/views/tags/index.html.erb:31 | app/controllers/mod/tags_controller.rb::Mod::TagsController.edit |  |  |  |  |
| . | GET | /mod/tags/new | app/views/tags/index.html.erb:41 | app/controllers/mod/tags_controller.rb::Mod::TagsController.new |  |  |  |  |
| . | GET | /categories/new | app/views/tags/index.html.erb:42 | app/controllers/categories_controller.rb::CategoriesController.new |  |  |  |  |
| . | POST | /categories | app/views/categories/_form.html.erb:2 | app/controllers/categories_controller.rb::CategoriesController.create |  |  |  |  |
| . | POST | /categories/:category_name | app/views/categories/_form.html.erb:2 | app/controllers/categories_controller.rb::CategoriesController.update |  |  |  |  |
| . | POST | /mod/tags | app/views/mod/tags/_form.html.erb:2 | app/controllers/mod/tags_controller.rb::Mod::TagsController.create |  | form_with model: [:mod, a new Tag] |  |  |
| . | PATCH | /mod/tags/:id | app/views/mod/tags/_form.html.erb:2 | app/controllers/mod/tags_controller.rb::Mod::TagsController.update |  | form_with model: [:mod, a saved Tag] |  |  |
| . | GET | /hat_requests/new | app/views/hats/index.html.erb:11 | app/controllers/hat_requests_controller.rb::HatRequestsController.new |  |  |  |  |
| . | POST | /hat_requests | app/views/hat_requests/new.html.erb:27 | app/controllers/hat_requests_controller.rb::HatRequestsController.create |  |  |  |  |
| . | POST | /hat_requests/:id/approve | app/views/hat_requests/index.html.erb:40 | app/controllers/hat_requests_controller.rb::HatRequestsController.approve |  |  |  |  |
| . | POST | /hat_requests/:id/reject | app/views/hat_requests/index.html.erb:41 | app/controllers/hat_requests_controller.rb::HatRequestsController.reject |  |  |  |  |
| . | GET | /hats/:id/edit | app/views/hats/index.html.erb:43 | app/controllers/hats_controller.rb::HatsController.edit |  |  |  |  |
| . | GET | /hats/:id/doff | app/views/users/show.html.erb:97 | app/controllers/hats_controller.rb::HatsController.doff |  |  |  |  |
| . | POST | /hats/:id/doff_by_user | app/views/hats/doff.html.erb:1 | app/controllers/hats_controller.rb::HatsController.doff_by_user |  |  |  |  |
| . | POST | /hats/:id/update_in_place | app/views/hats/edit.html.erb:14 | app/controllers/hats_controller.rb::HatsController.update_in_place |  |  |  |  |
| . | POST | /hats/:id/update_by_recreating | app/views/hats/edit.html.erb:15 | app/controllers/hats_controller.rb::HatsController.update_by_recreating |  |  |  |  |
| . | GET | /moderations | app/views/moderations/index.html.erb:2 | app/controllers/moderations_controller.rb::ModerationsController.index |  |  |  |  |
| . | POST | /mod/notes | app/views/users/show.html.erb:206 | app/controllers/mod/notes_controller.rb::Mod::NotesController.create |  | form_with model: a new ModNote |  |  |
| . | POST | /~:username/unban | app/views/users/show.html.erb:240 | app/controllers/users_controller.rb::UsersController.unban |  |  |  |  |
| . | POST | /~:username/enable_invitation | app/views/users/show.html.erb:250 | app/controllers/users_controller.rb::UsersController.enable_invitation |  |  |  |  |
| . | POST | /~:username/ban | app/views/users/show.html.erb:261 | app/controllers/users_controller.rb::UsersController.ban |  |  |  |  |
| . | POST | /~:username/disable_invitation | app/views/users/show.html.erb:271 | app/controllers/users_controller.rb::UsersController.disable_invitation |  |  |  |  |
| . | GET | /mod/reparents/new | app/views/users/show.html.erb:277 | app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.new |  |  |  |  |
| . | POST | /mod/reparents | app/views/mod/reparents/new.html.erb:3 | app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.create |  |  |  |  |
| . | GET | /mod | app/views/mod/_subnav.html.erb:4 | app/controllers/mod/activities_controller.rb::Mod::ActivitiesController.index |  |  |  |  |
| . | GET | /mod/flagged_stories/:period | app/views/mod/_subnav.html.erb:6 | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_stories |  |  |  |  |
| . | GET | /mod/flagged_comments/:period | app/views/mod/_subnav.html.erb:7 | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.flagged_comments |  |  |  |  |
| . | GET | /mod/hotspots/:period | app/views/mod/_subnav.html.erb:8 | app/controllers/mod/hotspots_controller.rb::Mod::HotspotsController.index |  |  |  |  |
| . | GET | /mod/commenters/:period | app/views/mod/_subnav.html.erb:9 | app/controllers/mod/flagged_controller.rb::Mod::FlaggedController.commenters |  |  |  |  |
| . | GET | /mod/mails | app/views/mod/mails/show.html.erb:5 | app/controllers/mod/mails_controller.rb::Mod::MailsController.index |  |  |  |  |
| . | GET | /mod/mails/new | app/views/mod/mails/index.html.erb:12 | app/controllers/mod/mails_controller.rb::Mod::MailsController.new |  |  |  |  |
| . | GET | /mod/mails/:id | app/views/mod/mails/index.html.erb:7 | app/controllers/mod/mails_controller.rb::Mod::MailsController.show |  |  |  |  |
| . | GET | /mod/mails/:id/edit | app/views/mod/mails/show.html.erb:4 | app/controllers/mod/mails_controller.rb::Mod::MailsController.edit |  |  |  |  |
| . | POST | /mod/mails | app/views/mod/mails/_form.html.erb:1 | app/controllers/mod/mails_controller.rb::Mod::MailsController.create |  | form_with model: [:mod, a new ModMail] |  |  |
| . | PATCH | /mod/mails/:id | app/views/mod/mails/_form.html.erb:1 | app/controllers/mod/mails_controller.rb::Mod::MailsController.update |  | form_with model: [:mod, a saved ModMail] |  |  |
| . | POST | /mod/mail_messages | app/views/mod/mail_messages/_form.html.erb:1 | app/controllers/mod/mail_messages_controller.rb::Mod::MailMessagesController.create |  | form_with model: [:mod, a new ModMailMessage] |  |  |
| . | GET | /mod/domains/:id/edit | app/views/home/_for_domain.html.erb:10 | app/controllers/mod/domains_controller.rb::Mod::DomainsController.edit |  |  |  |  |
| . | PATCH | /mod/domains/:id | app/views/mod/domains/edit.html.erb:4 | app/controllers/mod/domains_controller.rb::Mod::DomainsController.update |  | form_with model: [:mod, a saved Domain] |  |  |
| . | POST | /mod/domains | app/views/mod/domains/edit.html.erb:4 | app/controllers/mod/domains_controller.rb::Mod::DomainsController.create |  | form_with model: [:mod, a new Domain] |  |  |
| . | POST | /mod/domains_ban/:id | app/views/mod/domains/edit.html.erb:52 | app/controllers/mod/domains_ban_controller.rb::Mod::DomainsBanController.create_and_ban |  |  |  |  |
| . | PATCH | /mod/domains_ban/:id | app/views/mod/domains/edit.html.erb:52 | app/controllers/mod/domains_ban_controller.rb::Mod::DomainsBanController.update |  |  |  |  |
| . | GET | /mod/origins/:identifier/edit | app/views/home/_for_origin.html.erb:7 | app/controllers/mod/origins_controller.rb::Mod::OriginsController.edit |  |  |  |  |
| . | POST | /mod/origins_ban/:identifier | app/views/mod/origins/edit.html.erb:31 | app/controllers/mod/origins_ban_controller.rb::Mod::OriginsBanController.create_and_ban |  |  |  |  |
| . | PATCH | /mod/origins_ban/:identifier | app/views/mod/origins/edit.html.erb:31 | app/controllers/mod/origins_ban_controller.rb::Mod::OriginsBanController.update |  |  |  |  |
| . | PATCH | /mod/stories/:id | app/views/mod/stories/edit.html.erb:3 | app/controllers/mod/stories_controller.rb::Mod::StoriesController.update |  | form_with model: [:mod, a saved Story] |  |  |
| . | PATCH | /mod/stories/:story_id/undelete | app/views/mod/stories/edit.html.erb:34 | app/controllers/mod/stories_controller.rb::Mod::StoriesController.undelete |  |  |  |  |
| . | PATCH | /mod/stories/:story_id/destroy | app/views/mod/stories/edit.html.erb:38 | app/controllers/mod/stories_controller.rb::Mod::StoriesController.destroy |  |  |  |  |
| . | PATCH | /mod/stories/:story_id/destroy | app/views/mod/stories/edit.html.erb:41 | app/controllers/mod/stories_controller.rb::Mod::StoriesController.destroy |  |  |  |  |
| . | POST | /rails/action_mailbox/relay/inbound_emails | script/lobsters-ingress:14 | app/mailboxes/application_mailbox.rb::ApplicationMailbox |  |  |  | https://lobste.rs/rails/action_mailbox/relay/inbound_emails |

## 11. Calls to external services

| method | to | what | caller | through |
| --- | --- | --- | --- | --- |
| POST | GitHub | exchange of the OAuth code | extras/github.rb:13 | extras/sponge.rb:129 |
| GET | GitHub | GET https://api.github.com/user | extras/github.rb:24 | extras/sponge.rb:129 |
| GET | GitHub | address of the authorisation page, opened by the browser | extras/github.rb:35 |  |
| DELETE | GitHub | revocation of the grant | extras/github.rb:56 | extras/sponge.rb:129 |
| GET | GitHub | list of disposable e-mail domains | app/jobs/fetch_email_blocklist_job.rb:25 | extras/sponge.rb:129 |
| GET | GitHub | avatar image | app/models/user.rb:397 | app/models/user.rb:402 |
| GET | GitHub | list of link shorteners from raw.githubusercontent.com | lib/tasks/update_banned_url_shorteners.rake:9 |  |
| GET | Gravatar | avatar image | app/models/user.rb:393 | app/models/user.rb:402 |
| POST | Mastodon | accept a follow request | extras/mastodon.rb:13 |  |
| POST | Mastodon | add accounts to a list | extras/mastodon.rb:25 |  |
| DELETE | Mastodon | delete a post | extras/mastodon.rb:39 |  |
| POST | Mastodon | follow an account | extras/mastodon.rb:50 |  |
| GET | Mastodon | search an account | extras/mastodon.rb:62 |  |
| GET | Mastodon | list follow requests | extras/mastodon.rb:83 |  |
| GET | Mastodon | accounts of a list | extras/mastodon.rb:97 |  |
| POST | Mastodon | post a status | extras/mastodon.rb:110 |  |
| DELETE | Mastodon | remove accounts from a list | extras/mastodon.rb:124 |  |
| POST | Mastodon | unfollow an account | extras/mastodon.rb:136 |  |
| POST | Mastodon | register the bot's application, from the console | extras/mastodon.rb:153 |  |
| POST | Mastodon | token of the bot, from the console | extras/mastodon.rb:189 |  |
| GET | Mastodon | account of the bot, from the console | extras/mastodon.rb:205 |  |
| GET | Mastodon | address of the authorisation page, opened by the browser | app/models/mastodon_app.rb:10 |  |
| POST | Mastodon | register the site on the instance | app/models/mastodon_app.rb:25 |  |
| POST | Mastodon | exchange of the OAuth code | app/models/mastodon_app.rb:61 |  |
| GET | Mastodon | account of the token | app/models/mastodon_app.rb:80 |  |
| POST | Mastodon | revocation of the token | app/models/mastodon_app.rb:111 |  |
| POST | Pushover | push message | extras/pushover.rb:19 | extras/sponge.rb:129 |
| GET | Pushover | address of the subscription page, opened by the browser | extras/pushover.rb:29 |  |
| GET | Diffbot | text of a page; not reached in production (script/lobsters-cron comments its caller out) | extras/diff_bot.rb:23 | extras/sponge.rb:286 |
| GET | Internet Archive | archived copy of a page; same reach as Diffbot | extras/diff_bot.rb:39 | extras/sponge.rb:286 |
| GET | IANA | list of top-level domains | app/jobs/fetch_iana_tlds_job.rb:10 | extras/sponge.rb:129 |
| GET | Linked site | title and canonical address of a page | app/models/story.rb:1388 | extras/sponge.rb:286 |
| GET | Linked site | check of the canonical address | app/models/story.rb:1416 | extras/sponge.rb:286 |
| GET | Linked site | page and card image | app/models/story_image.rb:119 | extras/sponge.rb:286 |
| GET | Linked site | webmention endpoint | app/jobs/send_webmention_job.rb:71 | extras/sponge.rb:286 |
| POST | Linked site | webmention | app/jobs/send_webmention_job.rb:55 | extras/sponge.rb:286 |
| GET | RIPEstat | announced prefixes | script/ban-asn:43 |  |
|  | Telebugs | exceptions, through the sentry-rails gem | config/initializers/telebugs.rb:39 |  |
|  | Telebugs | messages, through the sentry-rails gem | config/initializers/telebugs.rb:50 |  |
|  | SMTP | reply e-mail | app/mailers/email_reply_mailer.rb:16 |  |
|  | SMTP | mention e-mail | app/mailers/email_reply_mailer.rb:29 |  |
|  | SMTP | private message e-mail | app/mailers/email_message_mailer.rb:6 |  |
|  | SMTP | mod mail e-mail | app/mailers/email_mod_mail_message_mailer.rb:7 |  |
|  | SMTP | invitation e-mail | app/mailers/invitation_mailer.rb:5 |  |
|  | SMTP | confirmation of an invitation request | app/mailers/invitation_request_mailer.rb:5 |  |
|  | SMTP | password reset e-mail | app/mailers/password_reset_mailer.rb:6 |  |
|  | SMTP | ban e-mail | app/mailers/ban_notification_mailer.rb:6 |  |
|  | Backup repository | restic backup of the server's files | app/jobs/restic_job.rb:14 |  |
|  | Backup repository | restic backup of /etc | hatchbox/root-deploy:138 |  |
| GET | GitHub | download of the Anubis package | hatchbox/root-deploy:36 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| primary/stories | sqlite table | db/schema.rb:392 | entità | app/controllers/stories_controller.rb::StoriesController.create, app/controllers/stories_controller.rb::StoriesController.update, app/controllers/stories_controller.rb::StoriesController.destroy, app/controllers/stories_controller.rb::StoriesController.undelete, app/controllers/mod/stories_controller.rb::Mod::StoriesController.update, app/controllers/mod/stories_controller.rb::Mod::StoriesController.destroy, app/models/story.rb::Story.update_score_and_recalculate, app/models/inactive_user.rb::InactiveUser.disown, script/mastodon_post.rb:52, lib/tasks/fake_data.rake:148 | app/controllers/home_controller.rb::HomeController.index, app/controllers/stories_controller.rb::StoriesController.show, app/models/search.rb::Search.perform_story_search, app/jobs/prefill_page_cache_job.rb::PrefillPageCacheJob.paths, app/jobs/refill_story_page_cache_job.rb::RefillStoryPageCacheJob.perform, app/models/stats.rb::Stats.fill_stories_graph_cache, config/sitemap.rb:19, script/mastodon_post.rb:9 |  |  |
| primary/taggings | sqlite table | db/schema.rb:471 | entità | app/controllers/stories_controller.rb::StoriesController.update_story_attributes | app/controllers/filters_controller.rb::FiltersController.index, app/models/tag.rb::Tag |  |  |
| primary/story_texts | sqlite table | db/schema.rb:436 | entità | app/models/story_text.rb::StoryText.fill_cache, app/models/story.rb::Story.update_story_text, lib/tasks/fake_data.rake:119 | app/models/story_text.rb::StoryText.cached |  |  |
| primary/story_texts_fts | sqlite FTS5 virtual table | db/schema.rb:627 | entità | app/models/full_text_search.rb:15 | app/models/story.rb:222 |  |  |
| primary/comments_fts | sqlite FTS5 virtual table | db/schema.rb:626 | entità | app/models/full_text_search.rb:15 | app/models/comment.rb:104, app/models/hotspot_term.rb::HotspotTerm.all_doc_frequencies |  |  |
| primary/comments | sqlite table | db/schema.rb:66 | entità | app/controllers/comments_controller.rb::CommentsController.create, app/controllers/comments_controller.rb::CommentsController.update, app/mailboxes/inbox_mailbox.rb::InboxMailbox.process, app/models/comment.rb::Comment.delete_for_user, app/models/comment.rb::Comment.delete_by_moderator, app/models/comment.rb::Comment.update_score_and_recalculate, app/models/inactive_user.rb::InactiveUser.disown | app/controllers/comments_controller.rb::CommentsController.index, app/controllers/stories_controller.rb::StoriesController.show, app/models/search.rb::Search.perform_comment_search, app/models/stats.rb::Stats.fill_comments_graph_cache, app/models/comment_stat.rb::CommentStat.daily_fill |  |  |
| primary/votes | sqlite table | db/schema.rb:545 | entità | app/models/vote.rb::Vote.vote_thusly_on_story_or_comment_for_user_because, app/models/hidden_story.rb::HiddenStory.unhide_story_for_user | app/models/vote.rb::Vote.comment_vote_summaries, app/models/stories_paginator.rb::StoriesPaginator.cache_votes, app/models/stats.rb::Stats.fill_votes_graph_cache |  |  |
| primary/users | sqlite table | db/schema.rb:504 | entità | app/controllers/signup_controller.rb::SignupController.signup, app/controllers/settings_controller.rb::SettingsController.update, app/controllers/login_controller.rb::LoginController.set_new_password, app/models/user.rb::User.ban_by_user_for_reason, app/models/user.rb::User.delete, app/models/vote.rb:161, app/controllers/mod/reparents_controller.rb::Mod::ReparentsController.create, db/seeds.rb:17 | app/controllers/concerns/authenticatable.rb::Authenticatable.authenticate_user, app/controllers/login_controller.rb::LoginController.login, app/controllers/users_controller.rb::UsersController.tree, app/mailboxes/inbox_mailbox.rb::InboxMailbox.sending_user |  |  |
| primary/usernames | sqlite table | db/schema.rb:496 | entità | app/models/user.rb:172, app/models/username.rb::Username.rename | app/models/username.rb::Username.rename |  |  |
| primary/invitations | sqlite table | db/schema.rb:190 | entità | app/controllers/invitations_controller.rb::InvitationsController.create, app/controllers/invitations_controller.rb::InvitationsController.send_for_request, app/controllers/signup_controller.rb::SignupController.signup | app/controllers/signup_controller.rb::SignupController.invited |  |  |
| primary/invitation_requests | sqlite table | db/schema.rb:177 | entità | app/controllers/invitations_controller.rb::InvitationsController.create_by_request, app/controllers/invitations_controller.rb::InvitationsController.confirm_email, app/controllers/invitations_controller.rb::InvitationsController.delete_request | app/controllers/invitations_controller.rb::InvitationsController.index, app/models/invitation_request.rb::InvitationRequest.verified_count |  |  |
| primary/categories | sqlite table | db/schema.rb:51 | entità | app/controllers/categories_controller.rb::CategoriesController.create, app/controllers/categories_controller.rb::CategoriesController.update, db/seeds.rb:33 | app/controllers/tags_controller.rb::TagsController.index, app/controllers/filters_controller.rb::FiltersController.index |  |  |
| primary/tags | sqlite table | db/schema.rb:478 | entità | app/controllers/mod/tags_controller.rb::Mod::TagsController.create, app/controllers/mod/tags_controller.rb::Mod::TagsController.update, db/seeds.rb:34 | app/controllers/tags_controller.rb::TagsController.index, app/controllers/stories_controller.rb::StoriesController.story_params |  |  |
| primary/tag_filters | sqlite table | db/schema.rb:462 | entità | app/controllers/filters_controller.rb::FiltersController.update | app/controllers/filters_controller.rb::FiltersController.index, app/helpers/application_helper.rb::ApplicationHelper.filtered_tags, app/models/tag.rb::Tag.all_with_filtered_counts_for |  |  |
| primary/domains | sqlite table | db/schema.rb:100 | entità | app/controllers/mod/domains_controller.rb::Mod::DomainsController.create, app/models/domain.rb::Domain.ban_by_user_for_reason, lib/tasks/update_banned_url_shorteners.rake:24 | app/controllers/home_controller.rb::HomeController.for_domain, app/models/story.rb::Story.set_domain_and_origin |  |  |
| primary/origins | sqlite table | db/schema.rb:355 | entità | app/models/origin.rb::Origin.ban_by_user_for_reason | app/controllers/home_controller.rb::HomeController.for_origin, app/controllers/origins_controller.rb::OriginsController.for_domain |  |  |
| primary/links | sqlite table | db/schema.rb:211 | entità | app/models/link.rb::Link.recreate_from_comment, app/models/link.rb::Link.recreate_from_story | app/controllers/stories_controller.rb::StoriesController.check_url_dupe |  |  |
| primary/hidden_stories | sqlite table | db/schema.rb:144 | entità | app/models/hidden_story.rb::HiddenStory.hide_story_for_user, app/models/hidden_story.rb::HiddenStory.unhide_story_for_user | app/models/stories_paginator.rb::StoriesPaginator.cache_votes, app/jobs/notify_comment_job.rb::NotifyCommentJob.deliver_reply_notifications |  |  |
| primary/saved_stories | sqlite table | db/schema.rb:381 | entità | app/models/saved_story.rb::SavedStory.save_story_for_user, app/controllers/stories_controller.rb::StoriesController.unsave | app/models/stories_paginator.rb::StoriesPaginator.cache_votes |  |  |
| primary/read_ribbons | sqlite table | db/schema.rb:371 | entità | app/models/read_ribbon.rb::ReadRibbon.bump, app/models/read_ribbon.rb::ReadRibbon.hide_replies_for, app/models/read_ribbon.rb::ReadRibbon.expire_old_ribbons | app/controllers/stories_controller.rb::StoriesController.track_story_reads |  |  |
| primary/suggested_titles | sqlite table | db/schema.rb:454 | entità | app/models/story.rb::Story.save_suggested_title_for_user | app/controllers/suggestions_controller.rb::SuggestionsController.new |  |  |
| primary/suggested_taggings | sqlite table | db/schema.rb:443 | entità | app/models/story.rb::Story.save_suggested_tags_for_user | app/controllers/suggestions_controller.rb::SuggestionsController.new |  |  |
| primary/notifications | sqlite table | db/schema.rb:342 | entità | app/jobs/notify_comment_job.rb::NotifyCommentJob.notify_once, app/jobs/notify_message_job.rb::NotifyMessageJob.deliver_message_notifications, app/jobs/notify_mod_mail_message_job.rb::NotifyModMailMessageJob.deliver_mod_mail_message_notifications, app/controllers/inbox_controller.rb::InboxController.update_read_at, app/controllers/messages_controller.rb::MessagesController.keep_as_new, lib/tasks/backfill_notifications.rake:11 | app/controllers/inbox_controller.rb::InboxController.all, app/models/user.rb::User.inbox_count |  |  |
| primary/messages | sqlite table | db/schema.rb:236 | entità | app/controllers/messages_controller.rb::MessagesController.create, app/controllers/messages_controller.rb::MessagesController.destroy, app/models/moderation.rb::Moderation.send_message_to_moderated, app/models/hat_request.rb::HatRequest.approve_by_user_for_reason, app/models/user.rb::User.disable_invite_by_user_for_reason | app/controllers/messages_controller.rb::MessagesController.index, app/controllers/messages_controller.rb::MessagesController.sent |  |  |
| primary/mod_mails | sqlite table | db/schema.rb:293 | entità | app/controllers/mod/mails_controller.rb::Mod::MailsController.create, app/controllers/mod/mails_controller.rb::Mod::MailsController.update, app/models/mod_mail.rb::ModMail.create_inviter_discussion | app/controllers/mod_mails_controller.rb::ModMailsController.index, app/controllers/mod/mails_controller.rb::Mod::MailsController.index |  |  |
| primary/mod_mail_messages | sqlite table | db/schema.rb:264 | entità | app/controllers/mod_mail_messages_controller.rb::ModMailMessagesController.create, app/controllers/mod/mail_messages_controller.rb::Mod::MailMessagesController.create, app/models/mod_mail.rb::ModMail.create_inviter_discussion | app/controllers/mod_mails_controller.rb::ModMailsController.show |  |  |
| primary/mod_mail_recipients | sqlite table | db/schema.rb:274 | entità | app/controllers/mod/mails_controller.rb::Mod::MailsController.parse_references_and_recipients | app/jobs/notify_mod_mail_message_job.rb::NotifyModMailMessageJob.perform |  |  |
| primary/mod_mail_references | sqlite table | db/schema.rb:283 | entità | app/controllers/mod/mails_controller.rb::Mod::MailsController.parse_references_and_recipients | app/models/mod_mail.rb::ModMail.story_reference_short_ids |  |  |
| primary/mod_notes | sqlite table | db/schema.rb:302 | entità | app/controllers/mod/notes_controller.rb::Mod::NotesController.create, app/models/mod_note.rb::ModNote.create_from_message, app/models/mod_note.rb::ModNote.tattle_on_banned_login | app/models/mod_activity.rb::ModActivity |  |  |
| primary/mod_activities | sqlite table | db/schema.rb:254 | entità | app/models/mod_activity.rb::ModActivity.create_for | app/controllers/mod/activities_controller.rb::Mod::ActivitiesController.index, app/controllers/users_controller.rb::UsersController.show |  |  |
| primary/moderations | sqlite table | db/schema.rb:315 | entità | app/models/story.rb::Story.log_moderation, app/models/comment.rb::Comment.delete_by_moderator, app/models/user.rb::User.ban_by_user_for_reason, app/models/domain.rb::Domain.ban_by_user_for_reason, app/models/origin.rb::Origin.ban_by_user_for_reason, app/models/tag.rb::Tag.log_modifications, app/models/category.rb::Category.log_modifications, app/models/hat.rb::Hat.log_moderation, app/models/username.rb::Username.rename, app/controllers/settings_controller.rb::SettingsController.deactivate | app/controllers/moderations_controller.rb::ModerationsController.index, app/controllers/stories_controller.rb::StoriesController.show |  |  |
| primary/hats | sqlite table | db/schema.rb:128 | entità | app/models/hat_request.rb::HatRequest.approve_by_user_for_reason, app/models/hat.rb::Hat.doff_by_user_with_reason, app/controllers/hats_controller.rb::HatsController.update_in_place, app/controllers/hats_controller.rb::HatsController.update_by_recreating | app/controllers/hats_controller.rb::HatsController.index, app/controllers/comments_controller.rb::CommentsController.create |  |  |
| primary/hat_requests | sqlite table | db/schema.rb:116 | entità | app/controllers/hat_requests_controller.rb::HatRequestsController.create, app/models/hat_request.rb::HatRequest.reject_by_user_for_reason | app/controllers/hat_requests_controller.rb::HatRequestsController.index, app/views/layouts/application.html.erb:152 |  |  |
| primary/hotspot_docs | sqlite table | db/schema.rb:154 | entità | app/models/hotspot_doc.rb::HotspotDoc.sync, app/models/hotspot_doc.rb::HotspotDoc.expire, app/models/hotspot_doc.rb::HotspotDoc.rebuild | app/controllers/mod/hotspots_controller.rb::Mod::HotspotsController.index |  |  |
| primary/hotspot_terms | sqlite table | db/schema.rb:172 | entità | app/models/hotspot_term.rb::HotspotTerm.refresh | app/models/hotspot_term.rb::HotspotTerm.weights, app/controllers/mod/hotspots_controller.rb::Mod::HotspotsController.index |  |  |
| primary/hotspot_term_counts | sqlite table | db/schema.rb:166 | entità | app/models/hotspot_term_count.rb::HotspotTermCount.add, app/models/hotspot_term_count.rb::HotspotTermCount.remove | app/models/hotspot_term.rb::HotspotTerm.refresh |  |  |
| primary/comment_stats | sqlite table | db/schema.rb:60 | entità | app/models/comment_stat.rb::CommentStat.daily_fill |  |  |  |
| primary/keystores | sqlite table | db/schema.rb:205 | entità | app/models/keystore.rb::Keystore.put, app/models/keystore.rb::Keystore.incremented_value_for | app/models/keystore.rb::Keystore.value_for | `{"writes": ["app/helpers/traffic_helper.rb::TrafficHelper.cache_traffic", "app/models/comment.rb::Comment.mark_submitter", "app/models/story.rb::Story.mark_submitter"], "reads": ["app/helpers/traffic_helper.rb::TrafficHelper.cached_current_intensity", "app/models/user.rb::User.stories_submitted_count"]}` |  |
| primary/mastodon_apps | sqlite table | db/schema.rb:227 | entità | app/models/mastodon_app.rb::MastodonApp.register_app | app/models/mastodon_app.rb::MastodonApp.find_or_register |  |  |
| primary/action_mailbox_inbound_emails | sqlite table of Action Mailbox | db/schema.rb:14 | entità |  |  |  | written by the framework's relay controller |
| primary/active_storage_blobs | sqlite table of Active Storage | db/schema.rb:33 | entità |  |  |  | written by the framework for the raw e-mails |
| cache/solid_cache_entries | Solid Cache in its own sqlite database | db/cache_schema.rb:14, config/cache.yml:2 | entità | app/models/stats.rb::Stats.cache_monthly_graph, app/controllers/home_controller.rb::HomeController.get_from_cache, app/models/flagged_commenters.rb::FlaggedCommenters.commenters, app/controllers/application_controller.rb::ApplicationController.refill_story_page_cache | app/models/stats.rb::Stats.get_cached_graph, app/controllers/home_controller.rb::HomeController.get_from_cache |  |  |
| rack_attack/solid_cache_entries | Solid Cache shard of the rate limiter in its own sqlite database | db/rack_attack_schema.rb:14 | entità | config/initializers/rack_attack.rb:80 | config/initializers/rack_attack.rb:80 |  |  |
| queue/solid_queue_jobs | Solid Queue in its own sqlite database | db/queue_schema.rb:41 | entità | config/environments/production.rb:85 | bin/jobs, app/jobs/refill_story_page_cache_job.rb::RefillStoryPageCacheJob.perform |  |  |
| files/public/cache | whole pages | config/environments/production.rb:109 | filesystem | app/jobs/cache_page_job.rb::CachePageJob.perform, config/initializers/page_caching_monkeypatch.rb::PageCache.write, app/controllers/application_controller.rb::ApplicationController.refill_story_page_cache, script/expire_page_cache, .hatchbox/post-deploy:8 | hatchbox/Caddyfile.pre:80 |  |  |
| files/comment_redirects | one file per comment | config/environments/production.rb:111 | filesystem | app/models/comment_redirect_cache.rb::CommentRedirectCache.write, app/models/comment_redirect_cache.rb::CommentRedirectCache.delete | hatchbox/Caddyfile.pre:130 |  |  |
| files/public/avatars | avatar images | app/controllers/avatars_controller.rb:6 | filesystem | app/controllers/avatars_controller.rb::AvatarsController.show, app/models/user.rb::User.expire_avatar | app/models/user.rb::User.expire_avatar |  |  |
| files/public/story_image | story card images | app/models/story_image.rb:2 | filesystem | app/models/story_image.rb::StoryImage.generate | app/controllers/story_image_controller.rb::StoryImageController.show |  |  |
| files/storage/disposable_email_blocklist.conf | text file | app/jobs/fetch_email_blocklist_job.rb:8 | filesystem | app/jobs/fetch_email_blocklist_job.rb::FetchEmailBlocklistJob.write_blocklist | app/models/concerns/email_blocklist_validation.rb::EmailBlocklistValidation.email_on_blocklist |  |  |
| files/storage/iana_tlds.conf | text file | app/jobs/fetch_iana_tlds_job.rb:7 | filesystem | app/jobs/fetch_iana_tlds_job.rb::FetchIanaTldsJob.write_iana_tlds | app/jobs/fetch_iana_tlds_job.rb::FetchIanaTldsJob.tlds |  |  |
| files/database-backups | copy of the primary database | app/jobs/restic_job.rb:12 | filesystem | app/jobs/restic_job.rb::ResticJob.perform | app/jobs/restic_job.rb::ResticJob.perform |  |  |
| files/iptables rules | firewall rules | script/ban-asn:17, fixtures/iptables | filesystem | script/ban-asn:139 | app/controllers/banned_ips_controller.rb::BannedIpsController.index, script/ban-asn:96 |  |  |
| files/log | log files | config/initializers/lograge.rb:6, config/environments/production.rb:69, config/environments/production.rb:79, config/initializers/slow_query_log.rb:3 | filesystem | config/initializers/lograge.rb:6, config/initializers/slow_query_log.rb:14 | hatchbox/logrotate.conf |  |  |
| cookies/lobster_trap | encrypted session cookie | config/initializers/session_store.rb:5 | entità | app/controllers/login_controller.rb::LoginController.login, app/controllers/signup_controller.rb::SignupController.signup, app/controllers/application_controller.rb::ApplicationController.clear_session_cookie | app/controllers/concerns/authenticatable.rb::Authenticatable.authenticate_user |  |  |
| cookies/tag_filters | browser cookie of a visitor | app/controllers/application_controller.rb:15 | entità | app/controllers/filters_controller.rb::FiltersController.update | app/helpers/application_helper.rb::ApplicationHelper.filtered_tags |  |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | config/application.rb:107 | OPEN_SIGNUPS | config/application.rb:107 |
|  | config/application.rb:148 | BANNED_DOMAINS_ADMIN | config/application.rb:148 |
|  | config/puma.rb:4, .github/workflows/check.yml:26 | RAILS_ENV | config/puma.rb:4, config/puma.rb:13, config/puma.rb:22, script/mastodon_post.rb:3, spec/rails_helper.rb:2 |
|  | config/puma.rb:12 | RAILS_MAX_THREADS | config/puma.rb:12 |
|  | config/puma.rb:31 | PIDFILE | config/puma.rb:31 |
|  | config/puma.rb:44 | PUMA_WORKERS | config/puma.rb:44 |
|  | config/puma.rb:67 | SOLID_QUEUE_IN_PUMA | config/puma.rb:67 |
|  | config/queue.yml:8 | JOB_CONCURRENCY | config/queue.yml:8 |
|  | config/recurring.yml:21 | CONFIG_FILE | config/recurring.yml:21 |
|  | config/cable.yml:9 | REDIS_URL | config/cable.yml:9 |
|  | config/environments/production.rb:28 | RAILS_SERVE_STATIC_FILES | config/environments/production.rb:28 |
|  | config/environments/production.rb:63 | RAILS_LOG_LEVEL | config/environments/production.rb:63, config/environments/test.rb:49 |
|  | config/environments/test.rb:18 | CI | config/environments/test.rb:18 |
|  | config/initializers/email.rb:3 | SMTP_HOST | config/initializers/email.rb:3 |
|  | config/initializers/email.rb:4 | SMTP_PORT | config/initializers/email.rb:4 |
|  | config/initializers/email.rb:6 | SMTP_STARTTLS_AUTO | config/initializers/email.rb:6 |
|  | config/initializers/email.rb:7 | SMTP_USERNAME | config/initializers/email.rb:7 |
|  | config/initializers/email.rb:8 | SMTP_PASSWORD | config/initializers/email.rb:8 |
|  | config/initializers/slow_query_log.rb:1 | ENABLE_SLOW_QUERY_LOGS | config/initializers/slow_query_log.rb:1 |
|  | config/initializers/slow_query_log.rb:2 | SLOW_QUERY_THRESHOLD_MS | config/initializers/slow_query_log.rb:2 |
|  | config/initializers/telebugs.rb:59 | REVISION | config/initializers/telebugs.rb:59 |
| Rails credential | config/initializers/telebugs.rb:22 | credentials.telebugs.dsn | config/initializers/telebugs.rb:18, config/initializers/telebugs.rb:22 |
| Rails credential | config/credentials.yml.enc.sample:7 | credentials.diffbot.api_key | extras/diff_bot.rb:7, extras/diff_bot.rb:18 |
| Rails credential | config/credentials.yml.enc.sample:10 | credentials.github.client_id | extras/github.rb:7, extras/github.rb:15, extras/github.rb:35, extras/github.rb:50, extras/github.rb:54 |
| Rails credential | config/credentials.yml.enc.sample:11 | credentials.github.client_secret | extras/github.rb:16, extras/github.rb:51 |
| Rails credential | config/credentials.yml.enc.sample:17 | credentials.mastodon.instance_name | extras/mastodon.rb:14, extras/mastodon.rb:111 |
| Rails credential | config/credentials.yml.enc.sample:18 | credentials.mastodon.bot_name | script/mastodon_post.rb:7, extras/mastodon.rb:147 |
| Rails credential | config/credentials.yml.enc.sample:20 | credentials.mastodon.client_id | extras/mastodon.rb:149 |
| Rails credential | config/credentials.yml.enc.sample:21 | credentials.mastodon.client_secret | extras/mastodon.rb:150 |
| Rails credential | config/credentials.yml.enc.sample:22 | credentials.mastodon.token | extras/mastodon.rb:5, extras/mastodon.rb:118 |
| Rails credential | config/credentials.yml.enc.sample:24 | credentials.mastodon.list_id | app/jobs/mastodon_sync_list_job.rb:15, extras/mastodon.rb:26 |
| Rails credential | extras/mastodon.rb:173 | credentials.client_id | extras/mastodon.rb:173 |
| Rails credential | extras/mastodon.rb:174 | credentials.client_secret | extras/mastodon.rb:174 |
| Rails credential | config/credentials.yml.enc.sample:27 | credentials.pushover.api_token | extras/pushover.rb:5, extras/pushover.rb:20 |
| Rails credential | config/credentials.yml.enc.sample:28 | credentials.pushover.subscription_code | extras/pushover.rb:29 |
| environment variable or Rails credential, resolved by Rails | config/credentials.yml.enc.sample:4 | SECRET_KEY_BASE | config/initializers/cookie_rotator.rb:11 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | before | note | in_daodan | from_docs | configured_in | whole_system | shell | port | port_in | ports | surface | also_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | bundle, exec, rspec | ci | dichiarato | .github/workflows/check.yml:49 | bundle exec rspec | Runs every spec: units, requests and Capybara features on rack_test. | `{"RAILS_ENV": "test"}` | rspec | integration | `{"env": [{"name": "RAILS_ENV", "at": ".github/workflows/check.yml:26"}], "tools": [{"name": "ruby", "at": ".github/workflows/check.yml:30"}, {"name": "libvips", "at": ".github/workflows/check.yml:37"}], "files": [{"name": "config/database.yml", "at": ".github/workflows/check.yml:43"}, {"name": "config/credentials.yml.enc", "at": ".github/workflows/check.yml:40"}]}` | `[{"root": ".", "argv": ["sudo", "apt", "update"], "declared_in": ".github/workflows/check.yml:36"}, {"root": ".", "argv": ["sudo", "apt", "install", "-y", "libvips"], "declared_in": ".github/workflows/check.yml:37"}, {"root": ".", "argv": ["cp", ".github/workflows/check/*", "config/"], "declared_in": ".github/workflows/check.yml:40"}, {"root": ".", "argv": ["cp", "config/database.yml.sample", "config/database.yml"], "declared_in": ".github/workflows/check.yml:43"}, {"root": ".", "argv": ["./bin/rails", "db:schema:load", "db:migrate"], "declared_in": ".github/workflows/check.yml:46"}]` | The feature specs drive no browser (spec/features/comment_spec.rb:3), so the scope is integration and not ui. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | make, test | project | dichiarato | Makefile:3 | test: | Runs every spec and then the security linter. |  | rspec | integration | `{"tools": [{"name": "brakeman", "at": "Makefile:5"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | . |  | Makefile | . | bundle, exec, rspec | project | dichiarato | Makefile:4 | bundle exec rspec | Runs every spec. |  | rspec | integration | `{"files": [{"name": "config/database.yml", "at": "bin/setup:25"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | bundle, exec, rake, build | project | dichiarato | CONTRIBUTING.md:116 | bundle exec rake build | Runs the specs, the linter, the security check, the database consistency check and the Ruby version check. |  | rspec | integration |  |  |  | not measured | yes | lib/tasks/build.rake:42 |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | docker, compose, run, app, rspec | project | dichiarato | docs/setup_with_docker.md:53 | docker compose run app rspec | Runs every spec in the development container. |  | rspec | integration | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  |  | not measured | yes | docker-compose.yaml:3 |  |  |  |  |  |  |  |  |
| starts |  |  | bin/dev | . | bundle, exec, foreman, start, -f, Procfile.dev, $@ | project | dichiarato | bin/dev:13 | foreman start -f Procfile.dev | Starts the site and the job worker together. |  |  |  | `{"commands": [{"name": "bin/setup", "at": "CONTRIBUTING.md:72"}], "files": [{"name": "config/database.yml", "at": "bin/setup:25"}], "env": [{"name": "PORT", "at": "bin/dev:9"}]}` |  | bin/dev exports PORT with 3000 as default, and config/puma.rb binds port 3000 in development whatever it says. | not measured |  |  | yes | yes | 3000 | bin/dev:9 | `[{"service": "web", "port": 3000, "port_in": "config/puma.rb:23"}]` | web |  |  |
| starts | . | Website |  | . | bundle, exec, rails, server, -b, 0.0.0.0 | project | dichiarato | Procfile.dev:1 | rails server -b 0.0.0.0 | Starts the site in development; it serves every screen. |  |  |  | `{"files": [{"name": "config/database.yml", "at": "bin/setup:25"}], "commands": [{"name": "rails db:setup", "at": "bin/setup:32"}]}` |  |  | not measured |  |  |  |  | 3000 | config/puma.rb:23 |  | web |  |  |
| starts | . |  |  | . | bin/jobs | project | dichiarato | Procfile.dev:2 | bin/jobs | Starts the job worker; it listens on no port. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | . | Website |  | . | bundle, exec, rails, server, -b, 0.0.0.0 | project | dichiarato | Dockerfile.dev:40 | "rails", "server" | Starts the site in the development image. |  |  |  |  |  |  | not measured |  |  |  |  | 3000 | Dockerfile.dev:37 |  | web |  |  |
| starts | . | Website |  | . | make, docker-serve | project | dichiarato | Makefile:10 | docker-serve | Builds and starts the site's container, without a job worker. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  |  | not measured |  |  |  |  | 3000 | docker-compose.yaml:12 |  | web |  |  |
| starts | . | Website | Makefile | . | docker, compose, up, --build | project | dichiarato | Makefile:11 | docker compose up --build | Builds and starts the site's container, without a job worker. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  |  | not measured |  |  |  |  | 3000 | docker-compose.yaml:12 | `[{"service": "app", "port": 3000, "port_in": "docker-compose.yaml:12"}]` | web |  |  |
| starts | . | Website |  | . | rails, server | project | dichiarato | CONTRIBUTING.md:100 | rails server | Starts the site in development. |  |  |  |  |  |  | not measured | yes | config/puma.rb:23 |  |  | 3000 | config/puma.rb:23 |  | web |  |  |
| starts | . | Website |  | . | rails, s, -b, 0.0.0.0 | project | dichiarato | docs/SETUP_DEVCONTAINER.md:24 | rails s -b 0.0.0.0 | Starts the site in the devcontainer. |  |  |  |  |  |  | not measured | yes | config/puma.rb:23 |  |  | 3000 | docs/SETUP_DEVCONTAINER.md:25 |  | web |  |  |
| starts | . | Website |  | . | bin/rails, server, -b, 127.0.0.1, -p, 9001 | project | dichiarato | hatchbox/lobsters-service.server.port.conf:3 | bin/rails server -b 127.0.0.1 -p 9001 | Starts the site on the production server, under systemd. |  |  |  |  |  |  | not measured |  |  |  |  | 9001 | hatchbox/lobsters-service.server.port.conf:3 |  | web |  |  |
| starts | . |  |  | . | bundle, exec, rails, solid_queue:start | project | dichiarato | README.md:79 | bundle exec rails solid_queue:start | Starts the job worker on the production server; it listens on no port. |  |  |  |  |  |  | not measured | yes | config/queue.yml:5 |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | bin/setup | project | dichiarato | Dockerfile.dev:34 | RUN bin/setup | Installs the gems, copies the database configuration and creates the databases with their seeds. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | CONTRIBUTING.md:72 |  |
| prepares | . |  | bin/setup | . | gem, install, bundler, --conservative | project | dichiarato | bin/setup:17 | gem install bundler --conservative | Installs Bundler. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | bin/update:17 |  |
| prepares | . |  | bin/setup | . | bundle, install | project | dichiarato | bin/setup:18 | bundle install | Installs the gems when bundle check fails. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | bin/update:18, bin/dev:4 |  |
| prepares | . |  | bin/setup | . | rails, db:setup | project | dichiarato | bin/setup:32 | rails db:setup | Creates the databases, loads the schemas and runs db/seeds.rb, which creates the test account. |  |  |  | `{"files": [{"name": "config/database.yml", "at": "bin/setup:25"}]}` |  |  | not measured |  |  |  |  |  |  |  |  | docs/SETUP_DEVCONTAINER.md:36 |  |
| prepares | . |  | bin/setup | . | rails, db:reset | project | dichiarato | bin/setup:33 | rails db:reset | Drops and creates the databases again, with --reset only. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | bin/update | . | bin/rails, db:migrate | project | dichiarato | bin/update:24 | bin/rails db:migrate | Applies the migrations. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, apt, install, -y, libvips | ci | dichiarato | .github/workflows/check.yml:37 | apt install -y libvips | Installs the image library that ruby-vips loads. |  |  |  |  | `[{"root": ".", "argv": ["sudo", "apt", "update"], "declared_in": ".github/workflows/check.yml:36"}]` |  | not measured |  |  |  |  |  |  |  |  | .github/workflows/check.yml:103 |  |
| prepares | . |  |  | . | cp, .github/workflows/check/*, config/ | ci | dichiarato | .github/workflows/check.yml:40 | cp .github/workflows/check/* config/ | Copies the encrypted credentials of the CI and their key. |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |  |  | .github/workflows/check.yml:106 |  |
| prepares | . |  |  | . | cp, config/database.yml.sample, config/database.yml | ci | dichiarato | .github/workflows/check.yml:43 | cp config/database.yml.sample config/database.yml | Copies the database configuration. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | .github/workflows/check.yml:109 |  |
| prepares | . |  |  | . | ./bin/rails, db:schema:load, db:migrate | ci | dichiarato | .github/workflows/check.yml:46 | db:schema:load db:migrate | Creates the tables of the test databases. | `{"RAILS_ENV": "test"}` |  |  | `{"env": [{"name": "RAILS_ENV", "at": ".github/workflows/check.yml:26"}]}` | `[{"root": ".", "argv": ["cp", "config/database.yml.sample", "config/database.yml"], "declared_in": ".github/workflows/check.yml:43"}]` |  | not measured |  |  |  |  |  |  |  |  | .github/workflows/check.yml:112 |  |
| prepares | . |  |  | . | bin/rails, fake_data | project | dichiarato | .devcontainer/devcontainer.json:32 | bin/rails fake_data | Fills the development database with fake users, stories and comments. |  |  |  | `{"commands": [{"name": "rails db:setup", "at": "bin/setup:32"}]}` |  | Development only (lib/tasks/fake_data.rake:371). It waits for an answer only when the database holds more than the four records of the seeds (lib/tasks/fake_data.rake:374). | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | rails, credentials:edit | project | dichiarato | CONTRIBUTING.md:79 | rails credentials:edit | Creates and edits the encrypted credentials in an editor. |  |  |  |  |  |  | not measured | yes | config/credentials.yml.enc.sample:1 |  |  |  |  |  |  |  | yes |
| prepares | . |  |  | . | docker, compose, run, app, bin/setup | project | dichiarato | docs/setup_with_docker.md:22 | docker compose run app bin/setup | Runs the setup in the development container. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  |  | not measured | yes | docker-compose.yaml:3 |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | docker, compose, run, app, rails, fake_data | project | dichiarato | docs/setup_with_docker.md:23 | docker compose run app rails fake_data | Fills the development database in the container. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  |  | not measured | yes | lib/tasks/fake_data.rake:370 |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | apt-get, update, -qq, &&, apt-get, install, -y, build-essential, libjemalloc2, libvips, clang, vim | project | dichiarato | Dockerfile.dev:5 | apt-get update -qq | Installs the system packages of the development image; the packages are on lines 6 to 10. |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |  |  |  |  |
| prepares | . |  |  | . | gem, install, bundler | project | dichiarato | Dockerfile.dev:19 | gem install bundler | Installs Bundler in the development image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| debug | . | Website |  | . | docker, compose, run, --rm, --service-ports, app | project | dichiarato | docs/setup_with_docker.md:46 | docker compose run --rm --service-ports app | Starts the site in a container with a terminal where a break point stops. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}]}` |  | The documentation names byebug, which the Gemfile does not list; the Gemfile lists the debug gem (Gemfile:67). | not measured | yes | docker-compose.yaml:3 |  |  | 3000 | docker-compose.yaml:12 |  | web |  | yes |
| debug | . | Website |  | . | docker, attach, <CONTAINER_NAME> | project | dichiarato | docs/setup_with_docker.md:42 | docker attach <CONTAINER_NAME> | Attaches a terminal to the running container, where a break point stops. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/setup_with_docker.md:3"}], "commands": [{"name": "docker compose up --build", "at": "Makefile:11"}]}` |  |  | not measured | yes | docker-compose.yaml:5 |  |  | 3000 | docker-compose.yaml:12 |  | web |  | yes |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RAILS_ENV | Rails environment; Puma started without rails server needs it (config/puma.rb:13). | no | . | tests, starts, prepares, release | config/puma.rb:4 | no | config/puma.rb:4 | `[{"where": "ci", "at": ".github/workflows/check.yml:26", "how": "literal"}, {"where": "docs", "at": "README.md:91", "how": "literal"}]` |  |
| RAILS_MAX_THREADS | Threads of each Puma worker. | no | . | starts | config/puma.rb:12 | no | config/puma.rb:16 | `[{"where": "docs", "at": "README.md:93", "how": "literal"}]` |  |
| PIDFILE | Puma's process id file. | no | . | starts | config/puma.rb:31 | no | config/puma.rb:35 |  |  |
| PUMA_WORKERS | Number of Puma workers. | no | . | starts | config/puma.rb:44 | no | config/puma.rb:48 |  |  |
| SOLID_QUEUE_IN_PUMA | Runs the job worker inside Puma. | no | . | starts | config/puma.rb:67 | no |  |  | job worker inside Puma |
| JOB_CONCURRENCY | Number of job worker processes. | no | . | starts | config/queue.yml:8 | no | config/queue.yml:8 |  |  |
| CONFIG_FILE | Sitemap configuration; the gem uses its own default when it is empty. | no | . | starts | config/recurring.yml:21 | no |  |  |  |
| PORT | Port of the web process under foreman. | no | . | starts | bin/dev:9 | no | bin/dev:9 | `[{"where": "script", "at": "bin/dev:9", "how": "literal"}, {"where": "docs", "at": "README.md:89", "how": "literal"}]` |  |
| OPEN_SIGNUPS | Lets anybody create an account. | no | . | starts | config/application.rb:107 | no |  |  | signup without an invitation |
| BANNED_DOMAINS_ADMIN | Account that bans domains in the URL shortener task. | no | . | starts | config/application.rb:148 | no | config/application.rb:148 |  |  |
| REDIS_URL | Address of Redis for Action Cable, which the application does not load. | yes | . | starts | config/cable.yml:9 | no | config/cable.yml:9 |  |  |
| RAILS_SERVE_STATIC_FILES | Lets Rails serve public files in production. | no | . | starts | config/environments/production.rb:28 | no |  |  | static files from Rails in production |
| RAILS_LOG_LEVEL | Log level, in production and in the tests (config/environments/test.rb:49). | no | . | tests, starts | config/environments/production.rb:63 | no | config/environments/production.rb:63 |  |  |
| RAILS_LOG_TO_STDOUT | Documented for production; no file of the project reads it. | no |  | starts | README.md:92 | no |  | `[{"where": "docs", "at": "README.md:92", "how": "literal"}]` |  |
| RACK_ENV | Documented for production; no file of the project reads it. | no |  | starts | README.md:90 | no |  | `[{"where": "docs", "at": "README.md:90", "how": "literal"}]` |  |
| DATABASE_URL | Documented for production; Rails reads it, while the site uses config/database.yml. | yes |  | starts | README.md:87 | no |  | `[{"where": "docs", "at": "README.md:87", "how": "literal"}]` |  |
| SECRET_KEY_BASE | Secret of the cookies; the code reads Rails.application.secret_key_base, which Rails takes from this variable or from the credential of the same name. | yes | . | starts | config/initializers/cookie_rotator.rb:11 | no |  | `[{"where": "docs", "at": "README.md:94", "how": "empty"}, {"where": "template", "at": "config/credentials.yml.enc.sample:4", "how": "empty"}]` |  |
| RAILS_MASTER_KEY | Key of the encrypted credentials; named by a comment, read by Rails, with config/master.key instead. | yes | . | starts, tests | config/environments/production.rb:23 | no |  |  |  |
| INGRESS_PASSWORD | Password with which the mail server hands e-mails to the site. | yes | . | starts | script/lobsters-ingress:13 | no |  | `[{"where": "docs", "at": "README.md:88", "how": "empty"}]` | comments by e-mail |
| BUNDLE_WITHOUT | Gem groups left out of the production install, read by Bundler. | no |  | prepares, release | README.md:86 | no |  | `[{"where": "docs", "at": "README.md:86", "how": "literal"}]` |  |
| BUNDLE_GEMFILE | Path of the Gemfile. | no | . | tests, starts, prepares | config/boot.rb:3 | no | config/boot.rb:3 |  |  |
| BUNDLE_BUILD__SQLITE3 | Compile flags of the sqlite3 gem, in Bundler's configuration. | no | . | prepares | .bundle/config:22 | no | .bundle/config:22 |  |  |
| CI | Loads the whole application before the specs. | no | . | tests | config/environments/test.rb:18 | no |  |  |  |
| RUBYOPT | Options of the Ruby interpreter in CI. | no |  | tests | .github/workflows/check.yml:16 | no |  | `[{"where": "ci", "at": ".github/workflows/check.yml:16", "how": "literal"}]` |  |
| RUBY_YJIT_ENABLE | Turns the just-in-time compiler on in the database consistency job. | no |  | tests | .github/workflows/check.yml:91 | no |  | `[{"where": "ci", "at": ".github/workflows/check.yml:91", "how": "literal"}]` |  |
| DATABASE_HOST | Set in the development image; no file of the project reads it. | no |  | starts | Dockerfile.dev:16 | no |  | `[{"where": "dockerfile", "at": "Dockerfile.dev:16", "how": "literal"}]` |  |
| SMTP_HOST | Mail server, in production. | no | . | starts | config/initializers/email.rb:3 | no | config/initializers/email.rb:3 |  |  |
| SMTP_PORT | Port of the mail server, in production. | no | . | starts | config/initializers/email.rb:4 | no | config/initializers/email.rb:4 |  |  |
| SMTP_STARTTLS_AUTO | Turns STARTTLS on, in production. | no | . | starts | config/initializers/email.rb:6 | no |  |  |  |
| SMTP_USERNAME | User of the mail server, in production. | no | . | starts | config/initializers/email.rb:7 | no | config/initializers/email.rb:7 |  |  |
| SMTP_PASSWORD | Password of the mail server, in production. | yes | . | starts | config/initializers/email.rb:8 | no | config/initializers/email.rb:8 |  |  |
| ENABLE_SLOW_QUERY_LOGS | Turns the slow query log on. | no | . | starts | config/initializers/slow_query_log.rb:1 | no |  |  | slow query log |
| SLOW_QUERY_THRESHOLD_MS | Milliseconds from which a query is slow. | no | . | starts | config/initializers/slow_query_log.rb:2 | no | config/initializers/slow_query_log.rb:2 |  |  |
| REVISION | Commit of the release, given by Hatchbox, sent with error reports. | no | . | starts | config/initializers/telebugs.rb:59 | no | config/initializers/telebugs.rb:59 |  |  |
| credentials.telebugs.dsn | Rails credential: address and key of Telebugs. | yes | . | starts | config/initializers/telebugs.rb:22 | no |  |  | error reports |
| credentials.diffbot.api_key | Rails credential: key of Diffbot. | yes | . | starts | extras/diff_bot.rb:7 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:7", "how": "empty"}]` | text extraction of linked pages |
| credentials.github.client_id | Rails credential: id of the GitHub OAuth application. | no | . | starts | extras/github.rb:7 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:10", "how": "empty"}]` | GitHub account link |
| credentials.github.client_secret | Rails credential: secret of the GitHub OAuth application. | yes | . | starts | extras/github.rb:16 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:11", "how": "empty"}]` | GitHub account link |
| credentials.mastodon.instance_name | Rails credential: instance of the site's Mastodon account. | no | . | starts | extras/mastodon.rb:111 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:17", "how": "literal"}]` | posts on Mastodon |
| credentials.mastodon.bot_name | Rails credential: name of the site's Mastodon account. | no | . | starts | script/mastodon_post.rb:7 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:18", "how": "literal"}]` | posts on Mastodon |
| credentials.mastodon.client_id | Rails credential: id of the Mastodon application. | no | . | starts | extras/mastodon.rb:149 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:20", "how": "empty"}]` | posts on Mastodon |
| credentials.mastodon.client_secret | Rails credential: secret of the Mastodon application. | yes | . | starts | extras/mastodon.rb:150 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:21", "how": "empty"}]` | posts on Mastodon |
| credentials.mastodon.token | Rails credential: token of the site's Mastodon account. | yes | . | starts | extras/mastodon.rb:5 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:22", "how": "empty"}]` | posts on Mastodon |
| credentials.mastodon.list_id | Rails credential: id of the Mastodon list. | no | . | starts | app/jobs/mastodon_sync_list_job.rb:15 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:24", "how": "empty"}]` | Mastodon list, not scheduled |
| credentials.client_id | Rails credential at the top level, read by the setup of the Mastodon account; no template names it. | no | . | prepares | extras/mastodon.rb:173 | no |  |  | setup of the Mastodon account from the console |
| credentials.client_secret | Rails credential at the top level, read by the setup of the Mastodon account; no template names it. | yes | . | prepares | extras/mastodon.rb:174 | no |  |  | setup of the Mastodon account from the console |
| credentials.pushover.api_token | Rails credential: token of Pushover. | yes | . | starts | extras/pushover.rb:5 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:27", "how": "empty"}]` | push notifications |
| credentials.pushover.subscription_code | Rails credential: code of the Pushover subscription page. | no | . | starts | extras/pushover.rb:29 | no |  | `[{"where": "template", "at": "config/credentials.yml.enc.sample:28", "how": "empty"}]` | push notifications |
| BIND | Address the bot gate listens on. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| TARGET | Address the bot gate forwards to. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| POLICY_FNAME | File of the bot gate's rules. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| ED25519_PRIVATE_KEY_HEX_FILE | Path of the bot gate's key. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| DIFFICULTY | Difficulty of the bot gate's challenge. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| METRICS_BIND | Address of the bot gate's metrics. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| SERVE_ROBOTS_TXT | Whether the bot gate serves its own robots.txt. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| REDIRECT_DOMAINS | Domains the bot gate may redirect to. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| GODEBUG | Go runtime options of the bot gate. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |
| COOKIE_EXPIRATION_TIME | Life of the bot gate's cookie. | no |  | release | hatchbox/root-deploy:96 | no |  | `[{"where": "env file", "at": "hatchbox/lobsters.anubis.env", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Login | form | login_path | The seeded administrator and moderator of a development database signs in with a username or an e-mail and a password. | app/views/login/index.html.erb:8 | app/controllers/login_controller.rb:58 | `{"from": "seed", "env": [], "at": "db/seeds.rb:17", "user": "test", "documented_in": "CONTRIBUTING.md:97"}` | starts of Website past the public pages, Login with password, Story submission, Comment posting, User ban, Story deletion by a moderator |
| . | Login | form | login_path | A fake user made by rails fake_data signs in; its username is random and all of them share one password. | app/views/login/index.html.erb:8 | app/controllers/login_controller.rb:58 | `{"from": "seed", "env": [], "at": "lib/tasks/fake_data.rake:67", "documented_in": "CONTRIBUTING.md:94"}` | Login with password, Story submission, Comment posting |
| . | Login | form | login_path | The specs sign in with a user of the factory (spec/support/authentication_helper.rb:9 and :19). | app/views/login/index.html.erb:8 | app/controllers/login_controller.rb:58 | `{"from": "fixture", "env": [], "at": "spec/factories/user.rb:2"}` | tests of . |
| . | Signup | form | signup_path | A person creates an account with an invitation, or without one when OPEN_SIGNUPS is true. | app/views/signup/invited.html.erb:1 | app/controllers/signup_controller.rb:62 | `{"from": "registration", "env": [], "at": "app/controllers/signup_controller.rb:62"}` | Signup by invitation |
| . | Login | form | twofa_login_url | A member who enrolled gives a time-based code after the password; development skips it. | app/views/login/twofa.html.erb:1 | app/controllers/login_controller.rb:211 | `{"from": "registration", "env": [], "at": "app/controllers/settings_controller.rb:133"}` | Two-factor login |
| . |  | token | user_token_link | A feed reader gets a member's private feed with the token of the address. | app/views/filters/index.html.erb:9 | app/controllers/application_controller.rb:91 | `{"from": "registration", "env": [], "at": "app/models/user.rb:168"}` | Story feed |
| . |  | token | shortname | A reply by e-mail is the member's whose token is in the recipient address. | app/mailboxes/inbox_mailbox.rb:77 | app/mailboxes/inbox_mailbox.rb:83 | `{"from": "registration", "env": [], "at": "app/models/user.rb:169"}` | Comment by e-mail |
| . |  | basic | action_mailbox:ingress:postfix | The mail server signs in to the ingress of the site; Rails checks the password. | script/lobsters-ingress:14 | config/environments/production.rb:6 | `{"from": "none", "env": ["INGRESS_PASSWORD"], "at": "script/lobsters-ingress:13"}` | Comment by e-mail |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Redis is named only by config/cable.yml, and no arrow reaches it | config/application.rb:14 comments out the Action Cable engine, so nothing of the project opens that connection |
| The text extraction through Diffbot and the request to the Internet Archive have no flow | only StoryText.fill_cache! reaches them (app/models/story_text.rb:19), it is called by script/mail_new_activity.rb:73 and by a spec, and script/lobsters-cron:20 comments that script out |
| The request of an invitation by a visitor, its confirmation and its answer have no flow | config/application.rb:94 defines allow_invitation_requests? as false and app/controllers/invitations_controller.rb:8 and :72 check it, so no request can be created at this commit |
| .bundle/config and vendor/assets/stylesheets/.gitkeep are members of no narrower node | Bundler configuration and an empty folder mark; the rest of vendor belongs to the website |
| The mailing list of new stories and comments has no flow | script/mail_new_activity.rb writes it and script/lobsters-cron:20 comments it out |
| The synchronisation of a Mastodon list has no flow | no line enqueues or schedules MastodonSyncListJob, and its comment says it does not run in production |
| The schedules of the page cache expiry and of the Mastodon poster are not in a configuration file | the cron lines are only in README.md; Hatchbox holds them |
| How the reverse proxy reaches the bot gate and the site is not established | hatchbox/Caddyfile imports parts of the server's shared folder and Hatchbox's own template, and hatchbox/lobsters.anubis.env is a file of values that was not opened |
| The production delivery method of e-mail is not certain | config/initializers/production.rb is not tracked; its sample sets sendmail, while config/initializers/email.rb sets SMTP with the loopback address as default, which is the server's own Postfix |
| The check of the password of the mail ingress is not in the project | the controller and the rake task are in Rails' Action Mailbox; the project writes only config.action_mailbox.ingress and the URL |
| The destination of the backups is unseen | shared/etc/restic-env exists only on the server |
| The DNS blocklists of hatchbox/main.cf and Let's Encrypt's certificates are not nodes | they belong to Postfix and to Caddy, and no code of the project calls them |
| sister_sites.md, docs, the Markdown files of the root and .github/ISSUE_TEMPLATE belong to no node | documentation |
| config/environments, config/locales, config/boot.rb, config/initializers/wrap_parameters.rb, the generated scripts of bin and script/detect_metasearch.rb are not members of a narrower node | general configuration and tooling of the whole system |
| Ghostarchive is not a node | the story page only links to it; nothing is requested |

### Of the graph

| what | class |
| --- | --- |
| the routes of resources, namespace and nested blocks were expanded by hand from config/routes.rb; the official list is rails routes, which runs the project | routes_expanded_by_hand |
| the routes of mounted engines are not written in the project: Mission Control under /jobs, and the Action Mailbox, Active Storage and Conductor routes of Rails; only /jobs and the relay address are listed | engine_routes |
| the target of form_with model: is given by Rails from the object, not written in the view; those callers say inferred | inferred_target |
| the calls of app/javascript/user.js for votes and flags build the last word of the path from a variable (lines 571 and 641), so one call reaches several routes | path_parameter |
| the joined callers are one per route, with every form and every fetch; about 200 further links (user_path in about 15 places, title_path in 9, tags, filters and login links, pagination links) are not enumerated; link_to_different_page, link_post and url_for hold the addresses | callers_not_enumerated |
| the routes without a caller in the project: /404, /hottest, /~:user/comments.rss, /c/:id.json, /s/:story_id/:title/comments/:id, /stories/url/all, /stories/url/latest, /privacy, /cabinet, /jobs, DELETE /stories/:id, the paginated variants and the redirects | no_caller |
| SuggestionsController.create renders the action suggest, which has no template | dead_code |
| app/views/mod/notes/index.html.erb has no action: the route of notes redirects to /mod/ | dead_code |
| config/application.rb:94 defines allow_invitation_requests? as false, so the routes /invitations/request and /invitations/create_by_request only redirect and no InvitationRequest is written at this commit | switched_off |
| MastodonSyncListJob is enqueued by no line, and script/mail_new_activity.rb, the only caller of StoryText.fill_cache!, is commented out in script/lobsters-cron:20, so Diffbot, the Internet Archive and the mailing list are not reached in production | unreached_code |
| config/cable.yml names Redis, but Action Cable is not loaded (config/application.rb:14) | unused_configuration |
| the two cron lines of the production server are only in README.md | schedule_outside_repository |
| the writers of active_record callbacks are cited on the model method that writes; the 117 spec files are listed by folder, not one by one | grouped |
| the values of the Rails credentials are in config/credentials.yml.enc, which is not tracked, and in the encrypted file of the CI folder, which was not opened | encrypted_credentials |
| hatchbox/lobsters.anubis.env is a tracked file of values that was not opened; its names are in commands.json | environment_file |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | no screen has a test that a browser drives | the Capybara feature specs run on rack_test (spec/features/comment_spec.rb:3) and no browser driver is in the Gemfile | no_ui_tests |
| . | the job worker has no port | bin/jobs and solid_queue:start listen on nothing | port_not_declared |
| . | lint and checks: make lint (Makefile:8 bundle exec standardrb --fix-unsafely), bundle exec standardrb (check.yml:65), bundle exec brakeman --ensure-ignore-notes (check.yml:81), brakeman -q (Makefile:5), bundle exec database_consistency --config .database_consistency.ignore.yml (check.yml:116), script/check_dockerfile_ruby_version.sh (check-docker-ruby-version.yml:21), make all | they are none of the five kinds | other_kind |
| . | operation and data tasks: rails log:clear tmp:clear and rails restart (bin/setup, bin/update), the rake tasks bulk_create_*, data_stats, dump_db, load_db, backfill_notifications, privacy_wipe, update_banned_url_shorteners, script/ban-asn, script/detect_metasearch.rb, script/expire_page_cache, script/lobsters-cron, script/lobsters-ingress, .hatchbox/pre-build, .hatchbox/post-deploy and hatchbox/root-deploy | they are none of the five kinds | other_kind |
| . | no build command is declared | lib/tasks/assets.rake extends assets:precompile, and no file of the project writes the command that runs it; Hatchbox does | not_established |
| . | the production build, release and processes | Hatchbox holds them; README.md describes its settings | outside_repository |
| . | the server's shared/etc files: credentials, master key, database.yml, restic-env, sasl_passwd, admin_email and Caddyfile parts | .hatchbox/pre-build and hatchbox/root-deploy read them on the server | outside_repository |
| . | the values of the Rails credentials (every variable named credentials.*) live in the encrypted file config/credentials.yml.enc | the file is not tracked and the encrypted file of the CI folder was not opened; a new one is made with rails credentials:edit | not_established |
| . | whether the site and the specs start without config/credentials.yml.enc | CI copies one before the specs (check.yml:40) and docs/setup_with_docker.md:7 makes one and shows an error without it, while the code checks most credentials before it uses them | not_established |
|  | hatchbox/lobsters.anubis.env is tracked: the names of its ten variables were read, its values were not | a file of values that is not a template | environment_file |
| . | the password of the seeded account test is in db/seeds.rb, lines 20 and 21 | a development password written in the source | secret_in_source |
| . | passwords of the fake users are in lib/tasks/fake_data.rake, lines 45 and 53, and the first lines of lib/tasks/bulk_create_test_data.rake have one at line 9 | development passwords written in the source | secret_in_source |
| . | the password of the factory users is in spec/factories/user.rb, line 6, and of the spec account at spec/rails_helper.rb, line 34 | test passwords written in the source | secret_in_source |
| . | the CI folder that check.yml:40 copies holds a tracked master key | the key of the CI credentials is in the repository; it was not opened | secret_in_source |
| . | the GitHub, Mastodon and Pushover links of the settings need an account of the third party and the site's credentials | their callbacks come from the third party; a local run can do without them | external_account_required |
| . | the mail ingress has no account for a local run | its password is a variable of the server and Rails checks it | no_test_account |
