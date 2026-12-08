# Radicale (`radicale`)

Written by `python tests/references/case_pages.py` from the references in `examples/radicale/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Kozea/Radicale |
| commit | 72332c3028691934ac87d23e5db6222349854dea |
| licence | GPL-3.0-or-later; bundled Feather and SVGrepo icons under radicale/web/internal_data/css/icons/ are MIT |
| why | Open-source Python CalDAV and CardDAV server with a built-in vanilla-JS Web UI, filesystem storage and sharing backends, pluggable auth/rights/group/hook plugins (LDAP, IMAP, OAuth2, Dovecot, PAM, SMTP/iTIP, RabbitMQ), WSGI/HTTP2/Cheroot servers, and Playwright plus CalDAV compatibility test suites. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 65 |
| flows | 23 |
| flow steps | 154 |
| modules | 1 |
| entry points | 63 |
| routes joined to callers | 19 |
| external calls | 13 |
| stores | 13 |
| declared commands | 35 |
| proposed commands | 1 |
| environment variables | 17 |
| of which secret | 3 |
| logins | 8 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Radicale | altro |  |  |  | Open-source Python CalDAV and CardDAV server with a built-in vanilla-JS Web UI, filesystem storage, collection sharing, pluggable authentication and rights backends, and outbound email/RabbitMQ hooks. | radicale, radicale.wsgi, pyproject.toml, config, rights, Dockerfile, Dockerfile.dev, compose.yaml, contrib, integ_tests, caldav_compat_tests, .github, .flake8, .mdl.style, .mdlrc, MANIFEST.in | `[{"at": "pyproject.toml:2", "has": "name = \"Radicale\""}, {"at": "radicale/__main__.py:41", "has": "def run() -> None:"}]` |  |  |  |  |  |  |
| CalDAV and CardDAV server | applicazione |  | Radicale | Server host | Core Python WSGI application and standalone HTTP/HTTPS/HTTP2 server implementing CalDAV, CardDAV, WebDAV, sharing APIs, authentication, authorization, and notification hooks. | radicale/__init__.py, radicale/__main__.py, radicale/server.py, radicale/server_cheroot.py, radicale/config.py, radicale/httputils.py, radicale/pathutils.py, radicale/xmlutils.py, radicale/utils.py, radicale/types.py, radicale/log.py, radicale/app, radicale/auth, radicale/group, radicale/rights, radicale/item, radicale/hook, radicale/sharing/__init__.py, radicale/sharing/common.py, radicale/sharing/none.py, radicale.wsgi, Dockerfile, Dockerfile.dev, compose.yaml, contrib | `[{"at": "radicale/app/__init__.py:73", "has": "class Application("}, {"at": "radicale/server.py:410", "has": "def serve(configuration: config.Configuration"}]` |  |  |  |  |  |  |
| HTTP and WSGI server | servizio o API |  | CalDAV and CardDAV server | Server host | Standalone server runner (built-in wsgiref, Hypercorn HTTP/2, or Cheroot) and WSGI entry point loading configuration, TLS sockets, and logging. | radicale/__main__.py, radicale/__init__.py, radicale/server.py, radicale/server_cheroot.py, radicale.wsgi, radicale/httputils.py, radicale/config.py, radicale/log.py, radicale/utils.py, radicale/types.py, radicale/pathutils.py | `[{"at": "radicale/server.py:431", "has": "if configuration.get(\"server\", \"type\") == \"hypercorn\":"}, {"at": "radicale/config.py:275", "has": "\"value\": \"localhost:5232\""}]` |  |  |  |  |  |  |
| CLI verification commands | funzionalità |  | CalDAV and CardDAV server |  | Offline CLI commands (--verify-storage, --verify-item, --verify-sharing) checking storage integrity, iCalendar/vCard validity, and sharing database consistency. | radicale/__main__.py::run, radicale/storage/multifilesystem/verify.py, radicale/item/__init__.py::verify, radicale/sharing/__init__.py::BaseSharing.verify | `[{"at": "radicale/__main__.py:67", "has": "parser.add_argument(\"--verify-storage\""}, {"at": "radicale/__main__.py:71", "has": "parser.add_argument(\"--verify-sharing\""}]` |  |  |  |  |  |  |
| WSGI request dispatcher | gateway |  | CalDAV and CardDAV server |  | WSGI front controller handling path sanitization, reverse-proxy prefix stripping, .well-known redirects, authentication, principal auto-creation, compression, and method dispatch. | radicale/app/__init__.py, radicale/app/base.py, radicale/xmlutils.py | `[{"at": "radicale/app/__init__.py:541", "has": "function = getattr(self, \"do_%s\" % request_method, None)"}, {"at": "radicale/app/__init__.py:548", "has": "if (path.rstrip(\"/\").endswith(\"/.well-known/caldav\") or"}]` | GET /.well-known/caldav, GET /.well-known/carddav |  |  |  |  |  |
| WebDAV discovery and options endpoints | servizio o API |  | CalDAV and CardDAV server |  | WebDAV/CalDAV/CardDAV capability advertisement (OPTIONS), property/collection discovery with shared overlays (PROPFIND), and metadata headers (HEAD). | radicale/app/options.py, radicale/app/propfind.py, radicale/app/head.py | `[{"at": "radicale/app/options.py:30", "has": "def do_OPTIONS("}, {"at": "radicale/app/propfind.py:678", "has": "def do_PROPFIND("}]` | OPTIONS /*, PROPFIND /*, HEAD /* |  |  |  |  |  |
| Collection and item read endpoints | servizio o API |  | CalDAV and CardDAV server |  | Handles collection and item downloads, free/busy calendar view, birthday calendar conversion, Apple .mobileconfig profile generation, and CalDAV/CardDAV/sync-collection REPORT queries. | radicale/app/get.py, radicale/app/report.py | `[{"at": "radicale/app/get.py:206", "has": "def do_GET("}, {"at": "radicale/app/report.py:1054", "has": "def do_REPORT("}]` | GET /, GET /.mobileconfig, GET /*, REPORT /* |  |  |  |  |  |
| Collection and item write endpoints | servizio o API |  | CalDAV and CardDAV server |  | Handles collection creation (MKCOL/MKCALENDAR), metadata updates (PROPPATCH), item and collection uploads (PUT), item moves (MOVE), and deletions (DELETE), triggering hooks on writes. | radicale/app/put.py, radicale/app/delete.py, radicale/app/mkcol.py, radicale/app/mkcalendar.py, radicale/app/proppatch.py, radicale/app/move.py | `[{"at": "radicale/app/put.py:191", "has": "def do_PUT("}, {"at": "radicale/app/mkcol.py:34", "has": "def do_MKCOL("}]` | PUT /*, DELETE /*, MKCOL /*, MKCALENDAR /*, PROPPATCH /*, MOVE /* |  |  |  |  |  |
| Sharing API endpoints | servizio o API |  | CalDAV and CardDAV server |  | JSON/CSV/text POST API under /.sharing/v1/ managing token and mapped collection shares, plus runtime path resolution for /.token/ and virtual mapped paths. | radicale/app/post.py, radicale/sharing/__init__.py, radicale/sharing/common.py, radicale/sharing/none.py | `[{"at": "radicale/app/post.py:33", "has": "elif path == \"/.sharing\" or path.startswith(\"/.sharing/\"):"}, {"at": "radicale/sharing/__init__.py:774", "has": "def post(self, environ:"}]` | POST /.sharing/v1/all/info, POST /.sharing/v1/all/list, POST /.sharing/v1/token/create, POST /.sharing/v1/token/update, POST /.sharing/v1/token/delete, POST /.sharing/v1/map/create, POST /.sharing/v1/map/update, POST /.sharing/v1/map/delete |  |  |  |  |  |
| Authentication engine | autenticazione |  | CalDAV and CardDAV server |  | Pluggable authentication dispatcher with credential caching, failed-login rate limiting, and backends for htpasswd, LDAP, IMAP, OAuth2, Dovecot, PAM, remote_user headers, none, and denyall. | radicale/auth | `[{"at": "radicale/auth/__init__.py:44", "has": "INTERNAL_TYPES: Sequence[str] = (\"none\", \"remote_user\", \"http_x_remote_user\","}, {"at": "radicale/auth/__init__.py:125", "has": "class AuthCache:"}]` |  |  |  |  |  |  |
| Local htpasswd authenticator | autenticazione |  | Authentication engine |  | Verifies HTTP Basic credentials against a local htpasswd file supporting bcrypt, argon2, sha256, sha512, md5apr1, plain, and autodetect hashes with live reload. | radicale/auth/htpasswd.py | `[{"at": "radicale/auth/htpasswd.py:246", "has": "with open(self._filename, encoding=self._encoding) as f:"}, {"at": "radicale/auth/htpasswd.py:314", "has": "def _login(self, login: str, password: str) -> str:"}]` |  |  |  |  |  |  |
| External directory and mail authenticators | autenticazione |  | Authentication engine |  | External credential verification plugins connecting to LDAP/OpenLDAP, IMAP, OAuth2 token endpoints, Dovecot auth sockets, or host PAM. | radicale/auth/ldap.py, radicale/auth/imap.py, radicale/auth/oauth2.py, radicale/auth/dovecot.py, radicale/auth/pam.py | `[{"at": "radicale/auth/ldap.py:420", "has": "def _login_ext_with_groups("}, {"at": "radicale/auth/oauth2.py:73", "has": "response = requests.post("}]` |  |  |  |  |  |  |
| Reverse-proxy header authenticator | autenticazione |  | Authentication engine |  | Trusts pre-authenticated identity headers (REMOTE_USER, HTTP_REMOTE_USER, HTTP_X_REMOTE_USER) from a reverse proxy or WSGI server, plus none and denyall modes. | radicale/auth/remote_user.py, radicale/auth/http_remote_user.py, radicale/auth/http_x_remote_user.py, radicale/auth/none.py, radicale/auth/denyall.py | `[{"at": "radicale/auth/remote_user.py:36", "has": "def get_external_login(self, environ: types.WSGIEnviron"}]` |  |  |  |  |  |  |
| Group and rights authorization engine | autenticazione |  | CalDAV and CardDAV server |  | Resolves user group memberships (htgroup or auth-provided LDAP/PAM groups) and evaluates collection/item access rights (owner_only, owner_write, authenticated, or regex from_file). | radicale/group, radicale/rights | `[{"at": "radicale/rights/__init__.py:120", "has": "def authorization(self, user: str, user_groups: set, path: str) -> str:"}, {"at": "radicale/group/htgroup.py:140", "has": "def _groups(self, login: str) -> Set[str]:"}]` |  |  |  |  |  |  |
| Calendar and contact item processor | funzionalità |  | CalDAV and CardDAV server |  | Parses, validates, filters, and serializes iCalendar (VEVENT/VTODO/VJOURNAL) and vCard (VCARD) items via vobject, including recurrence expansion and VCF-to-ICS birthday conversion. | radicale/item | `[{"at": "radicale/item/__init__.py:612", "has": "class Item:"}, {"at": "radicale/item/filter.py:662", "has": "def simplify_prefilters("}]` |  |  |  |  |  |  |
| Notification hooks dispatcher | funzionalità |  | CalDAV and CardDAV server |  | Pluggable post-mutation notification framework emitting upsert and delete events after PUT, DELETE, and PROPPATCH operations. | radicale/hook | `[{"at": "radicale/app/put.py:389", "has": "self._hook.notify(hook_notification_item)"}, {"at": "radicale/app/delete.py:151", "has": "self._hook.notify(notification_item)"}]` |  |  |  |  |  |  |
| Email and iTIP scheduling hook | funzionalità |  | Notification hooks dispatcher |  | Generates calendar event attendee notifications and RFC 5546 iTIP scheduling emails (REQUEST/CANCEL/REPLY) and delivers them over SMTP. | radicale/hook/email | `[{"at": "radicale/hook/email/__init__.py:1086", "has": "def notify(self, notification_item) -> None:"}, {"at": "radicale/hook/email/__init__.py:989", "has": "server = smtplib.SMTP(host=self.host, port=self.port)"}]` |  |  |  |  |  |  |
| RabbitMQ event hook | funzionalità |  | Notification hooks dispatcher |  | Publishes JSON HookNotificationItem messages for collection and item mutations to a durable RabbitMQ queue via pika. | radicale/hook/rabbitmq | `[{"at": "radicale/hook/rabbitmq/__init__.py:52", "has": "connection = pika.BlockingConnection(parameters)"}, {"at": "radicale/hook/rabbitmq/__init__.py:76", "has": "self._channel.basic_publish("}]` |  |  |  |  |  |  |
| Deployment and reverse proxy configurations | altro |  | CalDAV and CardDAV server |  | Container build files, Docker Compose stack, systemd unit, logwatch Perl script, and reference reverse-proxy configs for Nginx, Apache, Caddy, Lighttpd, and Ferron. | Dockerfile, Dockerfile.dev, compose.yaml, contrib | `[{"at": "compose.yaml:3", "has": "radicale:"}, {"at": "contrib/systemd/radicale.service:9", "has": "ExecStart=/usr/libexec/radicale/radicale"}]` |  |  |  |  |  |  |
| Web interface | applicazione |  | Radicale | Browser | Built-in single-page vanilla JavaScript web application served under /.web for signing in, browsing/creating/editing/uploading/deleting/downloading collections, downloading mobileconfig profiles, and managing shares. | radicale/web | `[{"at": "radicale/web/internal_data/index.html:14", "has": "<title>Radicale Web Interface</title>"}, {"at": "radicale/web/internal.py:59", "has": "return httputils.serve_resource("}]` |  |  |  |  |  |  |
| Web asset server | servizio o API |  | Web interface |  | Serves the built-in HTML/CSS/JS/SVG assets from radicale/web/internal_data/ and dynamically generates /.web/js/config.js from [web] prefer_browser_login. | radicale/web/__init__.py, radicale/web/internal.py, radicale/web/none.py | `[{"at": "radicale/web/internal.py:46", "has": "if path == \"/.web/js/config.js\":"}, {"at": "radicale/app/get.py:223", "has": "return self._web.get(environ, base_prefix, path, user, user_groups, request_info)"}]` | GET /.web, GET /.web/*, GET /.web/js/config.js, POST /.web/* |  |  |  |  |  |
| Sign in screen | schermata |  | Web interface | Browser | Login screen probing existing proxy authentication or collecting username and password to discover the user's DAV principal via PROPFIND /. | radicale/web/internal_data/index.html, radicale/web/internal_data/js/main.js, radicale/web/internal_data/js/scenes/LoginScene.js, radicale/web/internal_data/js/scenes/LoadingScene.js, radicale/web/internal_data/js/scenes/scene_manager.js, radicale/web/internal_data/js/config.js, radicale/web/internal_data/js/constants.js, radicale/web/internal_data/js/api/common.js, radicale/web/internal_data/js/api/api.js | `[{"at": "radicale/web/internal_data/index.html:47", "has": "<h1>Sign in</h1>"}, {"at": "radicale/web/internal_data/js/scenes/LoginScene.js:86", "has": "this._principal_req = get_principal("}]` |  |  |  |  |  |  |
| Collections overview screen | schermata |  | Web interface | Browser | Main dashboard listing own and incoming shared calendars, address books, and webcals with copyable DAV/free-busy URLs, ICS/VCF download, Apple mobileconfig download, and incoming share toggles. | radicale/web/internal_data/js/scenes/CollectionsScene.js, radicale/web/internal_data/js/models/collection.js, radicale/web/internal_data/js/utils | `[{"at": "radicale/web/internal_data/js/scenes/CollectionsScene.js:247", "has": "export class CollectionsScene {"}, {"at": "radicale/web/internal_data/js/utils/collections_cache.js:90", "has": "this.collections_req = get_collections("}]` |  |  |  |  |  |  |
| Create and edit collection screen | schermata |  | Web interface | Browser | Form screen for creating a new calendar, address book, or webcal (MKCOL) or updating display name, description, color, type, and source metadata (PROPPATCH). | radicale/web/internal_data/js/scenes/CreateEditCollectionScene.js | `[{"at": "radicale/web/internal_data/js/scenes/CreateEditCollectionScene.js:160", "has": "this._create_edit_req = edit_collection("}, {"at": "radicale/web/internal_data/js/scenes/CreateEditCollectionScene.js:162", "has": "this._create_edit_req = create_collection("}]` |  |  |  |  |  |  |
| Upload collection screen | schermata |  | Web interface | Browser | File picker screen uploading one or more .ics or .vcf files into new collections via PUT with If-None-Match: *. | radicale/web/internal_data/js/scenes/UploadCollectionScene.js | `[{"at": "radicale/web/internal_data/index.html:355", "has": "<h1>Upload Collection</h1>"}, {"at": "radicale/web/internal_data/js/scenes/UploadCollectionScene.js:130", "has": "this._upload_req = upload_collection("}]` |  |  |  |  |  |  |
| Delete confirmation screen | schermata |  | Web interface | Browser | Confirmation dialog requiring phrase verification before deleting a collection (DELETE) or a share entry (POST /.sharing/v1/*/delete). | radicale/web/internal_data/js/scenes/DeleteConfirmationScene.js | `[{"at": "radicale/web/internal_data/index.html:380", "has": "<h1 data-name=\"headertitle\">Delete Collection</h1>"}, {"at": "radicale/web/internal_data/js/scenes/DeleteConfirmationScene.js:92", "has": "this._delete_req = this._delete_action("}]` |  |  |  |  |  |  |
| Collection sharing screen | schermata |  | Web interface | Browser | Screen listing token and mapped shares for a collection with copyable share links and actions to add, edit, or delete shares. | radicale/web/internal_data/js/scenes/ShareCollectionScene.js, radicale/web/internal_data/js/api/sharing.js | `[{"at": "radicale/web/internal_data/index.html:168", "has": "<h1>Sharing</h1>"}, {"at": "radicale/web/internal_data/js/scenes/ShareCollectionScene.js:42", "has": "export class ShareCollectionScene {"}]` |  |  |  |  |  |  |
| Create and edit share screen | schermata |  | Web interface | Browser | Form screen configuring target user/path, permissions, enabled/hidden flags, birthday conversion templates, and property overlays for token or map shares. | radicale/web/internal_data/js/scenes/CreateEditShareScene.js | `[{"at": "radicale/web/internal_data/index.html:250", "has": "<h1>New Share</h1>"}, {"at": "radicale/web/internal_data/js/scenes/CreateEditShareScene.js:389", "has": "update_share_by_map("}]` |  |  |  |  |  |  |
| Filesystem storage | filesystem |  | Radicale | Server host | On-disk persistence layer storing user collections, .ics/.vcf items, .Radicale.props metadata, pickle caches, file locks, sharing databases, and configuration/credential files. | radicale/storage, radicale/sharing/csv.py, radicale/sharing/files.py, config, rights | `[{"at": "radicale/storage/multifilesystem/base.py:114", "has": "return os.path.join(self._filesystem_folder, \"collection-root\")"}, {"at": "radicale/sharing/csv.py:43", "has": "sharing_db_file = os.path.join(folder_db, \"sharing.csv\")"}]` |  |  |  |  |  |  |
| Collection filesystem store | filesystem |  | Filesystem storage | Server host | Folder tree under collection-root/ holding one directory per principal/collection, .Radicale.props JSON metadata, and one .ics or .vcf file per item with atomic writes. | radicale/storage/__init__.py, radicale/storage/multifilesystem/__init__.py, radicale/storage/multifilesystem/base.py, radicale/storage/multifilesystem/create_collection.py, radicale/storage/multifilesystem/discover.py, radicale/storage/multifilesystem/get.py, radicale/storage/multifilesystem/upload.py, radicale/storage/multifilesystem/delete.py, radicale/storage/multifilesystem/move.py, radicale/storage/multifilesystem/meta.py, radicale/storage/multifilesystem_nolock.py | `[{"at": "radicale/storage/multifilesystem/meta.py:39", "has": "self._filesystem_path, \".Radicale.props\")"}, {"at": "radicale/storage/multifilesystem/upload.py:38", "has": "def upload(self, href: str, item: radicale_item.Item"}]` |  |  |  |  |  |  |
| Collection cache and sync history store | filesystem |  | Filesystem storage | Server host | Pickle cache subfolders (.Radicale.cache/item, history, sync-token or collection-cache/) accelerating item parsing, ETag history tracking, and RFC 6578 sync-collection tokens. | radicale/storage/multifilesystem/cache.py, radicale/storage/multifilesystem/history.py, radicale/storage/multifilesystem/sync.py | `[{"at": "radicale/storage/multifilesystem/cache.py:92", "has": "self._storage._get_collection_cache_subfolder(self._filesystem_path, \".Radicale.cache\", \"item\")"}, {"at": "radicale/storage/multifilesystem/sync.py:73", "has": "self._storage._get_collection_cache_subfolder(self._filesystem_path, \".Radicale.cache\", \"sync-token\")"}]` |  |  |  |  |  |  |
| Storage lock and post-write hook | filesystem |  | Filesystem storage | Server host | Reader/writer lock file (.Radicale.lock) serializing storage mutations and executing the configured [storage] hook shell command after write locks finish. | radicale/storage/multifilesystem/lock.py | `[{"at": "radicale/storage/multifilesystem/lock.py:64", "has": "lock_path = os.path.join(self._filesystem_folder, \".Radicale.lock\")"}, {"at": "radicale/storage/multifilesystem/lock.py:114", "has": "p = subprocess.Popen("}]` |  |  |  |  |  |  |
| Sharing database store | filesystem |  | Filesystem storage | Server host | On-disk sharing registry persisting token and mapped collection share definitions either in collection-db/sharing.csv or per-share pickle files under collection-db/files/. | radicale/sharing/csv.py, radicale/sharing/files.py | `[{"at": "radicale/sharing/csv.py:390", "has": "writer = csv.DictWriter(csvfile, fieldnames=sharing.DB_FIELDS_V1, delimiter=';')"}, {"at": "radicale/sharing/files.py:294", "has": "pickle.dump((version, row), fb)"}]` |  |  |  |  |  |  |
| Configuration and credential files | filesystem |  | Filesystem storage | Server host | Local INI configuration files (/etc/radicale/config, ~/.config/radicale/config, RADICALE_CONFIG), htpasswd user credential files, htgroup group files, and custom regex rights files. | config, rights, radicale/config.py, radicale/auth/htpasswd.py, radicale/group/htgroup.py, radicale/rights/from_file.py | `[{"at": "radicale/config.py:48", "has": "\"?/etc/radicale/config\","}, {"at": "radicale/rights/from_file.py:58", "has": "with open(self._filename, \"r\") as f:"}]` |  |  |  |  |  |  |
| Principal | entità |  | Filesystem storage | Collection filesystem store | Per-user root collection directory (/{user}/) automatically provisioned on first authenticated request along with optional predefined collections. | store:collection_root/principal, radicale/app/__init__.py | `[{"at": "radicale/app/__init__.py:633", "has": "principal_path = \"/%s/\" % user"}, {"at": "radicale/app/__init__.py:641", "has": "new_coll, _, _ = self._storage.create_collection(principal_path)"}]` |  |  |  |  |  |  |
| Collection | entità |  | Filesystem storage | Collection filesystem store | Calendar (VCALENDAR), address book (VADDRESSBOOK), or subscribed webcal folder with JSON metadata stored in .Radicale.props. | store:collection_root/collection, store:collection_root/props, radicale/storage/multifilesystem/meta.py | `[{"at": "radicale/storage/multifilesystem/create_collection.py:61", "has": "def create_collection(self, href: str,"}, {"at": "radicale/storage/multifilesystem/meta.py:64", "has": "def set_meta(self, props: Mapping[str, str]) -> None:"}]` |  |  |  |  |  |  |
| Calendar or contact item | entità |  | Filesystem storage | Collection filesystem store | Individual iCalendar component (VEVENT, VTODO, VJOURNAL) or vCard contact (VCARD) stored as a single .ics or .vcf file inside its collection directory. | store:collection_root/item, radicale/item/__init__.py | `[{"at": "radicale/item/__init__.py:612", "has": "class Item:"}, {"at": "radicale/storage/multifilesystem/get.py:57", "has": "def _get(self, href: str, verify_href: bool = True"}]` |  |  |  |  |  |  |
| Sync token and item cache | entità |  | Filesystem storage | Collection cache and sync history store | Cached parsed item metadata, per-href history ETags, and SHA-based sync tokens used for incremental CalDAV/CardDAV synchronization. | store:collection_cache/item, store:collection_cache/history, store:collection_cache/sync_token, radicale/storage/multifilesystem/sync.py | `[{"at": "radicale/storage/multifilesystem/cache.py:84", "has": "def _store_item_cache("}, {"at": "radicale/storage/multifilesystem/history.py:42", "has": "def _update_history_etag(self, href, item):"}]` |  |  |  |  |  |  |
| Share record | entità |  | Filesystem storage | Sharing database store | Token or mapped collection share entry holding owner, target user/group/realm, permissions, enabled/hidden flags, overlay properties, and optional birthday/free-busy actions. | store:sharing_db/shares, radicale/sharing/common.py | `[{"at": "radicale/sharing/__init__.py:37", "has": "DB_FIELDS_V1: Sequence[str] = ('ShareType', 'PathOrToken', 'PathMapped'"}, {"at": "radicale/sharing/common.py:24", "has": "def database_common_check_row_match("}]` |  |  |  |  |  |  |
| CI and test suites | altro |  | Radicale |  | Automated testing, linting, JavaScript type checking, HTML validation, and multi-platform PyPI/Docker release infrastructure. | .github, radicale/tests, integ_tests, caldav_compat_tests, .flake8, .mdl.style, .mdlrc, MANIFEST.in, radicale/web/jsconfig.json | `[{"at": ".github/workflows/test.yml:56", "has": "run: tox -c pyproject.toml -e py"}, {"at": ".github/workflows/pypi-publish.yml:19", "has": "run: python -m build --sdist --wheel"}]` |  |  |  |  |  |  |
| Unit and storage test suite | altro |  | CI and test suites |  | Pytest unit and integration test suite covering DAV protocol handlers, auth/rights/group plugins, filesystem storage (including VFAT/NTFS/HFS+), hooks, sharing, and WSGI servers. | radicale/tests | `[{"at": "radicale/tests/test_base.py:71", "has": "class TestBaseRequests(BaseTest):"}, {"at": "pyproject.toml:106", "has": "commands = [[\"pytest\", \"-r\", \"s\", \".\"]]"}]` |  |  |  |  |  |  |
| Playwright Web UI integration tests | altro |  | CI and test suites |  | End-to-end Playwright Chromium tests launching live Radicale subprocesses to verify Web UI login, collection CRUD, upload/download, mobileconfig, and sharing scenes. | integ_tests | `[{"at": "integ_tests/common.py:181", "has": "[sys.executable, \"-m\", \"radicale\", \"--config\", str(config_path)],"}, {"at": "integ_tests/test_basic_operation.py:43", "has": "def test_index_html_loads("}]` |  |  |  |  |  |  |
| CalDAV compatibility test suite | altro |  | CI and test suites |  | Interoperability test suite running caldav-server-tester against a live Radicale server subprocess and asserting against a pinned compatibility baseline. | caldav_compat_tests | `[{"at": "caldav_compat_tests/common.py:86", "has": "[sys.executable, \"-m\", \"radicale\", \"--config\", str(config_path)],"}, {"at": "caldav_compat_tests/test_compatibility.py:99", "has": "def test_compatibility(radicale_server: str) -> None:"}]` |  |  |  |  |  |  |
| GitHub Actions workflows | altro |  | CI and test suites |  | CI/CD workflows running lint, Python/PyPy test matrices, JS tsc check, HTML5 validation, Playwright UI tests, CalDAV compatibility tests, CodeQL, Coveralls, PyPI publish, and Docker multi-arch image builds. | .github/workflows | `[{"at": ".github/workflows/test.yml:320", "has": "npx -y -p typescript@7.0.2 tsc -p radicale/web/jsconfig.json"}, {"at": ".github/workflows/docker-publish.yml:69", "has": "uses: docker/build-push-action@v6"}]` |  |  |  |  |  |  |
| Calendar and contacts user | attore | external |  |  | Authenticated user managing personal calendars, tasks, journals, and address books via the Web UI or CalDAV/CardDAV clients. |  | `[{"at": "radicale/web/internal_data/index.html:47", "has": "<h1>Sign in</h1>"}]` |  | radicale/web/internal_data/index.html:47, radicale/app/__init__.py:575 |  |  |  |  |
| Share recipient | attore | external |  |  | User accessing another owner's shared collection via a mapped path or an unauthenticated client fetching a secret /.token/ link. |  | `[{"at": "radicale/sharing/__init__.py:80", "has": "# token: share by secret token (does not require authentication)"}]` |  | radicale/sharing/__init__.py:79, radicale/app/get.py:284 |  |  |  |  |
| Server administrator | attore | external |  |  | Operator configuring Radicale, managing htpasswd/htgroup/rights files, running offline verification CLI checks, and operating deployments. |  | `[{"at": "radicale/__main__.py:67", "has": "parser.add_argument(\"--verify-storage\""}]` |  | radicale/__main__.py:67, contrib/systemd/radicale.service:9 |  |  |  |  |
| Maintainer | attore | external |  |  | Developer pushing changes, running tox/pytest/Playwright test suites, and releasing Python packages and Docker images. |  | `[{"at": ".github/workflows/pypi-publish.yml:19", "has": "run: python -m build --sdist --wheel"}]` |  | .github/workflows/test.yml:4, .github/workflows/pypi-publish.yml:19 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser executing the built-in vanilla-JS SPA served at /.web. |  | `[{"at": "radicale/web/internal_data/index.html:17", "has": "<script type=\"module\" src=\"js/main.js\"></script>"}]` |  | radicale/web/internal_data/index.html:14, radicale/web/internal_data/js/main.js:31 |  |  |  |  |
| CalDAV and CardDAV client | dispositivo | external |  |  | External desktop or mobile calendar/contacts client (such as Apple Calendar/Contacts, Thunderbird, or DAVx5) speaking WebDAV/CalDAV/CardDAV. |  | `[{"at": "radicale/app/get.py:246", "has": "PayloadDisplayName=\"Radicale Calendar+Contacts\","}]` |  | radicale/app/__init__.py:548, radicale/app/get.py:226 |  |  |  |  |
| Server host | dispositivo | external |  |  | Linux, macOS, Windows, or Alpine container host running the Radicale Python process and hosting its local filesystem storage. |  | `[{"at": "Dockerfile:29", "has": "ENTRYPOINT [ \"/app/bin/python\", \"/app/bin/radicale\"]"}]` |  | Dockerfile:16, contrib/systemd/radicale.service:9 |  |  |  |  |
| RabbitMQ | coda | external |  |  | Optional RabbitMQ message broker receiving durable JSON change notifications on item or collection writes and deletes. |  | `[{"at": "radicale/hook/rabbitmq/__init__.py:52", "has": "connection = pika.BlockingConnection(parameters)"}]` |  | radicale/hook/rabbitmq/__init__.py:52, radicale/hook/rabbitmq/__init__.py:76 | rabbitmq | provider | outbound change notification broker | AMQP basic_publish via pika |
| SMTP mail server | servizio o API | external |  |  | Optional external SMTP relay delivering attendee notification and iTIP scheduling emails generated by the email hook. |  | `[{"at": "radicale/hook/email/__init__.py:989", "has": "server = smtplib.SMTP(host=self.host, port=self.port)"}]` |  | radicale/hook/email/__init__.py:989, radicale/hook/email/__init__.py:998 |  | provider | outgoing calendar notification and iTIP scheduling email | SMTP, STARTTLS, or SMTPS via smtplib |
| OpenLDAP directory | autenticazione | external |  |  | Optional LDAP directory server authenticating users and providing group memberships. |  | `[{"at": "radicale/auth/ldap.py:78", "has": "import ldap3"}]` |  | radicale/auth/ldap.py:78, radicale/auth/ldap.py:420 | openldap | provider | directory authentication and group lookup | LDAP/LDAPS/StartTLS bind and search via ldap3 or python-ldap |
| IMAP mail server | autenticazione | external |  |  | Optional IMAP server verifying user credentials over TLS, StartTLS, or cleartext IMAP. |  | `[{"at": "radicale/auth/imap.py:71", "has": "connection = imaplib.IMAP4_SSL("}]` |  | radicale/auth/imap.py:71, radicale/auth/imap.py:85 |  | provider | mail account credential verification | IMAP/IMAPS PLAIN or LOGIN via imaplib |
| OAuth2 identity provider | autenticazione | external |  |  | Optional OAuth2 server validating username and password via grant_type=password against its token endpoint. |  | `[{"at": "radicale/auth/oauth2.py:73", "has": "response = requests.post("}]` |  | radicale/auth/oauth2.py:73 |  | provider | resource owner password credential validation | HTTPS POST to OAuth2 token endpoint via requests |
| Dovecot auth service | autenticazione | external |  |  | Optional Dovecot authentication socket verifying PLAIN credentials over AF_UNIX or TCP. |  | `[{"at": "radicale/auth/dovecot.py:79", "has": "sock.connect(self.address)"}]` |  | radicale/auth/dovecot.py:79, radicale/auth/dovecot.py:175 |  | provider | Dovecot user credential verification | Dovecot authentication protocol v1.1 over Unix or TCP socket |
| Host PAM subsystem | autenticazione | external |  |  | Optional host Linux/Unix PAM service authenticating local system accounts and returning primary and supplementary groups. |  | `[{"at": "radicale/auth/pam.py:123", "has": "if self.pam_authenticate(login, password, service=self._service):"}]` |  | radicale/auth/pam.py:58, radicale/auth/pam.py:123 |  | provider | local operating system account authentication and POSIX group resolution | PAM authenticate and POSIX pwd/grp lookup |
| Reverse proxy or external WSGI server | gateway | external |  |  | Optional front-end reverse proxy or WSGI server forwarding client requests with X-Script-Name, X-Forwarded-For, and REMOTE_USER headers. |  | `[{"at": "radicale.wsgi:7", "has": "from radicale import application"}]` |  | radicale.wsgi:7, radicale/app/__init__.py:506, contrib/nginx/radicale.conf |  | provider | TLS termination, path prefixing, and optional REMOTE_USER authentication | HTTP reverse proxy (Nginx, Apache, Caddy, Lighttpd, Ferron) or WSGI (uWSGI, Gunicorn, mod_wsgi) |
| External storage hook command | servizio o API | external |  |  | User-configured shell command executed inside the storage folder after every write lock release (commonly git add/commit). |  | `[{"at": "radicale/storage/multifilesystem/lock.py:114", "has": "p = subprocess.Popen("}]` |  | radicale/storage/multifilesystem/lock.py:114 |  | piattaforma di integrazione | post-write external command such as git commit or backup script | shell subprocess execution on storage write lock release |
| Github Actions | servizio o API | external |  |  | CI/CD platform running linting, multi-OS Python/PyPy test matrices, Playwright UI tests, CalDAV compatibility checks, and releases. |  | `[{"at": ".github/workflows/test.yml:44", "has": "test-ubuntu-python-newest:"}]` |  | .github/workflows/test.yml:44, .github/workflows/docker-publish.yml:15 | github.actions | provider | continuous integration, testing, and release automation | GitHub Actions workflows |
| Coveralls | servizio o API | external |  |  | External coverage service receiving pytest-cov results uploaded from the test workflow. |  | `[{"at": ".github/workflows/test.yml:291", "has": "run: coveralls --service=github"}]` |  | .github/workflows/test.yml:291, .github/workflows/test.yml:307 | coveralls | provider | test coverage reporting | HTTPS coverage upload from CI |
| GitHub | servizio o API | external |  |  | Hosts Kozea/Radicale source, publishes multi-arch container images on ghcr.io, and deploys documentation to gh-pages. |  | `[{"at": ".github/workflows/docker-publish.yml:11", "has": "GHCR_REGISTRY: ghcr.io"}]` |  | .github/workflows/docker-publish.yml:11, .github/workflows/generate-documentation.yml:17 | github | provider | source hosting, GHCR container registry, and documentation pages | Docker Buildx push to ghcr.io and gh-pages generation |
| Docker Hub | servizio o API | external |  |  | Public Docker registry receiving multi-architecture Radicale release and nightly images. |  | `[{"at": ".github/workflows/docker-publish.yml:50", "has": "name=${{ env.IMAGE_NAME }}"}]` |  | .github/workflows/docker-publish.yml:50, .github/workflows/docker-publish.yml:69 | docker-hub | provider | public container image registry | Docker Buildx push from CI |
| PyPI | servizio o API | external |  |  | Python Package Index receiving source distributions and wheels published on GitHub release. |  | `[{"at": ".github/workflows/pypi-publish.yml:21", "has": "uses: pypa/gh-action-pypi-publish@release/v1"}]` |  | .github/workflows/pypi-publish.yml:21 |  | provider | Python package distribution registry | OIDC trusted publishing via pypa/gh-action-pypi-publish |

## 4. Flows

### Web interface sign-in and principal bootstrap

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Calendar and contacts user, Sign in screen, Web asset server, WSGI request dispatcher, Local htpasswd authenticator, Configuration and credential files, Collection filesystem store, Principal, WebDAV discovery and options endpoints, Collections overview screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web asset server | GET /.web loading the SPA |
| controllo dell'interfaccia | Sign in screen | Sign in form submit on #loginscene |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Principal | User principal folder provisioned on disk if missing |
| shown value | Collections overview screen | Authenticated collections dashboard rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Web asset server | GET /.web request for the built-in SPA | attiva | radicale/app/get.py:223 | return self._web.get(environ, base_prefix, path, user, user_groups, request_info) |
| 2 | Web asset server | Sign in screen | index.html, JS modules, and dynamic config.js | trasferisce | radicale/web/internal.py:59 | return httputils.serve_resource( |
| 3 | Calendar and contacts user | Sign in screen | username and password form submission | attiva | radicale/web/internal_data/js/scenes/LoginScene.js:126 | this._perform_login(this._user, password); |
| 4 | Sign in screen | WSGI request dispatcher | PROPFIND / with HTTP Basic Authorization header | chiama | radicale/web/internal_data/js/api/api.js:35 | let request = create_request("PROPFIND", SERVER + ROOT_PATH, user, password); |
| 5 | WSGI request dispatcher | Local htpasswd authenticator | decoded login and password for verification | chiama | radicale/app/__init__.py:575 | (user, user_groups, info) = self._auth.login(login, password, context) |
| 6 | Configuration and credential files | Local htpasswd authenticator | htpasswd user hashes | legge | radicale/auth/htpasswd.py:246 | with open(self._filename, encoding=self._encoding) as f: |
| 7 | WSGI request dispatcher | Collection filesystem store | auto-create principal directory /{user}/ if absent | chiama | radicale/app/__init__.py:641 | new_coll, _, _ = self._storage.create_collection(principal_path) |
| 8 | Collection filesystem store | Principal | principal folder and optional predefined collections | scrive | radicale/storage/multifilesystem/create_collection.py:61 | def create_collection(self, href: str, |
| 9 | WSGI request dispatcher | WebDAV discovery and options endpoints | dispatched PROPFIND / for current-user-principal | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 10 | WebDAV discovery and options endpoints | Sign in screen | 207 Multi-Status with current-user-principal href and server version | trasferisce | radicale/web/internal_data/js/api/api.js:47 | callback(new Collection( |
| 11 | Sign in screen | Collections overview screen | authenticated user, credentials, and principal collection | attiva | radicale/web/internal_data/js/scenes/LoginScene.js:113 | replace_scene(collections_scene); |

### External directory and mail credential authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Calendar and contacts user, CalDAV and CardDAV client, WSGI request dispatcher, External directory and mail authenticators, OpenLDAP directory, IMAP mail server, OAuth2 identity provider, Dovecot auth service, Host PAM subsystem |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | WSGI request dispatcher | Authenticated HTTP/DAV request with Basic header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | External directory and mail authenticators | Verified username and optional groups cached in AuthCache |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | CalDAV and CardDAV client | account username and password | attiva | radicale/app/__init__.py:563 | elif authorization.startswith("Basic"): |
| 2 | CalDAV and CardDAV client | WSGI request dispatcher | DAV request carrying HTTP Basic credentials | chiama | radicale/app/__init__.py:565 | login, password = httputils.decode_request( |
| 3 | WSGI request dispatcher | External directory and mail authenticators | login, password, and AuthContext | chiama | radicale/app/__init__.py:575 | (user, user_groups, info) = self._auth.login(login, password, context) |
| 4 | External directory and mail authenticators | OpenLDAP directory | LDAP bind and user/group search when [auth] type=ldap | chiama | radicale/auth/ldap.py:420 | def _login_ext_with_groups( |
| 5 | External directory and mail authenticators | IMAP mail server | IMAP PLAIN or LOGIN authentication when [auth] type=imap | chiama | radicale/auth/imap.py:85 | connection.authenticate( |
| 6 | External directory and mail authenticators | OAuth2 identity provider | POST grant_type=password token request when [auth] type=oauth2 | chiama | radicale/auth/oauth2.py:73 | response = requests.post( |
| 7 | External directory and mail authenticators | Dovecot auth service | Dovecot v1.1 AUTH PLAIN command when [auth] type=dovecot | chiama | radicale/auth/dovecot.py:175 | b'AUTH\t%u\tPLAIN\tservice=radicale%s\tresp=%b\n' % |
| 8 | External directory and mail authenticators | Host PAM subsystem | PAM authenticate and POSIX group lookup when [auth] type=pam | chiama | radicale/auth/pam.py:123 | if self.pam_authenticate(login, password, service=self._service): |

### Reverse-proxy pre-authenticated access

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Reverse proxy or external WSGI server, WSGI request dispatcher, Reverse-proxy header authenticator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Reverse proxy or external WSGI server | Proxied HTTP/WSGI request carrying identity header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | WSGI request dispatcher | Request authorized under forwarded user identity without Basic challenge |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reverse proxy or external WSGI server | WSGI request dispatcher | forwarded HTTP/WSGI request with REMOTE_USER or X-Remote-User and X-Script-Name | chiama | radicale/app/__init__.py:506 | base_prefix_src = ("HTTP_X_SCRIPT_NAME" if "HTTP_X_SCRIPT_NAME" in |
| 2 | WSGI request dispatcher | Reverse-proxy header authenticator | WSGI environ to extract pre-authenticated identity | chiama | radicale/app/__init__.py:558 | external_login = self._auth.get_external_login(environ) |

### Access rights and group membership evaluation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | WSGI request dispatcher, Group and rights authorization engine, Configuration and credential files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | WSGI request dispatcher | Authenticated request requiring collection or item authorization |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | WSGI request dispatcher | Access permitted or rejected with 403/401 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | WSGI request dispatcher | Group and rights authorization engine | authenticated login for group resolution and path permission checks | chiama | radicale/app/__init__.py:621 | user_groups = self._group.groups(login) |
| 2 | Configuration and credential files | Group and rights authorization engine | htgroup group definitions and regex rights rules | legge | radicale/group/htgroup.py:83 | with open(self._filename, encoding=self._encoding) as f: |
| 3 | Configuration and credential files | Group and rights authorization engine | from_file regex access rules | legge | radicale/rights/from_file.py:58 | with open(self._filename, "r") as f: |
| 4 | Group and rights authorization engine | WSGI request dispatcher | resolved permission flags (R/r/W/w/i/f/P/T/M) | trasferisce | radicale/app/base.py:307 | self.permissions = self._rights.authorization(self.user, self.user_groups, self.path) |

### WebDAV discovery and principal collection listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Collections overview screen, CalDAV and CardDAV client, WSGI request dispatcher, WebDAV discovery and options endpoints, Sharing API endpoints, Collection filesystem store, Collection, Sharing database store, Share record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collections overview screen | Dashboard loading principal collections and shares |
| rotta | WebDAV discovery and options endpoints | OPTIONS /* and PROPFIND /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Collections overview screen | Sorted own and shared collection cards rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Collections overview screen | open collections overview or click Refresh | attiva | radicale/web/internal_data/js/utils/collections_cache.js:90 | this.collections_req = get_collections( |
| 2 | Calendar and contacts user | CalDAV and CardDAV client | calendar/addressbook discovery or sync | attiva | radicale/app/__init__.py:548 | if (path.rstrip("/").endswith("/.well-known/caldav") or |
| 3 | CalDAV and CardDAV client | WSGI request dispatcher | OPTIONS and PROPFIND requests (or .well-known redirect) | chiama | radicale/app/options.py:30 | def do_OPTIONS( |
| 4 | Collections overview screen | WSGI request dispatcher | PROPFIND /{user}/ (Depth: 1) and POST /.sharing/v1/all/list | chiama | radicale/web/internal_data/js/api/api.js:88 | let request = create_request("PROPFIND", SERVER + collection.href, user, password); |
| 5 | WSGI request dispatcher | WebDAV discovery and options endpoints | dispatched PROPFIND request | chiama | radicale/app/propfind.py:678 | def do_PROPFIND( |
| 6 | WSGI request dispatcher | Sharing API endpoints | dispatched POST /.sharing/v1/all/info and all/list | chiama | radicale/app/post.py:33 | elif path == "/.sharing" or path.startswith("/.sharing/"): |
| 7 | Collection | Collection filesystem store | collection directories and .Radicale.props metadata | legge | radicale/storage/multifilesystem/discover.py:41 | def discover( |
| 8 | Collection filesystem store | WebDAV discovery and options endpoints | discovered collections and item counts | legge | radicale/app/propfind.py:729 | items_iter = iter(self._storage.discover( |
| 9 | Share record | Sharing database store | incoming and outgoing share rows | legge | radicale/sharing/csv.py:94 | def database_get_sharing( |
| 10 | Sharing database store | Sharing API endpoints | filtered share definitions and overlay properties | legge | radicale/sharing/__init__.py:482 | def sharing_collection_list( |
| 11 | Sharing API endpoints | WebDAV discovery and options endpoints | virtual mapped collections merged into PROPFIND | trasferisce | radicale/app/propfind.py:818 | with self._storage.acquire_lock("r", c_user): |
| 12 | WebDAV discovery and options endpoints | Collections overview screen | 207 Multi-Status XML listing collections and privileges | trasferisce | radicale/web/internal_data/js/api/api.js:106 | callback(collections, null); |

### Calendar and address book creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Create and edit collection screen, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item write endpoints, Storage lock and post-write hook, Collection filesystem store, Collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create and edit collection screen | Create button on #createcollectionscene |
| rotta | Collection and item write endpoints | MKCOL /* and MKCALENDAR /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collection | New collection directory and metadata persisted on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Create and edit collection screen | new collection type, href, title, description, color, or webcal source | attiva | radicale/web/internal_data/js/scenes/CreateEditCollectionScene.js:162 | this._create_edit_req = create_collection( |
| 2 | Calendar and contacts user | CalDAV and CardDAV client | create calendar or address book command | attiva | radicale/app/mkcalendar.py:34 | def do_MKCALENDAR( |
| 3 | Create and edit collection screen | WSGI request dispatcher | MKCOL /{user}/{href}/ XML request | chiama | radicale/web/internal_data/js/api/api.js:322 | let request = create_request(create ? "MKCOL" : "PROPPATCH", SERVER + collection.href, user, password); |
| 4 | CalDAV and CardDAV client | WSGI request dispatcher | MKCOL or MKCALENDAR XML request | chiama | radicale/app/mkcol.py:34 | def do_MKCOL( |
| 5 | WSGI request dispatcher | Collection and item write endpoints | dispatched MKCOL or MKCALENDAR request | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 6 | Collection and item write endpoints | Storage lock and post-write hook | acquire exclusive storage write lock | usa | radicale/app/mkcol.py:72 | with self._storage.acquire_lock("w", user, path=path, request="MKCOL", actor=actor): |
| 7 | Collection and item write endpoints | Collection filesystem store | new collection path and initial WebDAV properties | chiama | radicale/app/mkcol.py:84 | self._storage.create_collection(path, props=props) |
| 8 | Collection filesystem store | Collection | collection directory and .Radicale.props file | scrive | radicale/storage/multifilesystem/create_collection.py:61 | def create_collection(self, href: str, |

### Calendar and address book metadata editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Create and edit collection screen, WSGI request dispatcher, Collection and item write endpoints, Collection filesystem store, Collection, Notification hooks dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create and edit collection screen | Save button on #editcollectionscene |
| rotta | Collection and item write endpoints | PROPPATCH /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collection | Collection .Radicale.props updated on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Create and edit collection screen | edited collection title, description, color, or component set | attiva | radicale/web/internal_data/js/scenes/CreateEditCollectionScene.js:160 | this._create_edit_req = edit_collection( |
| 2 | Create and edit collection screen | WSGI request dispatcher | PROPPATCH /{user}/{href}/ propertyupdate XML | chiama | radicale/web/internal_data/js/api/api.js:322 | let request = create_request(create ? "MKCOL" : "PROPPATCH", SERVER + collection.href, user, password); |
| 3 | WSGI request dispatcher | Collection and item write endpoints | dispatched PROPPATCH request | chiama | radicale/app/proppatch.py:109 | def do_PROPPATCH( |
| 4 | Collection and item write endpoints | Collection filesystem store | updated collection metadata mapping | chiama | radicale/app/proppatch.py:97 | collection.set_meta(all_props) |
| 5 | Collection filesystem store | Collection | atomically written .Radicale.props JSON | scrive | radicale/storage/multifilesystem/meta.py:64 | def set_meta(self, props: Mapping[str, str]) -> None: |
| 6 | Collection and item write endpoints | Notification hooks dispatcher | collection metadata update notification | chiama | radicale/app/proppatch.py:275 | self._hook.notify(hook_notification_item) |

### Calendar event and contact item upload and update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item write endpoints, Calendar and contact item processor, Storage lock and post-write hook, Collection filesystem store, Calendar or contact item, Notification hooks dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item write endpoints | PUT /{user}/{collection}/{item} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Calendar or contact item | Item file created or updated with new ETag |
| state change | Notification hooks dispatcher | Upsert event dispatched to configured hook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | CalDAV and CardDAV client | create or edit calendar event, task, journal, or contact | attiva | radicale/app/put.py:191 | def do_PUT( |
| 2 | CalDAV and CardDAV client | WSGI request dispatcher | PUT /{user}/{collection}/{item}.ics or .vcf | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 3 | WSGI request dispatcher | Collection and item write endpoints | dispatched PUT request with iCalendar/vCard body | chiama | radicale/app/put.py:191 | def do_PUT( |
| 4 | Collection and item write endpoints | Calendar and contact item processor | raw ICS/VCF payload for parsing, UID validation, and normalization | chiama | radicale/item/__init__.py:612 | class Item: |
| 5 | Collection and item write endpoints | Storage lock and post-write hook | acquire exclusive storage write lock | usa | radicale/app/put.py:246 | with self._storage.acquire_lock("w", user, path=path, request="PUT", actor=actor): |
| 6 | Collection and item write endpoints | Collection filesystem store | validated item to write into parent collection | chiama | radicale/app/put.py:376 | uploaded_item, replaced_item = parent_item.upload(href, prepared_item) |
| 7 | Collection filesystem store | Calendar or contact item | atomically written .ics or .vcf file | scrive | radicale/storage/multifilesystem/upload.py:38 | def upload(self, href: str, item: radicale_item.Item |
| 8 | Collection and item write endpoints | Notification hooks dispatcher | UPSERT HookNotificationItem with new and replaced content | chiama | radicale/app/put.py:389 | self._hook.notify(hook_notification_item) |

### Collection bulk file upload via Web UI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Upload collection screen, WSGI request dispatcher, Collection and item write endpoints, Collection filesystem store, Collection, Calendar or contact item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Upload collection screen | Upload form submit on #uploadcollectionscene |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collection | Collection created from uploaded file |
| state change | Calendar or contact item | Parsed events or contacts stored as individual files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Upload collection screen | selected .ics or .vcf files and optional target href | attiva | radicale/web/internal_data/js/scenes/UploadCollectionScene.js:130 | this._upload_req = upload_collection( |
| 2 | Upload collection screen | WSGI request dispatcher | PUT /{user}/{collection}/ with If-None-Match: * and file contents | chiama | radicale/web/internal_data/js/api/api.js:274 | let request = create_request("PUT", SERVER + collection_href, user, password); |
| 3 | WSGI request dispatcher | Collection and item write endpoints | dispatched collection-level PUT request | chiama | radicale/app/put.py:191 | def do_PUT( |
| 4 | Collection and item write endpoints | Collection filesystem store | bulk collection creation with split items | chiama | radicale/app/put.py:328 | col, replaced_items, new_item_hrefs = self._storage.create_collection( |
| 5 | Collection filesystem store | Collection | new collection folder and metadata | scrive | radicale/storage/multifilesystem/create_collection.py:61 | def create_collection(self, href: str, |
| 6 | Collection filesystem store | Calendar or contact item | individual split .ics or .vcf item files | scrive | radicale/storage/multifilesystem/upload.py:38 | def upload(self, href: str, item: radicale_item.Item |

### Item and collection deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Delete confirmation screen, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item write endpoints, Storage lock and post-write hook, Collection filesystem store, Collection, Calendar or contact item, Notification hooks dispatcher |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Delete confirmation screen | Delete confirmation button on #deleteconfirmationscene |
| rotta | Collection and item write endpoints | DELETE /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collection | Collection removed from disk when targeting a collection |
| state change | Calendar or contact item | Item removed from disk when targeting an item |
| state change | Notification hooks dispatcher | Delete notification dispatched to hook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Delete confirmation screen | confirmation phrase and Delete click | attiva | radicale/web/internal_data/js/scenes/DeleteConfirmationScene.js:92 | this._delete_req = this._delete_action( |
| 2 | Calendar and contacts user | CalDAV and CardDAV client | delete event, contact, or collection command | attiva | radicale/app/delete.py:71 | def do_DELETE( |
| 3 | Delete confirmation screen | WSGI request dispatcher | DELETE /{user}/{collection}/ request | chiama | radicale/web/internal_data/js/api/api.js:298 | let request = create_request("DELETE", SERVER + collection.href, user, password); |
| 4 | CalDAV and CardDAV client | WSGI request dispatcher | DELETE item or collection request | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 5 | WSGI request dispatcher | Collection and item write endpoints | dispatched DELETE request | chiama | radicale/app/delete.py:71 | def do_DELETE( |
| 6 | Collection and item write endpoints | Storage lock and post-write hook | acquire exclusive storage write lock | usa | radicale/app/delete.py:97 | with self._storage.acquire_lock("w", user, path=path, request="DELETE", actor=actor): |
| 7 | Collection and item write endpoints | Collection filesystem store | delete target collection or item href | chiama | radicale/app/delete.py:40 | collection.delete(item_href) |
| 8 | Collection filesystem store | Collection | removal of collection directory and metadata | scrive | radicale/storage/multifilesystem/delete.py:31 | def delete(self, href: Optional[str] = None) -> None: |
| 9 | Collection filesystem store | Calendar or contact item | removal of .ics or .vcf item file | scrive | radicale/storage/multifilesystem/delete.py:31 | def delete(self, href: Optional[str] = None) -> None: |
| 10 | Collection and item write endpoints | Notification hooks dispatcher | DELETE HookNotificationItem | chiama | radicale/app/delete.py:151 | self._hook.notify(notification_item) |

### Item move between collections

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item write endpoints, Storage lock and post-write hook, Collection filesystem store, Calendar or contact item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item write endpoints | MOVE /* with Destination header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Calendar or contact item | Item moved to destination collection on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | CalDAV and CardDAV client | move calendar event or contact to another collection | attiva | radicale/app/move.py:36 | def do_MOVE( |
| 2 | CalDAV and CardDAV client | WSGI request dispatcher | MOVE request with Destination header | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 3 | WSGI request dispatcher | Collection and item write endpoints | dispatched MOVE request | chiama | radicale/app/move.py:36 | def do_MOVE( |
| 4 | Collection and item write endpoints | Storage lock and post-write hook | acquire exclusive write lock with path and to_path | usa | radicale/app/move.py:100 | with self._storage.acquire_lock("w", user, path=path, request="MOVE", to_path=to_path, actor=actor): |
| 5 | Collection and item write endpoints | Collection filesystem store | source item, destination collection, and destination href | chiama | radicale/app/move.py:135 | self._storage.move(item, to_collection, to_href) |
| 6 | Collection filesystem store | Calendar or contact item | relocated .ics or .vcf file and moved cache entry | scrive | radicale/storage/multifilesystem/move.py:31 | def move(self, item: radicale_item.Item, |

### CalDAV and CardDAV filtered query and sync report

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item read endpoints, Calendar and contact item processor, Collection filesystem store, Calendar or contact item, Collection cache and sync history store, Sync token and item cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item read endpoints | REPORT /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CalDAV and CardDAV client | Filtered items and new sync-token returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | CalDAV and CardDAV client | calendar date-range query, addressbook search, or incremental sync | attiva | radicale/app/report.py:1054 | def do_REPORT( |
| 2 | CalDAV and CardDAV client | WSGI request dispatcher | REPORT XML request (calendar-query, addressbook-query, multiget, free-busy, sync-collection) | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 3 | WSGI request dispatcher | Collection and item read endpoints | dispatched REPORT request | chiama | radicale/app/report.py:1054 | def do_REPORT( |
| 4 | Sync token and item cache | Collection cache and sync history store | prior sync token snapshot and history ETags | legge | radicale/storage/multifilesystem/sync.py:37 | def sync(self, old_token: str = "") -> Tuple[str, Iterable[str]]: |
| 5 | Collection cache and sync history store | Collection and item read endpoints | new sync token and changed item hrefs | legge | radicale/app/report.py:384 | sync_token, names = collection.sync(old_sync_token) |
| 6 | Calendar or contact item | Collection filesystem store | stored .ics or .vcf item content | legge | radicale/storage/multifilesystem/get.py:57 | def _get(self, href: str, verify_href: bool = True |
| 7 | Collection filesystem store | Collection and item read endpoints | candidate items from collection | legge | radicale/app/report.py:1086 | item = next(iter(self._storage.discover(path)), None) |
| 8 | Collection and item read endpoints | Calendar and contact item processor | XML filter expressions and candidate items | chiama | radicale/item/filter.py:662 | def simplify_prefilters(filters: Iterable[ET.Element], collection_tag: str |
| 9 | Collection and item read endpoints | CalDAV and CardDAV client | 207 Multi-Status XML with matching items and updated sync-token | trasferisce | radicale/app/report.py:315 | def xml_report(base_prefix: str, path: str, xml_request: Optional[ET.Element], |

### Collection sharing by map or token

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calendar and contacts user, Collection sharing screen, Create and edit share screen, Delete confirmation screen, WSGI request dispatcher, Sharing API endpoints, Sharing database store, Share record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collection sharing screen | Sharing scene listing token and map shares |
| controllo dell'interfaccia | Create and edit share screen | Create/Save button on #createeditsharescene |
| rotta | Sharing API endpoints | POST /.sharing/v1/(token\|map\|all)/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Share record | Share entry created, updated, or deleted in sharing database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Collection sharing screen | open sharing panel for a collection | attiva | radicale/web/internal_data/js/scenes/ShareCollectionScene.js:120 | update_share_list(this._user, this._password, this._collection, this._errorHandler); |
| 2 | Calendar and contacts user | Create and edit share screen | share target user/path, permissions, conversion, and property overrides | attiva | radicale/web/internal_data/js/scenes/CreateEditShareScene.js:395 | add_share_by_map(this._user, this._password, new_share, callback); |
| 3 | Calendar and contacts user | Delete confirmation screen | confirm deletion of an existing share | attiva | radicale/web/internal_data/js/scenes/ShareCollectionScene.js:197 | let delete_collection_scene = new DeleteConfirmationScene( |
| 4 | Collection sharing screen | WSGI request dispatcher | POST /.sharing/v1/all/list request | chiama | radicale/web/internal_data/js/api/sharing.js:58 | let request = create_request( |
| 5 | Create and edit share screen | WSGI request dispatcher | POST /.sharing/v1/(token\|map)/(create\|update) JSON payload | chiama | radicale/web/internal_data/js/api/sharing.js:423 | call_sharing_api( |
| 6 | Delete confirmation screen | WSGI request dispatcher | POST /.sharing/v1/(token\|map)/delete JSON payload | chiama | radicale/web/internal_data/js/api/sharing.js:505 | call_sharing_api( |
| 7 | WSGI request dispatcher | Sharing API endpoints | dispatched POST /.sharing/v1/* request | chiama | radicale/app/post.py:34 | return self._sharing.post(environ, base_prefix, path, user, user_groups, request_info) |
| 8 | Sharing API endpoints | Sharing database store | validated share row to create, update, or delete | chiama | radicale/sharing/csv.py:194 | def database_create_sharing( |
| 9 | Sharing database store | Share record | persisted CSV row or per-share pickle file | scrive | radicale/sharing/csv.py:390 | writer = csv.DictWriter(csvfile, fieldnames=sharing.DB_FIELDS_V1, delimiter=';') |

### Shared collection access via token or mapped path

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Share recipient, Collections overview screen, CalDAV and CardDAV client, WSGI request dispatcher, Collection and item read endpoints, Sharing API endpoints, Sharing database store, Share record, Collection filesystem store, Collection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item read endpoints | GET /.token/* or mapped collection URL |
| controllo dell'interfaccia | Collections overview screen | Incoming share enabled/shown toggle buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CalDAV and CardDAV client | Owner collection served under restricted share permissions |
| state change | Share record | Recipient EnabledByUser or HiddenByUser flag updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Share recipient | CalDAV and CardDAV client | open /.token/<token> link or mapped /{recipient}/{alias}/ URL | attiva | radicale/app/get.py:284 | share = self._sharing.sharing_collection_resolver(path, user, user_groups) |
| 2 | Share recipient | Collections overview screen | toggle enabled or shown state on an incoming map share | attiva | radicale/web/internal_data/js/scenes/CollectionsScene.js:362 | update_incoming_share(this._user, this._password, share, (error) => { |
| 3 | Collections overview screen | WSGI request dispatcher | POST /.sharing/v1/map/update for recipient Enabled/Hidden flags | chiama | radicale/web/internal_data/js/api/sharing.js:652 | call_sharing_api( |
| 4 | CalDAV and CardDAV client | WSGI request dispatcher | GET/PROPFIND/REPORT request targeting /.token/* or mapped collection | chiama | radicale/app/__init__.py:693 | status, headers, answer, xml_request = function( |
| 5 | WSGI request dispatcher | Collection and item read endpoints | dispatched GET request on shared URL | chiama | radicale/app/get.py:206 | def do_GET( |
| 6 | WSGI request dispatcher | Sharing API endpoints | dispatched recipient share update | chiama | radicale/app/post.py:34 | return self._sharing.post(environ, base_prefix, path, user, user_groups, request_info) |
| 7 | Collection and item read endpoints | Sharing API endpoints | resolve token or virtual mapped path to owner PathMapped and permissions filter | chiama | radicale/app/get.py:284 | share = self._sharing.sharing_collection_resolver(path, user, user_groups) |
| 8 | Share record | Sharing database store | matching enabled token or map share row | legge | radicale/sharing/files.py:92 | def database_get_sharing( |
| 9 | Sharing database store | Sharing API endpoints | resolved PathMapped, Owner, Permissions, Conversion, and Actions | legge | radicale/sharing/__init__.py:515 | def sharing_collection_resolver(self, path: str, user: str, user_groups: set) -> Union[dict, None]: |
| 10 | Collection | Collection filesystem store | owner collection items for resolved PathMapped | legge | radicale/storage/multifilesystem/discover.py:41 | def discover( |
| 11 | Collection filesystem store | Collection and item read endpoints | serialized collection under intersected share permissions | legge | radicale/app/get.py:314 | item = next(iter(self._storage.discover(path)), None) |

### Free-busy calendar view and birthday calendar conversion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Share recipient, CalDAV and CardDAV client, Collection and item read endpoints, Calendar and contact item processor, Collection filesystem store, Calendar or contact item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item read endpoints | GET /*?view=freebusy or GET on bday-converted share |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CalDAV and CardDAV client | Derived free-busy or birthday iCalendar feed delivered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Share recipient | CalDAV and CardDAV client | request ?view=freebusy or subscribe to bday-converted address book share | attiva | radicale/app/get.py:309 | if requests_freebusy_view(environ): |
| 2 | CalDAV and CardDAV client | Collection and item read endpoints | GET request with ?view=freebusy or bday share conversion | chiama | radicale/app/get.py:148 | def _freebusy_view(self, environ: types.WSGIEnviron, path: str, user: str, |
| 3 | Calendar or contact item | Collection filesystem store | calendar VEVENTs or contact VCARD BDAY entries | legge | radicale/storage/multifilesystem/get.py:57 | def _get(self, href: str, verify_href: bool = True |
| 4 | Collection filesystem store | Collection and item read endpoints | collection items for view transformation | legge | radicale/app/get.py:156 | item = next(iter(self._storage.discover(path)), None) |
| 5 | Collection and item read endpoints | Calendar and contact item processor | expand busy intervals or convert VCARD BDAY fields into recurring VEVENTs | chiama | radicale/app/get.py:362 | item_converted = item.convert_vcf_to_ics(ShareActions=share['Actions']) |
| 6 | Calendar and contact item processor | Collection and item read endpoints | synthesized VFREEBUSY/busy VEVENT or birthday VCALENDAR text | trasferisce | radicale/item/__init__.py:754 | def convert_vcf_to_ics(self, ShareActions: dict = {}) -> Union["Item", None]: |
| 7 | Collection and item read endpoints | CalDAV and CardDAV client | text/calendar ICS response with Content-Disposition | trasferisce | radicale/app/get.py:193 | answer = freebusy_collection_text( |

### Collection ICS or VCF export download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Calendar and contacts user, Collections overview screen, WSGI request dispatcher, Collection and item read endpoints, Collection filesystem store, Collection, Calendar or contact item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collections overview screen | Download link on collection card |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Collections overview screen | Browser downloads .ics or .vcf export file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Collections overview screen | click Download on a collection card | attiva | radicale/web/internal_data/index.html:110 | <a href="" title="Download" class="green" data-name="download"> |
| 2 | Collections overview screen | WSGI request dispatcher | authenticated fetch GET /{user}/{collection}/ | chiama | radicale/web/internal_data/js/scenes/CollectionsScene.js:491 | fetch(url, { headers: headers }).then((response) => { |
| 3 | WSGI request dispatcher | Collection and item read endpoints | dispatched collection GET request | chiama | radicale/app/get.py:206 | def do_GET( |
| 4 | Collection | Collection filesystem store | collection metadata and displayname | legge | radicale/storage/multifilesystem/meta.py:47 | def get_meta(self, key: Optional[str] = None) |
| 5 | Calendar or contact item | Collection filesystem store | all .ics or .vcf items in the collection | legge | radicale/storage/multifilesystem/get.py:57 | def _get(self, href: str, verify_href: bool = True |
| 6 | Collection filesystem store | Collection and item read endpoints | combined serialized VCALENDAR or VADDRESSBOOK | legge | radicale/app/get.py:370 | answer = item.serialize() |
| 7 | Collection and item read endpoints | Collections overview screen | ICS or VCF attachment download | trasferisce | radicale/app/get.py:331 | content_disposition = self._content_disposition_attachment( |

### Apple mobileconfig profile download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Calendar and contacts user, Collections overview screen, WSGI request dispatcher, Collection and item read endpoints, CalDAV and CardDAV client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Collections overview screen | Mobileconfig button on #collectionsscene |
| rotta | Collection and item read endpoints | GET /.mobileconfig |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CalDAV and CardDAV client | Downloadable Apple CalDAV/CardDAV configuration profile produced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar and contacts user | Collections overview screen | click Mobileconfig download button | attiva | radicale/web/internal_data/js/scenes/CollectionsScene.js:753 | this._download_file(mobileconfig_url, (this._user ? `${this._user}.mobileconfig` : "radicale.mobileconfig")); |
| 2 | Collections overview screen | WSGI request dispatcher | authenticated GET /.mobileconfig request | chiama | radicale/web/internal_data/js/scenes/CollectionsScene.js:749 | const mobileconfig_url = SERVER + ROOT_PATH + ".mobileconfig"; |
| 3 | WSGI request dispatcher | Collection and item read endpoints | dispatched GET /.mobileconfig with user and server netloc | chiama | radicale/app/get.py:226 | if path == "/.mobileconfig": |
| 4 | Collection and item read endpoints | Collections overview screen | generated application/x-apple-aspen-config XML plist for CalDAV and CardDAV accounts | trasferisce | radicale/app/get.py:278 | answer = plistlib.dumps(pl).decode() |
| 5 | Collections overview screen | CalDAV and CardDAV client | .mobileconfig profile imported on Apple iOS/macOS device | trasferisce | radicale/app/get.py:249 | PayloadType="com.apple.caldav.account", |

### RabbitMQ change notification publishing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Collection and item write endpoints, Notification hooks dispatcher, RabbitMQ event hook, RabbitMQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item write endpoints | PUT, DELETE, or PROPPATCH mutation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | RabbitMQ | JSON change event published to configured RabbitMQ queue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Collection and item write endpoints | Notification hooks dispatcher | HookNotificationItem on PUT, DELETE, or PROPPATCH | chiama | radicale/app/put.py:389 | self._hook.notify(hook_notification_item) |
| 2 | Notification hooks dispatcher | RabbitMQ event hook | dispatched notification item when [hook] type=rabbitmq | chiama | radicale/hook/rabbitmq/__init__.py:67 | def notify(self, notification_item): |
| 3 | RabbitMQ event hook | RabbitMQ | JSON-encoded change event published to durable queue via pika | scrive | radicale/hook/rabbitmq/__init__.py:76 | self._channel.basic_publish( |

### Post-write external storage hook execution

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Collection and item write endpoints, Storage lock and post-write hook, External storage hook command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Storage lock and post-write hook | Storage write lock context exit when [storage] hook is set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | External storage hook command | External command executed after storage write |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Collection and item write endpoints | Storage lock and post-write hook | release exclusive storage write lock with path, to_path, request, user, actor | chiama | radicale/storage/multifilesystem/lock.py:70 | def acquire_lock(self, mode: str, user: str = "", *args, **kwargs) -> Iterator[None]: |
| 2 | Storage lock and post-write hook | External storage hook command | shell command with escaped placeholders executed in storage cwd | attiva | radicale/storage/multifilesystem/lock.py:114 | p = subprocess.Popen( |

### Calendar event email and iTIP scheduling notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Collection and item write endpoints, Notification hooks dispatcher, Email and iTIP scheduling hook, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Collection and item write endpoints | PUT or DELETE on a VCALENDAR event with attendees |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | SMTP mail server | Attendee notification or iTIP invite/cancel/reply email sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Collection and item write endpoints | Notification hooks dispatcher | HookNotificationItem with new and previous VEVENT ICS content | chiama | radicale/app/put.py:389 | self._hook.notify(hook_notification_item) |
| 2 | Notification hooks dispatcher | Email and iTIP scheduling hook | dispatched notification item when [hook] type=email | chiama | radicale/hook/email/__init__.py:1086 | def notify(self, notification_item) -> None: |
| 3 | Email and iTIP scheduling hook | SMTP mail server | MIME attendee notification or iTIP REQUEST/CANCEL/REPLY email via smtplib | chiama | radicale/hook/email/__init__.py:989 | server = smtplib.SMTP(host=self.host, port=self.port) |

### Offline storage, item, and sharing verification

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Server administrator, CLI verification commands, Collection filesystem store, Calendar and contact item processor, Sharing database store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI verification commands | radicale --verify-storage \| --verify-item \| --verify-sharing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | CLI verification commands | Process exits 0 on valid data or 1 with logged errors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server administrator | CLI verification commands | radicale --verify-storage, --verify-item <file>, or --verify-sharing | attiva | radicale/__main__.py:187 | if args_ns.verify_storage: |
| 2 | Collection filesystem store | CLI verification commands | collections, items, UID uniqueness, and sync state under read lock | legge | radicale/__main__.py:192 | if not storage_.verify(): |
| 3 | CLI verification commands | Calendar and contact item processor | single .ics or .vcf file path for standalone parse validation | chiama | radicale/__main__.py:206 | if not item.verify(args_ns.verify_item[0], encoding, max_vevent_rrule_occurrence): |
| 4 | Sharing database store | CLI verification commands | sharing CSV or file database consistency check | legge | radicale/__main__.py:219 | if not sharing_.verify(): |

### Item cache, history ETag, and sync-token maintenance

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Collection filesystem store, Collection cache and sync history store, Sync token and item cache, Calendar or contact item |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Collection filesystem store | Item read, upload, move, delete, or sync operation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sync token and item cache | Item cache, history ETags, and sync tokens kept consistent on disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar or contact item | Collection filesystem store | item file bytes, mtime, and size hash | legge | radicale/storage/multifilesystem/get.py:57 | def _get(self, href: str, verify_href: bool = True |
| 2 | Collection filesystem store | Collection cache and sync history store | parsed item cache payload and history ETag updates | chiama | radicale/storage/multifilesystem/cache.py:84 | def _store_item_cache( |
| 3 | Collection cache and sync history store | Sync token and item cache | pickled item metadata, history ETag, and sync-token snapshot | scrive | radicale/storage/multifilesystem/history.py:42 | def _update_history_etag(self, href, item): |
| 4 | Sync token and item cache | Collection cache and sync history store | cached item metadata avoiding full vobject re-parsing | legge | radicale/storage/multifilesystem/cache.py:103 | def _load_item_cache(self, href: str, cache_hash: str |

### CI testing, JS type checking, and multi-platform release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, GitHub Actions workflows, Unit and storage test suite, Playwright Web UI integration tests, CalDAV compatibility test suite, Coveralls, PyPI, GitHub, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub Actions workflows | Push, pull request, schedule, or release workflow trigger |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Coveralls | Coverage metrics recorded |
| external message | PyPI | Radicale wheel and sdist released |
| external message | GitHub | Container image published to GHCR |
| external message | Docker Hub | Container image published to Docker Hub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | git push, pull request, or tagged release | attiva | .github/workflows/test.yml:4 | on: |
| 2 | Github Actions | GitHub Actions workflows | trigger test, pypi-publish, docker-publish, and generate-documentation workflows | attiva | .github/workflows/test.yml:44 | test-ubuntu-python-newest: |
| 3 | GitHub Actions workflows | Unit and storage test suite | tox py, loglevel, VFAT/NTFS, and py_coverage runs across Python 3.9-3.15 and PyPy | chiama | .github/workflows/test.yml:56 | run: tox -c pyproject.toml -e py |
| 4 | GitHub Actions workflows | Playwright Web UI integration tests | uv run --extra dev pytest integ_tests/ -v and TypeScript jsconfig check | chiama | .github/workflows/test.yml:364 | run: uv run --extra dev pytest integ_tests/ -v |
| 5 | GitHub Actions workflows | CalDAV compatibility test suite | uv run --extra caldav_test pytest caldav_compat_tests/ -v | chiama | .github/workflows/test.yml:382 | run: uv run --extra caldav_test pytest caldav_compat_tests/ -v |
| 6 | GitHub Actions workflows | Coveralls | pytest-cov coverage report upload | scrive | .github/workflows/test.yml:291 | run: coveralls --service=github |
| 7 | GitHub Actions workflows | PyPI | built sdist and wheel published via OIDC trusted publisher | scrive | .github/workflows/pypi-publish.yml:19 | run: python -m build --sdist --wheel |
| 8 | GitHub Actions workflows | GitHub | multi-arch Docker image push to ghcr.io and documentation build | scrive | .github/workflows/docker-publish.yml:11 | GHCR_REGISTRY: ghcr.io |
| 9 | GitHub Actions workflows | Docker Hub | multi-arch Docker image push (linux/amd64, arm64, arm/v7) | scrive | .github/workflows/docker-publish.yml:69 | uses: docker/build-push-action@v6 |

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
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Radicale | module | app | web | yes | . | setuptools | pyproject.toml |  | python, javascript, html, css, ini, toml, yaml, json, xml, dockerfile, perl, ruby, nginx, apacheconf, caddyfile, kdl, svg, markdown | `[{"tool": "python", "version": ">=3.9.0", "declared_in": "pyproject.toml:31"}, {"tool": "python", "version": "3-alpine", "declared_in": "Dockerfile:3"}, {"tool": "python", "version": "3-alpine", "declared_in": "Dockerfile.dev:1"}, {"tool": "python", "version": "3.15", "declared_in": ".github/workflows/test.yml:52"}, {"tool": "python", "version": "3.14", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "3.13", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "3.10", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "3.9", "declared_in": ".github/workflows/test.yml:208"}, {"tool": "python", "version": "pypy-3.11", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "pypy-3.10", "declared_in": ".github/workflows/test.yml:190"}, {"tool": "python", "version": "pypy-3.9", "declared_in": ".github/workflows/test.yml:208"}, {"tool": "python", "version": "3.x", "declared_in": ".github/workflows/pypi-publish.yml:15"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/test.yml:317"}, {"tool": "tox", "version": "4.0", "declared_in": "pyproject.toml:73"}]` | python, setuptools, wsgi, wsgiref, hypercorn, cheroot, waitress, defusedxml, libpass, vobject, bcrypt, argon2-cffi, ldap3, python-ldap, pam, pika, requests, caldav, carddav, webdav, icalendar, vcard, vanilla-js, es-modules, html5, css3, pytest, playwright, tox, uv, flake8, isort, mypy, typescript-checkjs, html5validator, docker, docker-compose, systemd | `{"command": "python -m radicale", "declared_in": "radicale/__main__.py:22", "port": 5232}` | `{"command": "tox -c pyproject.toml -e py", "declared_in": ".github/workflows/test.yml:56", "runner": "pytest", "source": "ci"}` | CalDAV and CardDAV server for calendars and contacts with a built-in web interface, filesystem storage and pluggable authentication, rights and hooks. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | coda | pyproject.toml:49, radicale/hook/rabbitmq/__init__.py:19 | rabbitmq | radicale/hook/rabbitmq/__init__.py::Hook._make_connection_synced, radicale/hook/rabbitmq/__init__.py::Hook._notify |
| SMTP mail server | servizio o API | radicale/hook/email/__init__.py:24, radicale/hook/email/__init__.py:48 |  | radicale/hook/email/__init__.py::EmailConfig._smtp_send, radicale/hook/email/__init__.py::EmailConfig._send_email |
|  | autenticazione | pyproject.toml:46, radicale/auth/ldap.py:78 | openldap | radicale/auth/ldap.py::Auth._login3, radicale/auth/ldap.py::Auth._login2 |
| IMAP mail server | autenticazione | radicale/auth/imap.py:18, radicale/auth/imap.py:32 |  | radicale/auth/imap.py::Auth._login |
| OAuth2 identity provider | autenticazione | pyproject.toml:50, radicale/auth/oauth2.py:42 |  | radicale/auth/oauth2.py::Auth._login |
| Dovecot auth service | autenticazione | radicale/auth/dovecot.py:39, radicale/auth/dovecot.py:58 |  | radicale/auth/dovecot.py::Auth._login_ext |
| Host PAM subsystem | autenticazione | pyproject.toml:48, radicale/auth/pam.py:45 |  | radicale/auth/pam.py::Auth._login_ext_with_groups |
|  | gateway | contrib/nginx/radicale.conf | nginx | radicale/app/__init__.py::Application._handle_request |
|  | gateway | contrib/caddy/radicale.caddyfile | caddy | radicale/app/__init__.py::Application._handle_request |
|  | servizio o API | .github/workflows/test.yml:44, .github/workflows/docker-publish.yml:15, .github/workflows/pypi-publish.yml:10 | github.actions | .github/workflows/test.yml, .github/workflows/docker-publish.yml, .github/workflows/pypi-publish.yml |
|  | servizio o API | .github/workflows/test.yml:291 | coveralls | .github/workflows/test.yml |
|  | servizio o API | .github/workflows/docker-publish.yml:11, .github/workflows/docker-nightly-cleanup.yml:20, .github/workflows/generate-documentation.yml:17 | github | .github/workflows/docker-publish.yml, .github/workflows/docker-nightly-cleanup.yml, .github/workflows/generate-documentation.yml |
|  | servizio o API | .github/workflows/docker-publish.yml:50 | docker-hub | .github/workflows/docker-publish.yml |
| External storage hook command | servizio o API | radicale/storage/multifilesystem/lock.py:67, radicale/storage/multifilesystem/lock.py:114 |  | radicale/storage/multifilesystem/lock.py::StoragePartLock.acquire_lock |
| PyPI | servizio o API | .github/workflows/pypi-publish.yml:21 |  | .github/workflows/pypi-publish.yml |

## 9. Entry points

### main

| kind | module | symbol | at |
| --- | --- | --- | --- |
| cli-and-server | Radicale | radicale/__main__.py::run | radicale/__main__.py:41 |
| wsgi-entrypoint | Radicale | radicale/__init__.py::application | radicale/__init__.py:44 |
| wsgi-script | Radicale | radicale.wsgi | radicale.wsgi:7 |

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| Radicale | GET | / | if not pathutils.strip_path(path): | radicale/app/get.py::ApplicationPartGet.do_GET | radicale/app/get.py:210 |
| Radicale | GET | /.web | /.web | radicale/web/internal.py::Web.get | radicale/app/get.py:212 |
| Radicale | GET | /.web/* | /.web/ | radicale/web/internal.py::Web.get | radicale/app/get.py:212 |
| Radicale | GET | /.web/js/config.js | /.web/js/config.js | radicale/web/internal.py::Web.get | radicale/web/internal.py:46 |
| Radicale | POST | /.web/* | /.web/ | radicale/app/post.py::ApplicationPartPost.do_POST | radicale/app/post.py:31 |
| Radicale | GET | /.mobileconfig | /.mobileconfig | radicale/app/get.py::ApplicationPartGet.do_GET | radicale/app/get.py:226 |
| Radicale | * | /.well-known/caldav | /.well-known/caldav | radicale/app/__init__.py::Application._handle_request | radicale/app/__init__.py:548 |
| Radicale | * | /.well-known/carddav | /.well-known/carddav | radicale/app/__init__.py::Application._handle_request | radicale/app/__init__.py:549 |
| Radicale | POST | /.sharing/v1/all/info | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/all/list | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/create | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/update | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/delete | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/list | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/enable | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/disable | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/hide | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/unhide | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/token/info | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/create | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/update | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/delete | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/list | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/enable | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/disable | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/hide | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/unhide | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | POST | /.sharing/v1/map/info | /.sharing/v1/ | radicale/sharing/__init__.py::BaseSharing.post | radicale/sharing/__init__.py:834 |
| Radicale | GET | /.token/* | /.token | radicale/app/get.py::ApplicationPartGet.do_GET | radicale/app/__init__.py:713 |
| Radicale | GET | /*?view=freebusy | requests_freebusy_view | radicale/app/get.py::ApplicationPartGet._freebusy_view | radicale/app/get.py:309 |
| Radicale | OPTIONS | /* | def do_OPTIONS | radicale/app/options.py::ApplicationPartOptions.do_OPTIONS | radicale/app/options.py:30 |
| Radicale | PROPFIND | /* | def do_PROPFIND | radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND | radicale/app/propfind.py:678 |
| Radicale | HEAD | /* | def do_HEAD | radicale/app/head.py::ApplicationPartHead.do_HEAD | radicale/app/head.py:28 |
| Radicale | GET | /* | def do_GET | radicale/app/get.py::ApplicationPartGet.do_GET | radicale/app/get.py:206 |
| Radicale | REPORT | /* | def do_REPORT | radicale/app/report.py::ApplicationPartReport.do_REPORT | radicale/app/report.py:1054 |
| Radicale | PUT | /* | def do_PUT | radicale/app/put.py::ApplicationPartPut.do_PUT | radicale/app/put.py:191 |
| Radicale | DELETE | /* | def do_DELETE | radicale/app/delete.py::ApplicationPartDelete.do_DELETE | radicale/app/delete.py:71 |
| Radicale | MKCOL | /* | def do_MKCOL | radicale/app/mkcol.py::ApplicationPartMkcol.do_MKCOL | radicale/app/mkcol.py:34 |
| Radicale | MKCALENDAR | /* | def do_MKCALENDAR | radicale/app/mkcalendar.py::ApplicationPartMkcalendar.do_MKCALENDAR | radicale/app/mkcalendar.py:34 |
| Radicale | PROPPATCH | /* | def do_PROPPATCH | radicale/app/proppatch.py::ApplicationPartProppatch.do_PROPPATCH | radicale/app/proppatch.py:109 |
| Radicale | MOVE | /* | def do_MOVE | radicale/app/move.py::ApplicationPartMove.do_MOVE | radicale/app/move.py:36 |

### page

| module | template | route | title | rendered_by | at |
| --- | --- | --- | --- | --- | --- |
| Radicale | radicale/web/internal_data/index.html | /.web | Radicale Web Interface | radicale/web/internal.py::Web.get | radicale/web/internal_data/index.html:14 |

### test

| module | in | at | scope |
| --- | --- | --- | --- |
| Radicale | radicale/tests/test_base.py | radicale/tests/test_base.py:71 | unit |
| Radicale | radicale/tests/test_auth.py | radicale/tests/test_auth.py:1 | unit |
| Radicale | radicale/tests/test_storage.py | radicale/tests/test_storage.py:1 | unit |
| Radicale | radicale/tests/test_sharing.py | radicale/tests/test_sharing.py:1 | unit |
| Radicale | radicale/tests/test_server.py | radicale/tests/test_server.py:1 | integration |
| Radicale | radicale/tests/test_web.py | radicale/tests/test_web.py:1 | unit |
| Radicale | integ_tests/test_basic_operation.py | integ_tests/test_basic_operation.py:43 | ui |
| Radicale | integ_tests/test_scenes.py | integ_tests/test_scenes.py:1 | ui |
| Radicale | integ_tests/test_scenes_login.py | integ_tests/test_scenes_login.py:1 | ui |
| Radicale | integ_tests/test_sharing.py | integ_tests/test_sharing.py:1 | ui |
| Radicale | integ_tests/test_mobileconfig.py | integ_tests/test_mobileconfig.py:1 | ui |
| Radicale | caldav_compat_tests/test_compatibility.py | caldav_compat_tests/test_compatibility.py:99 | integration |

### workflow

| module | in | at |
| --- | --- | --- |
| Radicale | .github/workflows/test.yml | .github/workflows/test.yml:44 |
| Radicale | .github/workflows/docker-publish.yml | .github/workflows/docker-publish.yml:15 |
| Radicale | .github/workflows/docker-nightly-cleanup.yml | .github/workflows/docker-nightly-cleanup.yml:12 |
| Radicale | .github/workflows/pypi-publish.yml | .github/workflows/pypi-publish.yml:10 |
| Radicale | .github/workflows/codeql.yml | .github/workflows/codeql.yml:1 |
| Radicale | .github/workflows/generate-documentation.yml | .github/workflows/generate-documentation.yml:12 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| Radicale | GET | /.web/js/config.js | radicale/web/internal_data/js/scenes/LoginScene.js:23 | radicale/web/internal.py::Web.get |
| Radicale | PROPFIND | / | radicale/web/internal_data/js/scenes/LoginScene.js:168 | radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND |
| Radicale | PROPFIND | / | radicale/web/internal_data/js/api/api.js:35 | radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND |
| Radicale | PROPFIND | /* | radicale/web/internal_data/js/api/api.js:88 | radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND |
| Radicale | PUT | /* | radicale/web/internal_data/js/api/api.js:274 | radicale/app/put.py::ApplicationPartPut.do_PUT |
| Radicale | DELETE | /* | radicale/web/internal_data/js/api/api.js:298 | radicale/app/delete.py::ApplicationPartDelete.do_DELETE |
| Radicale | MKCOL | /* | radicale/web/internal_data/js/api/api.js:322 | radicale/app/mkcol.py::ApplicationPartMkcol.do_MKCOL |
| Radicale | PROPPATCH | /* | radicale/web/internal_data/js/api/api.js:322 | radicale/app/proppatch.py::ApplicationPartProppatch.do_PROPPATCH |
| Radicale | GET | /* | radicale/web/internal_data/js/scenes/CollectionsScene.js:491 | radicale/app/get.py::ApplicationPartGet.do_GET |
| Radicale | GET | /.mobileconfig | radicale/web/internal_data/js/scenes/CollectionsScene.js:749 | radicale/app/get.py::ApplicationPartGet.do_GET |
| Radicale | POST | /.sharing/v1/all/info | radicale/web/internal_data/js/api/sharing.js:98 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/all/list | radicale/web/internal_data/js/api/sharing.js:358 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/token/create | radicale/web/internal_data/js/api/sharing.js:423 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/map/create | radicale/web/internal_data/js/api/sharing.js:463 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/token/delete | radicale/web/internal_data/js/api/sharing.js:505 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/map/delete | radicale/web/internal_data/js/api/sharing.js:537 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/token/update | radicale/web/internal_data/js/api/sharing.js:568 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/map/update | radicale/web/internal_data/js/api/sharing.js:608 | radicale/sharing/__init__.py::BaseSharing.post |
| Radicale | POST | /.sharing/v1/map/update | radicale/web/internal_data/js/api/sharing.js:652 | radicale/sharing/__init__.py::BaseSharing.post |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| rabbitmq | Publishes JSON HookNotificationItem messages via pika basic_publish | radicale/hook/rabbitmq/__init__.py:76 |
| SMTP mail server | Sends attendee notification and iTIP scheduling emails via smtplib.SMTP | radicale/hook/email/__init__.py:989 |
| SMTP mail server | Sends attendee notification and iTIP scheduling emails via smtplib.SMTP_SSL | radicale/hook/email/__init__.py:998 |
| openldap | Authenticates users and queries groups against an LDAP server via ldap3 or python-ldap | radicale/auth/ldap.py:420 |
| IMAP mail server | Verifies credentials against an IMAP/IMAPS server via imaplib | radicale/auth/imap.py:71 |
| OAuth2 identity provider | POSTs grant_type=password credentials to the configured OAuth2 token endpoint | radicale/auth/oauth2.py:73 |
| Dovecot auth service | Connects to Dovecot auth socket (AF_UNIX/AF_INET/AF_INET6) for PLAIN verification | radicale/auth/dovecot.py:79 |
| Host PAM subsystem | Authenticates local OS users via pam.authenticate and reads POSIX groups | radicale/auth/pam.py:123 |
| External storage hook command | Executes configured [storage] hook shell command after write lock release | radicale/storage/multifilesystem/lock.py:114 |
| coveralls | Uploads pytest-cov coverage report to Coveralls | .github/workflows/test.yml:291 |
| github | Builds and pushes multi-arch Docker images to ghcr.io | .github/workflows/docker-publish.yml:69 |
| docker-hub | Builds and pushes multi-arch Docker images to Docker Hub | .github/workflows/docker-publish.yml:69 |
| PyPI | Publishes built sdist and wheel to PyPI via trusted publishing | .github/workflows/pypi-publish.yml:21 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| collection_root/principal | filesystem directory | radicale/app/__init__.py:633, radicale/storage/multifilesystem/base.py:114 | entità | radicale/app/__init__.py::Application._handle_request, radicale/storage/multifilesystem/create_collection.py::StoragePartCreateCollection.create_collection | radicale/app/__init__.py::Application._handle_request, radicale/storage/multifilesystem/discover.py::StoragePartDiscover.discover |
| collection_root/collection | filesystem directory | radicale/storage/multifilesystem/base.py:114, radicale/storage/multifilesystem/create_collection.py:61 | entità | radicale/app/mkcol.py::ApplicationPartMkcol.do_MKCOL, radicale/app/mkcalendar.py::ApplicationPartMkcalendar.do_MKCALENDAR, radicale/app/put.py::ApplicationPartPut.do_PUT, radicale/app/delete.py::ApplicationPartDelete.do_DELETE | radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND, radicale/app/get.py::ApplicationPartGet.do_GET, radicale/app/report.py::ApplicationPartReport.do_REPORT, radicale/storage/multifilesystem/verify.py::StoragePartVerify.verify |
| collection_root/props | JSON metadata file (.Radicale.props) | radicale/storage/multifilesystem/meta.py:39 | entità | radicale/storage/multifilesystem/meta.py::CollectionPartMeta.set_meta, radicale/app/proppatch.py::ApplicationPartProppatch.do_PROPPATCH | radicale/storage/multifilesystem/meta.py::CollectionPartMeta.get_meta, radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND |
| collection_root/item | iCalendar (.ics) or vCard (.vcf) file | radicale/storage/multifilesystem/upload.py:38, radicale/item/__init__.py:612 | entità | radicale/storage/multifilesystem/upload.py::CollectionPartUpload.upload, radicale/storage/multifilesystem/delete.py::CollectionPartDelete.delete, radicale/storage/multifilesystem/move.py::StoragePartMove.move | radicale/storage/multifilesystem/get.py::CollectionPartGet._get, radicale/app/get.py::ApplicationPartGet.do_GET, radicale/app/report.py::ApplicationPartReport.do_REPORT, radicale/storage/multifilesystem/verify.py::StoragePartVerify.verify |
| collection_cache/item | pickle cache file (.Radicale.cache/item) | radicale/storage/multifilesystem/cache.py:92 | entità | radicale/storage/multifilesystem/cache.py::CollectionPartCache._store_item_cache, radicale/storage/multifilesystem/delete.py::CollectionPartDelete.delete, radicale/storage/multifilesystem/move.py::StoragePartMove.move | radicale/storage/multifilesystem/cache.py::CollectionPartCache._load_item_cache |
| collection_cache/history | pickle history file (.Radicale.cache/history) | radicale/storage/multifilesystem/history.py:50 | entità | radicale/storage/multifilesystem/history.py::CollectionPartHistory._update_history_etag | radicale/storage/multifilesystem/sync.py::CollectionPartSync.sync |
| collection_cache/sync_token | pickle sync token file (.Radicale.cache/sync-token) | radicale/storage/multifilesystem/sync.py:73 | entità | radicale/storage/multifilesystem/sync.py::CollectionPartSync.sync | radicale/storage/multifilesystem/sync.py::CollectionPartSync.sync, radicale/app/propfind.py::ApplicationPartPropfind.do_PROPFIND, radicale/app/report.py::ApplicationPartReport.do_REPORT |
| storage_lock/radicale_lock | file lock (.Radicale.lock) | radicale/storage/multifilesystem/lock.py:64 | filesystem | radicale/storage/multifilesystem/lock.py::StoragePartLock.acquire_lock, radicale/storage/multifilesystem/lock.py::CollectionPartLock._acquire_cache_lock | radicale/storage/multifilesystem/lock.py::StoragePartLock.acquire_lock |
| sharing_db/shares | CSV file (collection-db/sharing.csv) or per-share pickle files (collection-db/files/) | radicale/sharing/csv.py:43, radicale/sharing/files.py:42 | entità | radicale/sharing/csv.py::Sharing.database_create_sharing, radicale/sharing/csv.py::Sharing.database_update_sharing, radicale/sharing/csv.py::Sharing.database_delete_sharing, radicale/sharing/files.py::Sharing.database_create_sharing, radicale/sharing/files.py::Sharing.database_update_sharing, radicale/sharing/files.py::Sharing.database_delete_sharing | radicale/sharing/csv.py::Sharing.database_get_sharing, radicale/sharing/files.py::Sharing.database_get_sharing, radicale/sharing/__init__.py::BaseSharing.sharing_collection_resolver, radicale/sharing/__init__.py::BaseSharing.verify |
| config_files/config | INI configuration file | radicale/config.py:47, config | filesystem |  | radicale/__main__.py::run, radicale/__init__.py::_get_application_instance |
| config_files/htpasswd | htpasswd credentials file | radicale/auth/htpasswd.py:246 | filesystem |  | radicale/auth/htpasswd.py::Auth._read_htpasswd, radicale/auth/htpasswd.py::Auth._login |
| config_files/htgroup | Apache htgroup file | radicale/group/htgroup.py:83 | filesystem |  | radicale/group/htgroup.py::Group._read_htgroup, radicale/group/htgroup.py::Group._groups |
| config_files/rights | INI regex rights file | radicale/rights/from_file.py:58, rights | filesystem |  | radicale/rights/from_file.py::Rights.__init__ |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| radicale/__init__.py:78, radicale/__main__.py:163 | RADICALE_CONFIG | radicale/__init__.py:78, radicale/__main__.py:163 |
| radicale/log.py:297 | RADICALE_LOG_FORMAT | radicale/log.py:297 |
| radicale.wsgi:10, radicale/auth/__init__.py:87 | SERVER_GATEWAY_INTERFACE | radicale/auth/__init__.py:87 |
| radicale/app/__init__.py:113, pyproject.toml:151 | TEMP | radicale/app/__init__.py:113 |
| radicale/log.py:186 | JOURNAL_STREAM | radicale/log.py:186 |
| radicale/server.py:421, integ_tests/common.py:176, caldav_compat_tests/common.py:78 | PYTHONPATH | radicale/server.py:421, radicale/tests/__init__.py:67 |
| radicale/app/__init__.py:367 | PYTEST_VERSION | radicale/app/__init__.py:367, radicale/app/__init__.py:602, radicale/app/options.py:37 |
| pyproject.toml:92, radicale/tests/__init__.py:46 | PYTEST_RADICALE_LOGLEVEL | radicale/tests/__init__.py:48, radicale/tests/test_server.py:597 |
| radicale/app/options.py:37 | PYTEST_RADICALE_RAISE_GENERIC_ERROR | radicale/app/options.py:37 |
| pyproject.toml:275 | PLAYWRIGHT_BROWSERS_PATH | pyproject.toml:275 |
| .github/workflows/test.yml:289 | COVERALLS_PARALLEL | .github/workflows/test.yml:289 |
| .github/workflows/docker-publish.yml:11 | GHCR_REGISTRY | .github/workflows/docker-publish.yml:34 |
| .github/workflows/docker-publish.yml:12 | IMAGE_NAME | .github/workflows/docker-publish.yml:49 |
| .github/workflows/docker-publish.yml:22 | DOCKERHUB_ORGNAME | .github/workflows/docker-publish.yml:41 |
| .github/workflows/docker-publish.yml:42 | DOCKERHUB_TOKEN | .github/workflows/docker-publish.yml:42 |
| .github/workflows/test.yml:290, .github/workflows/test.yml:306, .github/workflows/docker-publish.yml:36, .github/workflows/generate-documentation.yml:20 | GITHUB_TOKEN | .github/workflows/test.yml:290, .github/workflows/test.yml:306, .github/workflows/docker-publish.yml:36, .github/workflows/generate-documentation.yml:20 |
| .github/workflows/docker-nightly-cleanup.yml:18 | GH_TOKEN | .github/workflows/docker-nightly-cleanup.yml:18 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | configured_in | before | needs | in_daodan | surface | port | note | env | shell | from_docs | port_in | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | Radicale |  | . | tox, -c, pyproject.toml, -e, py | ci | dichiarato | .github/workflows/test.yml:56 | run: tox -c pyproject.toml -e py | Runs the main pytest suite across Python 3.9-3.15 and PyPy via tox in CI. | pytest | unit | .github/workflows/test.yml:86, .github/workflows/test.yml:182, .github/workflows/test.yml:200, .github/workflows/test.yml:218, .github/workflows/test.yml:243 | pyproject.toml:100 | `[{"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:54"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:50"}, {"name": "tox", "at": ".github/workflows/test.yml:54"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | tox, --fail-fast, -c, pyproject.toml, -e, py_radicale_loglevel_info,py_radicale_loglevel_info,py_radicale_loglevel_trace | ci | dichiarato | .github/workflows/test.yml:70 | run: tox --fail-fast -c pyproject.toml -e py_radicale_loglevel_info,py_radicale_loglevel_info,py_radicale_loglevel_trace | Runs pytest with Radicale log level set to info and trace in CI. | pytest | unit |  | pyproject.toml:116 | `[{"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:68"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:64"}, {"name": "tox", "at": ".github/workflows/test.yml:68"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | tox, -c, pyproject.toml, -e, py_filesystem_vfat | ci | dichiarato | .github/workflows/test.yml:100 | run: tox -c pyproject.toml -e py_filesystem_vfat | Runs pytest against a loopback-mounted VFAT filesystem image in CI. | pytest | integration |  | pyproject.toml:134 | `[{"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:98"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:94"}, {"name": "tox", "at": ".github/workflows/test.yml:98"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | tox, -c, pyproject.toml, -e, py_filesystem_vfat_utf8 | ci | dichiarato | .github/workflows/test.yml:114 | run: tox -c pyproject.toml -e py_filesystem_vfat_utf8 | Runs pytest against a loopback-mounted VFAT UTF-8 filesystem image in CI. | pytest | integration |  | pyproject.toml:164 | `[{"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:112"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:108"}, {"name": "tox", "at": ".github/workflows/test.yml:112"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | tox, -c, pyproject.toml, -e, py_filesystem_ntfs | ci | dichiarato | .github/workflows/test.yml:128 | run: tox -c pyproject.toml -e py_filesystem_ntfs | Runs pytest against a loopback-mounted NTFS filesystem image in CI. | pytest | integration |  | pyproject.toml:223 | `[{"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:126"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:122"}, {"name": "tox", "at": ".github/workflows/test.yml:126"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | tox, -c, pyproject.toml, -e, py_coverage | ci | dichiarato | .github/workflows/test.yml:263 | run: tox -c pyproject.toml -e py_coverage | Runs pytest with branch coverage and python-ldap in CI. | pytest | unit | .github/workflows/test.yml:284 | pyproject.toml:89 | `[{"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": ".github/workflows/test.yml:256"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "libldap-dev", "libsasl2-dev"], "declared_in": ".github/workflows/test.yml:259"}, {"root": ".", "argv": ["pip", "install", "tox"], "declared_in": ".github/workflows/test.yml:261"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:251"}, {"name": "tox", "at": ".github/workflows/test.yml:261"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale | Web interface | . | uv, run, --extra, dev, pytest, integ_tests/, -v | ci | dichiarato | .github/workflows/test.yml:364 | run: uv run --extra dev pytest integ_tests/ -v | Runs Playwright end-to-end Web UI integration tests against live Radicale server subprocesses in CI. | playwright | ui |  |  | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".github/workflows/test.yml:360"}, {"root": ".", "argv": ["uv", "run", "--extra", "dev", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/test.yml:362"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:356"}, {"name": "uv", "at": ".github/workflows/test.yml:360"}, {"name": "playwright", "at": ".github/workflows/test.yml:362"}]}` | not measured | web |  | Each test spawns Radicale on an ephemeral free localhost port via integ_tests/common.py:115. |  |  |  |  |  |
| tests | Radicale |  | . | uv, run, --extra, caldav_test, pytest, caldav_compat_tests/, -v | ci | dichiarato | .github/workflows/test.yml:382 | run: uv run --extra caldav_test pytest caldav_compat_tests/ -v | Runs the CalDAV interoperability suite (caldav-server-tester) against a live Radicale server subprocess in CI. | pytest | integration |  |  | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".github/workflows/test.yml:377"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:373"}, {"name": "uv", "at": ".github/workflows/test.yml:377"}]}` | not measured |  |  | Spawns Radicale on an ephemeral free localhost port via caldav_compat_tests/common.py:51. |  |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, . | project | dichiarato | pyproject.toml:106 | commands = [["pytest", "-r", "s", "."]] | Runs the core pytest suite under radicale/tests/ (excluding integ_tests and caldav_compat_tests via norecursedirs). | pytest | unit |  | pyproject.toml:301 |  | `{"tools": [{"name": "pytest", "at": "pyproject.toml:104"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --log-level, 5, --cov, --cov-report=term, --cov-report=xml, . | project | dichiarato | pyproject.toml:98 | commands = [["pytest", "-r", "s", "--log-level", "5", "--cov", "--cov-report=term", "--cov-report=xml", "."]] | Runs the core pytest suite with trace logging and terminal/XML branch coverage reports. | pytest | unit |  | pyproject.toml:339 |  | `{"env": [{"name": "PYTEST_RADICALE_LOGLEVEL", "at": "pyproject.toml:92"}], "tools": [{"name": "pytest", "at": "pyproject.toml:94"}]}` | not measured |  |  |  | `{"PYTEST_RADICALE_LOGLEVEL": "trace"}` |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --log-level, INFO, . | project | dichiarato | pyproject.toml:114 | commands = [["pytest", "-r", "s", "--log-level", "INFO", "."]] | Runs the core pytest suite with INFO log level (and optionally PYTEST_RADICALE_LOGLEVEL=info). | pytest | unit | pyproject.toml:123 | pyproject.toml:108 |  | `{"tools": [{"name": "pytest", "at": "pyproject.toml:112"}]}` | not measured |  |  |  |  |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --log-level, 5, . | project | dichiarato | pyproject.toml:132 | commands = [["pytest", "-r", "s", "--log-level", "5", "."]] | Runs the core pytest suite with Radicale TRACE logging enabled. | pytest | unit |  | pyproject.toml:125 |  | `{"env": [{"name": "PYTEST_RADICALE_LOGLEVEL", "at": "pyproject.toml:128"}], "tools": [{"name": "pytest", "at": "pyproject.toml:130"}]}` | not measured |  |  |  | `{"PYTEST_RADICALE_LOGLEVEL": "trace"}` |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --basetemp=/tmp/pytest-basetemp-vfat, . | project | dichiarato | pyproject.toml:154 | commands = [["pytest", "-r", "s", "--basetemp=/tmp/pytest-basetemp-vfat", "."]] | Runs pytest with storage pointed at a Linux loopback VFAT mount (requires tox commands_pre mount setup). | pytest | integration |  | pyproject.toml:134 |  | `{"env": [{"name": "TEMP", "at": "pyproject.toml:151"}], "tools": [{"name": "pytest", "at": "pyproject.toml:139"}]}` | not measured |  |  |  | `{"TEMP": "/tmp/vfat"}` |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --basetemp=/tmp/pytest-basetemp-vfat-utf8, . | project | dichiarato | pyproject.toml:184 | commands = [["pytest", "-r", "s", "--basetemp=/tmp/pytest-basetemp-vfat-utf8", "."]] | Runs pytest with storage pointed at a Linux loopback VFAT UTF-8 mount. | pytest | integration |  | pyproject.toml:164 |  | `{"env": [{"name": "TEMP", "at": "pyproject.toml:181"}], "tools": [{"name": "pytest", "at": "pyproject.toml:169"}]}` | not measured |  |  |  | `{"TEMP": "/tmp/vfat-utf8"}` |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, . | project | dichiarato | pyproject.toml:213 | commands = [["pytest", "-r", "s", "."]] | Runs pytest with storage pointed at a Linux loopback HFS+ mount. | pytest | integration |  | pyproject.toml:194 |  | `{"env": [{"name": "TEMP", "at": "pyproject.toml:212"}], "tools": [{"name": "pytest", "at": "pyproject.toml:200"}]}` | not measured |  |  |  | `{"TEMP": "/tmp/hfsp"}` |  |  |  |  |
| tests | Radicale |  | . | pytest, -r, s, --basetemp=/tmp/pytest-basetemp-ntfs, . | project | dichiarato | pyproject.toml:243 | commands = [["pytest", "-r", "s", "--basetemp=/tmp/pytest-basetemp-ntfs", "."]] | Runs pytest with storage pointed at a Linux loopback NTFS mount. | pytest | integration |  | pyproject.toml:223 |  | `{"env": [{"name": "TEMP", "at": "pyproject.toml:240"}], "tools": [{"name": "pytest", "at": "pyproject.toml:228"}]}` | not measured |  |  |  | `{"TEMP": "/tmp/ntfs"}` |  |  |  |  |
| tests | Radicale | Web interface | . | pytest, integ_tests | project | dichiarato | pyproject.toml:277 | commands = [["pytest", "integ_tests"]] | Runs Playwright Chromium Web UI integration tests declared in tox env integ_test. | playwright | ui |  | pyproject.toml:271 | `[{"root": ".", "argv": ["playwright", "install", "chromium"], "declared_in": "pyproject.toml:276"}]` | `{"env": [{"name": "PLAYWRIGHT_BROWSERS_PATH", "at": "pyproject.toml:275"}], "tools": [{"name": "pytest", "at": "pyproject.toml:273"}, {"name": "playwright", "at": "pyproject.toml:276"}]}` | not measured | web |  | Each test spawns Radicale on an ephemeral free localhost port via integ_tests/common.py:115. |  |  |  |  |  |
| tests | Radicale |  | . | pytest, caldav_compat_tests | project | dichiarato | pyproject.toml:285 | commands = [["pytest", "caldav_compat_tests"]] | Runs the CalDAV server compatibility test suite declared in tox env caldav_compat_test. | pytest | integration |  | pyproject.toml:279 |  | `{"tools": [{"name": "pytest", "at": "pyproject.toml:284"}]}` | not measured |  |  | Spawns Radicale on an ephemeral free localhost port via caldav_compat_tests/common.py:51. |  |  |  |  |  |
| prepares | Radicale |  | . | pip, install, tox | ci | dichiarato | .github/workflows/test.yml:54 | run: pip install tox | Installs tox in CI before running Python test and lint environments. |  |  | .github/workflows/test.yml:68, .github/workflows/test.yml:82, .github/workflows/test.yml:98, .github/workflows/test.yml:112, .github/workflows/test.yml:126, .github/workflows/test.yml:180, .github/workflows/test.yml:198, .github/workflows/test.yml:216, .github/workflows/test.yml:241, .github/workflows/test.yml:261, .github/workflows/test.yml:282, .github/workflows/test.yml:331 |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:50"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | Radicale |  | . | pip, install, uv | ci | dichiarato | .github/workflows/test.yml:360 | run: pip install uv | Installs uv in CI to provision virtualenvs for Playwright and CalDAV compatibility tests. |  |  | .github/workflows/test.yml:377 |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/test.yml:356"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | Radicale |  | . | uv, run, --extra, dev, playwright, install, --with-deps | ci | dichiarato | .github/workflows/test.yml:362 | run: uv run --extra dev playwright install --with-deps | Installs Playwright browsers and OS libraries required for Web UI integration tests in CI. |  |  |  |  | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".github/workflows/test.yml:360"}]` | `{"tools": [{"name": "uv", "at": ".github/workflows/test.yml:360"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | Radicale |  | . | playwright, install, chromium | project | dichiarato | pyproject.toml:276 | commands_pre = [["playwright", "install", "chromium"]] | Downloads the Chromium browser binary for Playwright Web UI tests in tox. |  |  |  |  |  | `{"env": [{"name": "PLAYWRIGHT_BROWSERS_PATH", "at": "pyproject.toml:275"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | Radicale |  | . | pip, install, build | ci | dichiarato | .github/workflows/pypi-publish.yml:17 | run: pip install build | Installs pypa/build before creating source and wheel distributions in CI. |  |  |  |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/pypi-publish.yml:13"}]}` | not measured |  |  |  |  |  |  |  |  |
| prepares | Radicale |  | . | python, -m, venv, /app/venv, &&, /app/venv/bin/pip, install, --no-cache-dir, .[${DEPENDENCIES}] | project | dichiarato | Dockerfile.dev:11 | && python -m venv /app/venv \ | Creates /app/venv and installs Radicale with optional extras from the local checkout in Dockerfile.dev. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}], "tools": [{"name": "python", "at": "Dockerfile.dev:1"}]}` | not measured |  |  | Image WORKDIR is /app (Dockerfile.dev:8); DEPENDENCIES ARG defaults to bcrypt,h2,oauth2,rabbitmq (Dockerfile.dev:4). |  | yes |  |  |  |
| prepares | Radicale |  | . | python, -m, venv, /app/venv, &&, /app/venv/bin/pip, install, --no-cache-dir, Radicale[${DEPENDENCIES}] @ https://github.com/Kozea/Radicale/archive/${VERSION}.tar.gz | project | dichiarato | Dockerfile:12 | && python -m venv /app/venv \ | Creates /app/venv and installs Radicale with optional extras from the GitHub release archive in Dockerfile. |  |  |  |  |  | `{"tools": [{"name": "python", "at": "Dockerfile:3"}]}` | not measured |  |  | Image WORKDIR is /app (Dockerfile:18); VERSION defaults to master (Dockerfile:6) and DEPENDENCIES defaults to bcrypt,h2,oauth2,rabbitmq (Dockerfile:9). |  | yes |  |  |  |
| prepares | Radicale |  | . | pip, install, -e, .[caldav_test] | project | dichiarato | caldav_compat_tests/README.md:34 | pip install -e ".[caldav_test]" | Installs Radicale in editable mode with pinned CalDAV compatibility test dependencies. |  |  |  |  |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}]}` | not measured |  |  |  |  |  | yes |  |  |
| builds | Radicale |  | . | python, -m, build, --sdist, --wheel | ci | dichiarato | .github/workflows/pypi-publish.yml:19 | run: python -m build --sdist --wheel | Builds the Radicale source distribution (.tar.gz) and wheel (.whl) using setuptools.build_meta. |  |  |  |  | `[{"root": ".", "argv": ["pip", "install", "build"], "declared_in": ".github/workflows/pypi-publish.yml:17"}]` | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml"}], "tools": [{"name": "python", "at": ".github/workflows/pypi-publish.yml:13"}]}` | not measured |  |  |  |  |  |  |  |  |
| starts | Radicale | Web interface | . | python, -m, radicale | project | dichiarato | radicale/__main__.py:22 | This module can be executed from a command line with ``$python -m radicale``. | Starts the standalone Radicale CalDAV/CardDAV server and built-in Web UI (/.web) on localhost:5232. |  |  |  |  |  | `{"tools": [{"name": "python", "at": "pyproject.toml:31"}]}` | not measured | web | 5232 |  |  |  |  | radicale/config.py:275 |  |
| starts | Radicale | Web interface | . | radicale | project | dichiarato | pyproject.toml:66 | radicale = "radicale.__main__:run" | Starts Radicale via its installed console script entry point, serving DAV endpoints and the Web UI on localhost:5232. |  |  |  |  |  |  | not measured | web | 5232 |  |  |  |  | radicale/config.py:275 |  |
| starts |  | Web interface | . | /app/bin/python, /app/bin/radicale, --hosts, 0.0.0.0:5232,[::]:5232 | project | dichiarato | Dockerfile:29 | ENTRYPOINT [ "/app/bin/python", "/app/bin/radicale"] | Starts the production container image serving CalDAV/CardDAV and the built-in Web UI on IPv4 and IPv6 port 5232. |  |  |  |  |  |  | not measured | web | 5232 | Image WORKDIR is /app (Dockerfile:18); combines ENTRYPOINT (Dockerfile:29) with CMD (Dockerfile:30). |  |  |  | Dockerfile:30 | yes |
| starts |  | Web interface | . | /app/bin/python, /app/bin/radicale, --hosts, 0.0.0.0:5232 | project | dichiarato | Dockerfile.dev:29 | ENTRYPOINT [ "/app/bin/python", "/app/bin/radicale"] | Starts the development container image built from the local checkout on 0.0.0.0:5232. |  |  |  |  |  |  | not measured | web | 5232 | Image WORKDIR is /app (Dockerfile.dev:16); combines ENTRYPOINT (Dockerfile.dev:29) with CMD (Dockerfile.dev:30). |  |  |  | Dockerfile.dev:27 | yes |
| starts |  | Web interface | . | docker, compose, up, -d | project | dichiarato | DOCUMENTATION.md:3540 | $ docker compose up -d | Starts the Radicale Docker Compose stack publishing port 5232 with bind-mounted config and data volumes. |  |  |  | compose.yaml:3 |  | `{"tools": [{"name": "docker", "at": "compose.yaml:4"}]}` | not measured | web | 5232 |  |  |  | yes | compose.yaml:6 | yes |
| starts | Radicale | Web interface | . | /usr/libexec/radicale/radicale | project | dichiarato | contrib/systemd/radicale.service:9 | ExecStart=/usr/libexec/radicale/radicale | Starts Radicale as a hardened systemd daemon serving CalDAV/CardDAV and the built-in Web UI. |  |  |  |  |  |  | not measured | web | 5232 | Systemd unit WorkingDirectory is /var/lib/radicale (contrib/systemd/radicale.service:15). |  |  |  | radicale/config.py:275 |  |
| starts | Radicale | Web interface | . | python3, -m, radicale, --storage-filesystem-folder=~/.var/lib/radicale/collections, --auth-type, none | project | dichiarato | DOCUMENTATION.md:95 | python3 -m radicale --storage-filesystem-folder=~/.var/lib/radicale/collections --auth-type none | Quick-start command running Radicale locally without authentication and with a local collections folder. |  |  |  |  |  |  | not measured | web | 5232 |  |  |  | yes | radicale/config.py:275 |  |
| starts | Radicale | Web interface | . | gunicorn, --bind, 127.0.0.1:5232, --env, RADICALE_CONFIG=/etc/radicale/config, --workers, 8, radicale | project | dichiarato | DOCUMENTATION.md:651 | gunicorn --bind '127.0.0.1:5232' --env 'RADICALE_CONFIG=/etc/radicale/config' \ | Serves Radicale's WSGI application via Gunicorn bound to 127.0.0.1:5232. |  |  |  |  |  | `{"env": [{"name": "RADICALE_CONFIG", "at": "DOCUMENTATION.md:651"}]}` | not measured | web | 5232 |  |  |  | yes | DOCUMENTATION.md:651 |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | Radicale | Web interface | . | python, -m, debugpy, --listen, 5678, -m, radicale, --debug | proposal | proposto | Starts Radicale under debugpy on DAP port 5678 with debug logging enabled, serving DAV and Web UI on port 5232. | No IDE debugger configuration is declared; debugpy is the standard Python DAP attachment convention wrapping `python -m radicale` with Radicale's declared `--debug` logging flag. | web | 5232 | radicale/config.py:275 | radicale/__main__.py:22, radicale/__main__.py:75, radicale/config.py:275 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RADICALE_CONFIG | Path (or os.pathsep-separated list of paths) to Radicale INI configuration files overriding defaults. | no | Radicale | starts, debug, tests | radicale/__init__.py:78, radicale/__main__.py:163 | no | custom configuration file path(s) | radicale/config.py:47 | `[{"where": "docs", "at": "DOCUMENTATION.md:651", "how": "literal"}]` |
| RADICALE_LOG_FORMAT | Overrides the log output format used by Radicale's logger. | no | Radicale | starts, debug | radicale/log.py:297 | no | custom log formatter selection |  |  |
| SERVER_GATEWAY_INTERFACE | Signals that Radicale is hosted behind an external WSGI server (mod_wsgi/uWSGI) when checking remote_user auth safety. | no | Radicale | starts | radicale/auth/__init__.py:87 | no | external WSGI server detection for loopback auth warning |  | `[{"where": "script", "at": "radicale.wsgi:10", "how": "literal"}]` |
| TEMP | Validated on startup if set; tox filesystem test envs point it at loopback VFAT/HFS+/NTFS mounts. | no | Radicale | starts, tests | radicale/app/__init__.py:113 | no | temporary directory override (used by filesystem test mounts) |  | `[{"where": "script", "at": "pyproject.toml:151", "how": "literal"}, {"where": "script", "at": "pyproject.toml:181", "how": "literal"}, {"where": "script", "at": "pyproject.toml:212", "how": "literal"}, {"where": "script", "at": "pyproject.toml:240", "how": "literal"}]` |
| JOURNAL_STREAM | Standard systemd variable checked to detect whether stderr is connected to journald. | no | Radicale | starts | radicale/log.py:186 | no | systemd journal log formatting detection |  |  |
| PYTHONPATH | Python module search path logged at startup and set when spawning Radicale test subprocesses. | no | Radicale | starts, tests | radicale/server.py:421, radicale/tests/__init__.py:67 | no |  |  | `[{"where": "script", "at": "integ_tests/common.py:176", "how": "reference"}, {"where": "script", "at": "caldav_compat_tests/common.py:78", "how": "reference"}]` |
| PYTEST_VERSION | Set automatically by pytest; disables random jitter on failed-auth sleep delays during tests. | no | Radicale | tests | radicale/app/__init__.py:367, radicale/app/__init__.py:602, radicale/app/options.py:37 | no | deterministic auth error delay under pytest |  |  |
| PYTEST_RADICALE_LOGLEVEL | Overrides Radicale's internal log level (e.g., info or trace) during pytest runs. | no | Radicale | tests | radicale/tests/__init__.py:48, radicale/tests/test_server.py:597 | no | Radicale log level override during pytest |  | `[{"where": "script", "at": "pyproject.toml:92", "how": "literal"}, {"where": "script", "at": "pyproject.toml:119", "how": "literal"}, {"where": "script", "at": "pyproject.toml:128", "how": "literal"}]` |
| PYTEST_RADICALE_RAISE_GENERIC_ERROR | Test-only hook causing OPTIONS handler to raise a generic error to exercise 500 handling. | no | Radicale | tests | radicale/app/options.py:37 | no | synthetic 500 error injection in tests |  | `[{"where": "script", "at": "radicale/tests/test_base.py:1197", "how": "literal"}]` |
| PLAYWRIGHT_BROWSERS_PATH | Directory where tox caches downloaded Playwright Chromium binaries for integ_tests. | no | Radicale | prepares, tests | pyproject.toml:275 | no | cached Playwright Chromium directory inside .tox |  | `[{"where": "script", "at": "pyproject.toml:275", "how": "literal"}]` |
| COVERALLS_PARALLEL | Enables parallel Coveralls build reporting in the test CI workflow. | no |  | tests | .github/workflows/test.yml:289 | no |  |  | `[{"where": "ci", "at": ".github/workflows/test.yml:289", "how": "literal"}]` |
| GITHUB_TOKEN | GitHub Actions token used to upload coverage to Coveralls, push images to GHCR, and publish gh-pages documentation. | yes |  | tests, release | .github/workflows/test.yml:290, .github/workflows/test.yml:306, .github/workflows/docker-publish.yml:36, .github/workflows/generate-documentation.yml:20 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/test.yml:290", "how": "secret"}, {"where": "ci", "at": ".github/workflows/test.yml:306", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/generate-documentation.yml:20", "how": "secret"}]` |
| GH_TOKEN | GitHub CLI token used by docker-nightly-cleanup workflow to prune old nightly container package versions. | yes |  | release | .github/workflows/docker-nightly-cleanup.yml:18, .github/workflows/docker-nightly-cleanup.yml:24 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker-nightly-cleanup.yml:18", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-nightly-cleanup.yml:24", "how": "secret"}]` |
| GHCR_REGISTRY | GitHub Container Registry hostname (ghcr.io) for published Docker images. | no |  | release | .github/workflows/docker-publish.yml:34, .github/workflows/docker-publish.yml:49 | no |  | .github/workflows/docker-publish.yml:11 | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:11", "how": "literal"}]` |
| IMAGE_NAME | Container image name derived from github.repository for GHCR and Docker Hub publishing. | no |  | release | .github/workflows/docker-publish.yml:49, .github/workflows/docker-publish.yml:50 | no |  | .github/workflows/docker-publish.yml:12 | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:12", "how": "reference"}]` |
| DOCKERHUB_ORGNAME | Docker Hub username/organization variable used when logging in to push container images. | no |  | release | .github/workflows/docker-publish.yml:22, .github/workflows/docker-publish.yml:41 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:41", "how": "variable"}]` |
| DOCKERHUB_TOKEN | Docker Hub access token used by docker-publish workflow to push multi-arch images. | yes |  | release | .github/workflows/docker-publish.yml:42 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:42", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Radicale | Web interface | form | <form data-name="form"> | Web UI form login sending HTTP Basic credentials to PROPFIND / using the Playwright integration test admin fixture account. | radicale/web/internal_data/index.html:49 | radicale/app/__init__.py:575 | `{"from": "fixture", "env": [], "at": "integ_tests/common.py:168", "user": "admin"}` | tests of Radicale (integ_tests), Web interface sign-in and principal bootstrap, Collection sharing by map or token |  |
| Radicale | Web interface | form | <form data-name="form"> | Web UI form login for the secondary recipient fixture user (max) created by Playwright integration tests. | radicale/web/internal_data/index.html:49 | radicale/app/__init__.py:575 | `{"from": "fixture", "env": [], "at": "integ_tests/common.py:168", "user": "max"}` | tests of Radicale (integ_tests), Shared collection access via token or mapped path |  |
| Radicale | Web interface | form | <form data-name="form"> | Production Web UI login verified against an administrator-provisioned htpasswd file (or bypassed when --auth-type none is configured). | radicale/web/internal_data/index.html:49 | radicale/auth/htpasswd.py:314 | `{"from": "none", "env": [], "at": "radicale/auth/htpasswd.py:246"}` | Web interface sign-in and principal bootstrap, Calendar and address book creation, Collection ICS or VCF export download |  |
| Radicale |  | basic | elif authorization.startswith("Basic"): | CalDAV/CardDAV API HTTP Basic authentication using the tester htpasswd fixture created by caldav_compat_tests. | radicale/app/__init__.py:563 | radicale/app/__init__.py:575 | `{"from": "fixture", "env": [], "at": "caldav_compat_tests/common.py:56", "user": "tester", "documented_in": "caldav_compat_tests/README.md:66"}` | tests of Radicale (caldav_compat_tests), Calendar event and contact item upload and update, CalDAV and CardDAV filtered query and sync report |  |
| Radicale |  | external provider | def _login(self, login: str, password: str) -> str: | Optional OAuth2 resource-owner password grant authentication against an external OAuth2 token endpoint. | radicale/auth/oauth2.py:50 | radicale/auth/oauth2.py:73 | `{"from": "external", "env": [], "at": "radicale/auth/oauth2.py:42"}` | External directory and mail credential authentication | OAuth2 identity provider |
| Radicale |  | external provider | def _login_ext_with_groups( | Optional LDAP/OpenLDAP bind authentication (similar external backends also exist for IMAP, Dovecot, and host PAM). | radicale/auth/ldap.py:420 | radicale/auth/ldap.py:272 | `{"from": "external", "env": [], "at": "radicale/auth/ldap.py:90"}` | External directory and mail credential authentication | OpenLDAP directory |
| Radicale |  | token | share = self._sharing.sharing_collection_resolver(path, user, user_groups) | Unauthenticated secret-token URL access (/.token/v1/<token>) resolved against the sharing database. | radicale/app/get.py:284 | radicale/sharing/__init__.py:640 | `{"from": "none", "env": [], "at": "radicale/sharing/__init__.py:795"}` | Shared collection access via token or mapped path |  |
| Radicale |  | certificate | context.verify_mode = ssl.CERT_REQUIRED | Optional mutual TLS client certificate verification when [server] ssl=True and certificate_authority is configured. | radicale/server.py:217 | radicale/server.py:270 | `{"from": "none", "env": [], "at": "radicale/server.py:216"}` | External directory and mail credential authentication |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation and legacy packaging files (README.md, DOCUMENTATION.md, CHANGELOG.md, CONTRIBUTING.md, COPYING.md, SECURITY.md, SHARING.md, AGENTS.md, docs/, setup.py.legacy, setup.cfg.legacy) are not runtime node members | Project documentation, license/governance files, and deprecated legacy setuptools wrappers retained only for compatibility. |
| Optional third-party plugin classes loaded dynamically via module path in [auth], [group], [rights], [storage], [web], [sharing], or [hook] type settings cannot be enumerated statically | utils.load_plugin dynamically imports user-installed external Python packages outside this repository. |

### Of the graph

| what | class |
| --- | --- |
| Only 12 representative test files are listed under entry_points.test out of 55 total test modules (39 in radicale/tests/test_*.py, 15 in integ_tests/test_*.py, and 1 in caldav_compat_tests/test_compatibility.py) | large_surface_not_enumerated |
| WebDAV/CalDAV/CardDAV method routing is dynamic by HTTP method (getattr(self, 'do_%s' % request_method)) on arbitrary user/collection/item paths rather than static URL patterns | dynamic_dispatch |
| Third-party auth, group, rights, storage, web, sharing, and hook plugins loaded dynamically via utils.load_plugin from INI configuration are outside this repository | dynamic_plugin_loading |
| Runtime configuration is primarily supplied through INI files (config, /etc/radicale/config, ~/.config/radicale/config) and CLI flags rather than environment variables | ini_configuration |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| Radicale | Lint, static typing, validation, CLI verification, and release commands are declared outside the five command kinds: flake8 (pyproject.toml:256), isort --check --diff . (pyproject.toml:262), mypy (pyproject.toml:268), tox -e flake8,isort,mypy (.github/workflows/test.yml:333), npx -y -p typescript@7.0.2 tsc -p radicale/web/jsconfig.json (.github/workflows/test.yml:320, pyproject.toml:292), html5validator (pyproject.toml:298, .github/workflows/test.yml:344), coveralls (.github/workflows/test.yml:291, 307), radicale --verify-storage/--verify-item/--verify-sharing (radicale/__main__.py:67-72), docker/build-push-action (.github/workflows/docker-publish.yml:69), pypa/gh-action-pypi-publish (.github/workflows/pypi-publish.yml:21), and gh api nightly cleanup (.github/workflows/docker-nightly-cleanup.yml:20). | Linters, type checkers, HTML/CSS validators, coverage uploaders, offline verification utilities, and release publishers are not start/prepare/build/test/debug commands. | other_kind |
| Radicale | Hardcoded test fixture passwords exist in integ_tests/common.py:169, integ_tests/common.py:170, caldav_compat_tests/common.py:44, and documentation example CLI flag in caldav_compat_tests/README.md:67 (plus test TLS private keys under radicale/tests/static/*.pem). | Test suites write temporary plaintext htpasswd files and use static test certificates for local test fixtures; no secret values were copied. | secret_in_source |
| Radicale | No default seeded user account exists for standalone local runs with [auth] type=htpasswd. | Local quick-start runs use --auth-type none (DOCUMENTATION.md:95) or require an administrator to create an htpasswd file; fixture accounts are only generated inside pytest tmp_path. | no_test_account |
| Radicale | Optional external auth backends (LDAP, IMAP, OAuth2, Dovecot, PAM), notification hooks (SMTP, RabbitMQ), and CI release jobs (Coveralls, Docker Hub, GHCR, PyPI) require external accounts or servers. | Credentials and endpoints for optional external backends are supplied via INI configuration or CI secrets outside the repository. | external_account_required |
| Radicale | Playwright UI tests (integ_tests/) and CalDAV compatibility tests (caldav_compat_tests/) do not listen on a fixed port. | Both harnesses bind an ephemeral free localhost port via get_free_port() (integ_tests/common.py:115, caldav_compat_tests/common.py:51). | port_not_declared |
