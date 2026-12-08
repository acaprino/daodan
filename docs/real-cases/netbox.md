# NetBox (`netbox`)

Written by `python tests/references/case_pages.py` from the references in `examples/netbox/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/netbox-community/netbox |
| commit | 836c1e43a0e812984d54bc6ccf59e869e4aaed6b |
| licence | Apache-2.0 |
| why | Django with DRF and Strawberry GraphQL, a yarn workspace for the static front end and a React GraphiQL package; services in a configuration template, optional extras and hard-coded URLs |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 175 |
| flows | 80 |
| flow steps | 271 |
| modules | 3 |
| entry points | 552 |
| routes joined to callers | 26 |
| external calls | 19 |
| stores | 76 |
| declared commands | 62 |
| proposed commands | 2 |
| environment variables | 40 |
| of which secret | 8 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NetBox | altro |  |  |  | The network source of truth: a Django application with its worker, its APIs, its front-end bundle, its documentation and its release tooling. | . | `[{"at": "pyproject.toml:9", "has": "name = \"netbox\""}]` |  |  |  |  |  |  |  |
| Network engineer | attore | external |  |  | A signed-in person who documents the network and runs scripts, within the object permissions granted. |  | `[{"at": "netbox/netbox/navigation/menu.py:14", "has": "Organization"}]` | netbox/netbox/navigation/menu.py:13, netbox/netbox/urls.py:17 |  |  |  |  |  |  |
| Administrator | attore | external |  |  | A superuser or staff member who manages users, permissions, configuration, plugins, background tasks and the installation. |  | `[{"at": "netbox/core/views.py:712", "has": "is_superuser"}]` | netbox/core/views.py:711, netbox/netbox/navigation/menu.py:433 |  |  |  |  |  |  |
| Contributor | attore | external |  |  | A developer who opens issues and pull requests on the repository. |  | `[{"at": ".github/workflows/vouch-check-pr.yml:6", "has": "opened, reopened"}]` | .github/workflows/ci.yml:1, .github/workflows/vouch-check-pr.yml:1 |  |  |  |  |  |  |
| Maintainer | attore | external |  |  | An owner or member of the project who tags releases and reviews changes. |  | `[{"at": ".github/workflows/claude.yml:21", "has": "OWNER"}]` | .github/workflows/release.yml:26, .github/workflows/claude.yml:21 |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser in which people use the interface, the GraphiQL explorer and the documentation. |  | `[{"at": "netbox/templates/base/base.html:19", "has": "viewport"}]` | netbox/templates/base/base.html:19, netbox/project-static/bundle.cjs:83 |  |  |  |  |  |  |
| Linux server | dispositivo | external |  |  | The machine on which systemd runs the WSGI server, the worker and the reverse proxy, under /opt/netbox. |  | `[{"at": "contrib/netbox.service:13", "has": "/opt/netbox"}]` | contrib/netbox.service:16, contrib/netbox-rq.service:14 |  |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server; the only engine the settings fill in. |  | `[{"at": "netbox/netbox/settings.py:306", "has": "django.db.backends.postgresql"}]` | netbox/netbox/settings.py:305, netbox/netbox/configuration_example.py:17 | postgresql | provider | relational database that holds all the data | SQL connection through psycopg, declared in DATABASES |  |  |
| Redis | database | external |  |  | The Redis server, with separate database numbers for tasks and caching. |  | `[{"at": "netbox/netbox/settings.py:385", "has": "TASKS_REDIS = REDIS['tasks']"}]` | netbox/netbox/settings.py:179, netbox/netbox/configuration_example.py:30 | redis | provider | task queue broker and application cache | Redis protocol, one connection for tasks and one for caching, with optional Sentinel and TLS |  |  |
| Mail server | servizio o API | external |  |  | The SMTP server declared in the configuration; no code of the project sends a message through it on its own. |  | `[{"at": "netbox/netbox/settings.py:468", "has": "smtp.EmailBackend"}]` | netbox/netbox/settings.py:466, netbox/netbox/configuration_example.py:132 |  | provider | outgoing e-mail | mail protocol (SMTP), from the EMAIL parameter |  |  |
| Sentry | servizio o API | external |  |  | The error tracker that receives unhandled exceptions, when enabled. |  | `[{"at": "netbox/netbox/settings.py:709", "has": "sentry_sdk.init("}]` | netbox/netbox/settings.py:686, pyproject.toml:31 | sentry | provider | error monitoring | Python SDK started by the settings when SENTRY_ENABLED is true |  |  |
| LDAP directory | autenticazione | external |  |  | The LDAP or Active Directory server used when the LDAP backend is configured. |  | `[{"at": "netbox/netbox/authentication/__init__.py:354", "has": "AUTH_LDAP_SERVER_URI"}]` | netbox/netbox/authentication/__init__.py:335, pyproject.toml:28 |  | provider | directory that checks users and gives their groups | LDAP protocol through django-auth-ldap, configured in ldap_config.py |  |  |
| Identity provider | autenticazione | external |  |  | The configured single sign-on service: Microsoft Entra ID, Okta, Keycloak, GitHub, Google, SAML and others are known by name; none is fixed. |  | `[{"at": "netbox/netbox/authentication/__init__.py:24", "has": "AUTH_BACKEND_ATTRS"}]` | netbox/netbox/settings.py:738, netbox/netbox/authentication/__init__.py:24 |  | provider | single sign-on of users | OAuth, OpenID Connect or SAML redirects through python-social-auth, backend chosen in the configuration |  |  |
| Git repository | servizio o API | external |  |  | A remote Git repository registered as a data source. |  | `[{"at": "netbox/core/data_backends.py:133", "has": "porcelain.clone("}]` | netbox/core/data_backends.py:57, pyproject.toml:34 |  | piattaforma di integrazione | source of data files, templates and scripts | shallow clone over HTTP(S) or SSH through dulwich |  |  |
| AWS S3 | servizio o API | external |  |  | An S3 bucket, or a compatible endpoint, registered as a data source. |  | `[{"at": "netbox/core/data_backends.py:178", "has": "boto3.resource("}]` | netbox/core/data_backends.py:143, pyproject.toml:33 | aws.s3 | piattaforma di integrazione | source of data files; optionally the storage of uploads | object download through boto3 with the keys of the data source |  |  |
| OpenStack Swift | servizio o API | external |  |  | The object store that can replace the local media folder. |  | `[{"at": "netbox/netbox/settings.py:363", "has": "import swift.utils"}]` | netbox/netbox/settings.py:363, pyproject.toml:32 | openstack.swift | provider | optional storage of uploaded media | django-storage-swift, through the deprecated STORAGE_BACKEND parameter |  |  |
| NetBox Census | servizio o API | external |  |  | The NetBox Labs endpoint that receives the census of installations. |  | `[{"at": "netbox/netbox/settings.py:724", "has": "census.netbox.oss.netboxlabs.com"}]` | netbox/netbox/settings.py:724, netbox/core/jobs.py:102 |  | piattaforma di integrazione | collection of anonymous usage reports | one GET a day from the housekeeping job, with version and deployment id |  |  |
| NetBox plugin catalog | servizio o API | external |  |  | The NetBox Labs API that lists the published plugins and their releases. |  | `[{"at": "netbox/netbox/settings.py:958", "has": "PLUGIN_CATALOG_URL"}]` | netbox/netbox/settings.py:958, netbox/core/plugins.py:143 |  | piattaforma di integrazione | source of the plugins that can be installed | paged GET calls, cached for an hour |  |  |
| NetBox Copilot | servizio o API | external |  |  | The NetBox Labs AI agent whose loader script the pages include. |  | `[{"at": "netbox/netbox/settings.py:731", "has": "static.copilot.netboxlabs.ai"}]` | netbox/netbox/settings.py:731, netbox/templates/base/base.html:73 |  | provider | AI assistant inside the pages | script loaded by the browser in every page, when the user has enabled it |  |  |
| Webhook receiver | servizio o API | external |  |  | Any remote HTTP endpoint a webhook points at. |  | `[{"at": "netbox/extras/webhooks.py:139", "has": "session.send("}]` | netbox/extras/webhooks.py:139, netbox/extras/models/models.py:210 |  | piattaforma di integrazione | receiver of change notifications | HTTP request sent by the worker, optionally signed |  |  |
| RSS feed | servizio o API | external |  |  | A remote RSS or Atom feed chosen by the user for a dashboard widget. |  | `[{"at": "netbox/extras/dashboard/widgets.py:381", "has": "requests.get("}]` | netbox/extras/dashboard/widgets.py:381 |  | piattaforma di integrazione | source of the news a dashboard widget shows | GET of the feed address, cached |  |  |
| GitHub | servizio o API | external |  |  | The code host: the releases API that the product can query and the repository where the project lives. |  | `[{"at": "netbox/netbox/configuration_example.py:213", "has": "api.github.com"}]` | netbox/netbox/configuration_example.py:213, .github/workflows/enforce-issue-labels.yml:29 | github | piattaforma di integrazione | list of new releases; host of the repository, its issues and its pull requests | REST call from the housekeeping job to RELEASE_CHECK_URL; events and gh commands of the workflows |  |  |
| Prometheus | servizio o API | external |  |  | The monitoring server that reads the metrics endpoint. |  | `[{"at": "netbox/netbox/urls.py:89", "has": "django_prometheus.urls"}]` | netbox/netbox/urls.py:89, netbox/netbox/metrics.py:1 | prometheus | provider | collection of metrics | scrapes /metrics when METRICS_ENABLED is true |  |  |
| Google Maps | servizio o API | external |  |  | The default map service that the address and coordinate links open. |  | `[{"at": "netbox/netbox/config/parameters.py:231", "has": "maps.google.com"}]` | netbox/netbox/config/parameters.py:231, netbox/netbox/ui/attrs.py:51 | gcp.maps | provider | map of a site's address or coordinates | link opened by the browser, address in MAPS_URL |  |  |
| API client | altro | external |  |  | A program of others (Ansible, a script, another system) that calls the REST or GraphQL API with a token. |  | `[{"at": "netbox/netbox/api/authentication.py:25", "has": "def authenticate"}]` | netbox/netbox/api/authentication.py:19, netbox/netbox/graphql/views.py:14 |  | piattaforma di integrazione | automation that reads and writes the data | REST and GraphQL requests with a token |  |  |
| Github Actions | servizio o API | external |  |  | The CI service that runs the thirteen workflows of the project. |  | `[{"at": ".github/workflows/ci.yml:2", "has": "name: CI"}]` | .github/workflows/ci.yml:2, .github/workflows/release.yml:1 | github.actions | provider | runner of checks, releases and repository care | workflows started by repository events and schedules |  |  |
| PyPI | servizio o API | external |  |  | The Python package index, with Test PyPI as a rehearsal channel. |  | `[{"at": ".github/workflows/release.yml:370", "has": "pypi.org/p/netbox"}]` | .github/workflows/release.yml:382, pyproject.toml:9 |  | provider | index where the package is published | trusted upload from the release workflow |  |  |
| Transifex | servizio o API | external |  |  | The translation platform that holds the strings of the project. |  | `[{"at": ".tx/config:2", "has": "app.transifex.com"}]` | .tx/config:2 |  | piattaforma di integrazione | translation of the interface strings | mapping of the source and translated PO files |  |  |
| Read The Docs | servizio o API | external |  |  | The service that builds and hosts the documentation. |  | `[{"at": ".readthedocs.yaml:8", "has": "zensical build"}]` | .readthedocs.yaml:8 | readthedocs | provider | hosting of the rendered documentation | build commands of .readthedocs.yaml |  |  |
| Anthropic | servizio o API | external |  |  | The model API the repository automation calls. |  | `[{"at": ".github/scripts/triage_issue.py:36", "has": "api.anthropic.com"}]` | .github/scripts/triage_issue.py:36, .github/workflows/claude.yml:36 | anthropic | provider | language model that triages issues and answers on pull requests | API calls from two workflows |  |  |
| GitHub CodeQL | servizio o API | external |  |  | The code scanning service. |  | `[{"at": ".github/workflows/codeql.yml:34", "has": "codeql-action/init"}]` | .github/workflows/codeql.yml:34 | github.codeql | provider | static analysis for security defects | actions run on push, pull request and weekly |  |  |
| Reverse proxy | gateway |  | NetBox | Linux server | The nginx or Apache example that ends TLS, serves the static files and forwards the rest to the WSGI server on port 8001. | contrib/nginx.conf, contrib/apache.conf | `[{"at": "contrib/nginx.conf:18", "has": "proxy_pass http://127.0.0.1:8001"}]` |  |  |  |  |  |  |  |
| WSGI server | servizio o API |  | NetBox | Linux server | The Gunicorn (or uWSGI) process that runs the Django application. | netbox/netbox/wsgi.py, contrib/gunicorn.py, contrib/uwsgi.ini, contrib/netbox.service | `[{"at": "contrib/netbox.service:16", "has": "netbox.wsgi"}]` |  |  |  |  |  |  |  |
| Web interface | applicazione |  | NetBox | Browser, Linux server | The server-rendered site people use, with HTMX fragments and a TypeScript bundle. | netbox/templates, netbox/project-static, netbox/netbox/views, netbox/netbox/navigation, netbox/netbox/ui, netbox/netbox/tables, netbox/netbox/forms, netbox/translations, netbox/netbox/urls.py | `[{"at": "netbox/templates/base/base.html:24", "has": "\| NetBox</title>"}]` |  |  |  |  |  |  |  |
| Front-end bundle | funzionalità |  | Web interface | Browser | The TypeScript and Sass sources and the committed bundles: selectors, dashboard grid, sign-on buttons, table settings, colour mode. | netbox/project-static/src, netbox/project-static/styles, netbox/project-static/js, netbox/project-static/img, netbox/project-static/dist, netbox/project-static/bundle.cjs, netbox/project-static/package.json | `[{"at": "netbox/project-static/bundle.cjs:77", "has": "src/index.ts"}]` |  |  |  |  |  |  |  |
| GraphiQL | schermata |  | Web interface | Browser | The page where a person writes and runs GraphQL queries, built on the GraphiQL packages. | netbox/project-static/netbox-graphiql, netbox/templates/graphql/graphiql.html | `[{"at": "netbox/templates/graphql/graphiql.html:125", "has": "GraphiQL.createFetcher"}]` |  |  |  |  |  | GET /graphql/ |  |
| Log In | schermata |  | Web interface | Browser | The sign-in form with the buttons of the configured single sign-on backends. | netbox/account/views.py::LoginView, netbox/account/views.py::LogoutView, netbox/account/views.py::SocialAuthBeginView, netbox/templates/login.html, netbox/project-static/src/sso.ts | `[{"at": "netbox/templates/login.html:42", "has": "{% url 'login' %}"}]` |  |  |  |  |  | GET /login/, POST /login/, GET /logout/, POST /oauth/begin/<str:backend>/ |  |
| Home | schermata |  | Web interface | Browser | The personal dashboard with its widgets: notes, object counts, object lists, RSS feed, bookmarks. | netbox/netbox/views/misc.py::HomeView, netbox/templates/home.html, netbox/extras/dashboard, netbox/templates/extras/dashboard, netbox/project-static/src/dashboard.ts, netbox/extras/views.py::DashboardWidgetAddView, netbox/extras/views.py::DashboardWidgetConfigView, netbox/extras/views.py::DashboardWidgetDeleteView, netbox/extras/views.py::DashboardResetView | `[{"at": "netbox/templates/home.html:31", "has": "id=\"dashboard\""}]` |  |  |  |  |  | GET /, POST /extras/dashboard/widgets/add/, POST /extras/dashboard/reset/ |  |
| Search | schermata |  | Web interface | Browser | The results of the global search. | netbox/netbox/views/misc.py::SearchView, netbox/templates/search.html, netbox/netbox/forms/search.py | `[{"at": "netbox/netbox/views/misc.py:83", "has": "class SearchView"}]` |  |  |  |  |  | GET /search/ |  |
| User account | schermata |  | Web interface | Browser | The pages of the current user: profile, bookmarks, notifications, subscriptions, preferences, password and API tokens. | netbox/account, netbox/templates/account, netbox/extras/views.py::NotificationsView | `[{"at": "netbox/account/urls.py:11", "has": "ProfileView"}]` |  |  |  |  |  | GET /user/profile/, GET /user/preferences/, POST /user/preferences/, POST /user/password/, GET /user/api-tokens/, POST /user/api-tokens/add/, GET /user/bookmarks/, GET /user/notifications/, GET /user/subscriptions/ |  |
| Object pages | funzionalità |  | Web interface |  | The list, detail, add, edit, delete, import, bulk edit, bulk rename, bulk delete and export pages that every kind of object reuses. | netbox/netbox/views/generic, netbox/templates/generic, netbox/templates/htmx, netbox/templates/inc, netbox/netbox/object_actions.py | `[{"at": "netbox/netbox/views/generic/object_views.py:183", "has": "class ObjectEditView"}]` |  |  |  |  |  |  |  |
| Media files page | servizio o API |  | Web interface |  | The route that serves an uploaded file after checking the permission on its object. | netbox/netbox/views/misc.py::MediaView | `[{"at": "netbox/netbox/urls.py:74", "has": "media/<path:path>"}]` |  |  |  |  |  | GET /media/<path:path> |  |
| Sites and locations | schermata |  | Web interface | Browser | Regions, site groups, sites and locations. | netbox/dcim/views.py::RegionListView, netbox/dcim/views.py::SiteGroupListView, netbox/dcim/views.py::SiteListView, netbox/dcim/views.py::SiteView, netbox/dcim/views.py::LocationListView, netbox/templates/dcim/site.html | `[{"at": "netbox/netbox/navigation/menu.py:22", "has": "Sites"}]` |  |  |  |  |  | GET /dcim/regions/, GET /dcim/site-groups/, GET /dcim/sites/, GET /dcim/locations/ |  |
| Racks | schermata |  | Web interface | Browser | Racks with their elevations, reservations, groups, roles and types. | netbox/dcim/views.py::RackListView, netbox/dcim/views.py::RackView, netbox/dcim/views.py::RackElevationListView, netbox/dcim/views.py::RackReservationListView, netbox/dcim/views.py::RackTypeListView, netbox/dcim/svg/racks.py, netbox/templates/dcim/rack.html, netbox/templates/dcim/rack | `[{"at": "netbox/netbox/navigation/menu.py:46", "has": "Racks"}]` |  |  |  |  |  | GET /dcim/racks/, GET /dcim/rack-elevations/, GET /dcim/rack-reservations/, GET /dcim/rack-types/, GET /dcim/rack-roles/, GET /dcim/rack-groups/ |  |
| Devices | schermata |  | Web interface | Browser | Devices, modules, roles, platforms, virtual chassis and virtual device contexts. | netbox/dcim/views.py::DeviceListView, netbox/dcim/views.py::DeviceView, netbox/dcim/views.py::DeviceBulkImportView, netbox/dcim/views.py::ModuleListView, netbox/dcim/views.py::VirtualChassisListView, netbox/dcim/views.py::PlatformListView, netbox/templates/dcim/device.html, netbox/templates/dcim/device | `[{"at": "netbox/netbox/navigation/menu.py:84", "has": "Devices"}]` |  |  |  |  |  | GET /dcim/devices/, GET /dcim/modules/, GET /dcim/device-roles/, GET /dcim/platforms/, GET /dcim/virtual-chassis/, GET /dcim/virtual-device-contexts/ |  |
| Device types | schermata |  | Web interface | Browser | The catalogue of device and module types with their component templates, and the manufacturers. | netbox/dcim/views.py::DeviceTypeListView, netbox/dcim/views.py::ModuleTypeListView, netbox/dcim/views.py::ManufacturerListView, netbox/templates/dcim/devicetype | `[{"at": "netbox/netbox/navigation/menu.py:95", "has": "Device Types"}]` |  |  |  |  |  | GET /dcim/device-types/, GET /dcim/module-types/, GET /dcim/module-type-profiles/, GET /dcim/module-bay-types/, GET /dcim/manufacturers/ |  |
| Device components | schermata |  | Web interface | Browser | The interfaces, ports, bays, outlets, inventory items and MAC addresses of all devices. | netbox/dcim/views.py::InterfaceListView, netbox/dcim/views.py::ConsolePortListView, netbox/dcim/views.py::PowerPortListView, netbox/dcim/views.py::InventoryItemListView, netbox/dcim/views.py::MACAddressListView, netbox/templates/dcim/interface.html | `[{"at": "netbox/netbox/navigation/menu.py:105", "has": "Interfaces"}]` |  |  |  |  |  | GET /dcim/interfaces/, GET /dcim/front-ports/, GET /dcim/rear-ports/, GET /dcim/console-ports/, GET /dcim/console-server-ports/, GET /dcim/power-ports/, GET /dcim/power-outlets/, GET /dcim/cooling-intakes/, GET /dcim/cooling-outflows/, GET /dcim/module-bays/, GET /dcim/device-bays/, GET /dcim/inventory-items/, GET /dcim/mac-addresses/ |  |
| Connections | schermata |  | Web interface | Browser | Cables, cable bundles, the connection lists and the trace of a path. | netbox/dcim/views.py::CableListView, netbox/dcim/views.py::CableEditView, netbox/dcim/views.py::PathTraceView, netbox/dcim/views.py::InterfaceConnectionsListView, netbox/templates/dcim/cable_edit.html, netbox/templates/dcim/cable_trace.html, netbox/project-static/src/buttons/connectionToggle.ts | `[{"at": "netbox/netbox/navigation/menu.py:136", "has": "Cables"}]` |  |  |  |  |  | GET /dcim/cables/, GET /dcim/cable-bundles/, GET /dcim/interface-connections/, GET /dcim/console-connections/, GET /dcim/power-connections/ |  |
| Power and cooling | schermata |  | Web interface | Browser | Power panels and feeds, cooling sources and feeds. | netbox/dcim/views.py::PowerPanelListView, netbox/dcim/views.py::PowerFeedListView, netbox/dcim/views.py::CoolingSourceListView, netbox/dcim/views.py::CoolingFeedListView | `[{"at": "netbox/netbox/navigation/menu.py:333", "has": "Power Feeds"}]` |  |  |  |  |  | GET /dcim/power-panels/, GET /dcim/power-feeds/, GET /dcim/cooling-sources/, GET /dcim/cooling-feeds/ |  |
| IPAM | schermata |  | Web interface | Browser | IP addresses, ranges, prefixes, aggregates, ASNs, VRFs, VLANs, FHRP groups and application services. | netbox/ipam/views.py, netbox/templates/ipam, netbox/ipam/forms, netbox/ipam/tables | `[{"at": "netbox/netbox/navigation/menu.py:174", "has": "IPAM"}]` |  |  |  |  |  | GET /ipam/ip-addresses/, GET /ipam/prefixes/, GET /ipam/ip-ranges/, GET /ipam/aggregates/, GET /ipam/vrfs/, GET /ipam/vlans/, GET /ipam/asns/, GET /ipam/services/ |  |
| Circuits | schermata |  | Web interface | Browser | Circuits, virtual circuits, terminations, groups, providers, accounts and networks. | netbox/circuits/views.py, netbox/templates/circuits, netbox/circuits/forms, netbox/circuits/tables | `[{"at": "netbox/netbox/navigation/menu.py:289", "has": "Circuits"}]` |  |  |  |  |  | GET /circuits/circuits/, GET /circuits/providers/, GET /circuits/virtual-circuits/ |  |
| Tenancy | schermata |  | Web interface | Browser | Tenants and contacts, with their groups, roles and assignments. | netbox/tenancy/views.py, netbox/templates/tenancy, netbox/tenancy/forms, netbox/tenancy/tables | `[{"at": "netbox/netbox/navigation/menu.py:29", "has": "Tenants"}]` |  |  |  |  |  | GET /tenancy/tenants/, GET /tenancy/contacts/, GET /tenancy/contact-assignments/ |  |
| Virtualization | schermata |  | Web interface | Browser | Virtual machines, their interfaces and disks, and clusters. | netbox/virtualization/views.py, netbox/templates/virtualization, netbox/virtualization/forms, netbox/virtualization/tables | `[{"at": "netbox/netbox/navigation/menu.py:265", "has": "Virtualization"}]` |  |  |  |  |  | GET /virtualization/virtual-machines/, GET /virtualization/clusters/, GET /virtualization/interfaces/, GET /virtualization/virtual-disks/ |  |
| VPN | schermata |  | Web interface | Browser | Tunnels, L2VPNs and the IKE and IPSec proposals, policies and profiles. | netbox/vpn/views.py, netbox/templates/vpn, netbox/vpn/forms, netbox/vpn/tables | `[{"at": "netbox/netbox/navigation/menu.py:233", "has": "VPN"}]` |  |  |  |  |  | GET /vpn/tunnels/, GET /vpn/l2vpns/, GET /vpn/ike-policies/, GET /vpn/ipsec-profiles/ |  |
| Wireless | schermata |  | Web interface | Browser | Wireless LANs, their groups and point-to-point links. | netbox/wireless/views.py, netbox/templates/wireless, netbox/wireless/forms, netbox/wireless/tables | `[{"at": "netbox/netbox/navigation/menu.py:160", "has": "Wireless"}]` |  |  |  |  |  | GET /wireless/wireless-lans/, GET /wireless/wireless-links/, GET /wireless/wireless-lan-groups/ |  |
| Provisioning | schermata |  | Web interface | Browser | Config contexts, profiles and templates, and the rendered configuration of a device or virtual machine. | netbox/extras/views.py::ConfigContextListView, netbox/extras/views.py::ConfigTemplateListView, netbox/extras/views.py::ConfigContextProfileListView, netbox/extras/views.py::ObjectRenderConfigView, netbox/extras/views.py::ObjectConfigContextView, netbox/dcim/views.py::DeviceRenderConfigView, netbox/virtualization/views.py::VirtualMachineRenderConfigView, netbox/templates/extras/object_render_config.html, netbox/templates/extras/object_configcontext.html | `[{"at": "netbox/netbox/navigation/menu.py:355", "has": "Provisioning"}]` |  |  |  |  |  | GET /extras/config-contexts/, GET /extras/config-context-profiles/, GET /extras/config-templates/, GET /dcim/devices/<int:pk>/render-config/ |  |
| Customization | schermata |  | Web interface | Browser | Custom fields and choices, custom links, export templates, saved filters, table configs, tags and image attachments. | netbox/extras/views.py::CustomFieldListView, netbox/extras/views.py::CustomLinkListView, netbox/extras/views.py::ExportTemplateListView, netbox/extras/views.py::SavedFilterListView, netbox/extras/views.py::TableConfigListView, netbox/extras/views.py::TagListView, netbox/extras/views.py::ImageAttachmentListView, netbox/templates/extras/customfield, netbox/templates/extras/tag | `[{"at": "netbox/netbox/navigation/menu.py:370", "has": "Customization"}]` |  |  |  |  |  | GET /extras/custom-fields/, GET /extras/custom-field-choices/, GET /extras/custom-links/, GET /extras/export-templates/, GET /extras/saved-filters/, GET /extras/table-configs/, GET /extras/tags/, GET /extras/image-attachments/ |  |
| Scripts | schermata |  | Web interface | Browser | The list of custom scripts, their upload, their run form and their results. | netbox/extras/views.py::ScriptListView, netbox/extras/views.py::ScriptView, netbox/extras/views.py::ScriptSourceView, netbox/extras/views.py::ScriptJobsView, netbox/extras/views.py::ScriptResultView, netbox/extras/views.py::ScriptModuleCreateView, netbox/templates/extras/script.html, netbox/templates/extras/script_list.html, netbox/templates/extras/script_result.html | `[{"at": "netbox/extras/views.py:1718", "has": "class ScriptView"}]` |  |  |  |  |  | GET /extras/scripts/, POST /extras/scripts/add/, POST /extras/scripts/<int:pk>/, GET /extras/scripts/results/<int:job_pk>/ |  |
| Operations | schermata |  | Web interface | Browser | Event rules, webhooks, jobs, notification groups, journal entries and the change log. | netbox/extras/views.py::WebhookListView, netbox/extras/views.py::EventRuleListView, netbox/extras/views.py::NotificationGroupListView, netbox/extras/views.py::JournalEntryListView, netbox/core/views.py::ObjectChangeListView, netbox/core/views.py::JobListView, netbox/templates/extras/eventrule, netbox/templates/core/objectchange.html, netbox/templates/core/job.html | `[{"at": "netbox/netbox/navigation/menu.py:401", "has": "Operations"}]` |  |  |  |  |  | GET /extras/event-rules/, GET /extras/webhooks/, GET /core/jobs/, GET /extras/notification-groups/, GET /extras/journal-entries/, GET /core/changelog/ |  |
| Data sources | schermata |  | Web interface | Browser | The remote data sources, their files and the button that synchronizes them. | netbox/core/views.py::DataSourceListView, netbox/core/views.py::DataSourceView, netbox/core/views.py::DataSourceSyncView, netbox/core/views.py::DataSourceEditView, netbox/core/views.py::DataFileListView, netbox/templates/core/datasource.html | `[{"at": "netbox/netbox/navigation/menu.py:407", "has": "Data Sources"}]` |  |  |  |  |  | GET /core/data-sources/, POST /core/data-sources/<int:pk>/sync/, GET /core/data-files/ |  |
| Users and permissions | schermata |  | Web interface | Browser | Users, groups, API tokens, object permissions, owners and owner groups. | netbox/users/views.py, netbox/templates/users, netbox/users/forms, netbox/users/tables.py | `[{"at": "netbox/netbox/navigation/menu.py:440", "has": "Users"}]` |  |  |  |  |  | GET /users/users/, GET /users/groups/, GET /users/tokens/, GET /users/permissions/, GET /users/owners/, GET /users/owner-groups/ |  |
| System administration | schermata |  | Web interface | Browser | System status and database schema, plugins, configuration history, background queues, tasks and workers. | netbox/core/views.py::SystemView, netbox/core/views.py::SystemDBSchemaView, netbox/core/views.py::PluginListView, netbox/core/views.py::PluginView, netbox/core/views.py::ConfigRevisionListView, netbox/core/views.py::ConfigRevisionEditView, netbox/core/views.py::ConfigRevisionRestoreView, netbox/core/views.py::BackgroundQueueListView, netbox/core/views.py::BackgroundTaskView, netbox/core/views.py::BackgroundTaskRequeueView, netbox/core/views.py::WorkerListView, netbox/templates/core/system.html, netbox/templates/core/plugin_list.html, netbox/templates/core/rq_queue_list.html | `[{"at": "netbox/core/views.py:709", "has": "class SystemView"}]` |  |  |  |  |  | GET /core/system/, GET /core/plugins/, GET /core/config-revisions/, GET /core/background-queues/, GET /core/background-tasks/<str:job_id>/, GET /core/background-workers/<int:queue_index>/ |  |
| REST API | servizio o API |  | NetBox | Linux server | The Django REST framework API under /api/, one group of routes per app, with bulk writes and background execution. | netbox/netbox/api, netbox/core/api, netbox/dcim/api, netbox/extras/api, netbox/ipam/api, netbox/circuits/api, netbox/tenancy/api, netbox/users/api, netbox/virtualization/api, netbox/vpn/api, netbox/wireless/api, contrib/openapi.json | `[{"at": "netbox/netbox/urls.py:45", "has": "APIRootView"}]` |  |  |  |  |  | GET /api/ |  |
| Status and schema API | servizio o API |  | REST API |  | The API root, the status, the authentication check and the OpenAPI schema with its Swagger and ReDoc pages. | netbox/netbox/api/views.py, netbox/core/api/schema.py | `[{"at": "netbox/netbox/urls.py:56", "has": "api/status/"}]` |  |  |  |  |  | GET /api/status/, GET /api/authentication-check/, GET /api/schema/, GET /api/schema/swagger-ui/, GET /api/schema/redoc/ |  |
| Circuits API | servizio o API |  | REST API |  | Eleven resources of circuits and providers. | netbox/circuits/api | `[{"at": "netbox/circuits/api/urls.py:15", "has": "CircuitViewSet"}]` |  |  |  |  |  | GET /api/circuits/circuits/, GET /api/circuits/providers/, GET /api/circuits/virtual-circuits/ |  |
| Core API | servizio o API |  | REST API |  | Data sources and files, jobs, object changes, object types, background queues, workers and tasks. | netbox/core/api | `[{"at": "netbox/core/api/urls.py:10", "has": "data-sources"}]` |  |  |  |  |  | GET /api/core/data-sources/, POST /api/core/data-sources/<int:pk>/sync/, GET /api/core/jobs/, GET /api/core/object-changes/, GET /api/core/background-tasks/ |  |
| DCIM API | servizio o API |  | REST API |  | Fifty-four resources of sites, racks, devices, components, cables, power and cooling, with the trace and elevation actions. | netbox/dcim/api | `[{"at": "netbox/dcim/api/urls.py:45", "has": "DeviceViewSet"}]` |  |  |  |  |  | GET /api/dcim/devices/, POST /api/dcim/devices/<int:pk>/render-config/, GET /api/dcim/racks/<int:pk>/elevation/, GET /api/dcim/interfaces/<int:pk>/trace/, GET /api/dcim/cables/, GET /api/dcim/connected-device/ |  |
| Extras API | servizio o API |  | REST API |  | Event rules, webhooks, custom fields, templates, notifications, tags, config contexts, scripts and the dashboard. | netbox/extras/api | `[{"at": "netbox/extras/api/urls.py:9", "has": "event-rules"}]` |  |  |  |  |  | GET /api/extras/dashboard/, PATCH /api/extras/dashboard/, POST /api/extras/scripts/<int:pk>/, POST /api/extras/scripts/upload/, POST /api/extras/config-templates/<int:pk>/render/, GET /api/extras/custom-fields/ |  |
| IPAM API | servizio o API |  | REST API |  | Eighteen resources of addressing, with the endpoints that find and create the next available object. | netbox/ipam/api | `[{"at": "netbox/ipam/api/urls.py:17", "has": "PrefixViewSet"}]` |  |  |  |  |  | GET /api/ipam/prefixes/, POST /api/ipam/prefixes/<int:pk>/available-ips/, POST /api/ipam/prefixes/<int:pk>/available-prefixes/, POST /api/ipam/ip-ranges/<int:pk>/available-ips/, POST /api/ipam/vlan-groups/<int:pk>/available-vlans/, POST /api/ipam/asn-ranges/<int:pk>/available-asns/ |  |
| Tenancy API | servizio o API |  | REST API |  | Tenants, contacts, their groups, roles and assignments. | netbox/tenancy/api | `[{"at": "netbox/tenancy/api/urls.py:10", "has": "TenantViewSet"}]` |  |  |  |  |  | GET /api/tenancy/tenants/, GET /api/tenancy/contacts/ |  |
| Users API | servizio o API |  | REST API |  | Users, groups, tokens, permissions, owners, the preferences of the caller and the provisioning of a token. | netbox/users/api | `[{"at": "netbox/users/api/urls.py:20", "has": "tokens/provision/"}]` |  |  |  |  |  | GET /api/users/users/, GET /api/users/tokens/, POST /api/users/tokens/provision/, GET /api/users/config/, PATCH /api/users/config/ |  |
| Virtualization API | servizio o API |  | REST API |  | Clusters, virtual machines, interfaces and disks. | netbox/virtualization/api | `[{"at": "netbox/virtualization/api/urls.py:17", "has": "VirtualMachineViewSet"}]` |  |  |  |  |  | GET /api/virtualization/virtual-machines/, GET /api/virtualization/clusters/ |  |
| VPN API | servizio o API |  | REST API |  | Tunnels, L2VPNs, IKE and IPSec objects. | netbox/vpn/api | `[{"at": "netbox/vpn/api/urls.py:13", "has": "TunnelViewSet"}]` |  |  |  |  |  | GET /api/vpn/tunnels/, GET /api/vpn/l2vpns/ |  |
| Wireless API | servizio o API |  | REST API |  | Wireless LANs, groups and links. | netbox/wireless/api | `[{"at": "netbox/wireless/api/urls.py:9", "has": "WirelessLANViewSet"}]` |  |  |  |  |  | GET /api/wireless/wireless-lans/, GET /api/wireless/wireless-links/ |  |
| Plugins API | servizio o API |  | REST API |  | The list of installed plugins and the mount point of their own routes. | netbox/netbox/plugins/views.py, netbox/netbox/plugins/urls.py | `[{"at": "netbox/netbox/plugins/urls.py:15", "has": "installed-plugins/"}]` |  |  |  |  |  | GET /api/plugins/, GET /api/plugins/installed-plugins/ |  |
| GraphQL API | servizio o API |  | NetBox | Linux server | The read-only Strawberry GraphQL endpoint, whose query type joins ten apps and the plugins. | netbox/netbox/graphql, netbox/core/graphql, netbox/dcim/graphql, netbox/extras/graphql, netbox/ipam/graphql, netbox/circuits/graphql, netbox/tenancy/graphql, netbox/users/graphql, netbox/virtualization/graphql, netbox/vpn/graphql, netbox/wireless/graphql | `[{"at": "netbox/netbox/graphql/schema.py:64", "has": "strawberry.Schema("}]` |  |  |  |  |  | GET /graphql/, POST /graphql/ |  |
| Metrics endpoint | servizio o API |  | NetBox | Linux server | The Prometheus endpoint, present only when metrics are enabled. | netbox/netbox/metrics.py, netbox/netbox/middleware.py::PrometheusAfterMiddleware | `[{"at": "netbox/netbox/urls.py:88", "has": "METRICS_ENABLED"}]` |  |  |  |  |  | GET /metrics |  |
| Application core | funzionalità |  | NetBox |  | The Django project and its apps: the framework that the interface, the APIs and the worker share. | netbox/netbox, netbox/utilities, netbox/core, netbox/extras, netbox/dcim, netbox/ipam, netbox/circuits, netbox/tenancy, netbox/users, netbox/virtualization, netbox/vpn, netbox/wireless | `[{"at": "netbox/netbox/settings.py:490", "has": "INSTALLED_APPS"}]` |  |  |  |  |  |  |  |
| Authentication and permissions | autenticazione |  | Application core |  | Sign-in with a local password, a trusted header, LDAP or single sign-on; API tokens; object-level permissions. | netbox/netbox/authentication, netbox/netbox/api/authentication.py, netbox/netbox/middleware.py::RemoteUserMiddleware, netbox/utilities/permissions.py, netbox/utilities/querysets.py, netbox/utilities/views.py | `[{"at": "netbox/netbox/authentication/__init__.py:166", "has": "class ObjectPermissionBackend"}]` |  |  |  |  |  |  |  |
| Change logging and event queue | funzionalità |  | Application core |  | The signal receivers that record every change and the per-request queue of events. | netbox/core/signals.py, netbox/netbox/context_managers.py, netbox/netbox/context.py, netbox/netbox/middleware.py::CoreMiddleware | `[{"at": "netbox/core/signals.py:107", "has": "def handle_changed_object"}]` |  |  |  |  |  |  |  |
| Event rules engine | funzionalità |  | Application core |  | The matching of events with event rules and the dispatch to a webhook, a script or a notification. | netbox/extras/events.py, netbox/extras/event_rules.py, netbox/netbox/event_rules.py, netbox/extras/conditions.py, netbox/extras/signals.py::process_job_end_event_rules | `[{"at": "netbox/extras/events.py:258", "has": "def process_event_queue"}]` |  |  |  |  |  |  |  |
| Subscription notifier | funzionalità |  | Application core |  | The receiver that notifies the users subscribed to an object when it changes. | netbox/extras/signals.py::notify_object_changed | `[{"at": "netbox/extras/signals.py:479", "has": "def notify_object_changed"}]` |  |  |  |  |  |  |  |
| Search index | funzionalità |  | Application core |  | The global search: the receivers that mark dirty objects, the buffer, and the search itself. | netbox/netbox/search | `[{"at": "netbox/netbox/search/backends.py:118", "has": "class CachedValueSearchBackend"}]` |  |  |  |  |  |  |  |
| Dynamic configuration | funzionalità |  | Application core |  | The parameters an administrator changes at run time, kept in revisions and cached. | netbox/netbox/config, netbox/core/models/config.py | `[{"at": "netbox/netbox/config/__init__.py:47", "has": "class Config"}]` |  |  |  |  |  |  |  |
| Static configuration | funzionalità |  | Application core |  | The Django settings, read from a Python configuration file of the instance. | netbox/netbox/settings.py, netbox/netbox/settings_utils.py, netbox/netbox/configuration_example.py, netbox/netbox/configuration_testing.py | `[{"at": "netbox/netbox/settings.py:63", "has": "load_configuration("}]` |  |  |  |  |  |  |  |
| Cable path tracing | funzionalità |  | Application core |  | The calculation of the path between two endpoints when a cable changes, and its drawing. | netbox/dcim/signals.py, netbox/dcim/utils.py, netbox/dcim/svg/cables.py | `[{"at": "netbox/dcim/signals.py:265", "has": "def update_connected_endpoints"}]` |  |  |  |  |  |  |  |
| Config context cache | funzionalità |  | Application core |  | The invalidation of the pre-rendered context of devices and virtual machines. | netbox/extras/cache.py, netbox/extras/querysets.py | `[{"at": "netbox/extras/cache.py:72", "has": "transaction.on_commit("}]` |  |  |  |  |  |  |  |
| Data source backends | funzionalità |  | Application core |  | The local, Git and S3 backends that fetch the files of a data source. | netbox/core/data_backends.py, netbox/netbox/data_backends.py, netbox/core/models/data.py | `[{"at": "netbox/core/data_backends.py:57", "has": "class GitBackend"}]` |  |  |  |  |  |  |  |
| Script framework | funzionalità |  | Application core |  | The base classes of custom scripts and the loader that executes an uploaded module. | netbox/extras/scripts.py, netbox/extras/reports.py, netbox/extras/models/scripts.py, netbox/extras/models/mixins.py, netbox/extras/storage.py | `[{"at": "netbox/extras/models/mixins.py:30", "has": "class CustomStoragesLoader"}]` |  |  |  |  |  |  |  |
| Plugin framework | funzionalità |  | Application core |  | The loading of plugins declared in the configuration and the registry of their extensions. | netbox/netbox/plugins, netbox/core/plugins.py, netbox/netbox/registry.py | `[{"at": "netbox/netbox/plugins/__init__.py:54", "has": "class PluginConfig"}]` |  |  |  |  |  |  |  |
| Background worker | coda |  | NetBox | Linux server | The RQ worker process that consumes the high, default and low queues and runs the scheduler. | netbox/utilities/rqworker.py, netbox/core/management/commands/rqworker.py, netbox/netbox/jobs.py, contrib/netbox-rq.service | `[{"at": "contrib/netbox-rq.service:14", "has": "manage.py rqworker high default low"}]` |  |  |  |  |  |  |  |
| Task queues | coda |  | Background worker | Redis | The three named RQ queues, plus those of QUEUE_MAPPINGS and of the plugins. | netbox/netbox/settings.py::RQ_QUEUES, netbox/netbox/constants.py | `[{"at": "netbox/netbox/settings.py:904", "has": "RQ_QUEUES = {"}]` |  |  |  |  |  |  |  |
| Data source synchronization | coda |  | Background worker | Redis | The job that fetches a data source and updates its files, on request or at its interval. | netbox/core/jobs.py::SyncDataSourceJob | `[{"at": "netbox/core/jobs.py:22", "has": "class SyncDataSourceJob"}]` |  |  |  |  |  |  |  |
| Script execution | coda |  | Background worker | Redis | The job that runs a custom script, now, at a time or at an interval. | netbox/extras/jobs.py::ScriptJob | `[{"at": "netbox/extras/jobs.py:263", "has": "class ScriptJob"}]` |  |  |  |  |  |  |  |
| Webhook delivery | coda |  | Background worker | Redis | The task that sends the HTTP request of a webhook. | netbox/extras/webhooks.py | `[{"at": "netbox/extras/webhooks.py:48", "has": "def send_webhook"}]` |  |  |  |  |  |  |  |
| Config context rendering | coda |  | Background worker | Redis | The job that renders again the config context of the invalidated devices and virtual machines. | netbox/extras/jobs.py::RenderConfigContextJob | `[{"at": "netbox/extras/jobs.py:48", "has": "class RenderConfigContextJob"}]` |  |  |  |  |  |  |  |
| Custom field data update | coda |  | Background worker | Redis | The jobs that write the default value of a new custom field, or remove the data of a deleted one. | netbox/extras/jobs.py::CustomFieldProvisioningJob, netbox/extras/jobs.py::CustomFieldPurgeJob | `[{"at": "netbox/extras/jobs.py:230", "has": "class CustomFieldProvisioningJob"}]` |  |  |  |  |  |  |  |
| Search index update | coda |  | Background worker | Redis | The job that applies the buffered changes to the search index. | netbox/netbox/search/jobs.py::SearchCacheJob | `[{"at": "netbox/netbox/search/jobs.py:13", "has": "class SearchCacheJob"}]` |  |  |  |  |  |  |  |
| Background request | coda |  | Background worker | Redis | The jobs that replay a bulk page or a bulk API write in the worker. | netbox/netbox/jobs.py::AsyncViewJob, netbox/netbox/jobs.py::AsyncAPIJob, netbox/utilities/jobs.py | `[{"at": "netbox/netbox/jobs.py:281", "has": "class AsyncViewJob"}]` |  |  |  |  |  |  |  |
| System housekeeping | lavoro a orario |  | Background worker | Redis | The daily job: census report, expired sessions, old change records, old jobs, new releases. | netbox/core/jobs.py::SystemHousekeepingJob | `[{"at": "netbox/core/jobs.py:61", "has": "INTERVAL_DAILY"}]` |  |  |  |  |  |  |  |
| Search index safety net | lavoro a orario |  | Background worker | Redis | The job that every five minutes recovers the search updates that were never applied. | netbox/netbox/search/jobs.py::SearchCacheSafetyNetJob | `[{"at": "netbox/netbox/search/jobs.py:49", "has": "interval=5"}]` |  |  |  |  |  |  |  |
| Application cache | database |  | NetBox | Redis | Django's cache on Redis: dynamic configuration, latest release, plugin catalog, feeds, API schema. | netbox/netbox/settings.py::CACHES, store:redis caching/config, store:redis caching/latest_release | `[{"at": "netbox/netbox/settings.py:422", "has": "django_redis.cache.RedisCache"}]` |  |  |  |  |  |  |  |
| Media folder | filesystem |  | Application core | Linux server | The uploaded image attachments and device type images (MEDIA_ROOT), unless another storage is configured. | netbox/media | `[{"at": "netbox/netbox/settings.py:172", "has": "MEDIA_ROOT"}]` |  |  |  |  |  |  |  |
| Scripts folder | filesystem |  | Application core | Linux server | The uploaded or synchronized script modules (SCRIPTS_ROOT) and the legacy reports folder. | netbox/scripts, netbox/reports | `[{"at": "netbox/netbox/settings.py:209", "has": "SCRIPTS_ROOT"}]` |  |  |  |  |  |  |  |
| Static files folder | filesystem |  | Web interface | Linux server | The collected static files and the rendered documentation, served by the reverse proxy. | netbox/netbox/settings.py::STATIC_ROOT | `[{"at": "netbox/netbox/settings.py:625", "has": "STATIC_ROOT"}]` |  |  |  |  |  |  |  |
| Temporary download folder | filesystem |  | Background worker | Linux server | The temporary directory into which a Git clone or the objects of a bucket are written during a synchronization. | netbox/core/data_backends.py::GitBackend, netbox/core/data_backends.py::S3Backend | `[{"at": "netbox/core/data_backends.py:105", "has": "tempfile.TemporaryDirectory()"}]` |  |  |  |  |  |  |  |
| Instance configuration files | filesystem | unseen |  |  | The Python files with the parameters and the credentials of one installation. |  | `[{"at": "netbox/netbox/settings_utils.py:208", "has": "configuration.py"}]` |  |  |  |  |  |  | netbox/netbox/configuration.py and ldap_config.py of a checkout, or NETBOX_ROOT/conf of a pip install: ignored by git, they hold the credentials of the instance |
| Database | database |  | NetBox | Postgres | The PostgreSQL database of the instance, whose schema is the Django models and migrations of ten apps. | netbox/circuits/models, netbox/core/models, netbox/dcim/models, netbox/extras/models, netbox/ipam/models, netbox/tenancy/models, netbox/users/models, netbox/virtualization/models, netbox/vpn/models, netbox/wireless/models.py, netbox/circuits/migrations, netbox/core/migrations, netbox/dcim/migrations, netbox/extras/migrations, netbox/ipam/migrations, netbox/tenancy/migrations, netbox/users/migrations, netbox/virtualization/migrations, netbox/vpn/migrations, netbox/wireless/migrations | `[{"at": "netbox/netbox/settings.py:115", "has": "DATABASES"}]` |  |  |  |  |  |  |  |
| Region | entità |  | Database | Database | A geographic region, nested. | netbox/dcim/models/sites.py::Region, store:postgres/dcim_region | `[{"at": "netbox/dcim/models/sites.py:28", "has": "class Region"}]` |  |  |  |  |  |  |  |
| Site | entità |  | Database | Database | A place where equipment is installed. | netbox/dcim/models/sites.py::Site, store:postgres/dcim_site | `[{"at": "netbox/dcim/models/sites.py:170", "has": "class Site"}]` |  |  |  |  |  |  |  |
| Location | entità |  | Database | Database | A part of a site, nested. | netbox/dcim/models/sites.py::Location, store:postgres/dcim_location | `[{"at": "netbox/dcim/models/sites.py:301", "has": "class Location"}]` |  |  |  |  |  |  |  |
| Rack | entità |  | Database | Database | A rack with its units. | netbox/dcim/models/racks.py::Rack, store:postgres/dcim_rack | `[{"at": "netbox/dcim/models/racks.py:286", "has": "class Rack"}]` |  |  |  |  |  |  |  |
| Device type | entità |  | Database | Database | A model of hardware with its component templates. | netbox/dcim/models/devices.py::DeviceType, netbox/dcim/models/device_component_templates.py, contrib/generated_schema.json, store:postgres/dcim_devicetype | `[{"at": "netbox/dcim/models/devices.py:66", "has": "class DeviceType"}]` |  |  |  |  |  |  |  |
| Device | entità |  | Database | Database | A piece of hardware installed in a site. | netbox/dcim/models/devices.py::Device, store:postgres/dcim_device | `[{"at": "netbox/dcim/models/devices.py:531", "has": "class Device("}]` |  |  |  |  |  |  |  |
| Module | entità |  | Database | Database | A module installed in a bay of a device. | netbox/dcim/models/modules.py::Module, store:postgres/dcim_module | `[{"at": "netbox/dcim/models/modules.py:374", "has": "class Module("}]` |  |  |  |  |  |  |  |
| Device component | entità |  | Database | Database | An interface, port, outlet, bay or inventory item of a device. | netbox/dcim/models/device_components.py, store:postgres/dcim_interface, store:postgres/dcim_consoleport, store:postgres/dcim_powerport | `[{"at": "netbox/dcim/models/device_components.py:998", "has": "class Interface("}]` |  |  |  |  |  |  |  |
| Cable | entità |  | Database | Database | A physical cable and its terminations. | netbox/dcim/models/cables.py::Cable, netbox/dcim/models/cables.py::CableTermination, store:postgres/dcim_cable, store:postgres/dcim_cabletermination | `[{"at": "netbox/dcim/models/cables.py:96", "has": "class Cable("}]` |  |  |  |  |  |  |  |
| Cable path | entità |  | Database | Database | The calculated path between two endpoints. | netbox/dcim/models/cables.py::CablePath, store:postgres/dcim_cablepath | `[{"at": "netbox/dcim/models/cables.py:846", "has": "class CablePath"}]` |  |  |  |  |  |  |  |
| Power feed | entità |  | Database | Database | A power feed and the panel it comes from. | netbox/dcim/models/power.py, store:postgres/dcim_powerfeed | `[{"at": "netbox/dcim/models/power.py:73", "has": "class PowerFeed"}]` |  |  |  |  |  |  |  |
| Cooling feed | entità |  | Database | Database | A cooling feed and the source it comes from. | netbox/dcim/models/cooling.py, store:postgres/dcim_coolingfeed | `[{"at": "netbox/dcim/models/cooling.py:103", "has": "class CoolingFeed"}]` |  |  |  |  |  |  |  |
| Prefix | entità |  | Database | Database | An IP prefix in a VRF. | netbox/ipam/models/ip.py::Prefix, store:postgres/ipam_prefix | `[{"at": "netbox/ipam/models/ip.py:216", "has": "class Prefix"}]` |  |  |  |  |  |  |  |
| IP range | entità |  | Database | Database | A range of IP addresses. | netbox/ipam/models/ip.py::IPRange, store:postgres/ipam_iprange | `[{"at": "netbox/ipam/models/ip.py:648", "has": "class IPRange"}]` |  |  |  |  |  |  |  |
| IP address | entità |  | Database | Database | An IP address, assigned or free. | netbox/ipam/models/ip.py::IPAddress, store:postgres/ipam_ipaddress | `[{"at": "netbox/ipam/models/ip.py:940", "has": "class IPAddress"}]` |  |  |  |  |  |  |  |
| VRF | entità |  | Database | Database | A virtual routing table and its route targets. | netbox/ipam/models/vrfs.py, store:postgres/ipam_vrf | `[{"at": "netbox/ipam/models/vrfs.py:13", "has": "class VRF"}]` |  |  |  |  |  |  |  |
| VLAN | entità |  | Database | Database | A VLAN and its group. | netbox/ipam/models/vlans.py::VLAN, netbox/ipam/models/vlans.py::VLANGroup, store:postgres/ipam_vlan | `[{"at": "netbox/ipam/models/vlans.py:201", "has": "class VLAN("}]` |  |  |  |  |  |  |  |
| ASN | entità |  | Database | Database | An autonomous system number and its range. | netbox/ipam/models/asns.py, store:postgres/ipam_asn | `[{"at": "netbox/ipam/models/asns.py:123", "has": "class ASN("}]` |  |  |  |  |  |  |  |
| Application service | entità |  | Database | Database | A network service offered by a device, a virtual machine or a FHRP group. | netbox/ipam/models/services.py, store:postgres/ipam_service | `[{"at": "netbox/ipam/models/services.py:157", "has": "class Service("}]` |  |  |  |  |  |  |  |
| Circuit | entità |  | Database | Database | A circuit with its type, group and terminations. | netbox/circuits/models/circuits.py, store:postgres/circuits_circuit | `[{"at": "netbox/circuits/models/circuits.py:48", "has": "class Circuit("}]` |  |  |  |  |  |  |  |
| Provider | entità |  | Database | Database | A carrier, with its accounts and networks. | netbox/circuits/models/providers.py, store:postgres/circuits_provider | `[{"at": "netbox/circuits/models/providers.py:15", "has": "class Provider("}]` |  |  |  |  |  |  |  |
| Virtual circuit | entità |  | Database | Database | A virtual circuit across a provider network. | netbox/circuits/models/virtual_circuits.py, store:postgres/circuits_virtualcircuit | `[{"at": "netbox/circuits/models/virtual_circuits.py:33", "has": "class VirtualCircuit("}]` |  |  |  |  |  |  |  |
| Tenant | entità |  | Database | Database | A customer or department that owns objects. | netbox/tenancy/models/tenants.py, store:postgres/tenancy_tenant | `[{"at": "netbox/tenancy/models/tenants.py:60", "has": "class Tenant("}]` |  |  |  |  |  |  |  |
| Contact | entità |  | Database | Database | A contact and its assignment to objects. | netbox/tenancy/models/contacts.py, store:postgres/tenancy_contact, store:postgres/tenancy_contactassignment | `[{"at": "netbox/tenancy/models/contacts.py:75", "has": "class Contact("}]` |  |  |  |  |  |  |  |
| Cluster | entità |  | Database | Database | A cluster of hosts. | netbox/virtualization/models/clusters.py, store:postgres/virtualization_cluster | `[{"at": "netbox/virtualization/models/clusters.py:47", "has": "class Cluster("}]` |  |  |  |  |  |  |  |
| Virtual machine | entità |  | Database | Database | A virtual machine, its interfaces and its disks. | netbox/virtualization/models/virtualmachines.py, store:postgres/virtualization_virtualmachine | `[{"at": "netbox/virtualization/models/virtualmachines.py:101", "has": "class VirtualMachine("}]` |  |  |  |  |  |  |  |
| Tunnel | entità |  | Database | Database | A VPN tunnel with its terminations and its IKE and IPSec settings. | netbox/vpn/models/tunnels.py, netbox/vpn/models/crypto.py, store:postgres/vpn_tunnel | `[{"at": "netbox/vpn/models/tunnels.py:29", "has": "class Tunnel("}]` |  |  |  |  |  |  |  |
| L2VPN | entità |  | Database | Database | A layer 2 VPN and its terminations. | netbox/vpn/models/l2vpn.py, store:postgres/vpn_l2vpn | `[{"at": "netbox/vpn/models/l2vpn.py:18", "has": "class L2VPN("}]` |  |  |  |  |  |  |  |
| Wireless LAN | entità |  | Database | Database | A wireless network. | netbox/wireless/models.py::WirelessLAN, netbox/wireless/models.py::WirelessLANGroup, store:postgres/wireless_wirelesslan | `[{"at": "netbox/wireless/models.py:78", "has": "class WirelessLAN("}]` |  |  |  |  |  |  |  |
| Wireless link | entità |  | Database | Database | A point-to-point wireless connection between two interfaces. | netbox/wireless/models.py::WirelessLink, store:postgres/wireless_wirelesslink | `[{"at": "netbox/wireless/models.py:132", "has": "class WirelessLink("}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | A user and the groups it belongs to. | netbox/users/models/users.py, store:postgres/users_user, store:postgres/users_group | `[{"at": "netbox/users/models/users.py:113", "has": "class User("}]` |  |  |  |  |  |  |  |
| User preferences | entità |  | Database | Database | The preferences of one user, in JSON. | netbox/users/models/preferences.py, store:postgres/users_userconfig | `[{"at": "netbox/users/models/preferences.py:12", "has": "class UserConfig"}]` |  |  |  |  |  |  |  |
| Object permission | entità |  | Database | Database | The actions granted to users and groups on object types, with constraints. | netbox/users/models/permissions.py, store:postgres/users_objectpermission | `[{"at": "netbox/users/models/permissions.py:17", "has": "class ObjectPermission"}]` |  |  |  |  |  |  |  |
| API token | entità |  | Database | Database | The token of a user; a version 2 token keeps only a digest. | netbox/users/models/tokens.py, netbox/account/models.py, store:postgres/users_token | `[{"at": "netbox/users/models/tokens.py:28", "has": "class Token("}]` |  |  |  |  |  |  |  |
| Owner | entità |  | Database | Database | A set of users and groups responsible for objects. | netbox/users/models/owners.py, store:postgres/users_owner | `[{"at": "netbox/users/models/owners.py:36", "has": "class Owner("}]` |  |  |  |  |  |  |  |
| User session | entità |  | Database | Database | The session of a signed-in browser; on disk instead, when SESSION_FILE_PATH is set. | netbox/netbox/settings.py::SESSION_COOKIE_NAME, store:postgres/django_session | `[{"at": "netbox/netbox/settings.py:219", "has": "SESSION_COOKIE_NAME"}]` |  |  |  |  |  |  |  |
| Data source | entità |  | Database | Database | A remote source of files with its parameters and interval. | netbox/core/models/data.py::DataSource, store:postgres/core_datasource | `[{"at": "netbox/core/models/data.py:35", "has": "class DataSource("}]` |  |  |  |  |  |  |  |
| Data file | entità |  | Database | Database | A copy of a remote file and the objects that follow it. | netbox/core/models/data.py::DataFile, netbox/core/models/data.py::AutoSyncRecord, store:postgres/core_datafile, store:postgres/core_autosyncrecord | `[{"at": "netbox/core/models/data.py:300", "has": "class DataFile"}]` |  |  |  |  |  |  |  |
| Job | entità |  | Database | Database | The record of a background job: status, schedule, log and result. | netbox/core/models/jobs.py, store:postgres/core_job | `[{"at": "netbox/core/models/jobs.py:35", "has": "class Job("}]` |  |  |  |  |  |  |  |
| Object change | entità |  | Database | Database | The record of a change, with the data before and after. | netbox/core/models/change_logging.py, store:postgres/core_objectchange | `[{"at": "netbox/core/models/change_logging.py:20", "has": "class ObjectChange"}]` |  |  |  |  |  |  |  |
| Config revision | entità |  | Database | Database | A revision of the dynamic configuration; one is active. | netbox/core/models/config.py, store:postgres/core_configrevision | `[{"at": "netbox/core/models/config.py:14", "has": "class ConfigRevision"}]` |  |  |  |  |  |  |  |
| Custom field | entità |  | Database | Database | A field added to object types, with its choices. | netbox/extras/models/customfields.py, store:postgres/extras_customfield, store:postgres/extras_customfieldchoiceset | `[{"at": "netbox/extras/models/customfields.py:143", "has": "class CustomField("}]` |  |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A label that can be put on any object. | netbox/extras/models/tags.py, store:postgres/extras_tag | `[{"at": "netbox/extras/models/tags.py:25", "has": "class Tag("}]` |  |  |  |  |  |  |  |
| Event rule | entità |  | Database | Database | The object types, events and conditions that start an action. | netbox/extras/models/models.py::EventRule, store:postgres/extras_eventrule | `[{"at": "netbox/extras/models/models.py:66", "has": "class EventRule("}]` |  |  |  |  |  |  |  |
| Webhook | entità |  | Database | Database | The address, method, headers, body template and secret of an outgoing request. | netbox/extras/models/models.py::Webhook, store:postgres/extras_webhook | `[{"at": "netbox/extras/models/models.py:210", "has": "class Webhook("}]` |  |  |  |  |  |  |  |
| Notification | entità |  | Database | Database | A notice for a user about an object or a job, and the groups that receive notices. | netbox/extras/models/notifications.py::Notification, netbox/extras/models/notifications.py::NotificationGroup, store:postgres/extras_notification | `[{"at": "netbox/extras/models/notifications.py:35", "has": "class Notification"}]` |  |  |  |  |  |  |  |
| Subscription | entità |  | Database | Database | The wish of a user to be told when an object changes. | netbox/extras/models/notifications.py::Subscription, store:postgres/extras_subscription | `[{"at": "netbox/extras/models/notifications.py:192", "has": "class Subscription"}]` |  |  |  |  |  |  |  |
| Script module | entità |  | Database | Database | An uploaded file of scripts and the scripts found in it. | netbox/extras/models/scripts.py, netbox/core/models/files.py, store:postgres/core_managedfile, store:postgres/extras_script | `[{"at": "netbox/extras/models/scripts.py:97", "has": "class ScriptModule"}]` |  |  |  |  |  |  |  |
| Config context | entità |  | Database | Database | JSON data that applies to the devices and virtual machines of a scope. | netbox/extras/models/configs.py::ConfigContext, netbox/extras/models/configs.py::ConfigContextProfile, store:postgres/extras_configcontext | `[{"at": "netbox/extras/models/configs.py:77", "has": "class ConfigContext("}]` |  |  |  |  |  |  |  |
| Config template | entità |  | Database | Database | A Jinja template of a device configuration. | netbox/extras/models/configs.py::ConfigTemplate, store:postgres/extras_configtemplate | `[{"at": "netbox/extras/models/configs.py:429", "has": "class ConfigTemplate("}]` |  |  |  |  |  |  |  |
| Export template | entità |  | Database | Database | A Jinja template for exporting a list. | netbox/extras/models/models.py::ExportTemplate, store:postgres/extras_exporttemplate | `[{"at": "netbox/extras/models/models.py:515", "has": "class ExportTemplate("}]` |  |  |  |  |  |  |  |
| Image attachment | entità |  | Database | Database | An image uploaded to an object. | netbox/extras/models/models.py::ImageAttachment, store:postgres/extras_imageattachment | `[{"at": "netbox/extras/models/models.py:793", "has": "class ImageAttachment"}]` |  |  |  |  |  |  |  |
| Dashboard | entità |  | Database | Database | The layout and the widgets of a user's home page. | netbox/extras/models/dashboard.py, store:postgres/extras_dashboard | `[{"at": "netbox/extras/models/dashboard.py:11", "has": "class Dashboard"}]` |  |  |  |  |  |  |  |
| Saved filter | entità |  | Database | Database | A saved filter or table layout, personal or shared. | netbox/extras/models/models.py::SavedFilter, netbox/extras/models/models.py::TableConfig, store:postgres/extras_savedfilter, store:postgres/extras_tableconfig | `[{"at": "netbox/extras/models/models.py:584", "has": "class SavedFilter("}]` |  |  |  |  |  |  |  |
| Search cache entry | entità |  | Database | Database | The indexed value of one field of one object. | netbox/extras/models/search.py, store:postgres/extras_cachedvalue | `[{"at": "netbox/extras/models/search.py:16", "has": "class CachedValue"}]` |  |  |  |  |  |  |  |
| Command line | funzionalità |  | NetBox | Linux server | The manage.py and netbox commands: setup, upgrade, migrations, search reindex, script runs, webhook test receiver. | netbox/manage.py, netbox/netbox/cli.py, netbox/netbox/__main__.py, netbox/netbox/scaffold.py, netbox/generate_secret_key.py, netbox/core/management, netbox/dcim/management, netbox/extras/management, netbox/ipam/management, netbox/utilities/management, upgrade.sh | `[{"at": "pyproject.toml:58", "has": "netbox.cli:main"}]` |  |  |  |  |  |  |  |
| Documentation | applicazione |  | NetBox | Browser | The documentation site, rendered by Zensical, hosted outside and bundled with the product under /static/docs. | docs, mkdocs.yml, .readthedocs.yaml | `[{"at": "mkdocs.yml:3", "has": "netbox/project-static/docs"}]` |  |  |  |  |  |  |  |
| Build and release | altro |  | NetBox |  | The workflows, the packaging scripts and the automation of the repository. | .github, scripts, pyproject.toml, requirements.txt, requirements_testing.txt, base_requirements.txt, .pre-commit-config.yaml, .tx/config, .claude/skills | `[{"at": ".github/workflows/ci.yml:2", "has": "name: CI"}]` |  |  |  |  |  |  |  |
| Continuous integration | funzionalità |  | Build and release | Github Actions | The checks of every push and pull request: lint, tests, front end, documentation. | .github/workflows/ci.yml, scripts/verify-bundles.sh, scripts/verify-openapi.sh, requirements_testing.txt | `[{"at": ".github/workflows/ci.yml:227", "has": "manage.py test netbox/"}]` |  |  |  |  |  |  |  |
| Package release | funzionalità |  | Build and release | Github Actions | The workflow that builds, verifies and publishes the wheel and the source archive. | .github/workflows/release.yml, scripts/packaging, scripts/verify_dependencies.py, scripts/verify_release_tag.py, scripts/verify_sdist_contents.py, scripts/verify_wheel_contents.py, scripts/verify_wheel_metadata.py, scripts/smoketest_configuration.py, pyproject.toml, netbox/release.yaml | `[{"at": ".github/workflows/release.yml:1", "has": "Build and publish Python package"}]` |  |  |  |  |  |  |  |
| Translation strings update | lavoro a orario |  | Build and release | Github Actions | The nightly job that extracts the source strings and commits them. | .github/workflows/update-translation-strings.yml, .tx/config | `[{"at": ".github/workflows/update-translation-strings.yml:5", "has": "0 5 * * *"}]` |  |  |  |  |  |  |  |
| Code scanning | lavoro a orario |  | Build and release | Github Actions | The CodeQL analysis, on changes and every Thursday. | .github/workflows/codeql.yml, .github/codeql | `[{"at": ".github/workflows/codeql.yml:9", "has": "38 16 * * 4"}]` |  |  |  |  |  |  |  |
| Issue triage | funzionalità |  | Build and release | Github Actions | The comment a model proposes on a new issue, and the rules on labels and milestones. | .github/workflows/claude-issue-triage.yml, .github/scripts/triage_issue.py, .github/workflows/enforce-issue-labels.yml, .github/workflows/enforce-milestone.yml, .github/ISSUE_TEMPLATE | `[{"at": ".github/workflows/claude-issue-triage.yml:1", "has": "Claude Issue Triage"}]` |  |  |  |  |  |  |  |
| Pull request assistant | funzionalità |  | Build and release | Github Actions | The Claude Code run that a maintainer starts with a mention on a pull request. | .github/workflows/claude.yml | `[{"at": ".github/workflows/claude.yml:1", "has": "Claude Code"}]` |  |  |  |  |  |  |  |
| Contributor vouching | funzionalità |  | Build and release | Github Actions | The check that the author of a pull request is in the list of vouched people. | .github/workflows/vouch-check-pr.yml, .github/workflows/vouch-manage-by-discussion.yml, .github/VOUCHED.td, .github/vouch-pr-unvouched-message | `[{"at": ".github/workflows/vouch-check-pr.yml:2", "has": "Vouch - Check PR"}]` |  |  |  |  |  |  |  |
| Stale issue closing | lavoro a orario |  | Build and release | Github Actions | The daily jobs that close stale or incomplete issues and lock old threads. | .github/workflows/close-stale-issues.yml, .github/workflows/close-incomplete-issues.yml, .github/workflows/lock-threads.yml | `[{"at": ".github/workflows/close-stale-issues.yml:6", "has": "0 4 * * *"}]` |  |  |  |  |  |  |  |
| Database scripts | funzionalità |  | Build and release |  | The shell scripts that save, load and recreate a development database. | scripts/save_database.sh, scripts/load_database.sh, scripts/drop_database.sh | `[{"at": "scripts/save_database.sh:11", "has": "pg_dump"}]` |  |  |  |  |  |  |  |

## 4. Flows

### Sign-in with username and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Network engineer, Log In, Authentication and permissions, User, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Sign In button |

**Effects**

| node | what |
| --- | --- |
| User | user recognized |
| User session | session opened and redirect to the requested page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Log In | the username and the password | attiva | netbox/templates/login.html:42 | {% url 'login' %} |
| 2 | Log In | Authentication and permissions | the credentials to check | chiama | netbox/account/views.py:113 | AuthenticationForm(request, data=request.POST) |
| 3 | User | Authentication and permissions | the user and its password hash | legge | netbox/netbox/authentication/__init__.py:166 | ModelBackend |
| 4 | Log In | User session | the session of the user | scrive | netbox/account/views.py:119 | auth_login(request, form.get_user()) |

### Sign-in with single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Network engineer, Log In, Identity provider, Authentication and permissions, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | button of a single sign-on backend |

**Effects**

| node | what |
| --- | --- |
| User | user created or found, with default groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Log In | the chosen provider | attiva | netbox/templates/login.html:94 | sso-login-form |
| 2 | Log In | Identity provider | the login request with the return address | chiama | netbox/account/views.py:214 | social_auth_begin(request, backend) |
| 3 | Identity provider | Authentication and permissions | the identity, on the return route | chiama | netbox/netbox/urls.py:24 | social_django.urls |
| 4 | Authentication and permissions | User | the new user and its default groups | scrive | netbox/netbox/authentication/__init__.py:401 | user.groups.add |

### Sign-in with a trusted proxy header

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authentication and permissions, User, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication and permissions | any request that carries the remote user header, when remote authentication is enabled |

**Effects**

| node | what |
| --- | --- |
| User | user created or updated |
| User session | session opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication and permissions | User | the user named by the header | scrive | netbox/netbox/authentication/__init__.py:229 | get_or_create |
| 2 | Authentication and permissions | User session | the session of the user | scrive | netbox/netbox/middleware.py:219 | auth.login(request, user) |

### Sign-in with the LDAP directory

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Network engineer, Log In, Authentication and permissions, Instance configuration files, LDAP directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Sign In button, when the LDAP backend is configured |

**Effects**

| node | what |
| --- | --- |
| Instance configuration files | settings read |
| LDAP directory | user checked by the directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Log In | the username and the password | attiva | netbox/templates/login.html:42 | {% url 'login' %} |
| 2 | Log In | Authentication and permissions | the credentials to check | chiama | netbox/account/views.py:113 | AuthenticationForm(request, data=request.POST) |
| 3 | Instance configuration files | Authentication and permissions | the directory's address and bind settings | legge | netbox/netbox/authentication/__init__.py:348 | load_ldap_config( |
| 4 | Authentication and permissions | LDAP directory | the credentials and the group search | chiama | netbox/netbox/authentication/__init__.py:360 | NBLDAPBackend() |

### API token creation from the account page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Network engineer, User account, API token, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Add a token |

**Effects**

| node | what |
| --- | --- |
| API token | token stored |
| User session | plain token shown on the next page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | User account | the token's options | attiva | netbox/account/urls.py:18 | UserTokenEditView |
| 2 | User account | API token | the token, as a digest | scrive | netbox/users/forms/model_forms.py:158 | def save |
| 3 | User account | User session | the plain token, to show it once | scrive | netbox/users/forms/model_forms.py:167 | request.session[ |

### API token provisioning with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client, Users API, Authentication and permissions, User, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /api/users/tokens/provision/ |

**Effects**

| node | what |
| --- | --- |
| User | user recognized |
| API token | token stored |
| API client | plain token received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Users API | the username and the password | chiama | netbox/users/api/urls.py:20 | tokens/provision/ |
| 2 | Users API | Authentication and permissions | the credentials to check | chiama | netbox/users/api/serializers_/tokens.py:110 | authenticate(request= |
| 3 | User | Authentication and permissions | the user and its password hash | legge | netbox/netbox/authentication/__init__.py:166 | ModelBackend |
| 4 | Users API | API token | the new token | scrive | netbox/users/api/views.py:81 | serializer.save() |
| 5 | Users API | API client | the plain token | trasferisce | netbox/users/api/views.py:75 | HTTP_201_CREATED |

### API request authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | API client, REST API, Authentication and permissions, API token, LDAP directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | any request under /api/ with an Authorization header |

**Effects**

| node | what |
| --- | --- |
| API token | token checked and time of use recorded |
| LDAP directory | user data read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | REST API | a request with a token | chiama | netbox/netbox/urls.py:45 | api/ |
| 2 | REST API | Authentication and permissions | the authorization header | chiama | netbox/netbox/settings.py:799 | DEFAULT_AUTHENTICATION_CLASSES |
| 3 | API token | Authentication and permissions | the token with that key | legge | netbox/netbox/api/authentication.py:66 | qs.get(version=version, key=key) |
| 4 | Authentication and permissions | API token | the time of last use | scrive | netbox/netbox/api/authentication.py:102 | last_used=timezone.now() |
| 5 | Authentication and permissions | LDAP directory | the user's groups, when LDAP is active | chiama | netbox/netbox/api/authentication.py:118 | populate_user( |

### Object permission check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Object pages, Authentication and permissions, Object permission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Object pages | any object page |

**Effects**

| node | what |
| --- | --- |
| Object permission | the objects the user may see or change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Object pages | Authentication and permissions | the required permission | chiama | netbox/utilities/views.py:125 | def has_permission |
| 2 | Object permission | Authentication and permissions | the permissions of the user and its groups, with constraints | legge | netbox/netbox/authentication/__init__.py:101 | ObjectPermission.objects.filter( |

### Password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Network engineer, User account, User, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Save on the password page |

**Effects**

| node | what |
| --- | --- |
| User | password changed |
| User session | session kept valid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | User account | the old and the new password | attiva | netbox/account/urls.py:16 | ChangePasswordView |
| 2 | User account | User | the new password hash | scrive | netbox/account/views.py:311 | form.save() |
| 3 | User account | User session | the new session hash | scrive | netbox/account/views.py:312 | update_session_auth_hash |

### Preferences change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Network engineer, User account, User preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Save on the preferences page |

**Effects**

| node | what |
| --- | --- |
| User preferences | preferences saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | User account | the preferences | attiva | netbox/account/urls.py:15 | UserConfigView |
| 2 | User account | User preferences | the preferences | scrive | netbox/account/views.py:268 | form.save() |

### Table columns choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Network engineer, Front-end bundle, Users API, User preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Save in the table configuration dialog |

**Effects**

| node | what |
| --- | --- |
| User preferences | columns saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Front-end bundle | the chosen columns | attiva | netbox/project-static/src/tableConfig.ts:41 | apiPatch<APIUserConfig> |
| 2 | Front-end bundle | Users API | the table settings | chiama | netbox/project-static/src/tableConfig.ts:41 | apiPatch<APIUserConfig> |
| 3 | Users API | User preferences | the merged preferences | scrive | netbox/users/api/views.py:140 | userconfig.save() |

### Preferences of a new user

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | User, User preferences |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User | a user is created |

**Effects**

| node | what |
| --- | --- |
| User preferences | preferences created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | User preferences | the default preferences | scrive | netbox/users/signals.py:64 | DEFAULT_USER_PREFERENCES |

### Notification display

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Network engineer, User account, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | bell in the top bar |

**Effects**

| node | what |
| --- | --- |
| Notification | unread notifications shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | User account | the opening of the bell menu | attiva | netbox/templates/inc/user_menu.html:15 | extras:notifications |
| 2 | Notification | User account | the unread notifications | legge | netbox/extras/views.py:638 | notifications.unread() |

### Object creation or change in a form

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Object pages, Database, Change logging and event queue, Object change, Event rules engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Create or Save on an object form |

**Effects**

| node | what |
| --- | --- |
| Database | object saved |
| Object change | change recorded |
| Event rules engine | event handed over |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Object pages | the fields of the object | attiva | netbox/netbox/views/generic/object_views.py:275 | def post |
| 2 | Object pages | Database | the object | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |
| 3 | Object pages | Change logging and event queue | the saved object, through the save signal | attiva | netbox/core/signals.py:106 | @receiver((post_save, m2m_changed)) |
| 4 | Change logging and event queue | Object change | the data before and after | scrive | netbox/core/signals.py:167 | objectchange.save() |
| 5 | Change logging and event queue | Event rules engine | the events of the request | chiama | netbox/netbox/context_managers.py:28 | flush_events(events) |

### Object deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Object pages, Database, Change logging and event queue, Object change |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Delete on the confirmation page |

**Effects**

| node | what |
| --- | --- |
| Database | object removed |
| Object change | deletion recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Object pages | the confirmation | attiva | netbox/netbox/views/generic/object_views.py:473 | def post |
| 2 | Object pages | Database | the removal of the object | scrive | netbox/netbox/views/generic/object_views.py:497 | obj.delete() |
| 3 | Object pages | Change logging and event queue | the object about to be deleted, through the delete signal | attiva | netbox/core/signals.py:190 | @receiver(pre_delete) |
| 4 | Change logging and event queue | Object change | the data before the deletion | scrive | netbox/core/signals.py:230 | objectchange.save() |

### Bulk import in the background

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Network engineer, Object pages, Task queues, Background request, Database, Job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Submit on an import page with the background option |

**Effects**

| node | what |
| --- | --- |
| Database | objects created or updated |
| Job | outcome recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Object pages | the records in CSV, JSON or YAML | attiva | netbox/netbox/views/generic/bulk_views.py:736 | def post |
| 2 | Object pages | Task queues | a copy of the request | scrive | netbox/netbox/views/generic/bulk_views.py:753 | process_request_as_job( |
| 3 | Task queues | Background request | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 4 | Background request | Object pages | the request, replayed | chiama | netbox/netbox/jobs.py:294 | view(request) |
| 5 | Object pages | Database | the imported objects | scrive | netbox/netbox/views/generic/bulk_views.py:760 | create_and_update_objects( |
| 6 | Background request | Job | the outcome | scrive | netbox/netbox/jobs.py:161 | job.terminate( |

### Object write over the REST API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, REST API, Database, Change logging and event queue, Object change |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST, PUT or PATCH on a resource of the API |

**Effects**

| node | what |
| --- | --- |
| Database | object saved |
| Object change | change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | REST API | the object in JSON | chiama | netbox/netbox/api/viewsets/__init__.py:322 | def create |
| 2 | REST API | Database | the validated object | scrive | netbox/netbox/api/viewsets/__init__.py:361 | serializer.save() |
| 3 | REST API | Change logging and event queue | the saved object, through the save signal | attiva | netbox/core/signals.py:106 | @receiver((post_save, m2m_changed)) |
| 4 | Change logging and event queue | Object change | the data before and after | scrive | netbox/core/signals.py:167 | objectchange.save() |

### Bulk write over the REST API in the background

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | API client, REST API, Task queues, Background request, Database, Job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST of a list with ?background=true |

**Effects**

| node | what |
| --- | --- |
| Database | objects saved |
| Job | result kept for the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | REST API | a list of objects with the background flag | chiama | netbox/netbox/api/viewsets/__init__.py:325 | _handle_background_request( |
| 2 | REST API | Task queues | the action and its payload | scrive | netbox/netbox/api/viewsets/mixins.py:385 | AsyncAPIJob.enqueue( |
| 3 | Task queues | Background request | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 4 | Background request | REST API | the action, replayed for the same user | chiama | netbox/netbox/jobs.py:421 | getattr(viewset, action) |
| 5 | REST API | Database | the objects | scrive | netbox/netbox/api/viewsets/mixins.py:481 | def perform_bulk_create |
| 6 | Background request | Job | the status code and the response | scrive | netbox/netbox/jobs.py:431 | self.job.data |

### Global search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Search, Search index, Search cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | search box |

**Effects**

| node | what |
| --- | --- |
| Search cache entry | results listed by relevance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Search | the words to find | attiva | netbox/templates/base/layout.html:83 | {% url 'search' %} |
| 2 | Search | Search index | the words, the object types and the kind of match | chiama | netbox/netbox/views/misc.py:101 | search_backend.search( |
| 3 | Search cache entry | Search index | the matching values the user may see | legge | netbox/netbox/search/backends.py:195 | CachedValue.objects.filter( |

### Search index refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Database, Search index, Task queues, Search index update, Search cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Database | a searchable object is saved or deleted |

**Effects**

| node | what |
| --- | --- |
| Search cache entry | index entries replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Search index | the saved object | attiva | netbox/netbox/search/signals.py:16 | @receiver(post_save) |
| 2 | Search index | Task queues | the object to index again, in a shared buffer and a delayed job | scrive | netbox/netbox/search/deferred.py:239 | SearchCacheJob.enqueue( |
| 3 | Task queues | Search index update | the delayed job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 4 | Search index update | Search cache entry | the values of the fields | scrive | netbox/netbox/search/jobs.py:46 | deferred.drain_and_apply( |

### Recovery of stranded search updates

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Search index safety net, Task queues, Search cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Search index safety net | every five minutes |

**Effects**

| node | what |
| --- | --- |
| Task queues | batches claimed |
| Search cache entry | index entries replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Task queues | Search index safety net | the batches never applied | legge | netbox/netbox/search/deferred.py:383 | scan_iter( |
| 2 | Search index safety net | Search cache entry | the values of the fields | scrive | netbox/netbox/search/deferred.py:402 | _apply_staging( |

### Next available address allocation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, IPAM API, Prefix, IP address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /api/ipam/prefixes/<int:pk>/available-ips/ |

**Effects**

| node | what |
| --- | --- |
| Prefix | free addresses found |
| IP address | addresses created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | IPAM API | the request for addresses of a prefix | chiama | netbox/ipam/api/urls.py:47 | available-ips/ |
| 2 | Prefix | IPAM API | the prefix and its free addresses | legge | netbox/ipam/api/views.py:454 | class PrefixAvailableIPAddressesView |
| 3 | IPAM API | IP address | the allocated addresses | scrive | netbox/ipam/api/views.py:308 | serializer.save() |

### Cable connection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Connections, Cable, Cable path tracing, Cable path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Connect or Save on the cable form |

**Effects**

| node | what |
| --- | --- |
| Cable path | path calculated and endpoints connected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Connections | the two ends of the cable | attiva | netbox/dcim/views.py:5050 | class CableEditView |
| 2 | Connections | Cable | the cable and its terminations | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |
| 3 | Cable | Cable path tracing | the saved cable, through a signal | attiva | netbox/dcim/models/cables.py:417 | trace_paths.send( |
| 4 | Cable path tracing | Cable path | the path between the endpoints | scrive | netbox/dcim/signals.py:289 | create_cablepaths( |

### Cable status change from a list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Front-end bundle, DCIM API, Cable, Cable path tracing, Cable path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Mark planned or Mark installed |

**Effects**

| node | what |
| --- | --- |
| Cable path | path marked active or not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Front-end bundle | the new status | attiva | netbox/project-static/src/buttons/connectionToggle.ts:31 | button.mark-planned |
| 2 | Front-end bundle | DCIM API | the status of the cable | chiama | netbox/project-static/src/buttons/connectionToggle.ts:16 | apiPatch(url, { status }) |
| 3 | DCIM API | Cable | the status | scrive | netbox/netbox/api/viewsets/__init__.py:416 | serializer.save() |
| 4 | Cable | Cable path tracing | the saved cable, through a signal | attiva | netbox/dcim/models/cables.py:417 | trace_paths.send( |
| 5 | Cable path tracing | Cable path | whether the path is active | scrive | netbox/dcim/signals.py:296 | is_active=False |

### Cable trace drawing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Connections, DCIM API, Cable path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Trace on an endpoint |

**Effects**

| node | what |
| --- | --- |
| Cable path | path read |
| Connections | drawing shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Connections | the endpoint to trace | attiva | netbox/dcim/views.py:175 | class PathTraceView |
| 2 | Connections | DCIM API | the address of the drawing | chiama | netbox/dcim/views.py:222 | -trace |
| 3 | Cable path | DCIM API | the segments of the path | legge | netbox/dcim/api/views.py:83 | obj.trace() |
| 4 | DCIM API | Connections | the drawing in SVG | trasferisce | netbox/dcim/api/views.py:80 | image/svg+xml |

### Rack elevation drawing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Racks, DCIM API, Rack |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | a rack's page |

**Effects**

| node | what |
| --- | --- |
| Rack | units read |
| Racks | elevation shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Racks | the rack to show | attiva | netbox/dcim/views.py:1127 | class RackView |
| 2 | Racks | DCIM API | the face of the rack | chiama | netbox/templates/dcim/inc/rack_elevation.html:4 | dcim-api:rack-elevation |
| 3 | Rack | DCIM API | the units and the devices in them | legge | netbox/dcim/api/views.py:244 | rack.get_elevation_svg( |
| 4 | DCIM API | Racks | the drawing in SVG | trasferisce | netbox/dcim/api/views.py:254 | image/svg+xml |

### Device configuration rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Provisioning, Config context, Config template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Render Config tab |

**Effects**

| node | what |
| --- | --- |
| Config context | context read |
| Config template | configuration shown or downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Provisioning | the device or the virtual machine | attiva | netbox/dcim/views.py:3267 | class DeviceRenderConfigView |
| 2 | Config context | Provisioning | the merged context | legge | netbox/extras/views.py:1309 | get_config_context() |
| 3 | Config template | Provisioning | the template, rendered with the context | legge | netbox/extras/views.py:1327 | config_template.render( |

### Device configuration rendering over the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API client, DCIM API, Config template, Config context |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /api/dcim/devices/<int:pk>/render-config/ |

**Effects**

| node | what |
| --- | --- |
| Config template | template read |
| Config context | context read |
| API client | configuration received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | DCIM API | the device and extra data | chiama | netbox/extras/api/mixins.py:115 | render-config |
| 2 | Config template | DCIM API | the template of the device | legge | netbox/extras/api/mixins.py:137 | get_config_template() |
| 3 | Config context | DCIM API | the merged context | legge | netbox/extras/api/mixins.py:144 | get_config_context() |
| 4 | DCIM API | API client | the rendered configuration | trasferisce | netbox/extras/api/mixins.py:148 | render_configtemplate( |

### Config context cache refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Config context, Config context cache, Device, Task queues, Config context rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Config context | a config context, or something in its scope, changes |

**Effects**

| node | what |
| --- | --- |
| Device | rendered context up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config context | Config context cache | the changed context | attiva | netbox/extras/signals.py:148 | sender=ConfigContext |
| 2 | Config context cache | Device | the cleared rendered context | scrive | netbox/extras/cache.py:53 | _config_context_data=None |
| 3 | Config context cache | Task queues | one sweep of the cleared objects | scrive | netbox/extras/cache.py:73 | RenderConfigContextJob.enqueue_once( |
| 4 | Task queues | Config context rendering | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 5 | Config context rendering | Device | the rendered context | scrive | netbox/extras/jobs.py:122 | Model.objects.filter( |

### GraphQL query

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, GraphiQL, GraphQL API, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Execute in GraphiQL |

**Effects**

| node | what |
| --- | --- |
| Database | result shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | GraphiQL | the query | attiva | netbox/templates/graphql/graphiql.html:58 | id="graphiql" |
| 2 | GraphiQL | GraphQL API | the query | chiama | netbox/templates/graphql/graphiql.html:125 | GraphiQL.createFetcher |
| 3 | Database | GraphQL API | the objects asked for | legge | netbox/dcim/graphql/schema.py:27 | strawberry_django.field() |

### GraphQL query of a client

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API client, GraphQL API, Authentication and permissions, API token, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | POST /graphql/ |

**Effects**

| node | what |
| --- | --- |
| API token | token checked |
| Database | result returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | GraphQL API | the query and a token | chiama | netbox/netbox/urls.py:71 | NetBoxGraphQLView |
| 2 | GraphQL API | Authentication and permissions | the token | chiama | netbox/netbox/graphql/views.py:31 | authenticator.authenticate(request) |
| 3 | API token | Authentication and permissions | the token with that key | legge | netbox/netbox/api/authentication.py:66 | qs.get(version=version, key=key) |
| 4 | Database | GraphQL API | the objects asked for | legge | netbox/dcim/graphql/schema.py:27 | strawberry_django.field() |

### List export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Object pages, Export template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Export menu of a list |

**Effects**

| node | what |
| --- | --- |
| Export template | file downloaded; CSV or YAML without a template |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Object pages | the export choice | attiva | netbox/netbox/views/generic/bulk_views.py:210 | 'export' in request.GET |
| 2 | Export template | Object pages | the template, rendered on the list | legge | netbox/netbox/views/generic/bulk_views.py:226 | self.export_template(template, request) |

### Image upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Customization, Image attachment, Media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Attach an image |

**Effects**

| node | what |
| --- | --- |
| Media folder | file stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Customization | the image | attiva | netbox/extras/views.py:1372 | class ImageAttachmentEditView |
| 2 | Customization | Image attachment | the attachment of the object | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |
| 3 | Image attachment | Media folder | the file | scrive | netbox/extras/models/models.py:807 | upload_to=image_upload |

### Media file download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Media files page, Image attachment, Media folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET /media/<path:path> |

**Effects**

| node | what |
| --- | --- |
| Image attachment | permission checked |
| Media folder | file sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Media files page | the path of the file | chiama | netbox/netbox/urls.py:74 | media/<path:path> |
| 2 | Image attachment | Media files page | whether the user may see it | legge | netbox/netbox/views/misc.py:153 | ImageAttachment.objects.restrict( |
| 3 | Media folder | Media files page | the file | legge | netbox/netbox/views/misc.py:161 | document_root=settings.MEDIA_ROOT |

### Dashboard layout saving

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Network engineer, Home, Extras API, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Save Layout |

**Effects**

| node | what |
| --- | --- |
| Dashboard | layout saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Home | the new layout | attiva | netbox/templates/home.html:62 | save_dashboard |
| 2 | Home | Extras API | the layout of the grid | chiama | netbox/project-static/src/dashboard.ts:26 | apiPatch |
| 3 | Extras API | Dashboard | the layout | scrive | netbox/extras/api/views.py:465 | class DashboardView |

### Dashboard widget addition

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Network engineer, Home, Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Add Widget |

**Effects**

| node | what |
| --- | --- |
| Dashboard | widget added |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Home | the widget and its settings | attiva | netbox/templates/home.html:54 | extras:dashboardwidget_add |
| 2 | Home | Dashboard | the widget | scrive | netbox/extras/views.py:1559 | request.user.dashboard.save() |

### RSS feed display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Home, Application cache, RSS feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | GET / with an RSS widget |

**Effects**

| node | what |
| --- | --- |
| RSS feed | entries fetched and shown |
| Application cache | entries kept for the cache time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Home | the request of the home page | chiama | netbox/netbox/urls.py:17 | HomeView |
| 2 | Home | RSS feed | the address of the feed | chiama | netbox/extras/dashboard/widgets.py:381 | requests.get( |
| 3 | Home | Application cache | the cleaned entries | scrive | netbox/extras/dashboard/widgets.py:402 | cache.set(self.cache_key |

### Data source synchronization on request

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Network engineer, Data sources, API client, Core API, Task queues, Data source synchronization, Data source backends, Git repository, AWS S3, Temporary download folder, Data file, Search cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Sync on a data source |
| rotta | API client | POST /api/core/data-sources/<int:pk>/sync/ |

**Effects**

| node | what |
| --- | --- |
| Data file | files up to date |
| Search cache entry | files indexed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Data sources | the source to synchronize | attiva | netbox/core/views.py:122 | class DataSourceSyncView |
| 2 | Data sources | Task queues | the source | scrive | netbox/core/views.py:136 | SyncDataSourceJob.enqueue( |
| 3 | API client | Core API | the source to synchronize | chiama | netbox/core/api/views.py:50 | def sync |
| 4 | Core API | Task queues | the source | scrive | netbox/core/api/views.py:61 | SyncDataSourceJob.enqueue( |
| 5 | Task queues | Data source synchronization | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 6 | Data source synchronization | Data source backends | the source | chiama | netbox/core/jobs.py:47 | datasource.sync() |
| 7 | Data source backends | Git repository | a shallow clone request | chiama | netbox/core/data_backends.py:133 | porcelain.clone( |
| 8 | Data source backends | AWS S3 | the request of the objects | chiama | netbox/core/data_backends.py:178 | boto3.resource( |
| 9 | Git repository | Temporary download folder | the files of the branch | trasferisce | netbox/core/data_backends.py:133 | local_path.name |
| 10 | AWS S3 | Temporary download folder | the objects under the path | trasferisce | netbox/core/data_backends.py:194 | bucket.download_file( |
| 11 | Temporary download folder | Data source backends | the downloaded files | legge | netbox/core/models/data.py:243 | self._walk(local_path) |
| 12 | Data source backends | Data file | the new, changed and deleted files | scrive | netbox/core/models/data.py:252 | bulk_create(new_datafiles |
| 13 | Data source synchronization | Search cache entry | the files to find | scrive | netbox/core/jobs.py:51 | search_backend.cache( |

### Data source synchronization at an interval

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Data source, Task queues, Data source synchronization, Data source backends, Data file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Data source | a source with an interval is saved |
| orario | Data source synchronization | the interval of the source, in minutes |

**Effects**

| node | what |
| --- | --- |
| Data file | files up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data source | Task queues | the source and its interval | attiva | netbox/core/signals.py:319 | SyncDataSourceJob.enqueue_once( |
| 2 | Task queues | Data source synchronization | the scheduled job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 3 | Data source synchronization | Task queues | the next run | scrive | netbox/netbox/jobs.py:194 | cls.enqueue( |
| 4 | Data source synchronization | Data source backends | the source | chiama | netbox/core/jobs.py:47 | datasource.sync() |
| 5 | Data source backends | Data file | the new, changed and deleted files | scrive | netbox/core/models/data.py:252 | bulk_create(new_datafiles |

### Update of the objects that follow a data file

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Data source synchronization, Data file, Config template, Script module, Scripts folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Data source synchronization | the end of a synchronization (post_sync signal) |

**Effects**

| node | what |
| --- | --- |
| Config template | template updated |
| Scripts folder | script file replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data file | Data source synchronization | the objects that follow the files of the source | legge | netbox/core/signals.py:345 | AutoSyncRecord.objects.filter( |
| 2 | Data file | Config template | the template code | trasferisce | netbox/extras/models/configs.py:469 | def sync_data |
| 3 | Data file | Script module | the script module | trasferisce | netbox/core/models/files.py:84 | def sync_data |
| 4 | Script module | Scripts folder | the file | scrive | netbox/core/models/files.py:90 | storage.open( |

### Webhook sending

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Change logging and event queue, Event rules engine, Event rule, Task queues, Webhook delivery, Webhook, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Change logging and event queue | an object is created, changed or deleted |

**Effects**

| node | what |
| --- | --- |
| Event rule | rules matched |
| Webhook | webhook read |
| Webhook receiver | change received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Change logging and event queue | Event rules engine | the events of the request | chiama | netbox/netbox/context_managers.py:28 | flush_events(events) |
| 2 | Event rule | Event rules engine | the enabled rules of the object type | legge | netbox/extras/events.py:272 | EventRule.objects.filter( |
| 3 | Event rules engine | Task queues | the rule, the event and the data | scrive | netbox/extras/event_rules.py:56 | extras.webhooks.send_webhook |
| 4 | Task queues | Webhook delivery | the queued task | attiva | netbox/extras/webhooks.py:47 | @job('default') |
| 5 | Webhook | Webhook delivery | the address, the headers and the body template | legge | netbox/extras/webhooks.py:54 | event_rule.action_object |
| 6 | Webhook delivery | Webhook receiver | the signed request | chiama | netbox/extras/webhooks.py:139 | session.send( |

### Script run by an event rule

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Change logging and event queue, Event rules engine, Event rule, Task queues, Script execution, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Change logging and event queue | an object is created, changed or deleted |

**Effects**

| node | what |
| --- | --- |
| Event rule | rules matched |
| Database | changes of the script |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Change logging and event queue | Event rules engine | the events of the request | chiama | netbox/netbox/context_managers.py:28 | flush_events(events) |
| 2 | Event rule | Event rules engine | the enabled rules of the object type | legge | netbox/extras/events.py:272 | EventRule.objects.filter( |
| 3 | Event rules engine | Task queues | the script and the data | scrive | netbox/extras/event_rules.py:95 | ScriptJob.enqueue( |
| 4 | Task queues | Script execution | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 5 | Script execution | Database | what the script changes | scrive | netbox/extras/jobs.py:324 | script.run(data, commit) |

### Notification of a group by an event rule

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Change logging and event queue, Event rules engine, Event rule, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Change logging and event queue | an object is created, changed or deleted |

**Effects**

| node | what |
| --- | --- |
| Event rule | rules matched |
| Notification | notices created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Change logging and event queue | Event rules engine | the events of the request | chiama | netbox/netbox/context_managers.py:28 | flush_events(events) |
| 2 | Event rule | Event rules engine | the enabled rules of the object type | legge | netbox/extras/events.py:272 | EventRule.objects.filter( |
| 3 | Event rules engine | Notification | one notice for each member of the group | scrive | netbox/extras/event_rules.py:117 | action_object.notify( |

### Notification of subscribers

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Subscription notifier, Subscription, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Subscription notifier | an object is changed or deleted |

**Effects**

| node | what |
| --- | --- |
| Subscription | subscribers found |
| Notification | notices created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Subscription | Subscription notifier | the users subscribed to the object | legge | netbox/extras/signals.py:497 | Subscription.objects.filter( |
| 2 | Subscription notifier | Notification | one notice for each of them | scrive | netbox/extras/signals.py:512 | Notification.objects.bulk_create( |

### Script upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Network engineer, Scripts, Script module, Scripts folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Add a script |

**Effects**

| node | what |
| --- | --- |
| Scripts folder | file stored |
| Script module | module registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Scripts | the Python file | attiva | netbox/extras/views.py:1649 | class ScriptModuleCreateView |
| 2 | Scripts | Scripts folder | the validated file | scrive | netbox/extras/forms/scripts.py:113 | storage.save(filename, data) |
| 3 | Scripts | Script module | the module | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |

### Script run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Network engineer, Scripts, API client, Extras API, Task queues, Script execution, Script module, Script framework, Scripts folder, Database, Job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Run Script |
| rotta | API client | POST /api/extras/scripts/<int:pk>/ |

**Effects**

| node | what |
| --- | --- |
| Script module | script found |
| Scripts folder | code loaded |
| Database | changes of the script |
| Job | log and output shown on the result page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Scripts | the form of the script, with an optional time and interval | attiva | netbox/extras/views.py:1739 | def post |
| 2 | Scripts | Task queues | the script and its data | scrive | netbox/extras/views.py:1760 | ScriptJob.enqueue( |
| 3 | API client | Extras API | the data of the script | chiama | netbox/extras/api/routers.py:26 | 'post': 'run' |
| 4 | Extras API | Task queues | the script and its data | scrive | netbox/extras/api/views.py:439 | ScriptJob.enqueue( |
| 5 | Task queues | Script execution | the queued or scheduled job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 6 | Script module | Script execution | the script | legge | netbox/extras/jobs.py:378 | ScriptModel.objects.get( |
| 7 | Script execution | Script framework | the class to run | chiama | netbox/extras/jobs.py:380 | script_model.python_class() |
| 8 | Scripts folder | Script framework | the code of the module | legge | netbox/extras/models/mixins.py:41 | storages["scripts"].open( |
| 9 | Script execution | Database | what the script changes, when committed | scrive | netbox/extras/jobs.py:324 | script.run(data, commit) |
| 10 | Script execution | Job | the log and the output | scrive | netbox/extras/jobs.py:366 | script.get_job_data() |

### Custom field provisioning

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Administrator, Customization, Custom field, Task queues, Custom field data update, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | Create a custom field |

**Effects**

| node | what |
| --- | --- |
| Database | field filled and made active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Customization | the field, its types and its default | attiva | netbox/extras/views.py:106 | class CustomFieldEditView |
| 2 | Customization | Custom field | the field | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |
| 3 | Custom field | Task queues | the object types to fill | scrive | netbox/extras/models/customfields.py:541 | CustomFieldProvisioningJob.enqueue_for( |
| 4 | Task queues | Custom field data update | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 5 | Custom field data update | Database | the default value on every object | scrive | netbox/extras/jobs.py:166 | populate_initial_data( |

### Custom field purge

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Custom field, Task queues, Custom field data update, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Custom field | a custom field is deleted |

**Effects**

| node | what |
| --- | --- |
| Database | values and field removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Custom field | Task queues | the deleted field | scrive | netbox/extras/models/customfields.py:722 | CustomFieldPurgeJob.enqueue_for( |
| 2 | Task queues | Custom field data update | the queued job | attiva | netbox/netbox/jobs.py:128 | cls(job).run( |
| 3 | Custom field data update | Database | the removal of the field's values | scrive | netbox/extras/jobs.py:201 | remove_stale_data( |

### Plugin catalog display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System administration, Plugin framework, NetBox plugin catalog, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | Plugins in the menu |

**Effects**

| node | what |
| --- | --- |
| NetBox plugin catalog | plugins listed beside the installed ones |
| Application cache | catalog kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System administration | the opening of the plugins page | attiva | netbox/core/urls.py:55 | PluginListView |
| 2 | System administration | Plugin framework | the request of the catalog | chiama | netbox/core/views.py:860 | get_catalog_plugins() |
| 3 | Plugin framework | NetBox plugin catalog | the request of one page | chiama | netbox/core/plugins.py:143 | session.get( |
| 4 | Plugin framework | Application cache | the catalog, for an hour | scrive | netbox/core/plugins.py:237 | CACHE_KEY_CATALOG_FEED |

### Copilot loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Web interface, User preferences, NetBox Copilot |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | any page, for a signed-in user |

**Effects**

| node | what |
| --- | --- |
| User preferences | preference read |
| NetBox Copilot | assistant loaded in the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Web interface | the request of a page | chiama | netbox/netbox/urls.py:17 | HomeView |
| 2 | User preferences | Web interface | whether the user enabled it | legge | netbox/netbox/context_processors.py:34 | ui.copilot_enabled |
| 3 | Web interface | NetBox Copilot | the address of the loader script | usa | netbox/templates/base/base.html:73 | NETBOX_COPILOT_URL |

### Map of an address

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Network engineer, Web interface, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network engineer | Map button of an address |

**Effects**

| node | what |
| --- | --- |
| Google Maps | map opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Network engineer | Web interface | the address or coordinates of an object | attiva | netbox/netbox/ui/attrs.py:490 | MAPS_URL |
| 2 | Web interface | Google Maps | the address in a link | usa | netbox/netbox/ui/attrs.py:51 | MAPS_URL |

### Configuration change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System administration, Config revision, Dynamic configuration, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | Save a configuration revision |

**Effects**

| node | what |
| --- | --- |
| Application cache | parameters in force |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System administration | the parameters | attiva | netbox/core/views.py:467 | class ConfigRevisionEditView |
| 2 | System administration | Config revision | a new revision | scrive | netbox/netbox/views/generic/object_views.py:305 | form.save() |
| 3 | Config revision | Dynamic configuration | the saved revision, through the save signal | attiva | netbox/core/signals.py:393 | sender=ConfigRevision |
| 4 | Dynamic configuration | Application cache | the parameters in force | scrive | netbox/core/models/config.py:77 | cache.set('config' |

### Configuration restore

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System administration, Config revision, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | Restore on a revision |

**Effects**

| node | what |
| --- | --- |
| Config revision | revision active |
| Application cache | parameters in force |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System administration | the revision to restore | attiva | netbox/core/views.py:485 | class ConfigRevisionRestoreView |
| 2 | System administration | Config revision | the active mark | scrive | netbox/core/views.py:515 | candidate_config.activate() |
| 3 | System administration | Application cache | the parameters of that revision | scrive | netbox/core/models/config.py:77 | cache.set('config' |

### Configuration loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Dynamic configuration, Application cache, Config revision |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Dynamic configuration | the first use of a parameter in a request or a job |

**Effects**

| node | what |
| --- | --- |
| Application cache | parameters read |
| Config revision | revision read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application cache | Dynamic configuration | the parameters in force | legge | netbox/netbox/config/__init__.py:78 | cache.get('config' |
| 2 | Config revision | Dynamic configuration | the active revision, when the cache is empty | legge | netbox/netbox/config/__init__.py:100 | ConfigRevision.objects.get(active=True) |

### Background task requeue

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System administration, Task queues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | Requeue on a background task |

**Effects**

| node | what |
| --- | --- |
| Task queues | task queued again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System administration | the task | attiva | netbox/core/urls.py:37 | BackgroundTaskRequeueView |
| 2 | System administration | Task queues | the task, put back in its queue | scrive | netbox/core/views.py:629 | requeue_rq_job(job_id) |

### System status display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, System administration, Postgres, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administrator | System in the menu |

**Effects**

| node | what |
| --- | --- |
| Postgres | version and size shown |
| Redis | worker count shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | System administration | the opening of the system page | attiva | netbox/core/urls.py:52 | SystemView |
| 2 | Postgres | System administration | the version and the size of the database | legge | netbox/core/views.py:718 | SELECT version() |
| 3 | Redis | System administration | the registered workers | legge | netbox/core/views.py:734 | get_all_workers() |

### Worker start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Background worker, Job, Task queues |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Background worker | manage.py rqworker |

**Effects**

| node | what |
| --- | --- |
| Job | system jobs recorded |
| Task queues | system jobs scheduled once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background worker | Job | the record of each system job | scrive | netbox/core/models/jobs.py:363 | job.save() |
| 2 | Background worker | Task queues | the recurring system jobs | scrive | netbox/core/management/commands/rqworker.py:25 | job.enqueue_once( |

### Usage report

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | System housekeeping, NetBox Census |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | System housekeeping | once a day |

**Effects**

| node | what |
| --- | --- |
| NetBox Census | installation counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System housekeeping | NetBox Census | the version, the Python version and the deployment id | chiama | netbox/core/jobs.py:102 | requests.get( |

### New release notice

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | System housekeeping, GitHub, Application cache, Home, Administrator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | System housekeeping | once a day, when RELEASE_CHECK_URL is set |

**Effects**

| node | what |
| --- | --- |
| Administrator | notice shown on the home page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System housekeeping | GitHub | the request of the releases | chiama | netbox/core/jobs.py:209 | requests.get( |
| 2 | GitHub | System housekeeping | the published releases | trasferisce | netbox/core/jobs.py:221 | response.json() |
| 3 | System housekeeping | Application cache | the latest release | scrive | netbox/core/jobs.py:233 | cache.set('latest_release' |
| 4 | Application cache | Home | the latest release | legge | netbox/netbox/views/misc.py:63 | cache.get('latest_release') |
| 5 | Home | Administrator | the notice of a new release | trasferisce | netbox/templates/home.html:15 | New Release Available |

### Expired data removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | System housekeeping, User session, Object change, Job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | System housekeeping | once a day |

**Effects**

| node | what |
| --- | --- |
| User session | expired sessions removed |
| Object change | old records removed |
| Job | old jobs removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System housekeeping | User session | the removal of expired sessions | scrive | netbox/core/jobs.py:118 | clear_expired() |
| 2 | System housekeeping | Object change | the removal of old change records | scrive | netbox/core/jobs.py:173 | expired_qs.delete() |
| 3 | System housekeeping | Job | the removal of old jobs | scrive | netbox/core/jobs.py:191 | Job.objects.filter(created__lt=cutoff).delete() |

### Job outcome notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Background worker, Job, Notification, Event rules engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Background worker | a job ends |

**Effects**

| node | what |
| --- | --- |
| Notification | owner notified |
| Event rules engine | rules on jobs evaluated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background worker | Job | the final status | scrive | netbox/netbox/jobs.py:161 | job.terminate( |
| 2 | Job | Notification | a notice for the owner of the job | scrive | netbox/core/models/jobs.py:289 | Notification.objects.update_or_create( |
| 3 | Job | Event rules engine | the end of the job, through a signal | attiva | netbox/extras/signals.py:456 | @receiver(job_end) |

### Error reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Application core, Static configuration, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Application core | a request that fails |

**Effects**

| node | what |
| --- | --- |
| Sentry | error recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Static configuration | Application core | the monitoring settings | legge | netbox/netbox/settings.py:686 | SENTRY_ENABLED |
| 2 | Static configuration | Sentry | the release and the settings of the SDK | chiama | netbox/netbox/settings.py:709 | sentry_sdk.init( |
| 3 | Application core | Sentry | the exception of a request, through Django's signal | trasferisce | netbox/netbox/middleware.py:124 | got_request_exception.send( |

### Metrics collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Metrics endpoint, Change logging and event queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Change logging and event queue | an object changes |
| rotta | Metrics endpoint | GET /metrics |

**Effects**

| node | what |
| --- | --- |
| Prometheus | metrics collected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Change logging and event queue | Metrics endpoint | the counts of created, changed and deleted objects | scrive | netbox/core/signals.py:185 | model_inserts.labels( |
| 2 | Metrics endpoint | Prometheus | the counters, at each scrape | trasferisce | netbox/netbox/urls.py:89 | django_prometheus.urls |

### Page delivery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Reverse proxy, Static files folder, WSGI server, Web interface |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | any address of the site |

**Effects**

| node | what |
| --- | --- |
| Static files folder | file sent |
| Web interface | page rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Reverse proxy | the HTTPS request | chiama | contrib/nginx.conf:2 | listen [::]:443 |
| 2 | Static files folder | Reverse proxy | the static files and the documentation | legge | contrib/nginx.conf:13 | alias /opt/netbox/netbox/static/ |
| 3 | Reverse proxy | WSGI server | every other request | chiama | contrib/nginx.conf:18 | proxy_pass http://127.0.0.1:8001 |
| 4 | WSGI server | Web interface | the request, matched with the routes | chiama | netbox/netbox/wsgi.py:13 | get_resolver().url_patterns |

### API schema publication

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | API client, Status and schema API, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API client | GET /api/schema/ |

**Effects**

| node | what |
| --- | --- |
| Application cache | schema returned and kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Status and schema API | the request of the OpenAPI schema | chiama | netbox/netbox/urls.py:61 | api/schema/ |
| 2 | Status and schema API | Application cache | the schema, for a day | scrive | netbox/netbox/urls.py:62 | cache_page(timeout=86400 |

### Installation upgrade

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Command line, Database, Cable path, Static files folder, Search cache entry, User session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Administrator | netbox upgrade or upgrade.sh |

**Effects**

| node | what |
| --- | --- |
| Database | schema up to date |
| Cable path | paths complete |
| Static files folder | static files in place |
| Search cache entry | index complete |
| User session | expired sessions removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Command line | the upgrade command | attiva | netbox/core/management/commands/upgrade.py:45 | def handle |
| 2 | Command line | Database | the pending migrations | scrive | netbox/core/management/commands/upgrade.py:54 | call_command('migrate' |
| 3 | Command line | Cable path | the missing paths | scrive | netbox/core/management/commands/upgrade.py:61 | call_command('trace_paths' |
| 4 | Command line | Static files folder | the collected static files | scrive | netbox/core/management/commands/upgrade.py:91 | call_command('collectstatic' |
| 5 | Command line | Search cache entry | the index of the types not yet indexed | scrive | netbox/core/management/commands/upgrade.py:105 | call_command('reindex' |
| 6 | Command line | User session | the removal of expired sessions | scrive | netbox/core/management/commands/upgrade.py:112 | call_command('clearsessions' |

### Instance setup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Command line, Instance configuration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Administrator | netbox setup |

**Effects**

| node | what |
| --- | --- |
| Instance configuration files | files created, never overwritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Command line | the folder of the instance | attiva | netbox/netbox/cli.py:67 | 'setup' |
| 2 | Command line | Instance configuration files | the configuration template and the deployment examples | scrive | netbox/netbox/scaffold.py:35 | destination.write_bytes(data) |

### Configuration parameters in their two places

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Config revision, Application cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Config revision | a revision becomes active |

**Effects**

| node | what |
| --- | --- |
| Application cache | copy renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config revision | Application cache | the parameters in force | stessa informazione | netbox/core/models/config.py:77 | cache.set('config' |

### Template content in its copies

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | Git repository, Data file, Config template |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Git repository | a new version of the file, seen at the next synchronization |

**Effects**

| node | what |
| --- | --- |
| Config template | copy renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git repository | Data file | the file of the repository | stessa informazione | netbox/core/data_backends.py:133 | porcelain.clone( |
| 2 | Data file | Config template | the template code | stessa informazione | netbox/extras/models/configs.py:469 | def sync_data |

### Config context in its rendered copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Config context, Device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Config context | a context changes |

**Effects**

| node | what |
| --- | --- |
| Device | rendered copy renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config context | Device | the merged context of the device | stessa informazione | netbox/extras/jobs.py:125 | _config_context_data=data |

### Check of a change

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | GitHub, Continuous integration, Application core, Front-end bundle, Documentation, Postgres, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or feature, or a pull request |

**Effects**

| node | what |
| --- | --- |
| Application core | tests passed or failed |
| Front-end bundle | bundle confirmed |
| Documentation | site built |
| Postgres | test database filled |
| Redis | used by the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | the push or the pull request | attiva | .github/workflows/ci.yml:4 | on: |
| 2 | Continuous integration | Postgres | a test database | usa | .github/workflows/ci.yml:117 | image: postgres:18 |
| 3 | Continuous integration | Redis | a test broker and cache | usa | .github/workflows/ci.yml:113 | image: redis:8 |
| 4 | Continuous integration | Application core | the test suite on three Python versions | chiama | .github/workflows/ci.yml:227 | manage.py test netbox/ |
| 5 | Continuous integration | Front-end bundle | the types, the lint and the bundle to compare | chiama | .github/workflows/ci.yml:275 | scripts/verify-bundles.sh |
| 6 | Continuous integration | Documentation | the build of the site | chiama | .github/workflows/ci.yml:303 | zensical build |

### Publication of a release

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Maintainer, Package release, Documentation, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push of a v* tag |

**Effects**

| node | what |
| --- | --- |
| Documentation | site rendered into the package |
| PyPI | package published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Package release | the version tag | attiva | .github/workflows/release.yml:26 | 'v*' |
| 2 | Package release | Documentation | the rendering of the site to bundle | chiama | .github/workflows/release.yml:88 | zensical build -c -s |
| 3 | Package release | PyPI | the verified wheel and source archive | trasferisce | .github/workflows/release.yml:385 | gh-action-pypi-publish |

### Source strings extraction

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Translation strings update, Web interface, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Translation strings update | every day at 05:00 UTC |

**Effects**

| node | what |
| --- | --- |
| Web interface | strings read |
| GitHub | strings committed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web interface | Translation strings update | the translatable strings | legge | .github/workflows/update-translation-strings.yml:48 | makemessages |
| 2 | Translation strings update | GitHub | the commit of the source strings | trasferisce | .github/workflows/update-translation-strings.yml:51 | add-and-commit |

### Publication of the documentation

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Documentation, Read The Docs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Documentation | a new version of the repository |

**Effects**

| node | what |
| --- | --- |
| Read The Docs | site published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation | Read The Docs | the sources, built there | trasferisce | .readthedocs.yaml:8 | zensical build |

### Triage of a new issue

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Issue triage, Anthropic, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Contributor | an issue is opened |

**Effects**

| node | what |
| --- | --- |
| Anthropic | verdict given |
| GitHub | comment posted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Issue triage | the new issue | attiva | .github/workflows/claude-issue-triage.yml:5 | types: [opened] |
| 2 | Issue triage | Anthropic | the issue, the templates and the possible duplicates | chiama | .github/scripts/triage_issue.py:103 | urllib.request.urlopen( |
| 3 | Issue triage | GitHub | the comment, when there is one | trasferisce | .github/workflows/claude-issue-triage.yml:214 | gh issue comment |

### Assistance on a pull request

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Maintainer, Pull request assistant, Anthropic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | a comment or a review on a pull request |

**Effects**

| node | what |
| --- | --- |
| Anthropic | answer prepared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Pull request assistant | a comment that mentions the assistant | attiva | .github/workflows/claude.yml:19 | @claude |
| 2 | Pull request assistant | Anthropic | the request and the code | chiama | .github/workflows/claude.yml:36 | anthropics/claude-code-action |

### Check of a contributor

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Contributor vouching, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Contributor | a pull request is opened |

**Effects**

| node | what |
| --- | --- |
| GitHub | pull request kept or closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Contributor vouching | the pull request | attiva | .github/workflows/vouch-check-pr.yml:6 | opened, reopened |
| 2 | Contributor vouching | GitHub | the closing of the pull request of an unknown author | trasferisce | .github/workflows/vouch-check-pr.yml:29 | auto-close: true |

### Closing of stale issues

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Stale issue closing, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale issue closing | every day at 03:00, 04:00 and 04:15 UTC |

**Effects**

| node | what |
| --- | --- |
| GitHub | old issues and pull requests closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale issue closing | GitHub | the labels, the comments and the closings | trasferisce | .github/workflows/close-stale-issues.yml:19 | actions/stale |

### Scanning of the code

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Code scanning, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Code scanning | every Thursday at 16:38 UTC, and on push or pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | alerts recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Code scanning | GitHub CodeQL | the Python, TypeScript and workflow code | chiama | .github/workflows/codeql.yml:41 | codeql-action/analyze |

### Development database restore

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Database scripts, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Contributor | scripts/load_database.sh |

**Effects**

| node | what |
| --- | --- |
| Database | database recreated and filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Database scripts | the dump to load | attiva | scripts/load_database.sh:7 | scripts/load_database.sh <dump.sql> |
| 2 | Database scripts | Database | the tables of the dump | scrive | scripts/load_database.sh:17 | psql $DB < $1 |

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
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | pyproject.toml |
| npm-package | netbox/project-static | netbox/project-static/package.json |
| npm-package | netbox/project-static/netbox-graphiql | netbox/project-static/netbox-graphiql/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | dependencies_in | languages | toolchains | technologies | start | test | lint | description | declared_name | lockfile | workspaces | build | workspace_of |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| netbox | module | app | web | yes | . | hatch | pyproject.toml | `{"declared_in": "requirements.txt"}` | python, markup, javascript, shell | `[{"tool": "python", "version": ">=3.12", "declared_in": "pyproject.toml:11"}, {"tool": "python", "version": "3.12, 3.13, 3.14", "declared_in": ".github/workflows/ci.yml:105"}, {"tool": "python", "version": "3.12", "declared_in": ".readthedocs.yaml:5"}, {"tool": "ruff", "version": "0.17.4", "declared_in": "pyproject.toml:51"}]` | django, django-rest-framework, drf-spectacular, strawberry-graphql, strawberry-graphql-django, rq, django-rq, django-tables2, django-filter, django-htmx, django-mptt, django-taggit, django-redis, django-storages, django-prometheus, django-cors-headers, django-debug-toolbar, django-timezone-field, django-rich, django-pgware, social-auth-app-django, social-auth-core, sorl-thumbnail, pillow, jinja, jsonschema, markdown, pymdown-extensions, feedparser, netaddr, nh3, psycopg, pyyaml, requests, svgwrite, tablib, colorama, gunicorn, uwsgi, mkdocs, mkdocstrings, zensical, django-auth-ldap, python3-saml, sentry-sdk, django-storage-swift, boto3, dulwich, hatch, ruff, pre-commit, coverage, tblib, twine, uv | `{"command": "/opt/netbox/venv/bin/gunicorn --pid /var/tmp/netbox.pid --pythonpath /opt/netbox/netbox --config /opt/netbox/gunicorn.py netbox.wsgi", "declared_in": "contrib/netbox.service:16", "port": 8001}` | `{"command": "python netbox/manage.py test netbox/ --parallel --keepdb --timing", "declared_in": ".github/workflows/ci.yml:227"}` | `{"command": "ruff check --output-format=github", "declared_in": ".github/workflows/ci.yml:89"}` | NetBox, the Django web application, REST and GraphQL API that is the source of truth for network automation. |  |  |  |  |  |
|  | module | library |  | no | netbox/project-static | yarn | netbox/project-static/package.json |  | typescript, javascript, css | `[{"tool": "yarn", "version": "1.22.22", "declared_in": "netbox/project-static/package.json:60"}, {"tool": "node", "version": "20.x", "declared_in": ".github/workflows/ci.yml:253"}]` | bootstrap, tabler, htmx, popperjs, tom-select, flatpickr, gridstack, clipboard, query-string, materialdesignicons, typeface-inter, typeface-roboto-mono, sass, esbuild, esbuild-sass-plugin, typescript, eslint, prettier |  |  | `{"command": "eslint ./src/**/*.ts", "declared_in": "netbox/project-static/package.json:19"}` | TypeScript and Sass sources of NetBox's front end, bundled with esbuild into the static files the application serves. | netbox | netbox/project-static/yarn.lock | netbox-graphiql | `{"command": "node bundle.cjs", "declared_in": "netbox/project-static/package.json:12"}` |  |
| netbox-graphiql | support | config |  | no | netbox/project-static/netbox-graphiql | yarn | netbox/project-static/netbox-graphiql/package.json |  |  | `[{"tool": "yarn", "version": "1.22.22", "declared_in": "netbox/project-static/package.json:60"}]` | react, graphiql, graphql, js-cookie |  |  |  | Yarn workspace that pins the GraphiQL, React and js-cookie files the bundle copies for NetBox's GraphiQL page. |  |  |  |  | netbox/project-static/package.json |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| workspace-member | netbox/project-static | netbox-graphiql | netbox/project-static/package.json:9 | workspace member |
| assets | netbox/project-static | netbox-graphiql | netbox/project-static/bundle.cjs:40 | build: copies the files of its dependencies into dist/graphiql |
| assets | netbox | netbox/project-static | netbox/netbox/settings.py:628 | static files: dist, img and js are collected |
| assets | netbox | netbox/project-static | netbox/templates/base/base.html:56 | page loads the bundle |
| assets | netbox | netbox-graphiql | netbox/templates/graphql/graphiql.html:59 | page loads the copied GraphiQL files |
| dependency | netbox | netbox/project-static | pyproject.toml:127 | package: dist is included in the wheel |
| http | netbox/project-static | netbox | netbox/project-static/src/util.ts:112 | same origin; the addresses are in data-url attributes of the pages |

## 8. External services and projects

| name | type | declared_in | registry | used_by | optional | url |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | netbox/netbox/settings.py:306, netbox/netbox/configuration_example.py:17, requirements.txt:31 | postgresql | netbox/netbox/settings.py:115, netbox/core/views.py::SystemView |  |  |
|  | database | netbox/netbox/settings.py:179, netbox/netbox/configuration_example.py:30, requirements.txt:34 | redis | netbox/netbox/settings.py:422, netbox/netbox/settings.py:904, netbox/utilities/rqworker.py::NetBoxRQWorker, netbox/netbox/search/deferred.py::_buffer_and_schedule |  |  |
|  | servizio o API | pyproject.toml:31, netbox/netbox/settings.py:686 | sentry | netbox/netbox/settings.py:709 | yes |  |
|  | servizio o API | pyproject.toml:33 | aws.s3 | netbox/core/data_backends.py::S3Backend.fetch | yes |  |
|  | servizio o API | pyproject.toml:32 | openstack.swift | netbox/netbox/settings.py:363 | yes |  |
|  | servizio o API | requirements.txt:9, netbox/netbox/settings.py:173 | prometheus | netbox/netbox/urls.py:89, netbox/netbox/metrics.py::Metrics | yes |  |
|  | servizio o API | netbox/netbox/configuration_example.py:213 | github | netbox/core/jobs.py::SystemHousekeepingJob.check_for_new_releases | yes | https://api.github.com/repos/netbox-community/netbox/releases |
|  | servizio o API | netbox/netbox/config/parameters.py:231 | gcp.maps | netbox/netbox/ui/attrs.py:51 |  | https://maps.google.com/?q= |
|  | servizio o API | .github/workflows | github.actions |  |  |  |
|  | servizio o API | .github/workflows/codeql.yml:34 | github.codeql |  |  |  |
|  | servizio o API | .readthedocs.yaml:8 | readthedocs |  |  |  |
|  | servizio o API | .github/scripts/triage_issue.py:36, .github/workflows/claude.yml:36 | anthropic | .github/scripts/triage_issue.py::_call |  | https://api.anthropic.com/v1/messages |
| Mail server | servizio o API | netbox/netbox/settings.py:466, netbox/netbox/configuration_example.py:132 |  | netbox/users/models/users.py::User.email_user |  |  |
| LDAP directory | autenticazione | pyproject.toml:28 |  | netbox/netbox/authentication/__init__.py::LDAPBackend, netbox/netbox/api/authentication.py::TokenAuthentication.authenticate | yes |  |
| Identity provider | autenticazione | requirements.txt:37, netbox/netbox/settings.py:738 |  | netbox/account/views.py::SocialAuthBeginView | yes |  |
| Git repository | servizio o API | pyproject.toml:34 |  | netbox/core/data_backends.py::GitBackend.fetch | yes |  |
| NetBox Census | servizio o API | netbox/netbox/settings.py:724 |  | netbox/core/jobs.py::SystemHousekeepingJob.send_census_report |  | https://census.netbox.oss.netboxlabs.com/api/v1/ |
| NetBox plugin catalog | servizio o API | netbox/netbox/settings.py:958 |  | netbox/core/plugins.py::get_catalog_plugins |  | https://api.netbox.oss.netboxlabs.com/v1/plugins |
| NetBox Copilot | servizio o API | netbox/netbox/settings.py:731 |  | netbox/templates/base/base.html:73 |  | https://static.copilot.netboxlabs.ai/load.js |
| Webhook receiver | servizio o API | netbox/extras/models/models.py::Webhook |  | netbox/extras/webhooks.py::send_webhook |  | the payload URL of each webhook, in the database |
| RSS feed | servizio o API | netbox/extras/dashboard/widgets.py::RSSFeedWidget |  | netbox/extras/dashboard/widgets.py::RSSFeedWidget.get_feed |  | the feed URL of each widget, in the dashboard |
| PyPI | servizio o API | .github/workflows/release.yml:370, .github/workflows/release.yml:353 |  |  |  |  |
| Transifex | servizio o API | .tx/config:2 |  |  |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- | --- |
|  | netbox | GET | / | netbox/netbox/views/misc.py::HomeView | netbox/netbox/urls.py:17 | '' |
|  | netbox | GET | /search/ | netbox/netbox/views/misc.py::SearchView | netbox/netbox/urls.py:18 | search/ |
|  | netbox | GET\|POST | /login/ | netbox/account/views.py::LoginView | netbox/netbox/urls.py:21 | login/ |
|  | netbox | GET | /logout/ | netbox/account/views.py::LogoutView | netbox/netbox/urls.py:22 | logout/ |
|  | netbox | POST | /oauth/begin/<str:backend>/ | netbox/account/views.py::SocialAuthBeginView | netbox/netbox/urls.py:23 | oauth/begin/ |
| include of python-social-auth (login, complete, disconnect) | netbox | GET\|POST | /oauth/ |  | netbox/netbox/urls.py:24 | oauth/ |
|  | netbox | GET\|POST | /htmx/object-selector/ | netbox/netbox/views/htmx.py::ObjectSelectorView | netbox/netbox/urls.py:42 | htmx/object-selector/ |
|  | netbox | GET | /api/ | netbox/netbox/api/views.py::APIRootView | netbox/netbox/urls.py:45 | api/ |
|  | netbox | GET | /api/status/ | netbox/netbox/api/views.py::StatusView | netbox/netbox/urls.py:56 | api/status/ |
|  | netbox | GET | /api/authentication-check/ | netbox/netbox/api/views.py::AuthenticationCheckView | netbox/netbox/urls.py:57 | api/authentication-check/ |
| drf-spectacular view, cached a day | netbox | GET | /api/schema/ |  | netbox/netbox/urls.py:61 | api/schema/ |
| drf-spectacular view | netbox | GET | /api/schema/swagger-ui/ |  | netbox/netbox/urls.py:67 | api/schema/swagger-ui/ |
| drf-spectacular view | netbox | GET | /api/schema/redoc/ |  | netbox/netbox/urls.py:68 | api/schema/redoc/ |
|  | netbox | GET\|POST | /graphql/ | netbox/netbox/graphql/views.py::NetBoxGraphQLView | netbox/netbox/urls.py:71 | graphql/ |
|  | netbox | GET | /media/<path:path> | netbox/netbox/views/misc.py::MediaView | netbox/netbox/urls.py:74 | media/<path:path> |
|  | netbox | GET | /media-failure/ | netbox/netbox/views/errors.py::StaticMediaFailureView | netbox/netbox/urls.py:75 | media-failure/ |
| mount point of the installed plugins | netbox | GET\|POST | /plugins/ |  | netbox/netbox/urls.py:78 | plugins/ |
|  | netbox | GET | /api/plugins/ | netbox/netbox/plugins/views.py::PluginsAPIRootView | netbox/netbox/plugins/urls.py:14 | '' |
|  | netbox | GET | /api/plugins/installed-plugins/ | netbox/netbox/plugins/views.py::InstalledPluginsAPIView | netbox/netbox/plugins/urls.py:15 | installed-plugins/ |
| django-debug-toolbar, only when DEBUG is true | netbox | GET | /__debug__/ |  | netbox/netbox/urls.py:85 | __debug__/ |
| django-prometheus, only when METRICS_ENABLED is true | netbox | GET | /metrics |  | netbox/netbox/urls.py:89 | django_prometheus.urls |
|  | netbox | GET | /user/profile/ | netbox/account/views.py::ProfileView | netbox/account/urls.py:11 | profile/ |
|  | netbox | GET | /user/bookmarks/ | netbox/account/views.py::BookmarkListView | netbox/account/urls.py:12 | bookmarks/ |
|  | netbox | GET | /user/notifications/ | netbox/account/views.py::NotificationListView | netbox/account/urls.py:13 | notifications/ |
|  | netbox | GET | /user/subscriptions/ | netbox/account/views.py::SubscriptionListView | netbox/account/urls.py:14 | subscriptions/ |
|  | netbox | GET\|POST | /user/preferences/ | netbox/account/views.py::UserConfigView | netbox/account/urls.py:15 | preferences/ |
|  | netbox | GET\|POST | /user/password/ | netbox/account/views.py::ChangePasswordView | netbox/account/urls.py:16 | password/ |
|  | netbox | GET | /user/api-tokens/ | netbox/account/views.py::UserTokenListView | netbox/account/urls.py:17 | api-tokens/ |
|  | netbox | GET\|POST | /user/api-tokens/add/ | netbox/account/views.py::UserTokenEditView | netbox/account/urls.py:18 | api-tokens/add/ |
| model | netbox | GET\|POST | /user/api-tokens/<int:pk>/ | netbox/account/views.py::UserTokenView | netbox/account/urls.py:19 | api-tokens/<int:pk>/ |
| model | netbox | GET\|POST | /circuits/providers/ | netbox/circuits/views.py::ProviderListView | netbox/circuits/urls.py:9 | providers/ |
| model | netbox | GET\|POST | /circuits/provider-accounts/ | netbox/circuits/views.py::ProviderAccountListView | netbox/circuits/urls.py:12 | provider-accounts/ |
| model | netbox | GET\|POST | /circuits/provider-networks/ | netbox/circuits/views.py::ProviderNetworkListView | netbox/circuits/urls.py:15 | provider-networks/ |
| model | netbox | GET\|POST | /circuits/circuit-types/ | netbox/circuits/views.py::CircuitTypeListView | netbox/circuits/urls.py:18 | circuit-types/ |
| model | netbox | GET\|POST | /circuits/circuits/ | netbox/circuits/views.py::CircuitListView | netbox/circuits/urls.py:21 | circuits/ |
| model | netbox | GET\|POST | /circuits/circuit-terminations/ | netbox/circuits/views.py::CircuitTerminationListView | netbox/circuits/urls.py:24 | circuit-terminations/ |
| model | netbox | GET\|POST | /circuits/circuit-groups/ | netbox/circuits/views.py::CircuitGroupListView | netbox/circuits/urls.py:27 | circuit-groups/ |
| model | netbox | GET\|POST | /circuits/circuit-group-assignments/ | netbox/circuits/views.py::CircuitGroupAssignmentListView | netbox/circuits/urls.py:30 | circuit-group-assignments/ |
| model | netbox | GET\|POST | /circuits/virtual-circuits/ | netbox/circuits/views.py::VirtualCircuitListView | netbox/circuits/urls.py:34 | virtual-circuits/ |
| model | netbox | GET\|POST | /circuits/virtual-circuit-types/ | netbox/circuits/views.py::VirtualCircuitTypeListView | netbox/circuits/urls.py:37 | virtual-circuit-types/ |
|  | netbox | GET | /circuits/virtual-circuit-terminations/ | netbox/circuits/views.py::VirtualCircuitTerminationListView | netbox/circuits/urls.py:42 | virtual-circuit-terminations/ |
|  | netbox | GET\|POST | /circuits/virtual-circuit-terminations/add/ | netbox/circuits/views.py::VirtualCircuitTerminationEditView | netbox/circuits/urls.py:47 | virtual-circuit-terminations/add/ |
|  | netbox | GET\|POST | /circuits/virtual-circuit-terminations/import/ | netbox/circuits/views.py::VirtualCircuitTerminationBulkImportView | netbox/circuits/urls.py:52 | virtual-circuit-terminations/import/ |
|  | netbox | GET\|POST | /circuits/virtual-circuit-terminations/edit/ | netbox/circuits/views.py::VirtualCircuitTerminationBulkEditView | netbox/circuits/urls.py:57 | virtual-circuit-terminations/edit/ |
|  | netbox | GET\|POST | /circuits/virtual-circuit-terminations/delete/ | netbox/circuits/views.py::VirtualCircuitTerminationBulkDeleteView | netbox/circuits/urls.py:62 | virtual-circuit-terminations/delete/ |
| model | netbox | GET\|POST | /circuits/virtual-circuit-terminations/<int:pk>/ | netbox/circuits/views.py::VirtualCircuitTerminationView | netbox/circuits/urls.py:66 | virtual-circuit-terminations/<int:pk>/ |
| model | netbox | GET\|POST | /core/data-sources/ | netbox/core/views.py::DataSourceListView | netbox/core/urls.py:10 | data-sources/ |
| model | netbox | GET\|POST | /core/data-files/ | netbox/core/views.py::DataFileListView | netbox/core/urls.py:13 | data-files/ |
| model | netbox | GET\|POST | /core/jobs/ | netbox/core/views.py::JobListView | netbox/core/urls.py:16 | jobs/ |
| model | netbox | GET | /core/changelog/ | netbox/core/views.py::ObjectChangeListView | netbox/core/urls.py:19 | changelog/ |
|  | netbox | GET | /core/background-queues/ | netbox/core/views.py::BackgroundQueueListView | netbox/core/urls.py:23 | background-queues/ |
|  | netbox | GET | /core/background-queues/<int:queue_index>/<str:status>/ | netbox/core/views.py::BackgroundTaskListView | netbox/core/urls.py:25 | background-queues/<int:queue_index>/<str:status>/ |
|  | netbox | GET | /core/background-tasks/<str:job_id>/ | netbox/core/views.py::BackgroundTaskView | netbox/core/urls.py:29 | background-tasks/<str:job_id>/ |
|  | netbox | GET\|POST | /core/background-tasks/<str:job_id>/delete/ | netbox/core/views.py::BackgroundTaskDeleteView | netbox/core/urls.py:31 | background-tasks/<str:job_id>/delete/ |
|  | netbox | GET | /core/background-tasks/<str:job_id>/requeue/ | netbox/core/views.py::BackgroundTaskRequeueView | netbox/core/urls.py:36 | background-tasks/<str:job_id>/requeue/ |
|  | netbox | GET | /core/background-tasks/<str:job_id>/enqueue/ | netbox/core/views.py::BackgroundTaskEnqueueView | netbox/core/urls.py:41 | background-tasks/<str:job_id>/enqueue/ |
|  | netbox | GET | /core/background-tasks/<str:job_id>/stop/ | netbox/core/views.py::BackgroundTaskStopView | netbox/core/urls.py:45 | background-tasks/<str:job_id>/stop/ |
|  | netbox | GET | /core/background-workers/<int:queue_index>/ | netbox/core/views.py::WorkerListView | netbox/core/urls.py:46 | background-workers/<int:queue_index>/ |
|  | netbox | GET | /core/background-workers/<str:key>/ | netbox/core/views.py::WorkerView | netbox/core/urls.py:47 | background-workers/<str:key>/ |
| model | netbox | GET\|POST | /core/config-revisions/ | netbox/core/views.py::ConfigRevisionListView | netbox/core/urls.py:49 | config-revisions/ |
|  | netbox | GET | /core/system/ | netbox/core/views.py::SystemView | netbox/core/urls.py:52 | system/ |
|  | netbox | GET | /core/system/db-schema/ | netbox/core/views.py::SystemDBSchemaView | netbox/core/urls.py:53 | system/db-schema/ |
|  | netbox | GET | /core/plugins/ | netbox/core/views.py::PluginListView | netbox/core/urls.py:55 | plugins/ |
|  | netbox | GET | /core/plugins/<str:name>/ | netbox/core/views.py::PluginView | netbox/core/urls.py:56 | plugins/<str:name>/ |
| model | netbox | GET\|POST | /dcim/regions/ | netbox/dcim/views.py::RegionListView | netbox/dcim/urls.py:10 | regions/ |
| model | netbox | GET\|POST | /dcim/site-groups/ | netbox/dcim/views.py::SiteGroupListView | netbox/dcim/urls.py:13 | site-groups/ |
| model | netbox | GET\|POST | /dcim/sites/ | netbox/dcim/views.py::SiteListView | netbox/dcim/urls.py:16 | sites/ |
| model | netbox | GET\|POST | /dcim/locations/ | netbox/dcim/views.py::LocationListView | netbox/dcim/urls.py:19 | locations/ |
| model | netbox | GET\|POST | /dcim/rack-groups/ | netbox/dcim/views.py::RackGroupListView | netbox/dcim/urls.py:22 | rack-groups/ |
| model | netbox | GET\|POST | /dcim/rack-roles/ | netbox/dcim/views.py::RackRoleListView | netbox/dcim/urls.py:25 | rack-roles/ |
| model | netbox | GET\|POST | /dcim/rack-reservations/ | netbox/dcim/views.py::RackReservationListView | netbox/dcim/urls.py:28 | rack-reservations/ |
| model | netbox | GET\|POST | /dcim/racks/ | netbox/dcim/views.py::RackListView | netbox/dcim/urls.py:31 | racks/ |
|  | netbox | GET | /dcim/rack-elevations/ | netbox/dcim/views.py::RackElevationListView | netbox/dcim/urls.py:33 | rack-elevations/ |
| model | netbox | GET\|POST | /dcim/rack-types/ | netbox/dcim/views.py::RackTypeListView | netbox/dcim/urls.py:35 | rack-types/ |
| model | netbox | GET\|POST | /dcim/manufacturers/ | netbox/dcim/views.py::ManufacturerListView | netbox/dcim/urls.py:38 | manufacturers/ |
| model | netbox | GET\|POST | /dcim/device-types/ | netbox/dcim/views.py::DeviceTypeListView | netbox/dcim/urls.py:41 | device-types/ |
| model | netbox | GET\|POST | /dcim/module-bay-types/ | netbox/dcim/views.py::ModuleBayTypeListView | netbox/dcim/urls.py:44 | module-bay-types/ |
| model | netbox | GET\|POST | /dcim/module-type-profiles/ | netbox/dcim/views.py::ModuleTypeProfileListView | netbox/dcim/urls.py:47 | module-type-profiles/ |
| model | netbox | GET\|POST | /dcim/module-types/ | netbox/dcim/views.py::ModuleTypeListView | netbox/dcim/urls.py:50 | module-types/ |
| model without a list | netbox | GET\|POST | /dcim/console-port-templates/ | netbox/dcim/views.py::ConsolePortTemplateCreateView | netbox/dcim/urls.py:53 | console-port-templates/ |
| model without a list | netbox | GET\|POST | /dcim/console-server-port-templates/ | netbox/dcim/views.py::ConsoleServerPortTemplateCreateView | netbox/dcim/urls.py:56 | console-server-port-templates/ |
| model without a list | netbox | GET\|POST | /dcim/power-port-templates/ | netbox/dcim/views.py::PowerPortTemplateCreateView | netbox/dcim/urls.py:59 | power-port-templates/ |
| model without a list | netbox | GET\|POST | /dcim/power-outlet-templates/ | netbox/dcim/views.py::PowerOutletTemplateCreateView | netbox/dcim/urls.py:62 | power-outlet-templates/ |
| model without a list | netbox | GET\|POST | /dcim/cooling-intake-templates/ | netbox/dcim/views.py::CoolingIntakeTemplateCreateView | netbox/dcim/urls.py:65 | cooling-intake-templates/ |
| model without a list | netbox | GET\|POST | /dcim/cooling-outflow-templates/ | netbox/dcim/views.py::CoolingOutflowTemplateCreateView | netbox/dcim/urls.py:68 | cooling-outflow-templates/ |
| model without a list | netbox | GET\|POST | /dcim/interface-templates/ | netbox/dcim/views.py::InterfaceTemplateCreateView | netbox/dcim/urls.py:71 | interface-templates/ |
| model without a list | netbox | GET\|POST | /dcim/front-port-templates/ | netbox/dcim/views.py::FrontPortTemplateCreateView | netbox/dcim/urls.py:74 | front-port-templates/ |
| model without a list | netbox | GET\|POST | /dcim/rear-port-templates/ | netbox/dcim/views.py::RearPortTemplateCreateView | netbox/dcim/urls.py:77 | rear-port-templates/ |
| model without a list | netbox | GET\|POST | /dcim/device-bay-templates/ | netbox/dcim/views.py::DeviceBayTemplateCreateView | netbox/dcim/urls.py:80 | device-bay-templates/ |
| model without a list | netbox | GET\|POST | /dcim/module-bay-templates/ | netbox/dcim/views.py::ModuleBayTemplateCreateView | netbox/dcim/urls.py:83 | module-bay-templates/ |
| model without a list | netbox | GET\|POST | /dcim/inventory-item-templates/ | netbox/dcim/views.py::InventoryItemTemplateCreateView | netbox/dcim/urls.py:86 | inventory-item-templates/ |
| model | netbox | GET\|POST | /dcim/device-roles/ | netbox/dcim/views.py::DeviceRoleListView | netbox/dcim/urls.py:89 | device-roles/ |
| model | netbox | GET\|POST | /dcim/platforms/ | netbox/dcim/views.py::PlatformListView | netbox/dcim/urls.py:92 | platforms/ |
| model | netbox | GET\|POST | /dcim/devices/ | netbox/dcim/views.py::DeviceListView | netbox/dcim/urls.py:95 | devices/ |
| model | netbox | GET\|POST | /dcim/virtual-device-contexts/ | netbox/dcim/views.py::VirtualDeviceContextListView | netbox/dcim/urls.py:98 | virtual-device-contexts/ |
| model | netbox | GET\|POST | /dcim/modules/ | netbox/dcim/views.py::ModuleListView | netbox/dcim/urls.py:101 | modules/ |
| model | netbox | GET\|POST | /dcim/console-ports/ | netbox/dcim/views.py::ConsolePortListView | netbox/dcim/urls.py:104 | console-ports/ |
|  | netbox | POST | /dcim/devices/console-ports/add/ | netbox/dcim/views.py::DeviceBulkAddConsolePortView | netbox/dcim/urls.py:107 | devices/console-ports/add/ |
| model | netbox | GET\|POST | /dcim/console-server-ports/ | netbox/dcim/views.py::ConsoleServerPortListView | netbox/dcim/urls.py:112 | console-server-ports/ |
|  | netbox | POST | /dcim/devices/console-server-ports/add/ | netbox/dcim/views.py::DeviceBulkAddConsoleServerPortView | netbox/dcim/urls.py:115 | devices/console-server-ports/add/ |
| model | netbox | GET\|POST | /dcim/power-ports/ | netbox/dcim/views.py::PowerPortListView | netbox/dcim/urls.py:120 | power-ports/ |
|  | netbox | POST | /dcim/devices/power-ports/add/ | netbox/dcim/views.py::DeviceBulkAddPowerPortView | netbox/dcim/urls.py:122 | devices/power-ports/add/ |
| model | netbox | GET\|POST | /dcim/power-outlets/ | netbox/dcim/views.py::PowerOutletListView | netbox/dcim/urls.py:124 | power-outlets/ |
|  | netbox | POST | /dcim/devices/power-outlets/add/ | netbox/dcim/views.py::DeviceBulkAddPowerOutletView | netbox/dcim/urls.py:127 | devices/power-outlets/add/ |
| model | netbox | GET\|POST | /dcim/cooling-intakes/ | netbox/dcim/views.py::CoolingIntakeListView | netbox/dcim/urls.py:132 | cooling-intakes/ |
|  | netbox | POST | /dcim/devices/cooling-intakes/add/ | netbox/dcim/views.py::DeviceBulkAddCoolingIntakeView | netbox/dcim/urls.py:135 | devices/cooling-intakes/add/ |
| model | netbox | GET\|POST | /dcim/cooling-outflows/ | netbox/dcim/views.py::CoolingOutflowListView | netbox/dcim/urls.py:140 | cooling-outflows/ |
|  | netbox | POST | /dcim/devices/cooling-outflows/add/ | netbox/dcim/views.py::DeviceBulkAddCoolingOutflowView | netbox/dcim/urls.py:143 | devices/cooling-outflows/add/ |
| model | netbox | GET\|POST | /dcim/interfaces/ | netbox/dcim/views.py::InterfaceListView | netbox/dcim/urls.py:148 | interfaces/ |
|  | netbox | POST | /dcim/devices/interfaces/add/ | netbox/dcim/views.py::DeviceBulkAddInterfaceView | netbox/dcim/urls.py:150 | devices/interfaces/add/ |
| model | netbox | GET\|POST | /dcim/front-ports/ | netbox/dcim/views.py::FrontPortListView | netbox/dcim/urls.py:152 | front-ports/ |
| model | netbox | GET\|POST | /dcim/rear-ports/ | netbox/dcim/views.py::RearPortListView | netbox/dcim/urls.py:155 | rear-ports/ |
|  | netbox | POST | /dcim/devices/rear-ports/add/ | netbox/dcim/views.py::DeviceBulkAddRearPortView | netbox/dcim/urls.py:157 | devices/rear-ports/add/ |
| model | netbox | GET\|POST | /dcim/module-bays/ | netbox/dcim/views.py::ModuleBayListView | netbox/dcim/urls.py:159 | module-bays/ |
|  | netbox | POST | /dcim/devices/module-bays/add/ | netbox/dcim/views.py::DeviceBulkAddModuleBayView | netbox/dcim/urls.py:161 | devices/module-bays/add/ |
| model | netbox | GET\|POST | /dcim/device-bays/ | netbox/dcim/views.py::DeviceBayListView | netbox/dcim/urls.py:163 | device-bays/ |
|  | netbox | POST | /dcim/devices/device-bays/add/ | netbox/dcim/views.py::DeviceBulkAddDeviceBayView | netbox/dcim/urls.py:165 | devices/device-bays/add/ |
| model | netbox | GET\|POST | /dcim/inventory-items/ | netbox/dcim/views.py::InventoryItemListView | netbox/dcim/urls.py:167 | inventory-items/ |
|  | netbox | POST | /dcim/devices/inventory-items/add/ | netbox/dcim/views.py::DeviceBulkAddInventoryItemView | netbox/dcim/urls.py:170 | devices/inventory-items/add/ |
| model | netbox | GET\|POST | /dcim/inventory-item-roles/ | netbox/dcim/views.py::InventoryItemRoleListView | netbox/dcim/urls.py:175 | inventory-item-roles/ |
| model | netbox | GET\|POST | /dcim/cables/ | netbox/dcim/views.py::CableListView | netbox/dcim/urls.py:178 | cables/ |
| model | netbox | GET\|POST | /dcim/cable-bundles/ | netbox/dcim/views.py::CableBundleListView | netbox/dcim/urls.py:181 | cable-bundles/ |
|  | netbox | GET | /dcim/console-connections/ | netbox/dcim/views.py::ConsoleConnectionsListView | netbox/dcim/urls.py:185 | console-connections/ |
|  | netbox | GET | /dcim/power-connections/ | netbox/dcim/views.py::PowerConnectionsListView | netbox/dcim/urls.py:186 | power-connections/ |
|  | netbox | GET | /dcim/interface-connections/ | netbox/dcim/views.py::InterfaceConnectionsListView | netbox/dcim/urls.py:187 | interface-connections/ |
| model | netbox | GET\|POST | /dcim/virtual-chassis/ | netbox/dcim/views.py::VirtualChassisListView | netbox/dcim/urls.py:189 | virtual-chassis/ |
|  | netbox | GET\|POST | /dcim/virtual-chassis-members/<int:pk>/delete/ | netbox/dcim/views.py::VirtualChassisRemoveMemberView | netbox/dcim/urls.py:192 | virtual-chassis-members/<int:pk>/delete/ |
| model | netbox | GET\|POST | /dcim/power-panels/ | netbox/dcim/views.py::PowerPanelListView | netbox/dcim/urls.py:197 | power-panels/ |
| model | netbox | GET\|POST | /dcim/power-feeds/ | netbox/dcim/views.py::PowerFeedListView | netbox/dcim/urls.py:200 | power-feeds/ |
| model | netbox | GET\|POST | /dcim/cooling-sources/ | netbox/dcim/views.py::CoolingSourceListView | netbox/dcim/urls.py:203 | cooling-sources/ |
| model | netbox | GET\|POST | /dcim/cooling-feeds/ | netbox/dcim/views.py::CoolingFeedListView | netbox/dcim/urls.py:206 | cooling-feeds/ |
| model | netbox | GET\|POST | /dcim/mac-addresses/ | netbox/dcim/views.py::MACAddressListView | netbox/dcim/urls.py:209 | mac-addresses/ |
| model | netbox | GET\|POST | /extras/custom-fields/ | netbox/extras/views.py::CustomFieldListView | netbox/extras/urls.py:9 | custom-fields/ |
| model | netbox | GET\|POST | /extras/custom-field-choices/ | netbox/extras/views.py::CustomFieldChoiceSetListView | netbox/extras/urls.py:12 | custom-field-choices/ |
| model | netbox | GET\|POST | /extras/custom-links/ | netbox/extras/views.py::CustomLinkListView | netbox/extras/urls.py:15 | custom-links/ |
| model | netbox | GET\|POST | /extras/export-templates/ | netbox/extras/views.py::ExportTemplateListView | netbox/extras/urls.py:18 | export-templates/ |
| model | netbox | GET\|POST | /extras/table-configs/ | netbox/extras/views.py::TableConfigListView | netbox/extras/urls.py:21 | table-configs/ |
| model | netbox | GET\|POST | /extras/saved-filters/ | netbox/extras/views.py::SavedFilterListView | netbox/extras/urls.py:24 | saved-filters/ |
| model without a list | netbox | GET\|POST | /extras/bookmarks/ | netbox/extras/views.py::BookmarkCreateView | netbox/extras/urls.py:27 | bookmarks/ |
| model | netbox | GET\|POST | /extras/notification-groups/ | netbox/extras/views.py::NotificationGroupListView | netbox/extras/urls.py:30 | notification-groups/ |
|  | netbox | GET | /extras/notifications/ | netbox/extras/views.py::NotificationsView | netbox/extras/urls.py:33 | notifications/ |
| model | netbox | GET\|POST | /extras/notifications/<int:pk>/ | netbox/extras/views.py::NotificationReadView | netbox/extras/urls.py:35 | notifications/<int:pk>/ |
| model without a list | netbox | GET\|POST | /extras/subscriptions/ | netbox/extras/views.py::SubscriptionCreateView | netbox/extras/urls.py:37 | subscriptions/ |
| model | netbox | GET\|POST | /extras/webhooks/ | netbox/extras/views.py::WebhookListView | netbox/extras/urls.py:40 | webhooks/ |
| model | netbox | GET\|POST | /extras/event-rules/ | netbox/extras/views.py::EventRuleListView | netbox/extras/urls.py:43 | event-rules/ |
| model | netbox | GET\|POST | /extras/tags/ | netbox/extras/views.py::TagListView | netbox/extras/urls.py:46 | tags/ |
| model | netbox | GET\|POST | /extras/config-context-profiles/ | netbox/extras/views.py::ConfigContextProfileListView | netbox/extras/urls.py:49 | config-context-profiles/ |
| model | netbox | GET\|POST | /extras/config-contexts/ | netbox/extras/views.py::ConfigContextListView | netbox/extras/urls.py:52 | config-contexts/ |
| model | netbox | GET\|POST | /extras/config-templates/ | netbox/extras/views.py::ConfigTemplateListView | netbox/extras/urls.py:55 | config-templates/ |
| model | netbox | GET\|POST | /extras/image-attachments/ | netbox/extras/views.py::ImageAttachmentListView | netbox/extras/urls.py:58 | image-attachments/ |
| model | netbox | GET\|POST | /extras/journal-entries/ | netbox/extras/views.py::JournalEntryListView | netbox/extras/urls.py:61 | journal-entries/ |
|  | netbox | GET\|POST | /extras/dashboard/reset/ | netbox/extras/views.py::DashboardResetView | netbox/extras/urls.py:65 | dashboard/reset/ |
|  | netbox | GET\|POST | /extras/dashboard/widgets/add/ | netbox/extras/views.py::DashboardWidgetAddView | netbox/extras/urls.py:66 | dashboard/widgets/add/ |
|  | netbox | GET\|POST | /extras/dashboard/widgets/<uuid:id>/configure/ | netbox/extras/views.py::DashboardWidgetConfigView | netbox/extras/urls.py:68 | dashboard/widgets/<uuid:id>/configure/ |
|  | netbox | GET\|POST | /extras/dashboard/widgets/<uuid:id>/delete/ | netbox/extras/views.py::DashboardWidgetDeleteView | netbox/extras/urls.py:73 | dashboard/widgets/<uuid:id>/delete/ |
|  | netbox | GET | /extras/scripts/ | netbox/extras/views.py::ScriptListView | netbox/extras/urls.py:79 | scripts/ |
|  | netbox | GET\|POST | /extras/scripts/add/ | netbox/extras/views.py::ScriptModuleCreateView | netbox/extras/urls.py:80 | scripts/add/ |
|  | netbox | GET | /extras/scripts/results/<int:job_pk>/ | netbox/extras/views.py::ScriptResultView | netbox/extras/urls.py:81 | scripts/results/<int:job_pk>/ |
|  | netbox | GET\|POST | /extras/scripts/<int:pk>/ | netbox/extras/views.py::ScriptView | netbox/extras/urls.py:82 | scripts/<int:pk>/ |
|  | netbox | GET\|POST | /extras/scripts/<str:module>.<str:name>/ | netbox/extras/views.py::ScriptView | netbox/extras/urls.py:83 | scripts/<str:module>.<str:name>/ |
|  | netbox | GET | /extras/scripts/<int:pk>/source/ | netbox/extras/views.py::ScriptSourceView | netbox/extras/urls.py:84 | scripts/<int:pk>/source/ |
|  | netbox | GET | /extras/scripts/<str:module>.<str:name>/source/ | netbox/extras/views.py::ScriptSourceView | netbox/extras/urls.py:85 | scripts/<str:module>.<str:name>/source/ |
|  | netbox | GET | /extras/scripts/<int:pk>/jobs/ | netbox/extras/views.py::ScriptJobsView | netbox/extras/urls.py:86 | scripts/<int:pk>/jobs/ |
|  | netbox | GET | /extras/scripts/<str:module>.<str:name>/jobs/ | netbox/extras/views.py::ScriptJobsView | netbox/extras/urls.py:87 | scripts/<str:module>.<str:name>/jobs/ |
| model | netbox | GET\|POST | /extras/script-modules/<int:pk>/ | netbox/extras/views.py::ScriptModuleDeleteView | netbox/extras/urls.py:88 | script-modules/<int:pk>/ |
|  | netbox | POST | /extras/render/markdown/ | netbox/extras/views.py::RenderMarkdownView | netbox/extras/urls.py:91 | render/markdown/ |
| model | netbox | GET\|POST | /ipam/asn-ranges/ | netbox/ipam/views.py::ASNRangeListView | netbox/ipam/urls.py:10 | asn-ranges/ |
| model | netbox | GET\|POST | /ipam/asns/ | netbox/ipam/views.py::ASNListView | netbox/ipam/urls.py:13 | asns/ |
| model | netbox | GET\|POST | /ipam/vrfs/ | netbox/ipam/views.py::VRFListView | netbox/ipam/urls.py:16 | vrfs/ |
| model | netbox | GET\|POST | /ipam/route-targets/ | netbox/ipam/views.py::RouteTargetListView | netbox/ipam/urls.py:19 | route-targets/ |
| model | netbox | GET\|POST | /ipam/rirs/ | netbox/ipam/views.py::RIRListView | netbox/ipam/urls.py:22 | rirs/ |
| model | netbox | GET\|POST | /ipam/aggregates/ | netbox/ipam/views.py::AggregateListView | netbox/ipam/urls.py:25 | aggregates/ |
| model | netbox | GET\|POST | /ipam/roles/ | netbox/ipam/views.py::RoleListView | netbox/ipam/urls.py:28 | roles/ |
| model | netbox | GET\|POST | /ipam/prefixes/ | netbox/ipam/views.py::PrefixListView | netbox/ipam/urls.py:31 | prefixes/ |
| model | netbox | GET\|POST | /ipam/ip-ranges/ | netbox/ipam/views.py::IPRangeListView | netbox/ipam/urls.py:34 | ip-ranges/ |
| model | netbox | GET\|POST | /ipam/ip-addresses/ | netbox/ipam/views.py::IPAddressListView | netbox/ipam/urls.py:37 | ip-addresses/ |
| model | netbox | GET\|POST | /ipam/fhrp-groups/ | netbox/ipam/views.py::FHRPGroupListView | netbox/ipam/urls.py:40 | fhrp-groups/ |
| model without a list | netbox | GET\|POST | /ipam/fhrp-group-assignments/ | netbox/ipam/views.py::FHRPGroupAssignmentEditView | netbox/ipam/urls.py:43 | fhrp-group-assignments/ |
| model | netbox | GET\|POST | /ipam/vlan-groups/ | netbox/ipam/views.py::VLANGroupListView | netbox/ipam/urls.py:46 | vlan-groups/ |
| model | netbox | GET\|POST | /ipam/vlans/ | netbox/ipam/views.py::VLANListView | netbox/ipam/urls.py:49 | vlans/ |
| model | netbox | GET\|POST | /ipam/vlan-translation-policies/ | netbox/ipam/views.py::VLANTranslationPolicyListView | netbox/ipam/urls.py:52 | vlan-translation-policies/ |
| model | netbox | GET\|POST | /ipam/vlan-translation-rules/ | netbox/ipam/views.py::VLANTranslationRuleListView | netbox/ipam/urls.py:55 | vlan-translation-rules/ |
| model | netbox | GET\|POST | /ipam/service-templates/ | netbox/ipam/views.py::ServiceTemplateListView | netbox/ipam/urls.py:58 | service-templates/ |
| model | netbox | GET\|POST | /ipam/services/ | netbox/ipam/views.py::ServiceListView | netbox/ipam/urls.py:61 | services/ |
| model | netbox | GET\|POST | /tenancy/tenant-groups/ | netbox/tenancy/views.py::TenantGroupListView | netbox/tenancy/urls.py:10 | tenant-groups/ |
| model | netbox | GET\|POST | /tenancy/tenants/ | netbox/tenancy/views.py::TenantListView | netbox/tenancy/urls.py:13 | tenants/ |
| model | netbox | GET\|POST | /tenancy/contact-groups/ | netbox/tenancy/views.py::ContactGroupListView | netbox/tenancy/urls.py:16 | contact-groups/ |
| model | netbox | GET\|POST | /tenancy/contact-roles/ | netbox/tenancy/views.py::ContactRoleListView | netbox/tenancy/urls.py:19 | contact-roles/ |
| model | netbox | GET\|POST | /tenancy/contacts/ | netbox/tenancy/views.py::ContactListView | netbox/tenancy/urls.py:22 | contacts/ |
| model | netbox | GET\|POST | /tenancy/contact-assignments/ | netbox/tenancy/views.py::ContactAssignmentListView | netbox/tenancy/urls.py:25 | contact-assignments/ |
| model | netbox | GET\|POST | /users/tokens/ | netbox/users/views.py::TokenListView | netbox/users/urls.py:10 | tokens/ |
| model | netbox | GET\|POST | /users/users/ | netbox/users/views.py::UserListView | netbox/users/urls.py:13 | users/ |
| model | netbox | GET\|POST | /users/groups/ | netbox/users/views.py::GroupListView | netbox/users/urls.py:16 | groups/ |
| model | netbox | GET\|POST | /users/permissions/ | netbox/users/views.py::ObjectPermissionListView | netbox/users/urls.py:19 | permissions/ |
| model | netbox | GET\|POST | /users/owner-groups/ | netbox/users/views.py::OwnerGroupListView | netbox/users/urls.py:22 | owner-groups/ |
| model | netbox | GET\|POST | /users/owners/ | netbox/users/views.py::OwnerListView | netbox/users/urls.py:25 | owners/ |
| model | netbox | GET\|POST | /virtualization/cluster-types/ | netbox/virtualization/views.py::ClusterTypeListView | netbox/virtualization/urls.py:10 | cluster-types/ |
| model | netbox | GET\|POST | /virtualization/cluster-groups/ | netbox/virtualization/views.py::ClusterGroupListView | netbox/virtualization/urls.py:13 | cluster-groups/ |
| model | netbox | GET\|POST | /virtualization/clusters/ | netbox/virtualization/views.py::ClusterListView | netbox/virtualization/urls.py:16 | clusters/ |
| model | netbox | GET\|POST | /virtualization/virtual-machine-types/ | netbox/virtualization/views.py::VirtualMachineTypeListView | netbox/virtualization/urls.py:19 | virtual-machine-types/ |
| model | netbox | GET\|POST | /virtualization/virtual-machines/ | netbox/virtualization/views.py::VirtualMachineListView | netbox/virtualization/urls.py:22 | virtual-machines/ |
| model | netbox | GET\|POST | /virtualization/interfaces/ | netbox/virtualization/views.py::VMInterfaceListView | netbox/virtualization/urls.py:25 | interfaces/ |
|  | netbox | POST | /virtualization/virtual-machines/interfaces/add/ | netbox/virtualization/views.py::VirtualMachineBulkAddInterfaceView | netbox/virtualization/urls.py:28 | virtual-machines/interfaces/add/ |
| model | netbox | GET\|POST | /virtualization/virtual-disks/ | netbox/virtualization/views.py::VirtualDiskListView | netbox/virtualization/urls.py:33 | virtual-disks/ |
|  | netbox | POST | /virtualization/virtual-machines/disks/add/ | netbox/virtualization/views.py::VirtualMachineBulkAddVirtualDiskView | netbox/virtualization/urls.py:36 | virtual-machines/disks/add/ |
| model | netbox | GET\|POST | /vpn/tunnel-groups/ | netbox/vpn/views.py::TunnelGroupListView | netbox/vpn/urls.py:10 | tunnel-groups/ |
| model | netbox | GET\|POST | /vpn/tunnels/ | netbox/vpn/views.py::TunnelListView | netbox/vpn/urls.py:13 | tunnels/ |
| model | netbox | GET\|POST | /vpn/tunnel-terminations/ | netbox/vpn/views.py::TunnelTerminationListView | netbox/vpn/urls.py:16 | tunnel-terminations/ |
| model | netbox | GET\|POST | /vpn/ike-proposals/ | netbox/vpn/views.py::IKEProposalListView | netbox/vpn/urls.py:19 | ike-proposals/ |
| model | netbox | GET\|POST | /vpn/ike-policies/ | netbox/vpn/views.py::IKEPolicyListView | netbox/vpn/urls.py:22 | ike-policies/ |
| model | netbox | GET\|POST | /vpn/ipsec-proposals/ | netbox/vpn/views.py::IPSecProposalListView | netbox/vpn/urls.py:25 | ipsec-proposals/ |
| model | netbox | GET\|POST | /vpn/ipsec-policies/ | netbox/vpn/views.py::IPSecPolicyListView | netbox/vpn/urls.py:28 | ipsec-policies/ |
| model | netbox | GET\|POST | /vpn/ipsec-profiles/ | netbox/vpn/views.py::IPSecProfileListView | netbox/vpn/urls.py:31 | ipsec-profiles/ |
| model | netbox | GET\|POST | /vpn/l2vpns/ | netbox/vpn/views.py::L2VPNListView | netbox/vpn/urls.py:34 | l2vpns/ |
| model | netbox | GET\|POST | /vpn/l2vpn-terminations/ | netbox/vpn/views.py::L2VPNTerminationListView | netbox/vpn/urls.py:37 | l2vpn-terminations/ |
| model | netbox | GET\|POST | /wireless/wireless-lan-groups/ | netbox/wireless/views.py::WirelessLANGroupListView | netbox/wireless/urls.py:10 | wireless-lan-groups/ |
| model | netbox | GET\|POST | /wireless/wireless-lans/ | netbox/wireless/views.py::WirelessLANListView | netbox/wireless/urls.py:13 | wireless-lans/ |
| model | netbox | GET\|POST | /wireless/wireless-links/ | netbox/wireless/views.py::WirelessLinkListView | netbox/wireless/urls.py:16 | wireless-links/ |
|  | netbox | GET | /api/circuits/ | netbox/circuits/api/views.py::CircuitsRootView | netbox/circuits/api/urls.py:6 | CircuitsRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/providers/ | netbox/circuits/api/views.py::ProviderViewSet | netbox/circuits/api/urls.py:9 | providers |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/provider-accounts/ | netbox/circuits/api/views.py::ProviderAccountViewSet | netbox/circuits/api/urls.py:10 | provider-accounts |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/provider-networks/ | netbox/circuits/api/views.py::ProviderNetworkViewSet | netbox/circuits/api/urls.py:11 | provider-networks |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/circuit-types/ | netbox/circuits/api/views.py::CircuitTypeViewSet | netbox/circuits/api/urls.py:14 | circuit-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/circuits/ | netbox/circuits/api/views.py::CircuitViewSet | netbox/circuits/api/urls.py:15 | circuits |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/circuit-terminations/ | netbox/circuits/api/views.py::CircuitTerminationViewSet | netbox/circuits/api/urls.py:16 | circuit-terminations |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/circuit-groups/ | netbox/circuits/api/views.py::CircuitGroupViewSet | netbox/circuits/api/urls.py:17 | circuit-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/circuit-group-assignments/ | netbox/circuits/api/views.py::CircuitGroupAssignmentViewSet | netbox/circuits/api/urls.py:18 | circuit-group-assignments |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/virtual-circuits/ | netbox/circuits/api/views.py::VirtualCircuitViewSet | netbox/circuits/api/urls.py:21 | virtual-circuits |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/virtual-circuit-types/ | netbox/circuits/api/views.py::VirtualCircuitTypeViewSet | netbox/circuits/api/urls.py:22 | virtual-circuit-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/circuits/virtual-circuit-terminations/ | netbox/circuits/api/views.py::VirtualCircuitTerminationViewSet | netbox/circuits/api/urls.py:23 | virtual-circuit-terminations |
|  | netbox | GET | /api/core/ | netbox/core/api/views.py::CoreRootView | netbox/core/api/urls.py:8 | CoreRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/core/data-sources/ | netbox/core/api/views.py::DataSourceViewSet | netbox/core/api/urls.py:10 | data-sources |
| router action | netbox | POST | /api/core/data-sources/<int:pk>/sync/ | netbox/core/api/views.py::DataSourceViewSet.sync | netbox/core/api/views.py:50 | sync |
| router | netbox | GET | /api/core/data-files/ | netbox/core/api/views.py::DataFileViewSet | netbox/core/api/urls.py:11 | data-files |
| router | netbox | GET | /api/core/jobs/ | netbox/core/api/views.py::JobViewSet | netbox/core/api/urls.py:12 | jobs |
| router | netbox | GET | /api/core/object-changes/ | netbox/core/api/views.py::ObjectChangeViewSet | netbox/core/api/urls.py:13 | object-changes |
| router | netbox | GET | /api/core/object-types/ | netbox/core/api/views.py::ObjectTypeViewSet | netbox/core/api/urls.py:14 | object-types |
| router | netbox | GET | /api/core/background-queues/ | netbox/core/api/views.py::BackgroundQueueViewSet | netbox/core/api/urls.py:15 | background-queues |
| router | netbox | GET | /api/core/background-workers/ | netbox/core/api/views.py::BackgroundWorkerViewSet | netbox/core/api/urls.py:16 | background-workers |
| router | netbox | GET | /api/core/background-tasks/ | netbox/core/api/views.py::BackgroundTaskViewSet | netbox/core/api/urls.py:17 | background-tasks |
| router action | netbox | POST | /api/core/background-tasks/<str:id>/delete/ | netbox/core/api/views.py::BackgroundTaskViewSet.delete | netbox/core/api/views.py:264 | delete |
| router action | netbox | POST | /api/core/background-tasks/<str:id>/requeue/ | netbox/core/api/views.py::BackgroundTaskViewSet.requeue | netbox/core/api/views.py:273 | requeue |
| router action | netbox | POST | /api/core/background-tasks/<str:id>/enqueue/ | netbox/core/api/views.py::BackgroundTaskViewSet.enqueue | netbox/core/api/views.py:282 | enqueue |
| router action | netbox | POST | /api/core/background-tasks/<str:id>/stop/ | netbox/core/api/views.py::BackgroundTaskViewSet.stop | netbox/core/api/views.py:291 | stop |
|  | netbox | GET | /api/dcim/ | netbox/dcim/api/views.py::DCIMRootView | netbox/dcim/api/urls.py:6 | DCIMRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/regions/ | netbox/dcim/api/views.py::RegionViewSet | netbox/dcim/api/urls.py:9 | regions |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/site-groups/ | netbox/dcim/api/views.py::SiteGroupViewSet | netbox/dcim/api/urls.py:10 | site-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/sites/ | netbox/dcim/api/views.py::SiteViewSet | netbox/dcim/api/urls.py:11 | sites |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/locations/ | netbox/dcim/api/views.py::LocationViewSet | netbox/dcim/api/urls.py:14 | locations |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rack-groups/ | netbox/dcim/api/views.py::RackGroupViewSet | netbox/dcim/api/urls.py:15 | rack-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rack-types/ | netbox/dcim/api/views.py::RackTypeViewSet | netbox/dcim/api/urls.py:16 | rack-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rack-roles/ | netbox/dcim/api/views.py::RackRoleViewSet | netbox/dcim/api/urls.py:17 | rack-roles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/racks/ | netbox/dcim/api/views.py::RackViewSet | netbox/dcim/api/urls.py:18 | racks |
| router action | netbox | GET | /api/dcim/racks/<int:pk>/elevation/ | netbox/dcim/api/views.py::RackViewSet.elevation | netbox/dcim/api/views.py:226 | elevation |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rack-reservations/ | netbox/dcim/api/views.py::RackReservationViewSet | netbox/dcim/api/urls.py:19 | rack-reservations |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/manufacturers/ | netbox/dcim/api/views.py::ManufacturerViewSet | netbox/dcim/api/urls.py:22 | manufacturers |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/device-types/ | netbox/dcim/api/views.py::DeviceTypeViewSet | netbox/dcim/api/urls.py:23 | device-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/module-types/ | netbox/dcim/api/views.py::ModuleTypeViewSet | netbox/dcim/api/urls.py:24 | module-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/module-type-profiles/ | netbox/dcim/api/views.py::ModuleTypeProfileViewSet | netbox/dcim/api/urls.py:25 | module-type-profiles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/module-bay-types/ | netbox/dcim/api/views.py::ModuleBayTypeViewSet | netbox/dcim/api/urls.py:26 | module-bay-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/console-port-templates/ | netbox/dcim/api/views.py::ConsolePortTemplateViewSet | netbox/dcim/api/urls.py:29 | console-port-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/console-server-port-templates/ | netbox/dcim/api/views.py::ConsoleServerPortTemplateViewSet | netbox/dcim/api/urls.py:30 | console-server-port-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-port-templates/ | netbox/dcim/api/views.py::PowerPortTemplateViewSet | netbox/dcim/api/urls.py:31 | power-port-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-outlet-templates/ | netbox/dcim/api/views.py::PowerOutletTemplateViewSet | netbox/dcim/api/urls.py:32 | power-outlet-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-intake-templates/ | netbox/dcim/api/views.py::CoolingIntakeTemplateViewSet | netbox/dcim/api/urls.py:33 | cooling-intake-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-outflow-templates/ | netbox/dcim/api/views.py::CoolingOutflowTemplateViewSet | netbox/dcim/api/urls.py:34 | cooling-outflow-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/interface-templates/ | netbox/dcim/api/views.py::InterfaceTemplateViewSet | netbox/dcim/api/urls.py:35 | interface-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/front-port-templates/ | netbox/dcim/api/views.py::FrontPortTemplateViewSet | netbox/dcim/api/urls.py:36 | front-port-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rear-port-templates/ | netbox/dcim/api/views.py::RearPortTemplateViewSet | netbox/dcim/api/urls.py:37 | rear-port-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/module-bay-templates/ | netbox/dcim/api/views.py::ModuleBayTemplateViewSet | netbox/dcim/api/urls.py:38 | module-bay-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/device-bay-templates/ | netbox/dcim/api/views.py::DeviceBayTemplateViewSet | netbox/dcim/api/urls.py:39 | device-bay-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/inventory-item-templates/ | netbox/dcim/api/views.py::InventoryItemTemplateViewSet | netbox/dcim/api/urls.py:40 | inventory-item-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/device-roles/ | netbox/dcim/api/views.py::DeviceRoleViewSet | netbox/dcim/api/urls.py:43 | device-roles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/platforms/ | netbox/dcim/api/views.py::PlatformViewSet | netbox/dcim/api/urls.py:44 | platforms |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/devices/ | netbox/dcim/api/views.py::DeviceViewSet | netbox/dcim/api/urls.py:45 | devices |
| router action, also on virtual machines | netbox | POST | /api/dcim/devices/<int:pk>/render-config/ | netbox/extras/api/mixins.py::render_config | netbox/extras/api/mixins.py:115 | render-config |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/virtual-device-contexts/ | netbox/dcim/api/views.py::VirtualDeviceContextViewSet | netbox/dcim/api/urls.py:46 | virtual-device-contexts |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/modules/ | netbox/dcim/api/views.py::ModuleViewSet | netbox/dcim/api/urls.py:47 | modules |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/console-ports/ | netbox/dcim/api/views.py::ConsolePortViewSet | netbox/dcim/api/urls.py:50 | console-ports |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/console-server-ports/ | netbox/dcim/api/views.py::ConsoleServerPortViewSet | netbox/dcim/api/urls.py:51 | console-server-ports |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-ports/ | netbox/dcim/api/views.py::PowerPortViewSet | netbox/dcim/api/urls.py:52 | power-ports |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-outlets/ | netbox/dcim/api/views.py::PowerOutletViewSet | netbox/dcim/api/urls.py:53 | power-outlets |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-intakes/ | netbox/dcim/api/views.py::CoolingIntakeViewSet | netbox/dcim/api/urls.py:54 | cooling-intakes |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-outflows/ | netbox/dcim/api/views.py::CoolingOutflowViewSet | netbox/dcim/api/urls.py:55 | cooling-outflows |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/interfaces/ | netbox/dcim/api/views.py::InterfaceViewSet | netbox/dcim/api/urls.py:56 | interfaces |
| router action, on every path endpoint | netbox | GET | /api/dcim/interfaces/<int:pk>/trace/ | netbox/dcim/api/views.py::PathEndpointMixin.trace | netbox/dcim/api/views.py:61 | trace |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/front-ports/ | netbox/dcim/api/views.py::FrontPortViewSet | netbox/dcim/api/urls.py:57 | front-ports |
| router action, on every pass-through port | netbox | GET | /api/dcim/front-ports/<int:pk>/paths/ | netbox/dcim/api/views.py::PassThroughPortMixin.paths | netbox/dcim/api/views.py:103 | paths |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/rear-ports/ | netbox/dcim/api/views.py::RearPortViewSet | netbox/dcim/api/urls.py:58 | rear-ports |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/module-bays/ | netbox/dcim/api/views.py::ModuleBayViewSet | netbox/dcim/api/urls.py:59 | module-bays |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/device-bays/ | netbox/dcim/api/views.py::DeviceBayViewSet | netbox/dcim/api/urls.py:60 | device-bays |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/inventory-items/ | netbox/dcim/api/views.py::InventoryItemViewSet | netbox/dcim/api/urls.py:61 | inventory-items |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/inventory-item-roles/ | netbox/dcim/api/views.py::InventoryItemRoleViewSet | netbox/dcim/api/urls.py:64 | inventory-item-roles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/mac-addresses/ | netbox/dcim/api/views.py::MACAddressViewSet | netbox/dcim/api/urls.py:67 | mac-addresses |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cables/ | netbox/dcim/api/views.py::CableViewSet | netbox/dcim/api/urls.py:70 | cables |
| router | netbox | GET | /api/dcim/cable-terminations/ | netbox/dcim/api/views.py::CableTerminationViewSet | netbox/dcim/api/urls.py:71 | cable-terminations |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cable-bundles/ | netbox/dcim/api/views.py::CableBundleViewSet | netbox/dcim/api/urls.py:72 | cable-bundles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/virtual-chassis/ | netbox/dcim/api/views.py::VirtualChassisViewSet | netbox/dcim/api/urls.py:75 | virtual-chassis |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-panels/ | netbox/dcim/api/views.py::PowerPanelViewSet | netbox/dcim/api/urls.py:78 | power-panels |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/power-feeds/ | netbox/dcim/api/views.py::PowerFeedViewSet | netbox/dcim/api/urls.py:79 | power-feeds |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-sources/ | netbox/dcim/api/views.py::CoolingSourceViewSet | netbox/dcim/api/urls.py:82 | cooling-sources |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/dcim/cooling-feeds/ | netbox/dcim/api/views.py::CoolingFeedViewSet | netbox/dcim/api/urls.py:83 | cooling-feeds |
| router | netbox | GET | /api/dcim/connected-device/ | netbox/dcim/api/views.py::ConnectedDeviceViewSet | netbox/dcim/api/urls.py:86 | connected-device |
|  | netbox | GET | /api/extras/ | netbox/extras/api/views.py::ExtrasRootView | netbox/extras/api/urls.py:7 | ExtrasRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/event-rules/ | netbox/extras/api/views.py::EventRuleViewSet | netbox/extras/api/urls.py:9 | event-rules |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/webhooks/ | netbox/extras/api/views.py::WebhookViewSet | netbox/extras/api/urls.py:10 | webhooks |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/custom-fields/ | netbox/extras/api/views.py::CustomFieldViewSet | netbox/extras/api/urls.py:11 | custom-fields |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/custom-field-choice-sets/ | netbox/extras/api/views.py::CustomFieldChoiceSetViewSet | netbox/extras/api/urls.py:12 | custom-field-choice-sets |
| router action | netbox | GET | /api/extras/custom-field-choice-sets/<int:pk>/choices/ | netbox/extras/api/views.py::CustomFieldChoiceSetViewSet.choices | netbox/extras/api/views.py:82 | choices |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/custom-links/ | netbox/extras/api/views.py::CustomLinkViewSet | netbox/extras/api/urls.py:13 | custom-links |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/export-templates/ | netbox/extras/api/views.py::ExportTemplateViewSet | netbox/extras/api/urls.py:14 | export-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/saved-filters/ | netbox/extras/api/views.py::SavedFilterViewSet | netbox/extras/api/urls.py:15 | saved-filters |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/table-configs/ | netbox/extras/api/views.py::TableConfigViewSet | netbox/extras/api/urls.py:16 | table-configs |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/bookmarks/ | netbox/extras/api/views.py::BookmarkViewSet | netbox/extras/api/urls.py:17 | bookmarks |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/notifications/ | netbox/extras/api/views.py::NotificationViewSet | netbox/extras/api/urls.py:18 | notifications |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/notification-groups/ | netbox/extras/api/views.py::NotificationGroupViewSet | netbox/extras/api/urls.py:19 | notification-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/subscriptions/ | netbox/extras/api/views.py::SubscriptionViewSet | netbox/extras/api/urls.py:20 | subscriptions |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/tags/ | netbox/extras/api/views.py::TagViewSet | netbox/extras/api/urls.py:21 | tags |
| router | netbox | GET | /api/extras/tagged-objects/ | netbox/extras/api/views.py::TaggedItemViewSet | netbox/extras/api/urls.py:22 | tagged-objects |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/image-attachments/ | netbox/extras/api/views.py::ImageAttachmentViewSet | netbox/extras/api/urls.py:23 | image-attachments |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/journal-entries/ | netbox/extras/api/views.py::JournalEntryViewSet | netbox/extras/api/urls.py:24 | journal-entries |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/config-contexts/ | netbox/extras/api/views.py::ConfigContextViewSet | netbox/extras/api/urls.py:25 | config-contexts |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/config-context-profiles/ | netbox/extras/api/views.py::ConfigContextProfileViewSet | netbox/extras/api/urls.py:26 | config-context-profiles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/extras/config-templates/ | netbox/extras/api/views.py::ConfigTemplateViewSet | netbox/extras/api/urls.py:27 | config-templates |
| router action | netbox | POST | /api/extras/config-templates/<int:pk>/render/ | netbox/extras/api/views.py::ConfigTemplateViewSet.render | netbox/extras/api/views.py:269 | render |
| router | netbox | POST\|PUT\|PATCH | /api/extras/scripts/upload/ | netbox/extras/api/views.py::ScriptModuleViewSet | netbox/extras/api/urls.py:28 | scripts/upload |
| router | netbox | GET | /api/extras/scripts/ | netbox/extras/api/views.py::ScriptViewSet | netbox/extras/api/urls.py:29 | scripts |
| router, POST mapped to run | netbox | POST | /api/extras/scripts/<int:pk>/ | netbox/extras/api/views.py::ScriptViewSet.run | netbox/extras/api/routers.py:26 | 'post': 'run' |
|  | netbox | GET\|PUT\|PATCH\|DELETE | /api/extras/dashboard/ | netbox/extras/api/views.py::DashboardView | netbox/extras/api/urls.py:33 | dashboard/ |
|  | netbox | GET | /api/ipam/ | netbox/ipam/api/views.py::IPAMRootView | netbox/ipam/api/urls.py:8 | IPAMRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/asns/ | netbox/ipam/api/views.py::ASNViewSet | netbox/ipam/api/urls.py:10 | asns |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/asn-ranges/ | netbox/ipam/api/views.py::ASNRangeViewSet | netbox/ipam/api/urls.py:11 | asn-ranges |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/vrfs/ | netbox/ipam/api/views.py::VRFViewSet | netbox/ipam/api/urls.py:12 | vrfs |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/route-targets/ | netbox/ipam/api/views.py::RouteTargetViewSet | netbox/ipam/api/urls.py:13 | route-targets |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/rirs/ | netbox/ipam/api/views.py::RIRViewSet | netbox/ipam/api/urls.py:14 | rirs |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/aggregates/ | netbox/ipam/api/views.py::AggregateViewSet | netbox/ipam/api/urls.py:15 | aggregates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/roles/ | netbox/ipam/api/views.py::RoleViewSet | netbox/ipam/api/urls.py:16 | roles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/prefixes/ | netbox/ipam/api/views.py::PrefixViewSet | netbox/ipam/api/urls.py:17 | prefixes |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/ip-ranges/ | netbox/ipam/api/views.py::IPRangeViewSet | netbox/ipam/api/urls.py:18 | ip-ranges |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/ip-addresses/ | netbox/ipam/api/views.py::IPAddressViewSet | netbox/ipam/api/urls.py:19 | ip-addresses |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/fhrp-groups/ | netbox/ipam/api/views.py::FHRPGroupViewSet | netbox/ipam/api/urls.py:20 | fhrp-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/fhrp-group-assignments/ | netbox/ipam/api/views.py::FHRPGroupAssignmentViewSet | netbox/ipam/api/urls.py:21 | fhrp-group-assignments |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/vlan-groups/ | netbox/ipam/api/views.py::VLANGroupViewSet | netbox/ipam/api/urls.py:22 | vlan-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/vlans/ | netbox/ipam/api/views.py::VLANViewSet | netbox/ipam/api/urls.py:23 | vlans |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/vlan-translation-policies/ | netbox/ipam/api/views.py::VLANTranslationPolicyViewSet | netbox/ipam/api/urls.py:24 | vlan-translation-policies |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/vlan-translation-rules/ | netbox/ipam/api/views.py::VLANTranslationRuleViewSet | netbox/ipam/api/urls.py:25 | vlan-translation-rules |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/service-templates/ | netbox/ipam/api/views.py::ServiceTemplateViewSet | netbox/ipam/api/urls.py:26 | service-templates |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/ipam/services/ | netbox/ipam/api/views.py::ServiceViewSet | netbox/ipam/api/urls.py:27 | services |
|  | netbox | GET\|POST | /api/ipam/asn-ranges/<int:pk>/available-asns/ | netbox/ipam/api/views.py::AvailableASNsView | netbox/ipam/api/urls.py:33 | asn-ranges/<int:pk>/available-asns/ |
|  | netbox | GET\|POST | /api/ipam/ip-ranges/<int:pk>/available-ips/ | netbox/ipam/api/views.py::IPRangeAvailableIPAddressesView | netbox/ipam/api/urls.py:38 | ip-ranges/<int:pk>/available-ips/ |
|  | netbox | GET\|POST | /api/ipam/prefixes/<int:pk>/available-prefixes/ | netbox/ipam/api/views.py::AvailablePrefixesView | netbox/ipam/api/urls.py:43 | prefixes/<int:pk>/available-prefixes/ |
|  | netbox | GET\|POST | /api/ipam/prefixes/<int:pk>/available-ips/ | netbox/ipam/api/views.py::PrefixAvailableIPAddressesView | netbox/ipam/api/urls.py:48 | prefixes/<int:pk>/available-ips/ |
|  | netbox | GET\|POST | /api/ipam/vlan-groups/<int:pk>/available-vlans/ | netbox/ipam/api/views.py::AvailableVLANsView | netbox/ipam/api/urls.py:53 | vlan-groups/<int:pk>/available-vlans/ |
|  | netbox | GET | /api/tenancy/ | netbox/tenancy/api/views.py::TenancyRootView | netbox/tenancy/api/urls.py:6 | TenancyRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/tenant-groups/ | netbox/tenancy/api/views.py::TenantGroupViewSet | netbox/tenancy/api/urls.py:9 | tenant-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/tenants/ | netbox/tenancy/api/views.py::TenantViewSet | netbox/tenancy/api/urls.py:10 | tenants |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/contact-groups/ | netbox/tenancy/api/views.py::ContactGroupViewSet | netbox/tenancy/api/urls.py:13 | contact-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/contact-roles/ | netbox/tenancy/api/views.py::ContactRoleViewSet | netbox/tenancy/api/urls.py:14 | contact-roles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/contacts/ | netbox/tenancy/api/views.py::ContactViewSet | netbox/tenancy/api/urls.py:15 | contacts |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/tenancy/contact-assignments/ | netbox/tenancy/api/views.py::ContactAssignmentViewSet | netbox/tenancy/api/urls.py:16 | contact-assignments |
|  | netbox | GET | /api/users/ | netbox/users/api/views.py::UsersRootView | netbox/users/api/urls.py:8 | UsersRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/users/ | netbox/users/api/views.py::UserViewSet | netbox/users/api/urls.py:10 | users |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/groups/ | netbox/users/api/views.py::GroupViewSet | netbox/users/api/urls.py:11 | groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/tokens/ | netbox/users/api/views.py::TokenViewSet | netbox/users/api/urls.py:12 | tokens |
|  | netbox | POST | /api/users/tokens/provision/ | netbox/users/api/views.py::TokenProvisionView | netbox/users/api/urls.py:20 | tokens/provision/ |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/permissions/ | netbox/users/api/views.py::ObjectPermissionViewSet | netbox/users/api/urls.py:13 | permissions |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/owner-groups/ | netbox/users/api/views.py::OwnerGroupViewSet | netbox/users/api/urls.py:14 | owner-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/users/owners/ | netbox/users/api/views.py::OwnerViewSet | netbox/users/api/urls.py:15 | owners |
| router | netbox | GET\|PATCH | /api/users/config/ | netbox/users/api/views.py::UserConfigViewSet | netbox/users/api/urls.py:16 | config |
|  | netbox | GET | /api/virtualization/ | netbox/virtualization/api/views.py::VirtualizationRootView | netbox/virtualization/api/urls.py:6 | VirtualizationRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/cluster-types/ | netbox/virtualization/api/views.py::ClusterTypeViewSet | netbox/virtualization/api/urls.py:9 | cluster-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/cluster-groups/ | netbox/virtualization/api/views.py::ClusterGroupViewSet | netbox/virtualization/api/urls.py:10 | cluster-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/clusters/ | netbox/virtualization/api/views.py::ClusterViewSet | netbox/virtualization/api/urls.py:11 | clusters |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/virtual-machine-types/ | netbox/virtualization/api/views.py::VirtualMachineTypeViewSet | netbox/virtualization/api/urls.py:14 | virtual-machine-types |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/virtual-machines/ | netbox/virtualization/api/views.py::VirtualMachineViewSet | netbox/virtualization/api/urls.py:17 | virtual-machines |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/interfaces/ | netbox/virtualization/api/views.py::VMInterfaceViewSet | netbox/virtualization/api/urls.py:18 | interfaces |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/virtualization/virtual-disks/ | netbox/virtualization/api/views.py::VirtualDiskViewSet | netbox/virtualization/api/urls.py:19 | virtual-disks |
|  | netbox | GET | /api/vpn/ | netbox/vpn/api/views.py::VPNRootView | netbox/vpn/api/urls.py:6 | VPNRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/ike-policies/ | netbox/vpn/api/views.py::IKEPolicyViewSet | netbox/vpn/api/urls.py:7 | ike-policies |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/ike-proposals/ | netbox/vpn/api/views.py::IKEProposalViewSet | netbox/vpn/api/urls.py:8 | ike-proposals |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/ipsec-policies/ | netbox/vpn/api/views.py::IPSecPolicyViewSet | netbox/vpn/api/urls.py:9 | ipsec-policies |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/ipsec-proposals/ | netbox/vpn/api/views.py::IPSecProposalViewSet | netbox/vpn/api/urls.py:10 | ipsec-proposals |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/ipsec-profiles/ | netbox/vpn/api/views.py::IPSecProfileViewSet | netbox/vpn/api/urls.py:11 | ipsec-profiles |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/tunnel-groups/ | netbox/vpn/api/views.py::TunnelGroupViewSet | netbox/vpn/api/urls.py:12 | tunnel-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/tunnels/ | netbox/vpn/api/views.py::TunnelViewSet | netbox/vpn/api/urls.py:13 | tunnels |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/tunnel-terminations/ | netbox/vpn/api/views.py::TunnelTerminationViewSet | netbox/vpn/api/urls.py:14 | tunnel-terminations |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/l2vpns/ | netbox/vpn/api/views.py::L2VPNViewSet | netbox/vpn/api/urls.py:15 | l2vpns |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/vpn/l2vpn-terminations/ | netbox/vpn/api/views.py::L2VPNTerminationViewSet | netbox/vpn/api/urls.py:16 | l2vpn-terminations |
|  | netbox | GET | /api/wireless/ | netbox/wireless/api/views.py::WirelessRootView | netbox/wireless/api/urls.py:6 | WirelessRootView |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/wireless/wireless-lan-groups/ | netbox/wireless/api/views.py::WirelessLANGroupViewSet | netbox/wireless/api/urls.py:8 | wireless-lan-groups |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/wireless/wireless-lans/ | netbox/wireless/api/views.py::WirelessLANViewSet | netbox/wireless/api/urls.py:9 | wireless-lans |
| router | netbox | GET\|POST\|PUT\|PATCH\|DELETE | /api/wireless/wireless-links/ | netbox/wireless/api/views.py::WirelessLinkViewSet | netbox/wireless/api/urls.py:10 | wireless-links |

### page

| module | template | rendered_by | at | route | title |
| --- | --- | --- | --- | --- | --- |
| netbox | netbox/templates/login.html | netbox/account/views.py::LoginView | netbox/account/views.py:49 | /login/ |  |
| netbox | netbox/templates/home.html | netbox/netbox/views/misc.py::HomeView | netbox/netbox/views/misc.py:43 | / | Home |
| netbox | netbox/templates/search.html | netbox/netbox/views/misc.py::SearchView | netbox/netbox/views/misc.py:131 | /search/ |  |
| netbox | netbox/templates/graphql/graphiql.html | netbox/netbox/graphql/views.py::NetBoxGraphQLView | netbox/netbox/graphql/views.py:14 | /graphql/ |  |
| netbox | netbox/templates/account/profile.html | netbox/account/views.py::ProfileView | netbox/account/views.py:235 | /user/profile/ |  |
| netbox | netbox/templates/account/preferences.html | netbox/account/views.py::UserConfigView | netbox/account/views.py:252 | /user/preferences/ |  |
| netbox | netbox/templates/account/password.html | netbox/account/views.py::ChangePasswordView | netbox/account/views.py:293 | /user/password/ |  |
| netbox | netbox/templates/account/bookmarks.html | netbox/account/views.py::BookmarkListView | netbox/account/views.py:328 | /user/bookmarks/ |  |
| netbox | netbox/templates/account/notifications.html | netbox/account/views.py::NotificationListView | netbox/account/views.py:345 | /user/notifications/ |  |
| netbox | netbox/templates/account/subscriptions.html | netbox/account/views.py::SubscriptionListView | netbox/account/views.py:358 | /user/subscriptions/ |  |
| netbox | netbox/templates/account/usertoken_edit.html | netbox/account/views.py::UserTokenEditView | netbox/account/views.py:425 | /user/api-tokens/add/ |  |
| netbox | netbox/templates/generic/object_list.html | netbox/netbox/views/generic/bulk_views.py::ObjectListView | netbox/netbox/views/generic/bulk_views.py:99 | every list of objects |  |
| netbox | netbox/templates/generic/object.html | netbox/netbox/views/generic/object_views.py::ObjectView | netbox/netbox/views/generic/object_views.py:40 | the page of an object, unless its model has its own template |  |
| netbox | netbox/templates/generic/object_children.html | netbox/netbox/views/generic/object_views.py::ObjectChildrenView | netbox/netbox/views/generic/object_views.py:110 | the tab with the children of an object |  |
| netbox | netbox/templates/generic/object_edit.html | netbox/netbox/views/generic/object_views.py::ObjectEditView | netbox/netbox/views/generic/object_views.py:190 | every add and edit form |  |
| netbox | netbox/templates/generic/object_delete.html | netbox/netbox/views/generic/object_views.py::ObjectDeleteView | netbox/netbox/views/generic/object_views.py:381 | every delete confirmation |  |
| netbox | netbox/templates/generic/bulk_import.html | netbox/netbox/views/generic/bulk_views.py::BulkImportView | netbox/netbox/views/generic/bulk_views.py:484 | every import |  |
| netbox | netbox/templates/generic/bulk_edit.html | netbox/netbox/views/generic/bulk_views.py::BulkEditView | netbox/netbox/views/generic/bulk_views.py:810 | every bulk edit |  |
| netbox | netbox/templates/generic/bulk_rename.html | netbox/netbox/views/generic/bulk_views.py::BulkRenameView | netbox/netbox/views/generic/bulk_views.py:1054 | every bulk rename |  |
| netbox | netbox/templates/generic/bulk_delete.html | netbox/netbox/views/generic/bulk_views.py::BulkDeleteView | netbox/netbox/views/generic/bulk_views.py:1197 | every bulk delete |  |
| netbox | netbox/templates/generic/bulk_add_component.html | netbox/netbox/views/generic/bulk_views.py::BulkComponentCreateView | netbox/netbox/views/generic/bulk_views.py:1325 | /dcim/devices/*/add/ |  |
| netbox | netbox/templates/tenancy/object_contacts.html | netbox/netbox/views/generic/feature_views.py::ObjectContactsView | netbox/netbox/views/generic/feature_views.py:272 | the Contacts tab of an object |  |
| netbox | netbox/templates/extras/object_configcontext.html | netbox/extras/views.py::ObjectConfigContextView | netbox/extras/views.py:1170 | /dcim/devices/<int:pk>/config-context/ |  |
| netbox | netbox/templates/extras/object_render_config.html | netbox/extras/views.py::ObjectRenderConfigView | netbox/extras/views.py:1277 | /dcim/devices/<int:pk>/render-config/ |  |
| netbox | netbox/templates/extras/script_list.html | netbox/extras/views.py::ScriptListView | netbox/extras/views.py:1691 | /extras/scripts/ |  |
| netbox | netbox/templates/extras/script.html | netbox/extras/views.py::ScriptView | netbox/extras/views.py:1731 | /extras/scripts/<int:pk>/ |  |
| netbox | netbox/templates/extras/dashboard/reset.html | netbox/extras/views.py::DashboardResetView | netbox/extras/views.py:1497 | /extras/dashboard/reset/ |  |
| netbox | netbox/templates/extras/dashboard/widget_add.html | netbox/extras/views.py::DashboardWidgetAddView | netbox/extras/views.py:1524 | /extras/dashboard/widgets/add/ |  |
| netbox | netbox/templates/extras/dashboard/widget_config.html | netbox/extras/views.py::DashboardWidgetConfigView | netbox/extras/views.py:1574 | /extras/dashboard/widgets/<uuid:id>/configure/ |  |
| netbox | netbox/templates/extras/tableconfig_edit.html | netbox/extras/views.py::TableConfigEditView | netbox/extras/views.py:489 | /extras/table-configs/add/ |  |
| netbox | netbox/templates/core/system.html | netbox/core/views.py::SystemView | netbox/core/views.py:782 | /core/system/ |  |
| netbox | netbox/templates/core/plugin_list.html | netbox/core/views.py::PluginListView | netbox/core/views.py:889 | /core/plugins/ |  |
| netbox | netbox/templates/core/rq_queue_list.html | netbox/core/views.py::BackgroundQueueListView | netbox/core/views.py:538 | /core/background-queues/ |  |
| netbox | netbox/templates/core/configrevision_restore.html | netbox/core/views.py::ConfigRevisionRestoreView | netbox/core/views.py:505 | /core/config-revisions/<int:pk>/restore/ |  |
| netbox | netbox/templates/core/objectchange_list.html | netbox/core/views.py::ObjectChangeListView | netbox/core/views.py:335 | /core/changelog/ |  |
| netbox | netbox/templates/core/job/log.html | netbox/core/views.py::JobLogView | netbox/core/views.py:271 | /core/jobs/<int:pk>/log/ |  |
| netbox | netbox/templates/dcim/cable_edit.html | netbox/dcim/views.py::CableEditView | netbox/dcim/views.py:5052 | /dcim/cables/add/ |  |
| netbox | netbox/templates/dcim/cable_trace.html | netbox/dcim/views.py::PathTraceView | netbox/dcim/views.py:180 | /dcim/interfaces/<int:pk>/trace/ |  |
| netbox | netbox/templates/dcim/connections_list.html | netbox/dcim/views.py::InterfaceConnectionsListView | netbox/dcim/views.py:5154 | /dcim/interface-connections/ |  |
| netbox | netbox/templates/dcim/device_edit.html | netbox/dcim/views.py::DeviceEditView | netbox/dcim/views.py:3041 | /dcim/devices/add/ |  |
| netbox | netbox/templates/dcim/device/interfaces.html | netbox/dcim/views.py::DeviceInterfacesView | netbox/dcim/views.py:3152 | /dcim/devices/<int:pk>/interfaces/ |  |
| netbox | netbox/templates/dcim/rack_list.html | netbox/dcim/views.py::RackListView | netbox/dcim/views.py:1071 | /dcim/racks/ |  |
| netbox | netbox/templates/ipam/prefix_list.html | netbox/ipam/views.py::PrefixListView | netbox/ipam/views.py:795 | /ipam/prefixes/ |  |
| netbox | netbox/templates/ipam/prefix/ip_addresses.html | netbox/ipam/views.py::PrefixIPAddressesView | netbox/ipam/views.py:938 | /ipam/prefixes/<int:pk>/ip-addresses/ |  |
| netbox | netbox/templates/ipam/ipaddress_edit.html | netbox/ipam/views.py::IPAddressEditView | netbox/ipam/views.py:1203 | /ipam/ip-addresses/add/ |  |
| netbox | netbox/templates/users/token_edit.html | netbox/users/views.py::TokenEditView | netbox/users/views.py:67 | /users/tokens/add/ |  |
| netbox | netbox/templates/virtualization/cluster_add_devices.html | netbox/virtualization/views.py::ClusterAddDevicesView | netbox/virtualization/views.py:355 | /virtualization/clusters/<int:pk>/devices/add/ |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Sign In | netbox/templates/login.html | netbox/templates/login.html:42 | POST /login/ |  |
| {provider} (single sign-on) | netbox/templates/login.html | netbox/templates/login.html:94 | POST /oauth/begin/<backend>/ asking for JSON, then goes to the provider | netbox/project-static/src/sso.ts:92 |
| Search box | netbox/templates/base/layout.html | netbox/templates/base/layout.html:83 | GET /search/ |  |
| Bell (notifications) | netbox/templates/inc/user_menu.html | netbox/templates/inc/user_menu.html:15 | GET /extras/notifications/ (HTMX) |  |
| Dismiss all | netbox/templates/htmx/notifications.html | netbox/templates/htmx/notifications.html:5 | GET /extras/notifications/dismiss-all/ (HTMX) |  |
| Dismiss | netbox/templates/htmx/notifications.html | netbox/templates/htmx/notifications.html:29 | GET /extras/notifications/<int:pk>/dismiss/ (HTMX) |  |
| Unlock Dashboard | netbox/templates/home.html | netbox/templates/home.html:39 | lets the widgets be moved | netbox/project-static/src/dashboard.ts:62 |
| Lock Dashboard | netbox/templates/home.html | netbox/templates/home.html:48 | fixes the widgets | netbox/project-static/src/dashboard.ts:54 |
| Add Widget | netbox/templates/home.html | netbox/templates/home.html:53 | GET /extras/dashboard/widgets/add/ (HTMX) |  |
| Save Layout | netbox/templates/home.html | netbox/templates/home.html:62 | PATCH /api/extras/dashboard/ | netbox/project-static/src/dashboard.ts:72 |
| Reset Dashboard | netbox/templates/home.html | netbox/templates/home.html:65 | GET /extras/dashboard/reset/ |  |
| Configure widget | netbox/templates/extras/dashboard/widget.html | netbox/templates/extras/dashboard/widget.html:16 | GET /extras/dashboard/widgets/<uuid:id>/configure/ (HTMX) |  |
| Delete widget | netbox/templates/extras/dashboard/widget.html | netbox/templates/extras/dashboard/widget.html:31 | GET /extras/dashboard/widgets/<uuid:id>/delete/ (HTMX) |  |
| Mark Planned | netbox/templates/dcim/inc/cable_toggle_buttons.html | netbox/templates/dcim/inc/cable_toggle_buttons.html:3 | PATCH of the cable's API address | netbox/project-static/src/buttons/connectionToggle.ts:31 |
| Mark Installed | netbox/templates/dcim/inc/cable_toggle_buttons.html | netbox/templates/dcim/inc/cable_toggle_buttons.html:6 | PATCH of the cable's API address | netbox/project-static/src/buttons/connectionToggle.ts:34 |
| Choice fields that load from the API | netbox/project-static/src/select/classes/dynamicTomSelect.ts | netbox/project-static/src/select/classes/dynamicTomSelect.ts:142 | GET of the list of the related objects in the REST API |  |
| Object selector | netbox/utilities/templates/widgets/apiselect.html | netbox/utilities/templates/widgets/apiselect.html:13 | GET /htmx/object-selector/ (HTMX) |  |
| Quick add | netbox/utilities/templates/widgets/apiselect.html | netbox/utilities/templates/widgets/apiselect.html:28 | GET of the add form of the related model (HTMX) |  |
| Markdown preview | netbox/utilities/templates/widgets/markdown_input.html | netbox/utilities/templates/widgets/markdown_input.html:10 | POST /extras/render/markdown/ (HTMX) |  |
| Quick search of a table | netbox/templates/inc/table_controls_htmx.html | netbox/templates/inc/table_controls_htmx.html:13 | GET of the same list (HTMX) |  |
| Page number | netbox/templates/inc/paginator.html | netbox/templates/inc/paginator.html:38 | GET of the same list (HTMX) |  |
| Column header | netbox/templates/inc/table_htmx.html | netbox/templates/inc/table_htmx.html:23 | GET of the same list, sorted (HTMX) |  |
| Save table configuration | netbox/project-static/src/tableConfig.ts | netbox/project-static/src/tableConfig.ts:126 | PATCH /api/users/config/ | netbox/project-static/src/tableConfig.ts:41 |
| Delete | netbox/utilities/templates/buttons/delete.html | netbox/utilities/templates/buttons/delete.html:2 | GET of the delete confirmation of the object (HTMX) |  |
| Database schema | netbox/templates/core/system.html | netbox/templates/core/system.html:183 | GET /core/system/db-schema/ (HTMX) |  |
| Script result refresh | netbox/templates/extras/script_result.html | netbox/templates/extras/script_result.html:101 | GET /extras/scripts/results/<int:job_pk>/ every five seconds until the job ends (HTMX) |  |
| Colour mode | netbox/project-static/src/colorMode.ts | netbox/project-static/src/colorMode.ts:118 | switches light and dark, kept in the browser's storage |  |
| Generate slug | netbox/project-static/src/buttons/reslug.ts | netbox/project-static/src/buttons/reslug.ts:44 | fills the slug from the name, in the browser |  |
| Show or hide a secret | netbox/project-static/src/buttons/secretToggle.ts | netbox/project-static/src/buttons/secretToggle.ts:74 | toggles the value, in the browser |  |
| Keyboard shortcuts | netbox/project-static/src/hotkeys.ts | netbox/project-static/src/hotkeys.ts:28 | moves the focus, in the browser |  |

### main

| module | symbol | how |
| --- | --- | --- |
| netbox | netbox/netbox/wsgi.py::application | Gunicorn or uWSGI loads netbox.wsgi |
| netbox | netbox/manage.py | python manage.py <command> |
| netbox | netbox/netbox/cli.py::main | console script netbox of the installed package |
| netbox | netbox/netbox/__main__.py | python -m netbox |
| netbox | netbox/generate_secret_key.py | python generate_secret_key.py |
| netbox/project-static | netbox/project-static/src/index.ts | bundled into dist/netbox.js, loaded by every page |
| netbox/project-static | netbox/project-static/bundle.cjs::bundleAll | yarn bundle |
| netbox | .github/scripts/triage_issue.py::main | run by the issue triage workflow |

### command

| name | module | symbol |
| --- | --- | --- |
| rqworker | netbox | netbox/core/management/commands/rqworker.py::Command |
| upgrade | netbox | netbox/core/management/commands/upgrade.py::Command |
| syncdatasource | netbox | netbox/core/management/commands/syncdatasource.py::Command |
| nbshell | netbox | netbox/core/management/commands/nbshell.py::Command |
| makemigrations | netbox | netbox/core/management/commands/makemigrations.py::Command |
| buildschema | netbox | netbox/dcim/management/commands/buildschema.py::Command |
| trace_paths | netbox | netbox/dcim/management/commands/trace_paths.py::Command |
| populate_image_sizes | netbox | netbox/extras/management/commands/populate_image_sizes.py::Command |
| rebuild_config_context_cache | netbox | netbox/extras/management/commands/rebuild_config_context_cache.py::Command |
| reindex | netbox | netbox/extras/management/commands/reindex.py::Command |
| renaturalize | netbox | netbox/extras/management/commands/renaturalize.py::Command |
| runscript | netbox | netbox/extras/management/commands/runscript.py::Command |
| webhook_receiver | netbox | netbox/extras/management/commands/webhook_receiver.py::Command |
| rebuild_prefixes | netbox | netbox/ipam/management/commands/rebuild_prefixes.py::Command |
| calculate_cached_counts | netbox | netbox/utilities/management/commands/calculate_cached_counts.py::Command |
| rebuild_ltree_paths | netbox | netbox/utilities/management/commands/rebuild_ltree_paths.py::Command |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| netbox | system housekeeping: census report, expired sessions, change records, jobs, new releases | netbox/core/jobs.py::SystemHousekeepingJob | netbox/core/jobs.py:61 | a day | netbox/core/management/commands/rqworker.py:25 |  |
| netbox | recovery of search updates that were never applied | netbox/netbox/search/jobs.py::SearchCacheSafetyNetJob | netbox/netbox/search/jobs.py:49 | 5 minutes | netbox/core/management/commands/rqworker.py:25 |  |
| netbox | synchronization of a data source at its own interval | netbox/core/jobs.py::SyncDataSourceJob | netbox/core/signals.py:319 | the sync_interval of the data source, in minutes |  |  |
| netbox | a custom script run at a time or at an interval | netbox/extras/jobs.py::ScriptJob | netbox/extras/views.py:1760 | the interval of the form, in minutes |  |  |
| netbox | update of the source translation strings |  | .github/workflows/update-translation-strings.yml:5 | every day at 05:00 UTC |  | Github Actions |
| netbox | closing of stale issues and pull requests |  | .github/workflows/close-stale-issues.yml:6 | every day at 04:00 UTC |  | Github Actions |
| netbox | closing of incomplete issues |  | .github/workflows/close-incomplete-issues.yml:6 | every day at 04:15 UTC |  | Github Actions |
| netbox | locking of old threads |  | .github/workflows/lock-threads.yml:6 | every day at 03:00 UTC |  | Github Actions |
| netbox | CodeQL analysis |  | .github/workflows/codeql.yml:9 | every Thursday at 16:38 UTC |  | Github Actions |

### job

| module | what | symbol | at |
| --- | --- | --- | --- |
| netbox | synchronization of a data source | netbox/core/jobs.py::SyncDataSourceJob.run | netbox/core/jobs.py:41 |
| netbox | run of a custom script | netbox/extras/jobs.py::ScriptJob.run | netbox/extras/jobs.py:263 |
| netbox | sending of a webhook | netbox/extras/webhooks.py::send_webhook | netbox/extras/webhooks.py:48 |
| netbox | rendering of config contexts | netbox/extras/jobs.py::RenderConfigContextJob | netbox/extras/jobs.py:48 |
| netbox | provisioning of a custom field | netbox/extras/jobs.py::CustomFieldProvisioningJob | netbox/extras/jobs.py:230 |
| netbox | purge of a custom field | netbox/extras/jobs.py::CustomFieldPurgeJob | netbox/extras/jobs.py:244 |
| netbox | update of the search index | netbox/netbox/search/jobs.py::SearchCacheJob | netbox/netbox/search/jobs.py:13 |
| netbox | a page replayed in the background | netbox/netbox/jobs.py::AsyncViewJob | netbox/netbox/jobs.py:281 |
| netbox | a bulk API write replayed in the background | netbox/netbox/jobs.py::AsyncAPIJob | netbox/netbox/jobs.py:300 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| netbox | netbox/netbox/middleware.py::CoreMiddleware | netbox/netbox/settings.py:544 | on every request: request id, event tracking, error handling |
| netbox | netbox/netbox/middleware.py::RemoteUserMiddleware | netbox/netbox/settings.py:543 | on every request, when remote authentication is enabled |
| netbox | netbox/netbox/middleware.py::MaintenanceModeMiddleware | netbox/netbox/settings.py:545 | on every request, when maintenance mode is on |
| netbox | netbox/netbox/middleware.py::SocialAuthExceptionMiddleware | netbox/netbox/settings.py:546 | on an error of single sign-on |
| netbox | netbox/netbox/middleware.py::PrometheusBeforeMiddleware | netbox/netbox/settings.py:558 | on every request, when metrics are enabled |
| netbox | netbox/netbox/context_managers.py::event_tracking | netbox/netbox/context_managers.py:9 | around every request and every replayed job: queues the events, then flushes them |
| netbox | netbox/core/signals.py::handle_changed_object | netbox/core/signals.py:106 | after an object is saved |
| netbox | netbox/core/signals.py::handle_deleted_object | netbox/core/signals.py:190 | before an object is deleted |
| netbox | netbox/core/signals.py::enqueue_sync_job | netbox/core/signals.py:311 | after a data source is saved |
| netbox | netbox/core/signals.py::auto_sync | netbox/core/signals.py:334 | after a data source is synchronized |
| netbox | netbox/core/signals.py::update_config | netbox/core/signals.py:393 | after a config revision is saved |
| netbox | netbox/netbox/search/signals.py::caching_handler | netbox/netbox/search/signals.py:16 | after an object is saved |
| netbox | netbox/netbox/search/signals.py::removal_handler | netbox/netbox/search/signals.py:25 | after an object is deleted |
| netbox | netbox/extras/signals.py::notify_object_changed | netbox/extras/signals.py:478 | after an object is changed, before it is deleted |
| netbox | netbox/extras/signals.py::process_job_start_event_rules | netbox/extras/signals.py:438 | when a job starts |
| netbox | netbox/extras/signals.py::process_job_end_event_rules | netbox/extras/signals.py:456 | when a job ends |
| netbox | netbox/dcim/signals.py::update_connected_endpoints | netbox/dcim/signals.py:264 | after a cable is saved |
| netbox | netbox/dcim/signals.py::retrace_cable_paths | netbox/dcim/signals.py:301 | after a cable is deleted |
| netbox | netbox/users/signals.py::create_userconfig | netbox/users/signals.py:57 | after a user is created |

### event

| what | at | runs_in |
| --- | --- | --- |
| CI, on a push to main or feature and on every pull request | .github/workflows/ci.yml:4 | Github Actions |
| Build and publish Python package, on a v* tag, by hand and on a pull request that touches the package | .github/workflows/release.yml:26 | Github Actions |
| CodeQL, on push and pull request to main and feature | .github/workflows/codeql.yml:5 | Github Actions |
| Claude Code, on a comment or review that mentions it | .github/workflows/claude.yml:19 | Github Actions |
| Claude Issue Triage, when an issue is opened | .github/workflows/claude-issue-triage.yml:5 | Github Actions |
| Enforce issue templates, when an issue is opened without a label | .github/workflows/enforce-issue-labels.yml:6 | Github Actions |
| Enforce milestone on close, when an issue is closed | .github/workflows/enforce-milestone.yml:6 | Github Actions |
| Vouch - Check PR, when a pull request is opened | .github/workflows/vouch-check-pr.yml:6 | Github Actions |
| Vouch - Manage by discussion, when a discussion is commented | .github/workflows/vouch-manage-by-discussion.yml:6 | Github Actions |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| netbox | netbox/account/tests.py | django test | 1 |
| netbox | netbox/circuits/tests | django test | 7 |
| netbox | netbox/core/tests | django test | 14 |
| netbox | netbox/dcim/tests | django test | 17 |
| netbox | netbox/extras/tests | django test | 24 |
| netbox | netbox/ipam/tests | django test | 12 |
| netbox | netbox/netbox/tests | django test | 27 |
| netbox | netbox/tenancy/tests | django test | 5 |
| netbox | netbox/users/tests | django test | 7 |
| netbox | netbox/utilities/tests | django test | 30 |
| netbox | netbox/virtualization/tests | django test | 6 |
| netbox | netbox/vpn/tests | django test | 5 |
| netbox | netbox/wireless/tests | django test | 6 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | built_at |
| --- | --- | --- | --- | --- | --- | --- |
| netbox | POST | /login/ |  | netbox/templates/login.html:42 | netbox/account/views.py::LoginView |  |
| netbox | POST | /oauth/begin/<str:backend>/ | netbox/project-static | netbox/project-static/src/sso.ts:62 | netbox/account/views.py::SocialAuthBeginView | netbox/templates/login.html:94 |
| netbox | GET | /search/ |  | netbox/templates/base/layout.html:83 | netbox/netbox/views/misc.py::SearchView |  |
| netbox | GET | /media-failure/ |  | netbox/templates/base/base.html:57 | netbox/netbox/views/errors.py::StaticMediaFailureView |  |
| netbox | GET | /extras/notifications/ |  | netbox/templates/inc/user_menu.html:15 | netbox/extras/views.py::NotificationsView |  |
| netbox | GET | /extras/notifications/dismiss-all/ |  | netbox/templates/htmx/notifications.html:5 | netbox/extras/views.py::NotificationDismissAllView |  |
| netbox | GET | /extras/notifications/<int:pk>/dismiss/ |  | netbox/templates/htmx/notifications.html:29 | netbox/extras/views.py::NotificationDismissView |  |
| netbox | GET | /extras/dashboard/widgets/add/ |  | netbox/templates/home.html:54 | netbox/extras/views.py::DashboardWidgetAddView |  |
| netbox | POST | /extras/dashboard/widgets/add/ |  | netbox/templates/extras/dashboard/widget_add.html:4 | netbox/extras/views.py::DashboardWidgetAddView |  |
| netbox | PATCH | /api/extras/dashboard/ | netbox/project-static | netbox/project-static/src/dashboard.ts:26 | netbox/extras/api/views.py::DashboardView | netbox/templates/home.html:62 |
| netbox | GET | /extras/dashboard/reset/ |  | netbox/templates/home.html:65 | netbox/extras/views.py::DashboardResetView |  |
| netbox | GET | /extras/dashboard/widgets/<uuid:id>/configure/ |  | netbox/templates/extras/dashboard/widget.html:16 | netbox/extras/views.py::DashboardWidgetConfigView |  |
| netbox | POST | /extras/dashboard/widgets/<uuid:id>/configure/ |  | netbox/templates/extras/dashboard/widget_config.html:4 | netbox/extras/views.py::DashboardWidgetConfigView |  |
| netbox | GET | /extras/dashboard/widgets/<uuid:id>/delete/ |  | netbox/templates/extras/dashboard/widget.html:31 | netbox/extras/views.py::DashboardWidgetDeleteView |  |
| netbox | PATCH | /api/dcim/cables/<int:pk>/ | netbox/project-static | netbox/project-static/src/buttons/connectionToggle.ts:16 | netbox/dcim/api/views.py::CableViewSet | netbox/templates/dcim/inc/cable_toggle_buttons.html:3 |
| netbox | PATCH | /api/users/config/ | netbox/project-static | netbox/project-static/src/tableConfig.ts:41 | netbox/users/api/views.py::UserConfigViewSet.patch |  |
| netbox | GET | /api/<app>/<objects>/ | netbox/project-static | netbox/project-static/src/select/classes/dynamicTomSelect.ts:142 | netbox/netbox/api/viewsets/__init__.py::NetBoxModelViewSet | netbox/utilities/forms/fields/dynamic.py:187 |
| netbox | GET | /api/dcim/racks/<int:pk>/elevation/ |  | netbox/templates/dcim/inc/rack_elevation.html:4 | netbox/dcim/api/views.py::RackViewSet.elevation |  |
| netbox | GET | /api/dcim/interfaces/<int:pk>/trace/ |  | netbox/dcim/views.py:223 | netbox/dcim/api/views.py::PathEndpointMixin.trace |  |
| netbox | GET | /core/system/db-schema/ |  | netbox/templates/core/system.html:183 | netbox/core/views.py::SystemDBSchemaView |  |
| netbox | GET | /extras/scripts/results/<int:job_pk>/ |  | netbox/templates/extras/script_result.html:101 | netbox/extras/views.py::ScriptResultView |  |
| netbox | GET | /extras/scripts/results/<int:job_pk>/ |  | netbox/templates/extras/htmx/script_result.html:45 | netbox/extras/views.py::ScriptResultView |  |
| netbox | GET | /htmx/object-selector/ |  | netbox/templates/htmx/object_selector.html:20 | netbox/netbox/views/htmx.py::ObjectSelectorView |  |
| netbox | GET | /htmx/object-selector/ |  | netbox/utilities/templates/widgets/apiselect.html:13 | netbox/netbox/views/htmx.py::ObjectSelectorView |  |
| netbox | POST | /extras/render/markdown/ |  | netbox/utilities/templates/widgets/markdown_input.html:10 | netbox/extras/views.py::RenderMarkdownView |  |
| netbox | POST | /graphql/ | netbox-graphiql | netbox/templates/graphql/graphiql.html:125 | netbox/netbox/graphql/views.py::NetBoxGraphQLView | netbox/templates/graphql/graphiql.html:106 |

## 11. Calls to external services

| method | to | what | caller |
| --- | --- | --- | --- |
| GET | NetBox Census | version, Python version and deployment id, once a day | netbox/core/jobs.py:102 |
| GET | github | the releases, at RELEASE_CHECK_URL | netbox/core/jobs.py:209 |
| GET | NetBox plugin catalog | the first page of the catalog | netbox/core/plugins.py:143 |
| GET | NetBox plugin catalog | the following pages | netbox/core/plugins.py:155 |
|  | Webhook receiver | the request of a webhook, with the method, headers and body it declares | netbox/extras/webhooks.py:139 |
| GET | RSS feed | the feed of a dashboard widget | netbox/extras/dashboard/widgets.py:381 |
|  | Git repository | shallow clone of a data source | netbox/core/data_backends.py:133 |
|  | aws.s3 | list of the objects of a data source | netbox/core/data_backends.py:190 |
|  | aws.s3 | download of one object | netbox/core/data_backends.py:194 |
|  | Identity provider | redirect to the provider's login | netbox/account/views.py:214 |
|  | LDAP directory | bind and group search, by django-auth-ldap | netbox/netbox/authentication/__init__.py:360 |
|  | LDAP directory | refresh of the user behind a token | netbox/netbox/api/authentication.py:118 |
|  | sentry | start of the SDK, when SENTRY_ENABLED is true | netbox/netbox/settings.py:709 |
|  | Mail server | a message to a user; nothing in the project calls it | netbox/users/models/users.py:201 |
| GET | NetBox Copilot | the loader script, by the browser | netbox/templates/base/base.html:73 |
| GET | gcp.maps | a link opened by the browser, with the address or coordinates | netbox/netbox/ui/attrs.py:51 |
|  | postgresql | SELECT version(), outside the ORM | netbox/core/views.py:718 |
|  | redis | HSET of the objects to index, outside Django's cache and RQ | netbox/netbox/search/deferred.py:220 |
| POST | anthropic | messages of the issue triage | .github/scripts/triage_issue.py:103 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/dcim_site | postgres table | netbox/dcim/models/sites.py::Site | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/netbox/views/generic/bulk_views.py::BulkImportView, netbox/dcim/api/views.py::SiteViewSet | netbox/dcim/views.py::SiteListView, netbox/dcim/views.py::SiteView, netbox/dcim/api/views.py::SiteViewSet, netbox/dcim/graphql/schema.py::DCIMQuery |
| postgres/dcim_rack | postgres table | netbox/dcim/models/racks.py::Rack | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/dcim/api/views.py::RackViewSet | netbox/dcim/views.py::RackListView, netbox/dcim/views.py::RackElevationListView, netbox/dcim/api/views.py::RackViewSet.elevation |
| postgres/dcim_device | postgres table, with the pre-rendered config context | netbox/dcim/models/devices.py::Device | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/dcim/views.py::DeviceBulkImportView, netbox/dcim/api/views.py::DeviceViewSet, netbox/extras/cache.py::invalidate_config_context_for_objects, netbox/extras/jobs.py::RenderConfigContextJob | netbox/dcim/views.py::DeviceListView, netbox/dcim/views.py::DeviceView, netbox/dcim/views.py::DeviceRenderConfigView, netbox/dcim/api/views.py::DeviceViewSet |
| postgres/dcim_cable | postgres table | netbox/dcim/models/cables.py::Cable | entità | netbox/dcim/views.py::CableEditView, netbox/dcim/api/views.py::CableViewSet | netbox/dcim/views.py::CableListView, netbox/dcim/signals.py::update_connected_endpoints |
| postgres/dcim_cablepath | postgres table | netbox/dcim/models/cables.py::CablePath | entità | netbox/dcim/signals.py::update_connected_endpoints, netbox/dcim/signals.py::retrace_cable_paths, netbox/dcim/management/commands/trace_paths.py::Command | netbox/dcim/views.py::PathTraceView, netbox/dcim/api/views.py::PassThroughPortMixin.paths |
| postgres/ipam_prefix | postgres table | netbox/ipam/models/ip.py::Prefix | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/ipam/api/views.py::AvailablePrefixesView, netbox/ipam/management/commands/rebuild_prefixes.py::Command | netbox/ipam/views.py::PrefixListView, netbox/ipam/api/views.py::PrefixAvailableIPAddressesView |
| postgres/ipam_ipaddress | postgres table | netbox/ipam/models/ip.py::IPAddress | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/ipam/api/views.py::AvailableIPAddressesView | netbox/ipam/views.py::IPAddressListView, netbox/ipam/views.py::PrefixIPAddressesView |
| postgres/ipam_vlan | postgres table | netbox/ipam/models/vlans.py::VLAN | entità | netbox/netbox/views/generic/object_views.py::ObjectEditView, netbox/ipam/api/views.py::AvailableVLANsView | netbox/ipam/views.py::VLANListView |
| postgres/users_user | postgres table | netbox/users/models/users.py::User | entità | netbox/netbox/authentication/__init__.py::RemoteUserBackend.authenticate, netbox/account/views.py::ChangePasswordView, netbox/users/views.py::UserEditView | netbox/account/views.py::LoginView, netbox/users/api/serializers_/tokens.py::TokenProvisionSerializer.validate, netbox/netbox/jobs.py::AsyncAPIJob.run |
| postgres/users_token | postgres table; version 2 tokens as an HMAC digest | netbox/users/models/tokens.py::Token | entità | netbox/users/forms/model_forms.py::UserTokenForm.save, netbox/users/api/views.py::TokenProvisionView.perform_create, netbox/netbox/api/authentication.py::TokenAuthentication.authenticate | netbox/netbox/api/authentication.py::TokenAuthentication.authenticate, netbox/account/views.py::UserTokenListView |
| postgres/users_objectpermission | postgres table | netbox/users/models/permissions.py::ObjectPermission | entità | netbox/users/views.py::ObjectPermissionEditView, netbox/users/api/views.py::ObjectPermissionViewSet | netbox/netbox/authentication/__init__.py::ObjectPermissionMixin.get_object_permissions |
| postgres/users_userconfig | postgres table, JSON | netbox/users/models/preferences.py::UserConfig | entità | netbox/users/signals.py::create_userconfig, netbox/account/views.py::UserConfigView.post, netbox/users/api/views.py::UserConfigViewSet.patch | netbox/netbox/context_processors.py::preferences, netbox/users/signals.py::set_language_on_login, netbox/users/api/views.py::UserConfigViewSet.list |
| postgres/django_session | postgres table; files under SESSION_FILE_PATH instead, when set | netbox/netbox/settings.py:493, netbox/netbox/settings.py:459 | entità | netbox/account/views.py::LoginView.post, netbox/netbox/middleware.py::RemoteUserMiddleware, netbox/users/forms/model_forms.py::UserTokenForm.save, netbox/core/jobs.py::SystemHousekeepingJob.clear_expired_sessions | netbox/account/views.py::UserTokenView |
| postgres/core_datasource | postgres table, with the backend's parameters | netbox/core/models/data.py::DataSource | entità | netbox/core/views.py::DataSourceEditView, netbox/core/models/data.py::DataSource.sync, netbox/core/jobs.py::SyncDataSourceJob.run | netbox/core/jobs.py::SyncDataSourceJob.run, netbox/core/views.py::DataSourceListView |
| postgres/core_datafile | postgres table, with the content | netbox/core/models/data.py::DataFile | entità | netbox/core/models/data.py::DataSource.sync | netbox/core/views.py::DataFileListView, netbox/core/models/files.py::ManagedFile.sync_data, netbox/extras/models/configs.py::ConfigTemplate.sync_data |
| postgres/core_job | postgres table | netbox/core/models/jobs.py::Job | entità | netbox/core/models/jobs.py::Job.enqueue, netbox/core/models/jobs.py::Job.start, netbox/core/models/jobs.py::Job.terminate, netbox/core/jobs.py::SystemHousekeepingJob.delete_expired_jobs | netbox/core/views.py::JobListView, netbox/extras/views.py::ScriptResultView, netbox/netbox/jobs.py::JobRunner.get_jobs |
| postgres/core_objectchange | postgres table | netbox/core/models/change_logging.py::ObjectChange | entità | netbox/core/signals.py::handle_changed_object, netbox/core/signals.py::handle_deleted_object, netbox/core/jobs.py::SystemHousekeepingJob.prune_changelog | netbox/core/views.py::ObjectChangeListView, netbox/account/views.py::ProfileView |
| postgres/core_configrevision | postgres table | netbox/core/models/config.py::ConfigRevision | entità | netbox/core/views.py::ConfigRevisionEditView, netbox/core/models/config.py::ConfigRevision.activate | netbox/netbox/config/__init__.py::Config._populate_from_db, netbox/core/views.py::ConfigRevisionListView |
| postgres/core_managedfile | postgres table | netbox/core/models/files.py::ManagedFile | entità | netbox/extras/views.py::ScriptModuleCreateView, netbox/extras/api/views.py::ScriptModuleViewSet | netbox/extras/views.py::ScriptListView |
| postgres/extras_customfield | postgres table | netbox/extras/models/customfields.py::CustomField | entità | netbox/extras/views.py::CustomFieldEditView, netbox/extras/jobs.py::provision_custom_field, netbox/extras/jobs.py::purge_custom_field | netbox/netbox/search/backends.py::CachedValueSearchBackend.cache, netbox/extras/views.py::CustomFieldListView |
| postgres/extras_eventrule | postgres table | netbox/extras/models/models.py::EventRule | entità | netbox/extras/views.py::EventRuleEditView, netbox/extras/api/views.py::EventRuleViewSet | netbox/extras/events.py::process_event_queue, netbox/extras/signals.py::process_job_end_event_rules |
| postgres/extras_webhook | postgres table, with the signing secret | netbox/extras/models/models.py::Webhook | entità | netbox/extras/views.py::WebhookEditView, netbox/extras/api/views.py::WebhookViewSet | netbox/extras/webhooks.py::send_webhook |
| postgres/extras_notification | postgres table | netbox/extras/models/notifications.py::Notification | entità | netbox/extras/signals.py::notify_object_changed, netbox/extras/models/notifications.py::NotificationGroup.notify, netbox/core/models/jobs.py::Job._dispatch_termination | netbox/extras/views.py::NotificationsView, netbox/account/views.py::NotificationListView |
| postgres/extras_subscription | postgres table | netbox/extras/models/notifications.py::Subscription | entità | netbox/extras/views.py::SubscriptionCreateView | netbox/extras/signals.py::notify_object_changed, netbox/account/views.py::SubscriptionListView |
| postgres/extras_script | postgres table | netbox/extras/models/scripts.py::Script | entità | netbox/extras/models/scripts.py::ScriptModule | netbox/extras/views.py::ScriptView, netbox/extras/jobs.py::ScriptJob.run |
| postgres/extras_configcontext | postgres table, JSON | netbox/extras/models/configs.py::ConfigContext | entità | netbox/extras/views.py::ConfigContextEditView, netbox/extras/models/configs.py::ConfigContext.sync_data | netbox/extras/models/configs.py::ConfigContextModel.render_config_context |
| postgres/extras_configtemplate | postgres table | netbox/extras/models/configs.py::ConfigTemplate | entità | netbox/extras/views.py::ConfigTemplateEditView, netbox/extras/models/configs.py::ConfigTemplate.sync_data | netbox/extras/views.py::ObjectRenderConfigView, netbox/extras/api/mixins.py::render_config |
| postgres/extras_exporttemplate | postgres table | netbox/extras/models/models.py::ExportTemplate | entità | netbox/extras/views.py::ExportTemplateEditView | netbox/netbox/views/generic/bulk_views.py::ObjectListView.get |
| postgres/extras_imageattachment | postgres table | netbox/extras/models/models.py::ImageAttachment | entità | netbox/extras/views.py::ImageAttachmentEditView | netbox/netbox/views/misc.py::MediaView.get, netbox/extras/views.py::ImageAttachmentListView |
| postgres/extras_dashboard | postgres table, JSON | netbox/extras/models/dashboard.py::Dashboard | entità | netbox/extras/views.py::DashboardWidgetAddView.post, netbox/extras/views.py::DashboardResetView.post, netbox/extras/api/views.py::DashboardView | netbox/netbox/views/misc.py::HomeView.get, netbox/extras/api/views.py::DashboardView.get_object |
| postgres/extras_cachedvalue | postgres table, the search index | netbox/extras/models/search.py::CachedValue | entità | netbox/netbox/search/backends.py::CachedValueSearchBackend.cache, netbox/netbox/search/backends.py::CachedValueSearchBackend.remove | netbox/netbox/search/backends.py::CachedValueSearchBackend.search |
| redis caching/config | redis key, no expiry | netbox/netbox/settings.py:420 | database | netbox/core/models/config.py::ConfigRevision.activate, netbox/netbox/config/__init__.py::Config._populate_from_db | netbox/netbox/config/__init__.py::Config._populate_from_cache |
| redis caching/latest_release | redis key, no expiry | netbox/netbox/settings.py:420 | database | netbox/core/jobs.py::SystemHousekeepingJob.check_for_new_releases | netbox/netbox/views/misc.py::HomeView.get |
| redis caching/plugin catalog | redis key, one hour; the failure mark five minutes | netbox/netbox/settings.py:420 | database | netbox/core/plugins.py::get_catalog_plugins, netbox/core/views.py::BasePluginView.get_cached_plugins | netbox/core/plugins.py::get_catalog_plugins, netbox/core/views.py::BasePluginView.get_cached_plugins |
| redis caching/dashboard_rss | redis key, the cache time of the widget | netbox/netbox/settings.py:420 | database | netbox/extras/dashboard/widgets.py::RSSFeedWidget.get_feed | netbox/extras/dashboard/widgets.py::RSSFeedWidget.get_feed |
| redis tasks/queues | RQ queues high, default and low, scheduled registries and workers | netbox/netbox/settings.py:904 | coda | netbox/core/models/jobs.py::Job.enqueue, netbox/extras/event_rules.py::WebhookAction.enqueue, netbox/core/utils.py::requeue_rq_job | netbox/utilities/rqworker.py::NetBoxRQWorker, netbox/core/views.py::BackgroundQueueListView, netbox/utilities/rqworker.py::get_all_workers |
| redis tasks/search buffer | redis hashes of the objects to index, with staging, lease and throttle keys | netbox/netbox/search/deferred.py::_pending_key | database | netbox/netbox/search/deferred.py::_buffer_and_schedule, netbox/netbox/search/deferred.py::_claim | netbox/netbox/search/deferred.py::_apply_staging, netbox/netbox/search/deferred.py::drain_stranded |
| media folder | MEDIA_ROOT, through the default storage | netbox/netbox/settings.py:172 | filesystem | netbox/extras/models/models.py::ImageAttachment, netbox/dcim/models/devices.py::DeviceType | netbox/netbox/views/misc.py::MediaView.get |
| scripts folder | SCRIPTS_ROOT, through the scripts storage | netbox/netbox/settings.py:209, netbox/extras/storage.py::ScriptFileSystemStorage | filesystem | netbox/extras/forms/scripts.py::ScriptFileForm.save, netbox/core/models/files.py::ManagedFile.sync_data | netbox/extras/models/mixins.py::CustomStoragesLoader.exec_module |
| static files folder | STATIC_ROOT | netbox/netbox/settings.py:625 | filesystem | netbox/core/management/commands/upgrade.py::Command | contrib/nginx.conf, contrib/apache.conf |
| browser storage/colour mode | localStorage | netbox/project-static/src/colorMode.ts::COLOR_MODE_KEY | database | netbox/project-static/src/colorMode.ts:19 | netbox/project-static/src/colorMode.ts:42, netbox/project-static/src/colorMode.ts:66, netbox/project-static/src/colorMode.ts:81 |
| browser storage/interface state | localStorage, the state objects of the interface | netbox/project-static/src/state/index.ts | database | netbox/project-static/src/state/index.ts:140 | netbox/project-static/src/state/index.ts:149 |
| session cookie | browser cookie SESSION_COOKIE_NAME | netbox/netbox/settings.py:219 | entità | netbox/account/views.py::LoginView.post | netbox/netbox/settings.py:534 |
| postgres/dcim_region | postgres table | netbox/dcim/models/sites.py:28 | entità |  |  |
| postgres/dcim_location | postgres table | netbox/dcim/models/sites.py:301 | entità |  |  |
| postgres/dcim_devicetype | postgres table | netbox/dcim/models/devices.py:66 | entità |  |  |
| postgres/dcim_module | postgres table | netbox/dcim/models/modules.py:374 | entità |  |  |
| postgres/dcim_interface | postgres table | netbox/dcim/models/device_components.py:998 | entità |  |  |
| postgres/dcim_consoleport | postgres table | netbox/dcim/models/device_components.py:998 | entità |  |  |
| postgres/dcim_powerport | postgres table | netbox/dcim/models/device_components.py:998 | entità |  |  |
| postgres/dcim_cabletermination | postgres table | netbox/dcim/models/cables.py:96 | entità |  |  |
| postgres/dcim_powerfeed | postgres table | netbox/dcim/models/power.py:73 | entità |  |  |
| postgres/dcim_coolingfeed | postgres table | netbox/dcim/models/cooling.py:103 | entità |  |  |
| postgres/ipam_iprange | postgres table | netbox/ipam/models/ip.py:648 | entità |  |  |
| postgres/ipam_vrf | postgres table | netbox/ipam/models/vrfs.py:13 | entità |  |  |
| postgres/ipam_asn | postgres table | netbox/ipam/models/asns.py:123 | entità |  |  |
| postgres/ipam_service | postgres table | netbox/ipam/models/services.py:157 | entità |  |  |
| postgres/circuits_circuit | postgres table | netbox/circuits/models/circuits.py:48 | entità |  |  |
| postgres/circuits_provider | postgres table | netbox/circuits/models/providers.py:15 | entità |  |  |
| postgres/circuits_virtualcircuit | postgres table | netbox/circuits/models/virtual_circuits.py:33 | entità |  |  |
| postgres/tenancy_tenant | postgres table | netbox/tenancy/models/tenants.py:60 | entità |  |  |
| postgres/tenancy_contact | postgres table | netbox/tenancy/models/contacts.py:75 | entità |  |  |
| postgres/tenancy_contactassignment | postgres table | netbox/tenancy/models/contacts.py:75 | entità |  |  |
| postgres/virtualization_cluster | postgres table | netbox/virtualization/models/clusters.py:47 | entità |  |  |
| postgres/virtualization_virtualmachine | postgres table | netbox/virtualization/models/virtualmachines.py:101 | entità |  |  |
| postgres/vpn_tunnel | postgres table | netbox/vpn/models/tunnels.py:29 | entità |  |  |
| postgres/vpn_l2vpn | postgres table | netbox/vpn/models/l2vpn.py:18 | entità |  |  |
| postgres/wireless_wirelesslan | postgres table | netbox/wireless/models.py:78 | entità |  |  |
| postgres/wireless_wirelesslink | postgres table | netbox/wireless/models.py:132 | entità |  |  |
| postgres/users_group | postgres table | netbox/users/models/users.py:113 | entità |  |  |
| postgres/users_owner | postgres table | netbox/users/models/owners.py:36 | entità |  |  |
| postgres/core_autosyncrecord | postgres table | netbox/core/models/data.py:300 | entità |  |  |
| postgres/extras_customfieldchoiceset | postgres table | netbox/extras/models/customfields.py:143 | entità |  |  |
| postgres/extras_tag | postgres table | netbox/extras/models/tags.py:25 | entità |  |  |
| postgres/extras_savedfilter | postgres table | netbox/extras/models/models.py:584 | entità |  |  |
| postgres/extras_tableconfig | postgres table | netbox/extras/models/models.py:584 | entità |  |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| environment variable: the Python module with the settings | .github/workflows/ci.yml:101, .github/workflows/release.yml:266, .github/workflows/update-translation-strings.yml:19 | NETBOX_CONFIGURATION | netbox/netbox/settings_utils.py:202 |  |
| environment variable: the folder of an installed instance | .github/workflows/release.yml:305 | NETBOX_ROOT | netbox/netbox/settings_utils.py:50 |  |
| environment variable set by the code | netbox/manage.py:6, netbox/netbox/wsgi.py:6, netbox/netbox/cli.py:92 | DJANGO_SETTINGS_MODULE | netbox/netbox/wsgi.py:8 |  |
| configuration parameter, required | netbox/netbox/configuration_example.py:11 | ALLOWED_HOSTS | netbox/netbox/settings.py:83 |  |
| configuration parameter, required (or DATABASE) | netbox/netbox/configuration_example.py:15 | DATABASES | netbox/netbox/settings.py:115 |  |
| configuration parameter, required | netbox/netbox/configuration_example.py:30 | REDIS | netbox/netbox/settings.py:179 |  |
| configuration parameter, required, secret | netbox/netbox/configuration_example.py:69 | SECRET_KEY | netbox/netbox/settings.py:211 |  |
| configuration parameter, secret | netbox/netbox/configuration_example.py:79 | API_TOKEN_PEPPERS | netbox/netbox/settings.py:84 |  |
| configuration parameter: prefix of every route | netbox/netbox/configuration_example.py:107 | BASE_PATH | netbox/netbox/settings.py:96, netbox/netbox/urls.py:93 |  |
| configuration parameter | netbox/netbox/configuration_example.py:132 | EMAIL | netbox/netbox/settings.py:142 |  |
| configuration parameter | netbox/netbox/configuration_example.py:188 | PLUGINS | netbox/netbox/settings.py:174 |  |
| configuration parameter | netbox/netbox/configuration_example.py:201 | REMOTE_AUTH_BACKEND | netbox/netbox/settings.py:183 |  |
| configuration parameter | netbox/netbox/configuration_example.py:200 | REMOTE_AUTH_ENABLED | netbox/netbox/settings.py:186, netbox/netbox/middleware.py:168 |  |
| configuration parameters, copied into the settings | netbox/netbox/settings.py:758 | SOCIAL_AUTH_* | netbox/netbox/settings.py:761 |  |
| configuration parameter | netbox/netbox/configuration_example.py:185 | METRICS_ENABLED | netbox/netbox/settings.py:173, netbox/netbox/urls.py:88 |  |
| configuration parameter | netbox/netbox/settings.py:217 | SENTRY_ENABLED | netbox/netbox/settings.py:686 |  |
| configuration parameter | netbox/netbox/settings.py:103 | CENSUS_REPORTING_ENABLED | netbox/core/jobs.py:92 |  |
| configuration parameter: no outgoing calls to the Internet | netbox/netbox/settings.py:161 | ISOLATED_DEPLOYMENT | netbox/core/jobs.py:89, netbox/core/jobs.py:199, netbox/core/plugins.py:136, netbox/netbox/context_processors.py:33 |  |
| configuration parameter | netbox/netbox/configuration_example.py:212 | RELEASE_CHECK_URL | netbox/netbox/settings.py:180, netbox/core/jobs.py:202 |  |
| configuration parameter | netbox/netbox/configuration_example.py:157 | HTTP_PROXIES | netbox/netbox/settings.py:159 |  |
| configuration parameter | netbox/netbox/configuration_example.py:248 | STORAGES | netbox/netbox/settings.py:225 |  |
| configuration parameter | netbox/netbox/configuration_example.py:182 | MEDIA_ROOT | netbox/netbox/settings.py:172 |  |
| configuration parameter | netbox/netbox/configuration_example.py:224 | SCRIPTS_ROOT | netbox/netbox/settings.py:209 |  |
| configuration parameter | netbox/netbox/configuration_example.py:220 | RQ_DEFAULT_TIMEOUT | netbox/netbox/settings.py:206 |  |
| configuration parameter | netbox/netbox/configuration_example.py:230 | WEBHOOK_DEFAULT_TIMEOUT | netbox/netbox/settings.py:228, netbox/extras/webhooks.py:122 |  |
| configuration parameter, deprecated | netbox/netbox/settings.py:168 | LOGIN_REQUIRED | netbox/netbox/views/misc.py:46, netbox/netbox/graphql/views.py:39 |  |
| literal constant | netbox/netbox/settings.py:724 | CENSUS_URL | netbox/core/jobs.py:103 | https://census.netbox.oss.netboxlabs.com/api/v1/ |
| literal constant | netbox/netbox/settings.py:958 | PLUGIN_CATALOG_URL | netbox/core/plugins.py:144 | https://api.netbox.oss.netboxlabs.com/v1/plugins |
| literal constant | netbox/netbox/settings.py:731 | NETBOX_COPILOT_URL | netbox/templates/base/base.html:73 | https://static.copilot.netboxlabs.ai/load.js |
| dynamic parameter, changed by an administrator | netbox/netbox/config/parameters.py:229 | MAPS_URL | netbox/netbox/ui/attrs.py:51 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | env | from_docs | configured_in | also_in | shell | interactive | surface | port | port_in | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | netbox |  |  | . | python, netbox/manage.py, test, netbox/, --parallel, --keepdb, --timing | ci | dichiarato | .github/workflows/ci.yml:227 | test netbox/ --parallel --keepdb --timing | The whole test suite, in parallel, on a migrated test database. | django test | integration | `{"services": [{"name": "Redis", "at": ".github/workflows/ci.yml:113"}, {"name": "Postgres", "at": ".github/workflows/ci.yml:117"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/ci.yml:101"}], "commands": [{"name": "collectstatic, because SVG tests read the collected CSS", "at": ".github/workflows/ci.yml:166"}], "tools": [{"name": "python 3.12, 3.13 or 3.14", "at": ".github/workflows/ci.yml:105"}]}` | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/ci.yml:157"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements_testing.txt"], "declared_in": ".github/workflows/ci.yml:158"}, {"root": ".", "argv": ["python", "netbox/manage.py", "makemigrations", "--check"], "declared_in": ".github/workflows/ci.yml:161"}, {"root": ".", "argv": ["python", "netbox/manage.py", "collectstatic", "--no-input"], "declared_in": ".github/workflows/ci.yml:166"}, {"root": ".", "argv": ["python", "netbox/manage.py", "migrate", "--no-input", "--run-syncdb"], "declared_in": ".github/workflows/ci.yml:206"}]` | The migrate step and the load of the dump run only when the release PR flag is off; without them Django builds the test database itself. The database password is in the test configuration. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | netbox |  |  | . | coverage, run, netbox/manage.py, test, netbox/, --parallel, --keepdb, --timing | ci | dichiarato | .github/workflows/ci.yml:231 | coverage run netbox/manage.py test netbox/ | The whole test suite with coverage, on Python 3.14 only. | django test | integration | `{"services": [{"name": "Redis", "at": ".github/workflows/ci.yml:113"}, {"name": "Postgres", "at": ".github/workflows/ci.yml:117"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/ci.yml:101"}], "tools": [{"name": "python 3.14", "at": ".github/workflows/ci.yml:109"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | netbox |  |  | netbox | python, manage.py, test, --keepdb | project | dichiarato | docs/development/getting-started.md:204 | SKIP_QUERY_COUNTS=1 python manage.py test --keepdb | The test suite without the check of the number of SQL queries. | django test | integration | `{"env": [{"name": "NETBOX_CONFIGURATION", "at": "netbox/netbox/settings_utils.py:202"}, {"name": "SKIP_QUERY_COUNTS", "at": "netbox/utilities/testing/query_counts.py:22"}]}` |  |  | not measured | `{"SKIP_QUERY_COUNTS": "1"}` | yes | netbox/utilities/testing/query_counts.py:22 |  |  |  |  |  |  |  |
| prepares | netbox |  |  | netbox | python, manage.py, test, --keepdb | project | dichiarato | docs/development/getting-started.md:196 | UPDATE_QUERY_COUNTS=1 python manage.py test --keepdb | Writes again the baselines of SQL query counts that the tests compare with. |  |  | `{"env": [{"name": "UPDATE_QUERY_COUNTS", "at": "netbox/utilities/testing/query_counts.py:21"}]}` |  | It must run serially. | not measured | `{"UPDATE_QUERY_COUNTS": "1"}` | yes | netbox/utilities/testing/query_counts.py:21 |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | python, -m, pip, install, --upgrade, pip | ci | dichiarato | .github/workflows/ci.yml:156 | python -m pip install --upgrade pip | Updates pip. |  |  |  |  |  | not measured |  |  |  | .github/workflows/ci.yml:299, .github/workflows/update-translation-strings.yml:44 |  |  |  |  |  |  |
| prepares | netbox |  |  | . | pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/ci.yml:157 | pip install -r requirements.txt | Installs the dependencies. |  |  |  |  | Outside a release PR, CI first replaces psycopg[c,pool] with psycopg[binary,pool] in requirements.txt (line 148), so that libpq is not needed. | not measured |  |  |  | .github/workflows/ci.yml:300, .github/workflows/update-translation-strings.yml:45 |  |  |  |  |  |  |
| prepares | netbox |  |  | . | pip, install, -r, requirements_testing.txt | ci | dichiarato | .github/workflows/ci.yml:158 | pip install -r requirements_testing.txt | Installs coverage, dulwich and tblib for the tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | sed, -i, s/^psycopg\[c,pool\]==/psycopg[binary,pool]==/, requirements.txt | ci | dichiarato | .github/workflows/ci.yml:148 | sed -i 's/^psycopg | Selects the prebuilt psycopg wheels. |  |  |  |  |  | not measured |  |  |  | .github/workflows/ci.yml:298 | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | python, netbox/manage.py, collectstatic, --no-input | ci | dichiarato | .github/workflows/ci.yml:166 | collectstatic --no-input | Collects the static files. |  |  | `{"env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/ci.yml:101"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | python, netbox/manage.py, migrate, --no-input, --run-syncdb | ci | dichiarato | .github/workflows/ci.yml:206 | migrate --no-input --run-syncdb | Builds the migrated database that becomes the test database. |  |  | `{"services": [{"name": "Postgres", "at": ".github/workflows/ci.yml:117"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/ci.yml:101"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | docker, exec, $POSTGRES_CONTAINER, pg_dump, -U, netbox, -Fc, netbox, >, $RUNNER_TEMP/test_netbox.dump | ci | dichiarato | .github/workflows/ci.yml:207 | pg_dump -U netbox -Fc netbox | Saves the migrated database. |  |  | `{"env": [{"name": "POSTGRES_CONTAINER", "at": ".github/workflows/ci.yml:204"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | docker, exec, $POSTGRES_CONTAINER, createdb, -U, netbox, test_netbox | ci | dichiarato | .github/workflows/ci.yml:214 | createdb -U netbox test_netbox | Creates the test database. |  |  | `{"env": [{"name": "POSTGRES_CONTAINER", "at": ".github/workflows/ci.yml:212"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | docker, exec, -i, $POSTGRES_CONTAINER, pg_restore, -U, netbox, -d, test_netbox, --exit-on-error, <, $RUNNER_TEMP/test_netbox.dump | ci | dichiarato | .github/workflows/ci.yml:215 | pg_restore -U netbox -d test_netbox | Loads the saved database into the test database. |  |  | `{"env": [{"name": "POSTGRES_CONTAINER", "at": ".github/workflows/ci.yml:212"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | sudo, apt, install, -y, gettext | ci | dichiarato | .github/workflows/update-translation-strings.yml:40 | sudo apt install -y gettext | Installs gettext for the extraction of the strings. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | python, netbox/manage.py, makemessages, -l, ${{ env.LOCALE }} | ci | dichiarato | .github/workflows/update-translation-strings.yml:48 | makemessages -l | Extracts the translatable strings. |  |  | `{"env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/update-translation-strings.yml:19"}, {"name": "LOCALE", "at": ".github/workflows/update-translation-strings.yml:12"}], "tools": [{"name": "gettext", "at": ".github/workflows/update-translation-strings.yml:40"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | netbox | ./manage.py, compilemessages | project | dichiarato | docs/development/release-checklist.md:149 | ./manage.py compilemessages | Compiles the translations. |  |  |  |  |  | not measured |  | yes |  | docs/development/translations.md:44 |  |  |  |  |  |  |
| prepares | netbox |  |  | netbox | ./manage.py, buildschema, --write | project | dichiarato | docs/development/release-checklist.md:169 | ./manage.py buildschema --write | Generates the validation schema of the device type definitions. |  |  |  |  |  | not measured |  | yes | netbox/dcim/management/commands/buildschema.py:33 |  |  |  |  |  |  |  |
| prepares | netbox |  |  | netbox | ./manage.py, spectacular, --format, openapi-json, >, ../contrib/openapi.json | project | dichiarato | docs/development/release-checklist.md:182 | spectacular --format openapi-json | Generates the stored OpenAPI schema. |  |  |  |  |  | not measured |  | yes |  |  | yes |  |  |  |  |  |
| prepares | netbox |  | scripts/verify-openapi.sh | . | python, $PROJECT_ROOT/netbox/manage.py, spectacular, --format, openapi-json | project | dichiarato | scripts/verify-openapi.sh:7 | spectacular --format openapi-json | Generates the OpenAPI schema that the script compares with the stored one. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | ./upgrade.sh | project | dichiarato | upgrade.sh:33 | ./upgrade.sh | Installs or upgrades an instance: virtual environment, dependencies, migrations, documentation, static files, search index. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}, {"name": "Redis", "at": "netbox/netbox/settings.py:179"}], "files": [{"name": "netbox/netbox/configuration.py, written by a person from configuration_example.py", "at": "netbox/netbox/settings_utils.py:230"}], "env": [{"name": "PYTHON", "at": "upgrade.sh:22"}]}` |  | With --readonly it stops after the dependencies. The line cited is the script's own help. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | ${PYTHON}, -m, venv, ${VIRTUALENV} | project | dichiarato | upgrade.sh:51 | -m venv | Creates the virtual environment. |  |  | `{"env": [{"name": "PYTHON", "at": "upgrade.sh:22"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | pip, install, --upgrade, pip | project | dichiarato | upgrade.sh:66 | pip install --upgrade pip | Updates pip. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | pip, install, wheel | project | dichiarato | upgrade.sh:72 | pip install wheel | Installs wheel. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | pip, install, -r, requirements.txt | project | dichiarato | upgrade.sh:77 | pip install -r requirements.txt | Installs the dependencies. |  |  |  |  |  | not measured |  |  |  | .readthedocs.yaml:7 |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | pip, install, -r, local_requirements.txt | project | dichiarato | upgrade.sh:83 | pip install -r local_requirements.txt | Installs the optional packages and plugins of the instance. |  |  | `{"files": [{"name": "local_requirements.txt, only when it exists", "at": "upgrade.sh:82"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, migrate | project | dichiarato | upgrade.sh:97 | netbox/manage.py migrate | Applies the database migrations. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, trace_paths, --no-input | project | dichiarato | upgrade.sh:103 | trace_paths --no-input | Calculates the missing cable paths. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, rebuild_config_context_cache | project | dichiarato | upgrade.sh:108 | rebuild_config_context_cache | Renders the config context of devices and virtual machines. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox | Documentation | upgrade.sh | . | zensical, build | project | dichiarato | upgrade.sh:113 | zensical build | Renders the documentation into netbox/project-static/docs. |  |  |  |  |  | not measured |  |  |  | .pre-commit-config.yaml:28 |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, collectstatic, --no-input | project | dichiarato | upgrade.sh:118 | collectstatic --no-input | Collects the static files. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, remove_stale_contenttypes, --no-input | project | dichiarato | upgrade.sh:123 | remove_stale_contenttypes | Removes the content types of models that no longer exist. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, reindex, --lazy | project | dichiarato | upgrade.sh:128 | reindex --lazy | Builds the search index where it is missing. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | upgrade.sh | . | python3, netbox/manage.py, clearsessions | project | dichiarato | upgrade.sh:133 | clearsessions | Removes the expired sessions. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | netbox | python3, manage.py, createsuperuser | project | dichiarato | docs/installation/3-netbox.md:282 | manage.py createsuperuser | Creates the first administrator, asking for name and password. |  |  |  |  |  | not measured |  | yes | netbox/users/models/users.py:92 |  |  | yes |  |  |  |  |
| prepares | netbox |  |  | . | scripts/load_database.sh, netbox.sql | project | dichiarato | scripts/load_database.sh:8 | scripts/load_database.sh netbox.sql | Recreates the development database and loads a dump into it. |  |  | `{"services": [{"name": "Postgres", "at": "scripts/load_database.sh:12"}], "files": [{"name": "a SQL dump, written by scripts/save_database.sh", "at": "scripts/save_database.sh:11"}]}` |  | The line cited is the usage comment of the script. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  | scripts/load_database.sh | . | sudo, -u, postgres, psql, $DB, <, $1 | project | dichiarato | scripts/load_database.sh:17 | psql $DB < $1 | Loads the tables of the dump. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | scripts/drop_database.sh | project | dichiarato | scripts/drop_database.sh:7 | scripts/drop_database.sh | Drops the development database and creates it empty. |  |  | `{"services": [{"name": "Postgres", "at": "scripts/drop_database.sh:11"}]}` |  | The line cited is the usage comment of the script. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | netbox | Web interface |  | . | /opt/netbox/venv/bin/gunicorn, --pid, /var/tmp/netbox.pid, --pythonpath, /opt/netbox/netbox, --config, /opt/netbox/gunicorn.py, netbox.wsgi | project | dichiarato | contrib/netbox.service:16 | gunicorn --pid /var/tmp/netbox.pid | The production start of the application: pages, REST API and GraphQL, behind the reverse proxy. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}, {"name": "Redis", "at": "netbox/netbox/settings.py:179"}], "files": [{"name": "netbox/netbox/configuration.py", "at": "netbox/netbox/settings_utils.py:230"}, {"name": "gunicorn.py, copied from contrib", "at": "contrib/gunicorn.py:2"}], "commands": [{"name": "./upgrade.sh", "at": "upgrade.sh:97"}]}` |  | The commented line 19 of the unit starts uWSGI with contrib/uwsgi.ini instead, on the same port. The same process serves GraphiQL. | not measured |  |  |  |  |  |  | web | 8001 | contrib/gunicorn.py:2 |  |
| starts | netbox | Web interface |  | netbox | ./manage.py, runserver | project | dichiarato | docs/development/getting-started.md:129 | ./manage.py runserver | The development server: pages, REST API and GraphQL. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}, {"name": "Redis", "at": "netbox/netbox/settings.py:179"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": "netbox/netbox/settings_utils.py:202"}], "files": [{"name": "netbox/netbox/configuration.py, or another module named by NETBOX_CONFIGURATION", "at": "netbox/netbox/settings_utils.py:230"}], "commands": [{"name": "manage.py migrate", "at": "upgrade.sh:97"}]}` |  | It serves the static files only with DEBUG on. | not measured |  | yes | netbox/manage.py:8 |  |  |  | web | 8000 | docs/development/getting-started.md:135 |  |
| starts | netbox | Web interface |  | netbox | python3, manage.py, runserver, 0.0.0.0:8000, --insecure | project | dichiarato | docs/installation/3-netbox.md:293 | runserver 0.0.0.0:8000 --insecure | A trial start of an installation, which serves the static files with DEBUG off. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}, {"name": "Redis", "at": "netbox/netbox/settings.py:179"}], "files": [{"name": "netbox/netbox/configuration.py", "at": "netbox/netbox/settings_utils.py:230"}], "commands": [{"name": "./upgrade.sh", "at": "upgrade.sh:97"}, {"name": "manage.py createsuperuser", "at": "docs/installation/3-netbox.md:282"}]}` |  |  | not measured |  | yes | netbox/manage.py:8 |  |  |  | web | 8000 | docs/installation/3-netbox.md:293 |  |
| starts | netbox |  |  | . | /opt/netbox/venv/bin/python3, /opt/netbox/netbox/manage.py, rqworker, high, default, low | project | dichiarato | contrib/netbox-rq.service:14 | manage.py rqworker high default low | The background worker with its scheduler; it also schedules the system jobs. |  |  | `{"services": [{"name": "Postgres", "at": "netbox/netbox/settings.py:306"}, {"name": "Redis", "at": "netbox/netbox/settings.py:385"}], "files": [{"name": "netbox/netbox/configuration.py", "at": "netbox/netbox/settings_utils.py:230"}]}` |  | It listens on no port. | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | netbox |  |  | . | python3, netbox/manage.py, webhook_receiver | project | dichiarato | docs/administration/management-commands.md:173 | netbox/manage.py webhook_receiver | A local listener that prints the webhooks it receives, for trials. |  |  |  |  |  | not measured |  | yes | netbox/extras/management/commands/webhook_receiver.py:64 |  |  |  |  | 9000 | netbox/extras/management/commands/webhook_receiver.py:64 |  |
| starts | netbox | Documentation |  | . | zensical, serve | project | dichiarato | docs/development/release-checklist.md:53 | zensical serve | Serves the documentation locally. |  |  |  |  |  | not measured |  | yes | mkdocs.yml:3 |  |  |  | web |  |  |  |
| builds | netbox | Documentation |  | . | zensical, build | ci | dichiarato | .github/workflows/ci.yml:303 | zensical build | Renders the documentation. |  |  | `{"tools": [{"name": "python 3.12", "at": ".github/workflows/ci.yml:289"}]}` | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/ci.yml:300"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox | Documentation |  | . | zensical, build, -c, -s | ci | dichiarato | .github/workflows/release.yml:88 | zensical build -c -s | Renders the documentation from a clean cache, refusing warnings, for the package. |  |  |  | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/release.yml:59"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox | Documentation |  | . | python, -m, zensical, build, --config-file, mkdocs.yml | project | dichiarato | .readthedocs.yaml:8 | python -m zensical build --config-file mkdocs.yml | Renders the documentation on Read The Docs. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox |  |  | . | python, -m, pip, install, --upgrade, build, twine==$EXPECTED_TWINE_VERSION, packaging==$EXPECTED_PACKAGING_VERSION | ci | dichiarato | .github/workflows/release.yml:53 | python -m pip install --upgrade | Installs the packaging tools. |  |  | `{"env": [{"name": "EXPECTED_TWINE_VERSION", "at": ".github/workflows/release.yml:36"}, {"name": "EXPECTED_PACKAGING_VERSION", "at": ".github/workflows/release.yml:37"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | python, -m, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/release.yml:59 | python -m pip install -r requirements.txt | Installs the documentation tools, which are dependencies of the project. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox |  |  | . | python, -m, build | ci | dichiarato | .github/workflows/release.yml:91 | python -m build | Builds the source archive and the wheel. |  |  |  | `[{"root": ".", "argv": ["zensical", "build", "-c", "-s"], "declared_in": ".github/workflows/release.yml:88"}]` | The rendered documentation must be there: it is included in both. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox |  |  | . | python, -m, pip, wheel, --no-deps, dist/*.tar.gz, -w, sdist-wheel/ | ci | dichiarato | .github/workflows/release.yml:184 | pip wheel --no-deps dist/*.tar.gz | Builds a wheel from the source archive. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | sudo, apt-get, update, &&, sudo, apt-get, install, -y, libpq-dev | ci | dichiarato | .github/workflows/release.yml:294 | apt-get install -y libpq-dev | Installs the library that psycopg is compiled against. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | $RUNNER_TEMP/netbox-wheel-venv/bin/python, -m, pip, install, dist/*.whl | ci | dichiarato | .github/workflows/release.yml:300 | pip install dist/*.whl | Installs the built wheel in a clean environment. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | $RUNNER_TEMP/netbox-wheel-venv/bin/netbox, upgrade, --no-input | ci | dichiarato | .github/workflows/release.yml:310 | upgrade --no-input | Migrates the database and collects the static files of an installed package. |  |  | `{"services": [{"name": "Postgres", "at": ".github/workflows/release.yml:243"}, {"name": "Redis", "at": ".github/workflows/release.yml:256"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": ".github/workflows/release.yml:266"}, {"name": "NETBOX_ROOT", "at": ".github/workflows/release.yml:305"}, {"name": "NETBOX_SMOKETEST_BASE", "at": ".github/workflows/release.yml:306"}, {"name": "PYTHONPATH", "at": ".github/workflows/release.yml:307"}, {"name": "POSTGRES_PASSWORD", "at": ".github/workflows/release.yml:269"}]}` |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |
| prepares | netbox |  |  | . | $RUNNER_TEMP/netbox-wheel-venv/bin/netbox, setup, --target, $RUNNER_TEMP/nbroot | ci | dichiarato | .github/workflows/release.yml:316 | setup --target | Creates the configuration files of a new instance. |  |  |  |  | Line 224 runs it from the environment netbox-cli-venv. | not measured |  |  |  | .github/workflows/release.yml:224 | yes |  |  |  |  |  |
| prepares | netbox/project-static |  |  | . | npm, install, -g, yarn | ci | dichiarato | .github/workflows/ci.yml:256 | npm install -g yarn | Installs Yarn. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | netbox/project-static |  |  | . | yarn, --cwd, netbox/project-static | ci | dichiarato | .github/workflows/ci.yml:266 | yarn --cwd netbox/project-static | Installs the dependencies of the front end and of its GraphiQL workspace. |  |  | `{"tools": [{"name": "node 20.x", "at": ".github/workflows/ci.yml:253"}, {"name": "yarn", "at": ".github/workflows/ci.yml:256"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  | netbox/project-static, netbox-graphiql |
| builds | netbox/project-static |  |  | . | scripts/verify-bundles.sh | ci | dichiarato | .github/workflows/ci.yml:275 | scripts/verify-bundles.sh | Bundles again and checks that the committed bundles do not change. |  |  |  | `[{"root": ".", "argv": ["yarn", "--cwd", "netbox/project-static"], "declared_in": ".github/workflows/ci.yml:266"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox/project-static |  |  | . | scripts/verify-bundles.sh | project | dichiarato | .pre-commit-config.yaml:42 | scripts/verify-bundles.sh | The same check, as a pre-commit hook. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox/project-static |  | scripts/verify-bundles.sh | . | yarn, --cwd, $PROJECT_STATIC, bundle | project | dichiarato | scripts/verify-bundles.sh:15 | yarn --cwd $PROJECT_STATIC bundle | Bundles the scripts and the styles. |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  | netbox-graphiql |
| builds | netbox/project-static |  |  | netbox/project-static | node, bundle.cjs | project | dichiarato | netbox/project-static/package.json:12 | node bundle.cjs | Bundles the styles and the scripts and copies the GraphiQL files, with esbuild. |  |  |  |  | The script is yarn bundle. | not measured |  |  |  |  |  |  |  |  |  | netbox-graphiql |
| builds | netbox/project-static |  |  | netbox/project-static | node, bundle.cjs, --styles | project | dichiarato | netbox/project-static/package.json:13 | node bundle.cjs --styles | Bundles the styles only. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | netbox/project-static |  |  | netbox/project-static | node, bundle.cjs, --scripts | project | dichiarato | netbox/project-static/package.json:14 | node bundle.cjs --scripts | Bundles the scripts only. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | before | port | port_in | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web interface | netbox | python, manage.py, runserver | proposal | proposto | The server and its worker, with the two services they need. | No file starts everything together: the services must be there, the schema migrated, the worker running, then the server. | yes | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/ci.yml:157"}, {"root": "netbox", "argv": ["python", "manage.py", "migrate"], "declared_in": "upgrade.sh:97"}, {"root": "netbox", "argv": ["python", "manage.py", "collectstatic", "--no-input"], "declared_in": "upgrade.sh:118"}, {"root": "netbox", "argv": ["python", "manage.py", "rqworker", "high", "default", "low"], "declared_in": "contrib/netbox-rq.service:14"}]` | 8000 | docs/development/getting-started.md:135 | `{"services": [{"name": "Postgres", "at": ".github/workflows/ci.yml:117"}, {"name": "Redis", "at": ".github/workflows/ci.yml:113"}], "env": [{"name": "NETBOX_CONFIGURATION", "at": "netbox/netbox/settings_utils.py:202"}]}` | docs/development/getting-started.md:129, contrib/netbox-rq.service:14, upgrade.sh:97, .github/workflows/ci.yml:117, .github/workflows/ci.yml:113 | The worker stays running in another process. | not measured |
| debug | netbox | Web interface | netbox | python, -m, debugpy, --listen, 5678, --wait-for-client, manage.py, runserver, --noreload | proposal | proposto | The development server, waiting for a debugger. | The project declares no debug configuration; debugpy is the documented way to attach to a Python process, and the development server is the process to attach to. |  | web | `[{"root": "netbox", "argv": ["pip", "install", "debugpy"], "declared_in": null}]` |  |  |  | docs/development/getting-started.md:129, netbox/manage.py:8 | debugpy is not a dependency of the project. With DEBUG on, django-debug-toolbar shows its panel in the pages. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NETBOX_CONFIGURATION | The Python module with the configuration of the instance; without it netbox.configuration, which a checkout does not have. | no | netbox | tests, starts, prepares | netbox/netbox/settings_utils.py:202 | no | netbox/netbox/settings_utils.py:230 | `[{"where": "ci", "at": ".github/workflows/ci.yml:101", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:266", "how": "literal"}, {"where": "ci", "at": ".github/workflows/update-translation-strings.yml:19", "how": "literal"}, {"where": "docs", "at": "AGENTS.md:180", "how": "literal"}]` |  |
| NETBOX_ROOT | The folder of an instance installed from the package; a checkout does not read it. | no | netbox | starts, prepares | netbox/netbox/settings_utils.py:50 | no | netbox/netbox/settings_utils.py:50 | `[{"where": "ci", "at": ".github/workflows/release.yml:305", "how": "literal"}, {"where": "env file", "at": "contrib/netbox.env", "how": "literal"}, {"where": "docs", "at": "docs/installation/3b-python-package.md:187", "how": "literal"}]` |  |
| DJANGO_SETTINGS_MODULE | Django's settings module, set by the entry points. | no | netbox | tests, starts, prepares | netbox/netbox/wsgi.py:6 | no | netbox/manage.py:6 | `[{"where": "script", "at": "netbox/manage.py:6", "how": "literal"}, {"where": "script", "at": "netbox/netbox/cli.py:92", "how": "literal"}]` |  |
| UPDATE_QUERY_COUNTS | Makes the tests write the query count baselines. | no | netbox | tests, prepares | netbox/utilities/testing/query_counts.py:30 | no |  | `[{"where": "docs", "at": "docs/development/getting-started.md:196", "how": "literal"}]` | writing the baselines of SQL query counts |
| SKIP_QUERY_COUNTS | Makes the tests skip the query count baselines. | no | netbox | tests | netbox/utilities/testing/query_counts.py:35 | no |  | `[{"where": "docs", "at": "docs/development/getting-started.md:204", "how": "literal"}]` | skipping the check of SQL query counts |
| PYTHON | The Python executable that creates the virtual environment. | no | netbox | prepares | upgrade.sh:22 | no | upgrade.sh:22 | `[{"where": "script", "at": "upgrade.sh:33", "how": "literal"}]` |  |
| NETBOX_SMOKETEST_BASE | The folder of the media, reports and scripts in the smoke test of the package. | no | netbox | prepares, release | scripts/smoketest_configuration.py:6 | no | scripts/smoketest_configuration.py:6 | `[{"where": "ci", "at": ".github/workflows/release.yml:306", "how": "literal"}]` |  |
| NETBOX_SMOKETEST_API_TOKEN_PEPPER | The pepper of the API tokens in the smoke test. | yes | netbox | release | scripts/smoketest_configuration.py:11 | no | scripts/smoketest_configuration.py:11 |  |  |
| NETBOX_SMOKETEST_SECRET_KEY | Django's secret key in the smoke test. | yes | netbox | release | scripts/smoketest_configuration.py:13 | no | scripts/smoketest_configuration.py:13 |  |  |
| POSTGRES_DB | The name of the database in the smoke test and in its service container. | no | netbox | prepares, release | scripts/smoketest_configuration.py:17 | no | scripts/smoketest_configuration.py:17 | `[{"where": "ci", "at": ".github/workflows/release.yml:245", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:267", "how": "literal"}]` |  |
| POSTGRES_USER | The user of the database in the smoke test and in the service containers of CI. | no | netbox | tests, prepares, release | scripts/smoketest_configuration.py:18 | no | scripts/smoketest_configuration.py:18 | `[{"where": "ci", "at": ".github/workflows/ci.yml:119", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:246", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:268", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | The password of the database in the smoke test; required by the service containers of CI. | yes | netbox | tests, prepares, release | scripts/smoketest_configuration.py:19 | no | scripts/smoketest_configuration.py:19 | `[{"where": "ci", "at": ".github/workflows/ci.yml:120", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:247", "how": "literal"}, {"where": "ci", "at": ".github/workflows/release.yml:269", "how": "literal"}]` |  |
| POSTGRES_HOST | The host of the database in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:20 | no | scripts/smoketest_configuration.py:20 | `[{"where": "ci", "at": ".github/workflows/release.yml:270", "how": "literal"}]` |  |
| POSTGRES_PORT | The port of the database in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:21 | no | scripts/smoketest_configuration.py:21 | `[{"where": "ci", "at": ".github/workflows/release.yml:271", "how": "literal"}]` |  |
| REDIS_HOST | The host of Redis in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:26 | no | scripts/smoketest_configuration.py:26 | `[{"where": "ci", "at": ".github/workflows/release.yml:272", "how": "literal"}]` |  |
| REDIS_PORT | The port of Redis in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:27 | no | scripts/smoketest_configuration.py:27 | `[{"where": "ci", "at": ".github/workflows/release.yml:273", "how": "literal"}]` |  |
| REDIS_PASSWORD | The password of Redis in the smoke test. | yes | netbox | prepares, release | scripts/smoketest_configuration.py:32 | no | scripts/smoketest_configuration.py:32 |  |  |
| REDIS_TASKS_DATABASE | The Redis database of the tasks in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:33 | no | scripts/smoketest_configuration.py:33 |  |  |
| REDIS_CACHING_DATABASE | The Redis database of the cache in the smoke test. | no | netbox | prepares, release | scripts/smoketest_configuration.py:40 | no | scripts/smoketest_configuration.py:40 |  |  |
| PYTHONPATH | Lets the smoke test import its configuration from scripts. | no | netbox | release | .github/workflows/release.yml:307 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:307", "how": "literal"}]` |  |
| POSTGRES_CONTAINER | The id of the database container, for the dump and its load. | no | netbox | prepares | .github/workflows/ci.yml:207 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:204", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:212", "how": "reference"}]` |  |
| RELEASE_PR | Tells the CI job that the pull request is a release. | no | netbox | tests, prepares | .github/workflows/ci.yml:144 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:102", "how": "reference"}]` | tests against the compiled psycopg and a database built from scratch |
| PSYCOPG_IMPL | Which psycopg implementation the CI job uses. | no | netbox | tests | .github/workflows/ci.yml:145 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:145", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:151", "how": "literal"}]` |  |
| RUNNER_TEMP | The temporary folder that the CI runner gives. | no | netbox | prepares, release | .github/workflows/ci.yml:207 | yes |  |  |  |
| LOCALE | The language whose strings are extracted. | no | netbox | prepares | .github/workflows/update-translation-strings.yml:48 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-translation-strings.yml:12", "how": "literal"}]` |  |
| EXPECTED_TWINE_VERSION | The version of twine that the release requires. | no | netbox | release | .github/workflows/release.yml:70 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:36", "how": "literal"}]` |  |
| EXPECTED_PACKAGING_VERSION | The version of packaging that the release requires. | no | netbox | release | .github/workflows/release.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:37", "how": "literal"}]` |  |
| TAG | The release tag to verify. | no | netbox | release | .github/workflows/release.yml:104 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:102", "how": "reference"}]` |  |
| READTHEDOCS_OUTPUT | The output folder that Read The Docs gives. | no | netbox | builds | .readthedocs.yaml:9 | yes |  |  |  |
| HOUSEKEEPING_SECRET_KEY | The key of the GitHub app that commits the source strings and the list of vouched people. | yes |  | release | .github/workflows/update-translation-strings.yml:27 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-translation-strings.yml:27", "how": "secret"}, {"where": "ci", "at": ".github/workflows/vouch-manage-by-discussion.yml:30", "how": "secret"}]` |  |
| ANTHROPIC_API_KEY | The key of the model API used by the triage and the pull request assistant. | yes | netbox |  | .github/scripts/triage_issue.py:207 | yes |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:47", "how": "secret"}, {"where": "ci", "at": ".github/workflows/claude.yml:38", "how": "secret"}]` |  |
| ANTHROPIC_MODEL | The model of the issue triage. | no | netbox |  | .github/scripts/triage_issue.py:37 | no | .github/scripts/triage_issue.py:37 | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:48", "how": "literal"}]` |  |
| GITHUB_TOKEN | The token of the workflow run, for the vouching actions. | yes |  |  | .github/workflows/vouch-check-pr.yml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/vouch-check-pr.yml:32", "how": "secret"}, {"where": "ci", "at": ".github/workflows/vouch-manage-by-discussion.yml:49", "how": "secret"}]` |  |
| GH_TOKEN | The token of the workflow run, for the gh commands. | yes |  |  | .github/workflows/claude-issue-triage.yml:36 | yes |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:50", "how": "secret"}, {"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:207", "how": "secret"}, {"where": "ci", "at": ".github/workflows/enforce-issue-labels.yml:20", "how": "secret"}, {"where": "ci", "at": ".github/workflows/enforce-milestone.yml:20", "how": "secret"}]` |  |
| QUERY_PROMPT | The prompt that proposes the searches of the triage. | no | netbox |  | .github/scripts/triage_issue.py:143 | no |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:55", "how": "literal"}]` | search of possible duplicates |
| TRIAGE_PROMPT | The prompt of the triage. | no | netbox |  | .github/scripts/triage_issue.py:210 | yes |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:74", "how": "literal"}]` |  |
| TEMPLATES_PATH | The file with the issue templates, for the triage. | no | netbox |  | .github/scripts/triage_issue.py:232 | no |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:51", "how": "literal"}]` |  |
| RELEASES_PATH | The file with the latest releases, for the triage. | no | netbox |  | .github/scripts/triage_issue.py:233 | no |  | `[{"where": "ci", "at": ".github/workflows/claude-issue-triage.yml:52", "how": "literal"}]` |  |
| GITHUB_REPOSITORY | The repository, given by the CI runner, for the triage searches. | no | netbox |  | .github/scripts/triage_issue.py:168 | yes |  |  |  |
| GITHUB_EVENT_PATH | The file with the event, given by the CI runner, for the triage. | no | netbox |  | .github/scripts/triage_issue.py:73 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| netbox | Log In | form | {% url 'login' %} | The sign-in form with an administrator created by createsuperuser. | netbox/templates/login.html:42 | netbox/account/views.py:113 | `{"from": "seed", "env": [], "at": "netbox/users/models/users.py:92", "documented_in": "docs/installation/3-netbox.md:282"}` | starts of netbox, Sign-in with username and password |  |
| netbox | Log In | form | {% url 'login' %} | The account that the tests create and sign in without the form. | netbox/templates/login.html:42 | netbox/account/views.py:113 | `{"from": "fixture", "env": [], "at": "netbox/utilities/testing/base.py:40", "user": "testuser"}` | tests of netbox |  |
|  | Log In | external provider | sso-login-form | The buttons of the single sign-on backends that the instance configures. | netbox/templates/login.html:94 | netbox/netbox/urls.py:24 | `{"from": "external", "env": [], "at": "netbox/netbox/settings.py:738"}` | Sign-in with single sign-on | Identity provider |
|  | Log In | form | {% url 'login' %} | The same form, checked by the directory when the LDAP backend is configured. | netbox/templates/login.html:42 | netbox/netbox/authentication/__init__.py:360 | `{"from": "external", "env": [], "at": "netbox/netbox/authentication/__init__.py:348"}` | Sign-in with the LDAP directory | LDAP directory |
| netbox |  | token | def authenticate | A token in the Authorization header, created on the account page or with the provisioning route. | netbox/netbox/api/authentication.py:25 | netbox/netbox/api/authentication.py:66 | `{"from": "registration", "env": [], "at": "netbox/users/api/views.py:81", "documented_in": "docs/integrations/rest-api.md:935"}` | API request authentication, Object write over the REST API, GraphQL query of a client |  |
| netbox |  | token | def authenticate | The token that the API tests create. | netbox/netbox/api/authentication.py:25 | netbox/netbox/api/authentication.py:66 | `{"from": "fixture", "env": [], "at": "netbox/utilities/testing/api.py:126"}` | tests of netbox |  |
| netbox |  | basic | tokens/provision/ | A name and a password in the JSON body, to obtain a token. | netbox/users/api/urls.py:20 | netbox/users/api/serializers_/tokens.py:110 | `{"from": "seed", "env": [], "at": "netbox/users/models/users.py:92", "documented_in": "docs/installation/3-netbox.md:282"}` | API token provisioning with a password |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Of the concrete models of the ten apps (about 148), 55 entities are drawn; the others belong to the members of Database or of a neighbouring entity. | One entity per model would give a node per symbol: rack roles, types, groups, templates and through tables follow their main entity. |
| The screens are grouped by menu: 1,203 registrations of views on models (479 in dcim, 166 in ipam, 148 in extras, 91 in circuits, 88 in vpn, 70 in virtualization, 52 in tenancy, 52 in users, 27 in core, 27 in wireless, 3 in account) are not nodes of their own. | Each object has the same list, detail, add, edit, delete, import, bulk edit, rename and bulk delete pages, drawn once as Object pages. |
| Who pulls the translated strings from Transifex and commits them to the repository. | Only the mapping .tx/config is here; no workflow calls Transifex. |
| No flow reaches the Mail server. | The SMTP settings are there and User.email_user() can send, but no code of the project calls it; Django's default handler of errors to ADMINS is outside the repository. |
| No flow reaches OpenStack Swift, nor an S3 bucket as storage of uploads. | The storage backend is chosen in the instance's STORAGES or STORAGE_BACKEND parameter, which is not in the repository. |
| Which identity providers are used, and how the session of a single sign-on is opened. | The backend comes from REMOTE_AUTH_BACKEND and SOCIAL_AUTH_* of the instance; the return route and the login are code of python-social-auth. |
| The plugins of an instance (routes, jobs, data backends, event actions). | They are installed and named in the PLUGINS parameter; the repository has only two test plugins. |
| The way GitHub tells Read The Docs to build. | The webhook is set in that service; the repository has only the build commands. |
| contrib/netbox.env was not opened. | It is a file of values; only the name of its one variable was taken. |
| The links of the interface to docs, help and plugin pages of NetBox Labs are not drawn. | They are plain links, not calls. |

### Of the graph

| what | class |
| --- | --- |
| the Python project and the front-end package.json are both named netbox: the front end is written with name null and declared_name netbox, so that its root, netbox/project-static, names it without ambiguity | duplicate_module_name |
| the dependencies of the Python project are dynamic: scripts/packaging/hatch_metadata.py, a Hatch hook, reads them from requirements.txt at build time | dynamic_dependencies |
| every object has one entry for its collection line of urls.py (kind model): get_model_urls() turns it, and the <int:pk>/ line just below it, into the views registered with register_model_view; 1,203 registrations (dcim 479, ipam 166, extras 148, circuits 91, vpn 88, virtualization 70, tenancy 52, users 52, core 27, wireless 27, account 3) are not enumerated. A registered name gives the path: list is the empty path, add, import, edit, rename and delete follow it, and the tabs of an object (changelog, journal, jobs, contacts, trace, render-config) are registered too, some by a mixin of the model's features | registered_routes |
| every REST resource has one entry (kind router): DRF's router adds /{id}/ with GET, PUT, PATCH and DELETE, and NetBoxRouter adds PUT, PATCH and DELETE on the list; the read-only resources are written with GET only. The trace action exists on six endpoint resources and paths on four pass-through resources (two of them in circuits), each written once; render-config also on virtual machines | registered_routes |
| the routes of python-social-auth, django-prometheus, django-debug-toolbar and drf-spectacular come from their packages: written once as an include, without a handler in the project | library_routes |
| the addresses that the front end calls are in data-url attributes written by the forms (get_action_url) and by the templates: the choice fields can call any list of the REST API (about 150), joined here once | address_from_markup |
| the links, forms and buttons of the 369 templates that go to the views registered on models (action_url, the table columns, the menu of navigation/menu.py with 127 entries) are not joined one by one | joined_callers |
| only the main 47 pages are listed; the other templates are the panels, tabs, HTMX fragments and widgets of the same pages | pages_not_enumerated |
| the 67 addEventListener lines of the TypeScript sources are listed only where they call a route or change a state a person sees (30 actions) | actions_not_enumerated |
| of about 148 tables, 31 have their writers and readers; the others are written by the same generic views and view sets and read by the same lists, through the queryset of each view | generic_access |
| the GraphQL query has 130 types with a single and a list field each (260 fields), resolved by strawberry-django from the models: the endpoint is one route | graphql_fields |
| the order of the jobs is a run-time fact: a call of JobRunner.enqueue() reaches the run() of the class through RQ, which stores the function by name and the record of the job by key | queue_link |
| events reach the rules engine through EVENTS_PIPELINE, a list of dotted names imported at run time, and the actions through a registry that plugins extend | dynamic_import |
| the Django signals connect receivers to every model: the link from a save to the change log, the search index and the notifications is not in the code that saves | signal_link |
| the variables that Jinja templates read with env() depend on JINJA_ENVIRONMENT_PARAMS of the instance | run_time_names |
| the plugins, the storage backends, the data backends and the authentication backends are named in the configuration of the instance, which is not in the repository | instance_configuration |
| the two test plugins under netbox/netbox/tests are loaded only with the test configuration; their routes are not listed | test_only |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| netbox | Web interface, GraphiQL and Documentation have no test driven by a browser. | The tests call the views with Django's test client; there is no Selenium or Playwright. | no_ui_tests |
| netbox/project-static | The front end has no tests. | package.json has only bundle, format and validate scripts, and no test file exists. | no_tests |
| netbox/project-static | No debug command. | It runs in the browser, from a bundle with source maps. | no_debug |
| netbox | ruff check (CI action and pre-commit), manage.py check and makemigrations --check, coverage combine and report, twine check, scripts/verify_dependencies.py, verify_release_tag.py, verify_sdist_contents.py, verify_wheel_contents.py and verify_wheel_metadata.py, scripts/verify-openapi.sh, scripts/save_database.sh, netbox version, secret-key and check, manage.py nbshell, syncdatasource and runscript, gh issue commands of the workflows. | Lint, checks, release, dumps and shells are none of the five kinds. | other_kind |
| netbox/project-static | yarn format, format:scripts, format:styles, validate, validate:lint, validate:types, validate:formatting and its two parts. | Format, lint and type check; CI and pre-commit run validate. | other_kind |
| netbox | The port of zensical serve. | mkdocs.yml has no address; the tool's default is not written in the project. | port_not_declared |
| netbox | contrib/netbox.env: one name, NETBOX_ROOT, was read; its value was not. | It is a tracked file of values, an example for the systemd units of a pip installation. | environment_file |
| netbox | netbox/netbox/configuration_testing.py:12, 47 and 52: the database password, the secret key and the pepper of the test configuration. | Written as literals; the file says that they are for tests only. | secret_in_source |
| netbox | .github/workflows/ci.yml:120 and .github/workflows/release.yml:247 and 269: the password of the service containers. | Written as literals in the workflows. | secret_in_source |
| netbox | scripts/smoketest_configuration.py:11, 13 and 19: default values of the pepper, of the secret key and of the database password. | Defaults of the variables of the smoke test. | secret_in_source |
| netbox | .claude/skills/run-tests/SKILL.md:22: the credentials of the test database. | Written in the instructions for the tests. | secret_in_source |
| netbox | A started instance has no account. | createsuperuser asks a person for the name and the password; the project has no seed, and the demo data of the documentation are in another repository. | no_test_account |
| netbox | Single sign-on and LDAP need an account of the configured service. | The backend and its credentials are in the configuration of the instance. | external_account_required |
| netbox | netbox/netbox/configuration.py and ldap_config.py, gunicorn.py and local_requirements.txt of an instance. | They are written by who installs, from the templates, and git ignores them; the required parameters are ALLOWED_HOSTS, DATABASES, REDIS and SECRET_KEY, with API_TOKEN_PEPPERS for version 2 tokens. They are Python names, not environment variables. | outside_repository |
| netbox | The demo data loaded with loaddata. | They are in the netbox-demo-data repository. | outside_repository |
| netbox | The sign-in with a trusted header of the reverse proxy is not in logins. | None of the methods of the brief is a header; it is off by default, the header is HTTP_REMOTE_USER, read at netbox/netbox/middleware.py:179. | not_established |
| netbox | The order of the units is not declared: whether the server runs without the worker. | It does run, but scripts, background writes, webhooks and synchronizations wait for a worker (netbox/extras/views.py:1755 refuses a script without one). | not_established |
| netbox | The variables that Jinja templates read with env(). | The names are patterns in JINJA_ENVIRONMENT_PARAMS of the instance (netbox/utilities/jinja2.py:45). | not_established |
| netbox | The variables of the workflow steps that only close or comment issues (GH_REPO, NUMBER, COMMENT, ISSUE, ISSUE_NUMBER, VERDICT_JSON). | They are values of the event, in steps that neither test, start, build, prepare nor release; the variables of the triage script and the tokens are listed with an empty used_for. | not_established |
