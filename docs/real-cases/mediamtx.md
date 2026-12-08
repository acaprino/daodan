# MediaMTX (`mediamtx`)

Written by `python tests/references/case_pages.py` from the references in `examples/mediamtx/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/bluenviron/mediamtx |
| commit | a84d3ac0123bdeb898d59ddd306b1f13c33d2746 |
| licence | MIT |
| why | A single-binary Go media daemon with no database: six streaming protocols, a control API, embedded browser pages, hooks that run commands, and configuration as the only store. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 67 |
| flows | 25 |
| flow steps | 142 |
| modules | 1 |
| entry points | 221 |
| routes joined to callers | 20 |
| external calls | 14 |
| stores | 7 |
| declared commands | 26 |
| proposed commands | 1 |
| environment variables | 9 |
| of which secret | 6 |
| logins | 4 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MediaMTX | altro |  |  |  | The whole product: one Go binary that receives, serves, records, forwards and plays back live media streams over RTSP, RTMP, HLS, WebRTC, SRT and MoQ, with a control API. | main.go, internal | `[{"at": "main.go:11", "has": "core.New"}]` |  |  |  |  |  |
| Publisher | attore | external |  |  | A person or system that sends a live stream into a path of the server. |  | `[{"at": "internal/servers/rtsp/session.go:390", "has": "AddPublisher"}]` | internal/servers/rtsp/session.go:390, mediamtx.yml:498 |  |  |  |  |
| Viewer | attore | external |  |  | A person who watches or listens to a stream, live or recorded. |  | `[{"at": "internal/servers/rtsp/session.go:282", "has": "AddReader"}]` | internal/servers/rtsp/session.go:282 |  |  |  |  |
| Administrator | attore | external |  |  | The operator who writes the configuration file, calls the control API and runs or upgrades the binary. |  | `[{"at": "internal/api/api.go:115", "has": "router.Group(\"/v3\")"}]` | internal/api/api.go:115, mediamtx.yml:66 |  |  |  |  |
| Contributor | attore | external |  |  | A person who develops MediaMTX: runs the tests, the linters and the release. |  | `[{"at": "Makefile:13", "has": "run tests"}]` | Makefile:7, scripts/test.mk:25 |  |  |  |  |
| Camera or encoder | dispositivo | external |  |  | An IP camera, a hardware encoder or a program such as OBS, FFmpeg or GStreamer that publishes a stream to the server. |  | `[{"at": "internal/servers/rtmp/conn.go:331", "has": "AddPublisher"}]` | internal/servers/rtmp/conn.go:331, internal/servers/srt/conn.go:293 |  |  |  |  |
| Media player | dispositivo | external |  |  | A program such as VLC, FFmpeg or GStreamer that reads a stream over RTSP, RTMP, SRT or HLS. |  | `[{"at": "internal/servers/rtsp/conn.go:154", "has": "Describe"}]` | internal/servers/rtsp/conn.go:154, internal/servers/srt/conn.go:330 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that opens the read and publish pages the server embeds. |  | `[{"at": "internal/servers/webrtc/http_server.go:448", "has": "onPage"}]` | internal/servers/webrtc/http_server.go:448, internal/servers/hls/http_server.go:80 |  |  |  |  |
| Raspberry Pi camera | dispositivo | external |  |  | A camera attached to a Raspberry Pi, used as the source of a path set to rpiCamera. |  | `[{"at": "internal/staticsources/handler.go:192", "has": "\"rpiCamera\""}]` | internal/staticsources/handler.go:192, mediamtx.yml:498 |  |  |  |  |
| Server machine | dispositivo | external |  |  | The Linux, macOS or Windows machine, container or Raspberry Pi on which the binary runs. |  | `[{"at": "docker/standard.Dockerfile:14", "has": "ENTRYPOINT"}, {"at": "docs/2-features/16-start-on-boot.md:25", "has": "ExecStart"}]` | docker/standard.Dockerfile:14, docs/2-features/16-start-on-boot.md:25 |  |  |  |  |
| Media server | servizio o API |  | MediaMTX |  | The core: parses the command line, loads the configuration, creates every server, the path manager and the API, and rebuilds them when the configuration changes. | internal/core/core.go, internal/core/core_api.go | `[{"at": "internal/core/core.go:728", "has": "&pathManager{"}]` |  |  |  |  |  |
| Path manager | funzionalità |  | Media server |  | Finds or creates the path a client asks for, checks access with the authentication manager and hands publishers and readers to the path. | internal/core/path_manager.go | `[{"at": "internal/core/path_manager.go:444", "has": "Authenticate"}]` |  |  |  |  |  |
| Stream path | funzionalità |  | Media server |  | One named path: its source (a publisher or a static source), its in-memory stream, its readers, its hooks, its recording and its forwarding. | internal/core/path.go, internal/stream | `[{"at": "internal/core/path.go:967", "has": "&stream.Stream{"}]` |  |  |  |  |  |
| Hooks | funzionalità |  | Media server |  | Runs the commands of runOnInit, runOnDemand, runOnReady/Available, runOnRead, runOnConnect and runOnRecordSegment* with MTX_ variables. | internal/hooks, internal/externalcmd | `[{"at": "internal/externalcmd/cmd_os_other.go:25", "has": "exec.Command"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | Media server |  | Reads mediamtx.yml, decrypts it when MTX_CONFKEY is set, overrides every field from MTX_ variables and validates it. | internal/conf | `[{"at": "internal/conf/conf.go:621", "has": "os.ReadFile"}, {"at": "internal/conf/conf.go:594", "has": "env.Load(\"MTX\", conf)"}]` |  |  |  |  |  |
| Configuration watcher | funzionalità |  | Media server |  | Watches the configuration file and signals the core when it changes. | internal/confwatcher | `[{"at": "internal/confwatcher/confwatcher.go:39", "has": "fsnotify.NewWatcher"}]` |  |  |  |  |  |
| Logger | funzionalità |  | Media server |  | Writes the log to standard output, a file or syslog. | internal/logger | `[{"at": "internal/logger/destination_file.go:18", "has": "os.OpenFile"}]` |  |  |  |  |  |
| Upgrade command | funzionalità |  | Media server |  | With --upgrade, finds the newest release tag and replaces the running binary; with --check-version, only compares the versions. | internal/upgrade | `[{"at": "internal/upgrade/upgrade.go:98", "has": "selfupdate.Apply"}, {"at": "internal/core/core.go:309", "has": "upgrade.Upgrade"}]` |  |  |  |  |  |
| Authentication manager | autenticazione |  | MediaMTX |  | Decides whether a request may publish, read, play back or use the API: internal users of the configuration, an external HTTP server or a JWT. | internal/auth | `[{"at": "internal/auth/manager.go:199", "has": "func (m *Manager) Authenticate"}]` |  |  |  |  |  |
| Static sources | funzionalità |  | Media server |  | Pulls a path's stream from a URL (RTSP, RTMP, HLS, MPEG-TS, SRT, MoQ, WHEP, RTP) or from the Raspberry Pi camera, always or on demand. | internal/staticsources | `[{"at": "internal/staticsources/handler.go:118", "has": "&ssrtsp.Source{"}]` |  |  |  |  |  |
| Forwarder | funzionalità |  | Media server |  | Sends a copy of a ready stream to each destination in the path's forward list. | internal/forward | `[{"at": "internal/forward/dest_handler.go:227", "has": "&forwardrtsp.Dest{"}]` |  |  |  |  |  |
| Recorder | funzionalità |  | Media server |  | Writes a ready stream to disk as fMP4 or MPEG-TS segments under recordPath. | internal/recorder, internal/recordstore | `[{"at": "internal/recorder/format_fmp4_segment.go:177", "has": "os.Create"}, {"at": "internal/core/path.go:1060", "has": "&recorder.Recorder{"}]` |  |  |  |  |  |
| Recording cleaner | lavoro a orario |  | Media server |  | Every 30 minutes, or every half of the shortest recordDeleteAfter, deletes the segments older than recordDeleteAfter and the empty folders. | internal/recordcleaner | `[{"at": "internal/recordcleaner/cleaner.go:83", "has": "30 * 60 * time.Second"}, {"at": "internal/recordcleaner/cleaner.go:64", "has": "time.NewTimer"}]` |  |  |  |  |  |
| RTSP server | servizio o API |  | MediaMTX |  | Accepts RTSP publishers and readers on :8554 and RTSPS on :8322, with UDP, multicast and TCP transports. | internal/servers/rtsp | `[{"at": "internal/core/core.go:758", "has": "&rtsp.Server{"}, {"at": "mediamtx.yml:245", "has": "rtspAddress: :8554"}]` |  |  |  |  |  |
| RTMP server | servizio o API |  | MediaMTX |  | Accepts RTMP publishers and readers on :1935 and RTMPS on :1936. | internal/servers/rtmp | `[{"at": "internal/core/core.go:845", "has": "&rtmp.Server{"}, {"at": "mediamtx.yml:290", "has": "rtmpAddress: :1935"}]` |  |  |  |  |  |
| HLS server | servizio o API |  | MediaMTX |  | Muxes paths into HLS playlists and segments and serves them, with a player page, on :8888. | internal/servers/hls | `[{"at": "internal/core/core.go:901", "has": "&hls.Server{"}, {"at": "mediamtx.yml:311", "has": "hlsAddress: :8888"}]` |  |  |  |  |  |
| WebRTC server | servizio o API |  | MediaMTX |  | Serves WHIP and WHEP on :8889 with read and publish pages, and carries media over ICE on UDP :8189. | internal/servers/webrtc | `[{"at": "internal/core/core.go:934", "has": "&webrtc.Server{"}, {"at": "mediamtx.yml:374", "has": "webrtcAddress: :8889"}]` |  |  |  |  |  |
| SRT server | servizio o API |  | MediaMTX |  | Accepts SRT publishers and readers on UDP :8890; the stream id names the path and the action. | internal/servers/srt | `[{"at": "internal/core/core.go:972", "has": "&srt.Server{"}, {"at": "mediamtx.yml:434", "has": "srtAddress: :8890"}]` |  |  |  |  |  |
| MoQ server | servizio o API |  | MediaMTX |  | Serves Media over QUIC through WebTransport on :8892 and native QUIC on :8893, with read and publish pages. | internal/servers/moq | `[{"at": "internal/core/core.go:999", "has": "&moq.Server{"}, {"at": "mediamtx.yml:451", "has": "moqQUICAddress: :8893"}]` |  |  |  |  |  |
| Control API | servizio o API |  | MediaMTX |  | The HTTP API under /v3 on :9997, off by default: configuration, paths, connections and sessions of every protocol, recordings. | internal/api, api/openapi.yaml | `[{"at": "internal/core/core.go:1025", "has": "&api.API{"}, {"at": "mediamtx.yml:153", "has": "apiAddress: :9997"}]` |  |  |  |  |  |
| Configuration endpoints | funzionalità |  | Control API |  | Read and change the global settings, the path defaults, the paths and the internal users; changes are applied at once and not saved to the file. | internal/api/api_config_global.go, internal/api/api_config_path_defaults.go, internal/api/api_config_paths.go, internal/api/api_config_internal_users.go | `[{"at": "internal/api/api.go:141", "has": "/config/paths/patch/*name"}]` |  |  |  |  |  |
| Path endpoints | funzionalità |  | Control API |  | List the active paths, their readers, forward destinations and static sources. | internal/api/api_paths.go, internal/api/api_path_readers.go, internal/api/api_forward_dests.go, internal/api/api_static_sources.go | `[{"at": "internal/api/api.go:145", "has": "/paths/list"}]` |  |  |  |  |  |
| Connection and session endpoints | funzionalità |  | Control API |  | List, show and kick the connections and sessions of each protocol server. | internal/api/api_rtsp.go, internal/api/api_rtmp.go, internal/api/api_hls.go, internal/api/api_webrtc.go, internal/api/api_srt.go, internal/api/api_moq.go | `[{"at": "internal/api/api.go:178", "has": "/rtsp/sessions/kick/:id"}]` |  |  |  |  |  |
| Recording endpoints | funzionalità |  | Control API |  | List the recorded paths and segments and delete a segment. | internal/api/api_recordings.go | `[{"at": "internal/api/api.go:261", "has": "/recordings/segments/delete"}]` |  |  |  |  |  |
| Playback server | servizio o API |  | MediaMTX |  | HTTP server on :9996, off by default, that lists recorded spans and serves a time range as fMP4 or MP4. | internal/playback, api/playback.openapi.yaml | `[{"at": "internal/playback/server.go:55", "has": "\"/list\""}, {"at": "mediamtx.yml:216", "has": "playbackAddress: :9996"}]` |  |  |  |  |  |
| Metrics endpoint | servizio o API |  | MediaMTX |  | HTTP server on :9998, off by default, that exposes paths, connections and sessions as Prometheus metrics. | internal/metrics | `[{"at": "internal/metrics/metrics.go:137", "has": "\"/metrics\""}, {"at": "mediamtx.yml:174", "has": "metricsAddress: :9998"}]` |  |  |  |  |  |
| pprof endpoint | servizio o API |  | MediaMTX |  | HTTP server on :9999, off by default, that exposes the Go profiler. | internal/pprof | `[{"at": "internal/core/core.go:675", "has": "&pprof.PPROF{"}, {"at": "mediamtx.yml:195", "has": "pprofAddress: :9999"}]` |  |  |  |  |  |
| WebRTC read page | schermata |  | WebRTC server | Browser | The page at /<path>/ that plays a stream through WHEP. | internal/servers/webrtc/read_index.html, internal/servers/webrtc/reader.js | `[{"at": "internal/servers/webrtc/read_index.html:91", "has": "MediaMTXWebRTCReader"}]` |  |  |  |  |  |
| WebRTC publish page | schermata |  | WebRTC server | Browser | The page at /<path>/publish that sends the browser's camera and microphone through WHIP. | internal/servers/webrtc/publish_index.html, internal/servers/webrtc/publisher.js | `[{"at": "internal/servers/webrtc/publish_index.html:188", "has": "MediaMTXWebRTCPublisher"}]` |  |  |  |  |  |
| HLS read page | schermata |  | HLS server | Browser | The page at /<path>/ that plays the path's HLS playlist with hls.js. | internal/servers/hls/index.html | `[{"at": "internal/servers/hls/index.html:99", "has": "new Hls("}]` |  |  |  |  |  |
| MoQ read page | schermata |  | MoQ server | Browser | The page at /<path>/ that plays a stream over WebTransport. | internal/servers/moq/read_index.html, internal/servers/moq/reader.js | `[{"at": "internal/servers/moq/read_index.html:84", "has": "MediaMTXMoQReader"}]` |  |  |  |  |  |
| MoQ publish page | schermata |  | MoQ server | Browser | The page at /<path>/publish that sends the browser's camera over WebTransport. | internal/servers/moq/publish_index.html, internal/servers/moq/publisher.js | `[{"at": "internal/servers/moq/publish_index.html:198", "has": "MediaMTXMoQPublisher"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Media server |  | mediamtx.yml, or the path given on the command line: every setting, the internal users, the path definitions and the hooks. | mediamtx.yml | `[{"at": "internal/conf/conf.go:621", "has": "os.ReadFile(fpath)"}, {"at": "mediamtx.yml:879", "has": "paths:"}]` |  |  |  |  |  |
| Recordings folder | filesystem |  | Media server |  | ./recordings/<path>/ by default: the recorded segments, named by their start time. | internal/recordstore | `[{"at": "mediamtx.yml:578", "has": "recordPath: ./recordings/%path"}]` |  |  |  |  |  |
| HLS directory | filesystem |  | HLS server |  | When hlsDirectory is set, the folder where the muxers write segments instead of keeping them in memory. | internal/servers/hls/muxer_instance.go | `[{"at": "internal/servers/hls/muxer_instance.go:86", "has": "os.MkdirAll"}, {"at": "mediamtx.yml:359", "has": "hlsDirectory"}]` |  |  |  |  |  |
| Log file | filesystem |  | Logger |  | mediamtx.log when logDestinations includes file. | internal/logger/destination_file.go | `[{"at": "mediamtx.yml:16", "has": "logFile: mediamtx.log"}]` |  |  |  |  |  |
| TLS key and certificate files | filesystem |  | Media server |  | The server key and certificate of the encrypted listeners; MoQ generates auto.key and auto.crt when they are missing. | internal/certloader | `[{"at": "internal/certloader/certloader.go:134", "has": "os.WriteFile(cl.KeyPath"}, {"at": "mediamtx.yml:459", "has": "moqServerCert: auto.crt"}]` |  |  |  |  |  |
| Packet capture files | filesystem |  | Media server |  | With dumpPackets, one .pcapng file per connection, for debugging. | internal/packetdumper | `[{"at": "internal/packetdumper/conn.go:99", "has": ".pcapng"}, {"at": "mediamtx.yml:20", "has": "dumpPackets: false"}]` |  |  |  |  |  |
| Build and test scripts | funzionalità |  | MediaMTX |  | The make targets: tests, linters, formatting, binaries for every platform, Docker Hub images and API docs, most run inside Docker. | Makefile, scripts | `[{"at": "Makefile:28", "has": "include scripts/*.mk"}]` |  |  |  |  |  |
| CI workflows | funzionalità |  | MediaMTX |  | The four GitHub Actions workflows: test, lint, nightly binaries and release. | .github/workflows | `[{"at": ".github/workflows/test.yml:21", "has": "make test"}]` |  |  |  |  |  |
| Container images | funzionalità |  | MediaMTX |  | The four Dockerfiles that wrap the built binaries: standard, with FFmpeg, for the Raspberry Pi, and both. | docker | `[{"at": "docker/standard.Dockerfile:14", "has": "ENTRYPOINT"}]` |  |  |  |  |  |
| End-to-end tests | funzionalità |  | MediaMTX |  | Tests behind the enable_e2e_tests tag that build FFmpeg, GStreamer and VLC images and publish and read through them. | internal/teste2e | `[{"at": "internal/teste2e/rtsp_server_test.go:14", "has": "TestRTSPServerPublishRead"}]` |  |  |  |  |  |
| Code generators | funzionalità |  | MediaMTX |  | The go generate programs: the version file, the downloads of hls.js and of the Raspberry Pi camera component, and the API docs. | internal/core/versiongetter, internal/servers/hls/hlsjsdownloader, internal/staticsources/rpicamera/mtxrpicamdownloader, internal/apidocsgen | `[{"at": "internal/core/core.go:45", "has": "go:generate"}]` |  |  |  |  |  |
| External authentication server | servizio o API | external |  |  | A web service of the operator, used when authMethod is http. |  | `[{"at": "internal/auth/manager.go:312", "has": "httpClient.Post"}]` | internal/auth/manager.go:312, mediamtx.yml:104 | provider | decides whether a user may publish, read, play back or use the API | HTTP POST of the request as JSON to authHTTPAddress |  |
| JWT identity provider | autenticazione | external |  |  | An identity server such as Keycloak, used when authMethod is jwt. |  | `[{"at": "internal/auth/manager.go:409", "has": "httpClient.Get(m.JWTJWKS)"}]` | internal/auth/manager.go:409, mediamtx.yml:130 | provider | issues the JWTs that clients present and publishes their keys | HTTP GET of the JWKS at authJWTJWKS |  |
| STUN or TURN server | servizio o API | external |  |  | A STUN or TURN server the operator configures. |  | `[{"at": "internal/servers/webrtc/server.go:527", "has": "generateICEServers"}]` | internal/servers/webrtc/server.go:527, mediamtx.yml:414 | provider | gives the public address of a peer, or relays WebRTC traffic | ICE servers listed in webrtcICEServers2, none by default |  |
| Remote media source | servizio o API | external |  |  | The URL in a path's source setting. |  | `[{"at": "internal/staticsources/rtsp/source.go:279", "has": "c.Start()"}]` | internal/staticsources/handler.go:112, internal/staticsources/rtsp/source.go:279 | provider | a camera or server the server pulls a stream from | client connection over RTSP, RTMP, HLS, MPEG-TS, SRT, MoQ, WHEP or RTP |  |
| Forward destination | servizio o API | external |  |  | A URL in a path's forward list, such as another server, a CDN or a streaming platform. |  | `[{"at": "internal/forward/rtsp/dest.go:110", "has": "client.Start()"}]` | internal/forward/dest_handler.go:52, internal/forward/rtsp/dest.go:110 | provider | a server that receives a copy of a stream | client connection over RTMP, RTSP, SRT, MoQ or WHIP |  |
| External command | altro | external |  |  | A command of the operator, written in a run* setting. |  | `[{"at": "internal/externalcmd/cmd_os_other.go:34", "has": "cmd.Start()"}]` | internal/externalcmd/cmd_os_other.go:25, mediamtx.yml:786 | provider | the program a hook runs, often FFmpeg or GStreamer | child process with the MTX_ variables in its environment |  |
| Raspberry Pi camera component | altro | external |  |  | mtxrpicam from the mediamtx-rpicamera project. |  | `[{"at": "internal/staticsources/rpicamera/camera_arm_.go:214", "has": "exec.Command"}]` | internal/staticsources/rpicamera/camera_arm_.go:214, internal/staticsources/rpicamera/mtxrpicamdownloader/main.go:100 | provider | drives the camera through libcamera and encodes the video | the mtxrpicam program, embedded in the binary, extracted and run as a child process; frames come back through pipes |  |
| Syslog | servizio o API | external |  |  | The syslog of the server machine, when logDestinations includes syslog. |  | `[{"at": "internal/logger/destination_syslog_other.go:18", "has": "syslog.New"}]` | internal/logger/destination_syslog_other.go:18 | provider | the system log | messages to the local syslog daemon |  |
| Prometheus | servizio o API | external |  |  | A Prometheus server of the operator. |  | `[{"at": "docs/2-features/21-metrics.md:3", "has": "Prometheus"}]` | docs/2-features/21-metrics.md:3, internal/metrics/metrics.go:137 | provider | collector of the metrics | scrapes /metrics on the metrics port | prometheus |
| GitHub | servizio o API | external |  |  | github.com. |  | `[{"at": "internal/upgrade/upgrade.go:20", "has": "https://github.com/bluenviron/mediamtx"}]` | internal/upgrade/upgrade.go:20, internal/servers/hls/hlsjsdownloader/main.go:33 | provider | hosts the releases of MediaMTX, hls.js and mediamtx-rpicamera | git tag listing and HTTPS downloads | github |
| Github Actions | servizio o API | external |  |  | The service that runs the four workflows. |  | `[{"at": ".github/workflows/test.yml:21", "has": "make test"}]` | .github/workflows/test.yml:21, .github/workflows/release.yml:23 | provider | continuous integration and release | workflows started by pushes, pull requests, tags and by hand | github.actions |
| Codecov | servizio o API | external |  |  | Codecov. |  | `[{"at": ".github/workflows/test.yml:23", "has": "codecov/codecov-action"}]` | .github/workflows/test.yml:23 | provider | test coverage reports | upload from the test workflow | codecov |
| Docker Hub | altro | external |  |  | The bluenviron/mediamtx repository on Docker Hub. |  | `[{"at": "scripts/dockerhub.mk:3", "has": "dockerhub:"}]` | scripts/dockerhub.mk:3, .github/workflows/release.yml:151 | provider | registry of the published images | docker buildx push from the release workflow | docker-hub |
| Docker | altro | external |  |  | The Docker engine of the developer or the CI runner. |  | `[{"at": "scripts/test.mk:26", "has": "docker build"}]` | scripts/test.mk:26, scripts/binaries.mk:58 | provider | runs the tests, linters and cross builds in containers | docker build and docker run from the make targets | docker |

## 4. Flows

### Publish a stream over RTSP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Publisher, Camera or encoder, RTSP server, Path manager, Authentication manager, Stream path, Hooks, External command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | RTSP server | an encoder connects and sends ANNOUNCE and RECORD |

**Effects**

| node | what |
| --- | --- |
| Stream path | the path has a ready stream that readers can attach to |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Publisher | Camera or encoder | the stream to publish and the path name | usa | docs/3-publish/index.md:1 | Publish with |
| 2 | Camera or encoder | RTSP server | RTSP session with the track description | trasferisce | internal/servers/rtsp/server.go:178 | net.Listen |
| 3 | RTSP server | Path manager | path name, credentials and tracks | chiama | internal/servers/rtsp/session.go:390 | s.pathManager.AddPublisher |
| 4 | Path manager | Authentication manager | the publish request | chiama | internal/core/path_manager.go:444 | pm.authManager.Authenticate |
| 5 | Path manager | Stream path | the publisher | chiama | internal/core/path.go:602 | doAddPublisher |
| 6 | Stream path | Hooks | path name, query and source | attiva | internal/core/path.go:991 | hooks.OnAvailable |
| 7 | Hooks | External command | the runOnAvailable command with MTX_PATH and the other variables | attiva | internal/externalcmd/cmd_os_other.go:25 | exec.Command |

### Read a stream with a media player

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Viewer, Media player, RTSP server, RTMP server, SRT server, Path manager, Authentication manager, Stream path, Hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | RTSP server | a player connects and asks for a path |
| evento hardware | SRT server | a player connects with a read stream id |

**Effects**

| node | what |
| --- | --- |
| Media player | the player shows the live stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Media player | the stream URL | usa | docs/4-read/index.md:1 | Read with |
| 2 | Media player | RTSP server | DESCRIBE, SETUP and PLAY | chiama | internal/servers/rtsp/server.go:178 | net.Listen |
| 3 | Media player | RTMP server | RTMP play request | chiama | internal/servers/rtmp/server.go:115 | net.Listen |
| 4 | RTSP server | Path manager | path name and credentials | chiama | internal/servers/rtsp/session.go:282 | s.pathManager.AddReader |
| 5 | RTMP server | Path manager | path name and credentials | chiama | internal/servers/rtmp/conn.go:167 | c.pathManager.AddReader |
| 6 | SRT server | Path manager | path name and credentials from the stream id | chiama | internal/servers/srt/conn.go:330 | c.pathManager.AddReader |
| 7 | Path manager | Authentication manager | the read request | chiama | internal/core/path_manager.go:406 | pm.authManager.Authenticate |
| 8 | Path manager | Stream path | the reader | chiama | internal/core/path.go:664 | doAddReader |
| 9 | Stream path | RTMP server | media packets | trasferisce | internal/servers/rtmp/conn.go:249 | res.Stream.AddReader |
| 10 | Stream path | SRT server | media packets | trasferisce | internal/servers/srt/conn.go:419 | res.Stream.AddReader |
| 11 | RTSP server | Hooks | reader type and id | attiva | internal/servers/rtsp/session.go:366 | hooks.OnRead |

### Watch a stream in the browser over WebRTC

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Browser, WebRTC read page, WebRTC server, Path manager, Authentication manager, Stream path, STUN or TURN server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | WebRTC read page | GET /<path>/ on the WebRTC port |

**Effects**

| node | what |
| --- | --- |
| WebRTC read page | the video plays in the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser | the page address | usa | docs/4-read/07-web-browsers.md:22 | http://localhost:8889/mystream |
| 2 | Browser | WebRTC read page | page request | chiama | internal/servers/webrtc/http_server.go:448 | s.onPage |
| 3 | WebRTC read page | WebRTC server | SDP offer posted to the whep address | chiama | internal/servers/webrtc/read_index.html:92 | new URL("whep" |
| 4 | WebRTC server | Path manager | path name and credentials | chiama | internal/servers/webrtc/session.go:536 | s.pathManager.AddReader |
| 5 | Path manager | Authentication manager | the read request | chiama | internal/core/path_manager.go:406 | pm.authManager.Authenticate |
| 6 | Path manager | Stream path | the reader | chiama | internal/core/path.go:664 | doAddReader |
| 7 | Stream path | WebRTC server | media packets | trasferisce | internal/servers/webrtc/session.go:660 | res.Stream.AddReader |
| 8 | WebRTC server | STUN or TURN server | ICE server list for the connection | usa | internal/servers/webrtc/server.go:527 | generateICEServers |

### Publish from the browser over WebRTC

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Publisher, Browser, WebRTC publish page, WebRTC server, Path manager, Authentication manager, Stream path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | WebRTC publish page | GET /<path>/publish on the WebRTC port |

**Effects**

| node | what |
| --- | --- |
| Stream path | the browser's camera is a ready stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Publisher | Browser | camera and microphone | usa | internal/servers/webrtc/publish_index.html:242 | getUserMedia |
| 2 | Browser | WebRTC publish page | page request | chiama | internal/servers/webrtc/http_server.go:441 | s.onPage |
| 3 | WebRTC publish page | WebRTC server | SDP offer posted to the whip address | chiama | internal/servers/webrtc/publish_index.html:189 | new URL("whip" |
| 4 | WebRTC server | Path manager | path name, credentials and tracks | chiama | internal/servers/webrtc/session.go:505 | s.pathManager.AddPublisher |
| 5 | Path manager | Authentication manager | the publish request | chiama | internal/core/path_manager.go:444 | pm.authManager.Authenticate |
| 6 | Path manager | Stream path | the publisher | chiama | internal/core/path.go:602 | doAddPublisher |

### Watch a stream over HLS

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Browser, HLS read page, HLS server, Path manager, Authentication manager, Stream path, HLS directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | HLS read page | GET /<path>/ on the HLS port |

**Effects**

| node | what |
| --- | --- |
| HLS read page | hls.js plays the playlist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser | the page address | usa | docs/4-read/07-web-browsers.md:3 | accessing web pages hosted by the server |
| 2 | Browser | HLS read page | page request | chiama | internal/servers/hls/http_server.go:241 | hlsIndex |
| 3 | HLS read page | HLS server | requests of index.m3u8, media playlists and segments | chiama | internal/servers/hls/index.html:125 | hls.loadSource("index.m3u8" |
| 4 | HLS server | Path manager | path name and credentials | chiama | internal/servers/hls/http_server.go:207 | s.pathManager.FindPathConf |
| 5 | Path manager | Authentication manager | the read request | chiama | internal/core/path_manager.go:376 | pm.authManager.Authenticate |
| 6 | HLS server | Path manager | a muxer as reader of the path | chiama | internal/servers/hls/muxer.go:124 | m.pathManager.AddReader |
| 7 | Stream path | HLS server | media packets | trasferisce | internal/servers/hls/muxer_instance.go:126 | mi.stream.AddReader |
| 8 | HLS server | HLS directory | playlists and segments, when hlsDirectory is set | scrive | internal/servers/hls/muxer_instance.go:86 | os.MkdirAll |

### Watch a stream over MoQ in the browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Viewer, Browser, MoQ read page, MoQ server, Path manager, Stream path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MoQ read page | GET /<path>/ on the MoQ port |

**Effects**

| node | what |
| --- | --- |
| MoQ read page | the video plays over WebTransport |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Browser | the page address | usa | docs/4-read/07-web-browsers.md:3 | Media-over-QUIC |
| 2 | Browser | MoQ read page | page request | chiama | internal/servers/moq/http_server.go:315 | s.onPage |
| 3 | MoQ read page | MoQ server | credentials check at authmirror, then a WebTransport session | chiama | internal/servers/moq/read_index.html:78 | authmirror |
| 4 | MoQ server | Path manager | path name and credentials | chiama | internal/servers/moq/session.go:462 | s.pathManager.AddReader |
| 5 | Path manager | Stream path | the reader | chiama | internal/core/path.go:664 | doAddReader |
| 6 | Stream path | MoQ server | media packets | trasferisce | internal/servers/moq/session.go:623 | s.stream.AddReader |

### Publish a stream over RTMP or SRT

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Publisher, Camera or encoder, RTMP server, SRT server, Path manager, Authentication manager, Stream path, Hooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | RTMP server | an encoder such as OBS connects and publishes |
| evento hardware | SRT server | an encoder connects with a publish stream id |

**Effects**

| node | what |
| --- | --- |
| Stream path | the path has a ready stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Publisher | Camera or encoder | server address, path name and credentials | usa | docs/3-publish/index.md:1 | Publish with |
| 2 | Camera or encoder | RTMP server | RTMP publish session | trasferisce | internal/servers/rtmp/server.go:115 | net.Listen |
| 3 | Camera or encoder | SRT server | SRT connection with the stream id | trasferisce | internal/servers/srt/conn.go:147 | hooks.OnConnect |
| 4 | RTMP server | Hooks | connection type and id | attiva | internal/servers/rtmp/conn.go:90 | hooks.OnConnect |
| 5 | RTMP server | Path manager | path name, credentials and tracks | chiama | internal/servers/rtmp/conn.go:331 | c.pathManager.AddPublisher |
| 6 | SRT server | Path manager | path name, credentials and tracks | chiama | internal/servers/srt/conn.go:293 | c.pathManager.AddPublisher |
| 7 | Path manager | Authentication manager | the publish request | chiama | internal/core/path_manager.go:444 | pm.authManager.Authenticate |
| 8 | Path manager | Stream path | the publisher | chiama | internal/core/path.go:602 | doAddPublisher |

### Pull a stream from a static source

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Configuration file, Configuration loader, Stream path, Static sources, Remote media source |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Stream path | a path whose source is a URL is created, or first read when sourceOnDemand is set |

**Effects**

| node | what |
| --- | --- |
| Stream path | the remote stream is a ready stream of the path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration file | Configuration loader | the path's source URL | legge | internal/conf/conf.go:621 | os.ReadFile |
| 2 | Stream path | Static sources | the path settings | attiva | internal/core/path.go:256 | &staticsources.Handler{ |
| 3 | Static sources | Remote media source | RTSP, RTMP, HLS, SRT, MoQ or WHEP client request | chiama | internal/staticsources/rtsp/source.go:279 | c.Start() |
| 4 | Remote media source | Static sources | media tracks and packets | trasferisce | internal/staticsources/rtsp/source.go:182 | &gortsplib.Client{ |
| 5 | Static sources | Stream path | the source is ready, with its tracks | chiama | internal/staticsources/handler.go:305 | StaticSourceHandlerSetReady |

### Start a publisher on demand

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Media player, RTSP server, Path manager, Stream path, Hooks, External command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | RTSP server | a player asks for a path that has runOnDemand and no publisher |

**Effects**

| node | what |
| --- | --- |
| Stream path | the command publishes and the waiting reader is served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Media player | RTSP server | read request | chiama | internal/servers/rtsp/server.go:178 | net.Listen |
| 2 | RTSP server | Path manager | path name and credentials | chiama | internal/servers/rtsp/session.go:282 | s.pathManager.AddReader |
| 3 | Path manager | Stream path | the reader | chiama | internal/core/path.go:664 | doAddReader |
| 4 | Stream path | Hooks | path name and query | attiva | internal/core/path.go:894 | hooks.OnDemand |
| 5 | Hooks | External command | the runOnDemand command with MTX_PATH and RTSP_PORT | attiva | internal/externalcmd/cmd_os_other.go:34 | cmd.Start() |
| 6 | External command | RTSP server | the stream it publishes back | trasferisce | docs/2-features/13-on-demand-publishing.md:8 | rtsp://localhost:$RTSP_PORT/$MTX_PATH |

### Record a stream

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, tecnico |
| nodes | Stream path, Recorder, Recordings folder, External command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Stream path | a path with record set to yes becomes ready |

**Effects**

| node | what |
| --- | --- |
| Recordings folder | segment files of the stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream path | Recorder | record path, format and segment duration | attiva | internal/core/path.go:1060 | &recorder.Recorder{ |
| 2 | Stream path | Recorder | media packets | trasferisce | internal/recorder/recorder_instance.go:75 | ri.stream.AddReader |
| 3 | Recorder | Recordings folder | fMP4 or MPEG-TS segments | scrive | internal/recorder/format_fmp4_segment.go:177 | os.Create |
| 4 | Stream path | External command | runOnRecordSegmentCreate with MTX_SEGMENT_PATH | attiva | internal/core/path.go:1081 | cmd.Start() |

### Delete expired recordings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, operativo |
| nodes | Recording cleaner, Recordings folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Recording cleaner | every 30 minutes, or every half of the shortest recordDeleteAfter |

**Effects**

| node | what |
| --- | --- |
| Recordings folder | segments older than recordDeleteAfter and empty folders are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recordings folder | Recording cleaner | the segments of each path and their start times | legge | internal/recordcleaner/cleaner.go:127 | recordstore.FindSegments |
| 2 | Recording cleaner | Recordings folder | removal of expired segments | scrive | internal/recordcleaner/cleaner.go:134 | os.Remove |

### Play back a recording

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Viewer, Media player, Playback server, Authentication manager, Recordings folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Playback server | GET /list or GET /get on the playback port |

**Effects**

| node | what |
| --- | --- |
| Media player | the requested time range as an MP4 file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Viewer | Media player | path, start time and duration | usa | docs/4-read/index.md:1 | Read with |
| 2 | Media player | Playback server | GET /get with path, start and duration | chiama | internal/playback/server.go:56 | "/get" |
| 3 | Playback server | Authentication manager | the playback request | chiama | internal/playback/server.go:163 | s.AuthManager.Authenticate |
| 4 | Recordings folder | Playback server | the segments of the time range | legge | internal/playback/on_get.go:174 | recordstore.FindSegments |
| 5 | Recordings folder | Playback server | segment contents, remuxed into one file | legge | internal/playback/on_get.go:40 | os.Open |

### Change a path through the control API

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Control API, Configuration endpoints, Authentication manager, Media server, Path manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Configuration endpoints | PATCH /v3/config/paths/patch/<name> |

**Effects**

| node | what |
| --- | --- |
| Path manager | the path runs with the new settings; the file is not changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Configuration endpoints | new path settings as JSON | chiama | internal/api/api.go:141 | /config/paths/patch/*name |
| 2 | Control API | Authentication manager | the API request with its credentials | chiama | internal/api/api.go:373 | a.AuthManager.Authenticate |
| 3 | Configuration endpoints | Media server | the patched path | chiama | internal/api/api_config_paths.go:94 | APIConfigPathsPatch |
| 4 | Media server | Path manager | the new path settings | chiama | internal/core/core.go:1184 | p.pathManager.ReloadPathConfs |

### Inspect and kick clients through the control API

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Control API, Authentication manager, Path endpoints, Connection and session endpoints, Path manager, RTSP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Connection and session endpoints | POST /v3/rtsp/sessions/kick/<id> |
| rotta | Path endpoints | GET /v3/paths/list |

**Effects**

| node | what |
| --- | --- |
| RTSP server | the session is closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Path endpoints | list request | chiama | internal/api/api.go:145 | /paths/list |
| 2 | Control API | Authentication manager | the API request with its credentials | chiama | internal/api/api.go:373 | a.AuthManager.Authenticate |
| 3 | Path manager | Path endpoints | active paths with their source, tracks and readers | legge | internal/api/api_paths.go:16 | a.PathManager.APIPathsList |
| 4 | Administrator | Connection and session endpoints | session id to kick | chiama | internal/api/api.go:178 | /rtsp/sessions/kick/:id |
| 5 | Connection and session endpoints | RTSP server | session id | chiama | internal/api/api_rtsp.go:116 | a.RTSPServer.APISessionsKick |

### Manage recordings through the control API

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Administrator, Control API, Authentication manager, Recording endpoints, Recordings folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Recording endpoints | GET /v3/recordings/list and DELETE /v3/recordings/segments/delete |

**Effects**

| node | what |
| --- | --- |
| Recordings folder | the chosen segment is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Recording endpoints | path and segment start time | chiama | internal/api/api.go:261 | /recordings/segments/delete |
| 2 | Control API | Authentication manager | the API request with its credentials | chiama | internal/api/api.go:373 | a.AuthManager.Authenticate |
| 3 | Recordings folder | Recording endpoints | the recorded paths and their segments | legge | internal/api/api_recordings.go:48 | recordstore.FindSegments |
| 4 | Recording endpoints | Recordings folder | removal of the segment file | scrive | internal/api/api_recordings.go:151 | os.Remove |

### Scrape the metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Prometheus, Metrics endpoint, Authentication manager, Path manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics endpoint | GET /metrics on the metrics port |

**Effects**

| node | what |
| --- | --- |
| Prometheus | counters of paths, connections and sessions in the Prometheus text format |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Metrics endpoint | scrape request | chiama | internal/metrics/metrics.go:137 | router.GET("/metrics" |
| 2 | Metrics endpoint | Authentication manager | the metrics request | chiama | internal/metrics/metrics.go:217 | m.AuthManager.Authenticate |
| 3 | Path manager | Metrics endpoint | paths with their bytes and readers | legge | internal/metrics/metrics.go:280 | pathManager.APIPathsList |

### Check a client's access

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Path manager, Authentication manager, Configuration file, External authentication server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Path manager | a protocol server asks to publish or read a path |

**Effects**

| node | what |
| --- | --- |
| Path manager | the request is accepted, or refused with a request for credentials |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Path manager | Authentication manager | user, password or token, IP, action, path and protocol | chiama | internal/core/path_manager.go:444 | pm.authManager.Authenticate |
| 2 | Configuration file | Authentication manager | internal users with their IPs and permissions, when authMethod is internal | legge | internal/auth/manager.go:240 | verifyCredentials |
| 3 | Authentication manager | External authentication server | the request as JSON, when authMethod is http | chiama | internal/auth/manager.go:312 | httpClient.Post |

### Check a client's access with a JWT

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Path manager, Authentication manager, JWT identity provider, Administrator, Control API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Path manager | a request carries a JWT and authMethod is jwt |
| rotta | Control API | POST /v3/auth/jwks/refresh |

**Effects**

| node | what |
| --- | --- |
| Authentication manager | the token's claims grant or deny the action |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Path manager | Authentication manager | the token and the request | chiama | internal/core/path_manager.go:406 | pm.authManager.Authenticate |
| 2 | JWT identity provider | Authentication manager | the signing keys (JWKS) | legge | internal/auth/manager.go:409 | httpClient.Get(m.JWTJWKS) |
| 3 | Administrator | Control API | refresh request | chiama | internal/api/api.go:119 | /auth/jwks/refresh |
| 4 | Control API | Authentication manager | order to fetch the keys again | chiama | internal/api/api.go:399 | RefreshJWTJWKS |

### Reload the configuration file

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Administrator, Configuration file, Configuration watcher, Media server, Configuration loader, Path manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Configuration file | the file is saved while the server runs |

**Effects**

| node | what |
| --- | --- |
| Media server | only the parts whose settings changed are recreated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Configuration file | edited settings | scrive | docs/2-features/04-configuration.md:33 | hot reloading |
| 2 | Configuration file | Configuration watcher | file change event | legge | internal/confwatcher/confwatcher.go:39 | fsnotify.NewWatcher |
| 3 | Configuration watcher | Media server | change signal | attiva | internal/core/core.go:417 | case <-confChanged: |
| 4 | Media server | Configuration loader | the configuration path | chiama | internal/core/core.go:420 | conf.Load |
| 5 | Configuration file | Configuration loader | the new settings | legge | internal/conf/conf.go:621 | os.ReadFile |
| 6 | Media server | Path manager | the new path settings | chiama | internal/core/core.go:1184 | p.pathManager.ReloadPathConfs |

### Start the server

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Administrator, Server machine, Media server, Configuration loader, Configuration file, Logger, Log file, Syslog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Media server | ./mediamtx, the container's entry point or a systemd service |

**Effects**

| node | what |
| --- | --- |
| Media server | every enabled server listens on its port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Server machine | the mediamtx command and an optional configuration path | usa | docs/1-kickoff/2-install.md:17 | ./mediamtx |
| 2 | Server machine | Media server | command-line arguments | attiva | main.go:11 | core.New(os.Args[1:]) |
| 3 | Media server | Configuration loader | the configuration path, or the default places | chiama | internal/core/core.go:353 | conf.Load |
| 4 | Configuration file | Configuration loader | the settings | legge | internal/conf/conf.go:621 | os.ReadFile |
| 5 | Media server | Logger | log level, destinations and file | chiama | internal/core/core.go:589 | &logger.Logger{ |
| 6 | Logger | Log file | log lines | scrive | internal/logger/destination_file.go:18 | os.OpenFile |
| 7 | Logger | Syslog | log lines | trasferisce | internal/logger/destination_syslog_other.go:18 | syslog.New |

### Forward a stream

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Stream path, Forwarder, Forward destination |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Stream path | a path with a forward list becomes ready |

**Effects**

| node | what |
| --- | --- |
| Forward destination | a copy of the stream, restarted when it fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream path | Forwarder | the ready stream | attiva | internal/core/path.go:1004 | pa.forwardManager.Start |
| 2 | Stream path | Forwarder | media packets | trasferisce | internal/forward/rtsp/dest.go:184 | d.Stream.AddReader |
| 3 | Forwarder | Forward destination | the stream over RTMP, RTSP, SRT, MoQ or WHIP | trasferisce | internal/forward/rtsp/dest.go:110 | client.Start() |

### Upgrade the binary

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Media server, Upgrade command, GitHub, Server machine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Media server | mediamtx --upgrade |

**Effects**

| node | what |
| --- | --- |
| Server machine | the binary is replaced by the newest release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Media server | --upgrade | chiama | docs/1-kickoff/3-upgrade.md:10 | ./mediamtx --upgrade |
| 2 | Media server | Upgrade command | current version and architecture | chiama | internal/core/core.go:309 | upgrade.Upgrade |
| 3 | GitHub | Upgrade command | release tags of the repository | legge | internal/upgrade/upgrade.go:31 | git.NewRemote |
| 4 | GitHub | Upgrade command | the release archive | trasferisce | internal/upgrade/upgrade.go:83 | http.Get |
| 5 | Upgrade command | Server machine | the new executable | scrive | internal/upgrade/upgrade.go:98 | selfupdate.Apply |

### Stream from the Raspberry Pi camera

| field | value |
| --- | --- |
| area | funzioni principali |
| types | hardware, funzionale |
| nodes | Raspberry Pi camera, Raspberry Pi camera component, Static sources, Stream path |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Stream path | a path whose source is rpiCamera is created |

**Effects**

| node | what |
| --- | --- |
| Stream path | the camera's video is a ready stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stream path | Static sources | the camera settings of the path | attiva | internal/core/path.go:256 | &staticsources.Handler{ |
| 2 | Static sources | Raspberry Pi camera component | the extracted mtxrpicam program with the camera settings | attiva | internal/staticsources/rpicamera/camera_arm_.go:214 | exec.Command |
| 3 | Raspberry Pi camera | Raspberry Pi camera component | raw frames through libcamera | trasferisce | docs/3-publish/14-raspberry-pi-cameras.md:43 | libcamera |
| 4 | Raspberry Pi camera component | Static sources | encoded video through a pipe | trasferisce | internal/staticsources/rpicamera/camera_arm_.go:195 | newPipe |
| 5 | Static sources | Stream path | the source is ready | chiama | internal/staticsources/handler.go:305 | StaticSourceHandlerSetReady |

### Test the code in CI

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Github Actions, CI workflows, Build and test scripts, Docker, Codecov, End-to-end tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push or pull request to main |

**Effects**

| node | what |
| --- | --- |
| Codecov | the coverage of the run |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | a push or a pull request | attiva | .github/workflows/test.yml:4 | push: |
| 2 | Github Actions | CI workflows | the test and lint jobs | attiva | .github/workflows/test.yml:3 | on: |
| 3 | CI workflows | Build and test scripts | make test and make test-32 | chiama | .github/workflows/test.yml:21 | make test |
| 4 | Build and test scripts | Docker | a Go image and a container that runs make test-nodocker | chiama | scripts/test.mk:26 | docker build |
| 5 | CI workflows | Codecov | coverage files | trasferisce | .github/workflows/test.yml:23 | codecov/codecov-action |
| 6 | CI workflows | End-to-end tests | make test-e2e-nodocker | chiama | .github/workflows/test.yml:49 | make test-e2e-nodocker |
| 7 | End-to-end tests | Docker | the FFmpeg, GStreamer and VLC images | chiama | internal/teste2e/build_images_test.go:15 | exec.Command("docker", "build" |

### Release a version

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Contributor, Github Actions, CI workflows, Build and test scripts, Code generators, Docker, GitHub, Container images, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a tag that starts with v |

**Effects**

| node | what |
| --- | --- |
| GitHub | a release with the binaries of every platform |
| Docker Hub | the four image variants |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Github Actions | a v* tag | attiva | .github/workflows/release.yml:6 | "v*" |
| 2 | Github Actions | CI workflows | the release jobs | attiva | .github/workflows/release.yml:3 | on: |
| 3 | CI workflows | Build and test scripts | make binaries | chiama | .github/workflows/release.yml:23 | make binaries |
| 4 | Build and test scripts | Docker | the cross-build Dockerfile | chiama | scripts/binaries.mk:58 | docker build |
| 5 | Build and test scripts | Code generators | go generate | chiama | scripts/binaries.mk:14 | go generate |
| 6 | GitHub | Code generators | the hls.js and mtxrpicam archives | trasferisce | internal/servers/hls/hlsjsdownloader/main.go:33 | http.Get |
| 7 | CI workflows | GitHub | the release and its archives | trasferisce | .github/workflows/release.yml:73 | createRelease |
| 8 | CI workflows | Build and test scripts | make dockerhub | chiama | .github/workflows/release.yml:151 | make dockerhub |
| 9 | Build and test scripts | Container images | the four Dockerfiles | usa | scripts/dockerhub.mk:36 | docker/standard.Dockerfile |
| 10 | Build and test scripts | Docker Hub | multi-platform images | trasferisce | scripts/dockerhub.mk:41 | --push |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | module | service |  | yes | . | go | go.mod | go.sum | go, html, javascript, yaml, markdown, make, dockerfile, shell, c | `[{"tool": "go", "version": "1.27.0", "declared_in": "go.mod"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/test.yml"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/lint.yml"}, {"tool": "go", "version": "golang:1.27-alpine3.24", "declared_in": "Makefile"}, {"tool": "golangci-lint", "version": "v2.15.0", "declared_in": "Makefile"}, {"tool": "node", "version": "node:26-alpine3.24", "declared_in": "Makefile"}]` | gin, gortsplib, gortmplib, gohlslib, gosrt, pion webrtc, quic-go, webtransport-go, mediacommon, go-astits, kong, goccy go-yaml, golang-jwt, keyfunc, fsnotify, go-git, minio selfupdate, testify, prometheus, hls.js, docker, golangci-lint, prettier, redocly openapi | `{"command": "go run .", "declared_in": "docs/7-misc/1-compile.md", "port": 8554}` | `{"command": "make test", "declared_in": "scripts/test.mk"}` | Real-time media server and proxy that publishes, reads, records and proxies video and audio streams over RTSP, RTMP, HLS, WebRTC, SRT and MPEG-TS, with a control API. |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | used_by | also |
| --- | --- | --- | --- | --- |
| servizio o API | docs/2-features/21-metrics.md:3 | prometheus | internal/metrics/metrics.go:137 |  |
| servizio o API | internal/upgrade/upgrade.go:20, internal/upgrade/upgrade.go:21 | github | internal/upgrade/upgrade.go:31, internal/upgrade/upgrade.go:83, internal/servers/hls/hlsjsdownloader/main.go:33, internal/staticsources/rpicamera/mtxrpicamdownloader/main.go:100, .github/workflows/release.yml:73 |  |
| servizio o API | .github/workflows/test.yml, .github/workflows/lint.yml, .github/workflows/release.yml, .github/workflows/nightly_binaries.yml | github.actions | .github/workflows/test.yml:21 |  |
| servizio o API | .github/workflows/test.yml:23 | codecov | .github/workflows/test.yml:23 |  |
| altro | scripts/dockerhub.mk:1 | docker-hub | scripts/dockerhub.mk:41, .github/workflows/release.yml:151 |  |
| altro | scripts/test.mk:26, scripts/binaries.mk:58, docker/standard.Dockerfile | docker | scripts/test.mk:26, scripts/test-e2e.mk:16, scripts/binaries.mk:58, internal/teste2e/build_images_test.go:15 |  |
| altro | docker/ffmpeg.Dockerfile:11, internal/teste2e/images/ffmpeg/Dockerfile | ffmpeg | docs/2-features/13-on-demand-publishing.md:8 | the server never calls FFmpeg itself: it is the usual command of a hook, installed in the ffmpeg image variants |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at | auth |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | github.com/bluenviron/mediamtx | GET | /v3/info | /info | internal/api/api.go::onInfo | internal/api/api.go:117 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/auth/jwks/refresh | /auth/jwks/refresh | internal/api/api.go::onAuthJwksRefresh | internal/api/api.go:119 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/global/get | /config/global/get | internal/api/api_config_global.go::onConfigGlobalGet | internal/api/api.go:121 | action api |
|  | github.com/bluenviron/mediamtx | PATCH | /v3/config/global/patch | /config/global/patch | internal/api/api_config_global.go::onConfigGlobalPatch | internal/api/api.go:122 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/path-defaults/get | /config/path-defaults/get | internal/api/api_config_path_defaults.go::onConfigPathDefaultsGet | internal/api/api.go:124 | action api |
|  | github.com/bluenviron/mediamtx | PATCH | /v3/config/path-defaults/patch | /config/path-defaults/patch | internal/api/api_config_path_defaults.go::onConfigPathDefaultsPatch | internal/api/api.go:125 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/config/pathdefaults/get | /config/pathdefaults/get | internal/api/api_config_path_defaults.go::onConfigPathDefaultsGet | internal/api/api.go:128 | action api |
| legacy | github.com/bluenviron/mediamtx | PATCH | /v3/config/pathdefaults/patch | /config/pathdefaults/patch | internal/api/api_config_path_defaults.go::onConfigPathDefaultsPatch | internal/api/api.go:129 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/internal-users/list | /config/internal-users/list | internal/api/api_config_internal_users.go::onConfigInternalUsersList | internal/api/api.go:131 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/internal-users/get/:id | /config/internal-users/get/:id | internal/api/api_config_internal_users.go::onConfigInternalUsersGet | internal/api/api.go:132 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/config/internal-users/add | /config/internal-users/add | internal/api/api_config_internal_users.go::onConfigInternalUsersAdd | internal/api/api.go:133 | action api |
|  | github.com/bluenviron/mediamtx | PATCH | /v3/config/internal-users/patch/:id | /config/internal-users/patch/:id | internal/api/api_config_internal_users.go::onConfigInternalUsersPatch | internal/api/api.go:134 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/config/internal-users/replace/:id | /config/internal-users/replace/:id | internal/api/api_config_internal_users.go::onConfigInternalUsersReplace | internal/api/api.go:135 | action api |
|  | github.com/bluenviron/mediamtx | DELETE | /v3/config/internal-users/delete/:id | /config/internal-users/delete/:id | internal/api/api_config_internal_users.go::onConfigInternalUsersDelete | internal/api/api.go:136 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/paths/list | /config/paths/list | internal/api/api_config_paths.go::onConfigPathsList | internal/api/api.go:138 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/config/paths/get/*name | /config/paths/get/*name | internal/api/api_config_paths.go::onConfigPathsGet | internal/api/api.go:139 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/config/paths/add/*name | /config/paths/add/*name | internal/api/api_config_paths.go::onConfigPathsAdd | internal/api/api.go:140 | action api |
|  | github.com/bluenviron/mediamtx | PATCH | /v3/config/paths/patch/*name | /config/paths/patch/*name | internal/api/api_config_paths.go::onConfigPathsPatch | internal/api/api.go:141 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/config/paths/replace/*name | /config/paths/replace/*name | internal/api/api_config_paths.go::onConfigPathsReplace | internal/api/api.go:142 | action api |
|  | github.com/bluenviron/mediamtx | DELETE | /v3/config/paths/delete/*name | /config/paths/delete/*name | internal/api/api_config_paths.go::onConfigPathsDelete | internal/api/api.go:143 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/list | /paths/list | internal/api/api_paths.go::onPathsList | internal/api/api.go:145 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/get/*name | /paths/get/*name | internal/api/api_paths.go::onPathsGet | internal/api/api.go:146 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/readers/list | /paths/readers/list | internal/api/api_path_readers.go::onPathReadersList | internal/api/api.go:147 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/readers/get | /paths/readers/get | internal/api/api_path_readers.go::onPathReadersGet | internal/api/api.go:148 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/forward-dests/list | /paths/forward-dests/list | internal/api/api_forward_dests.go::onForwardDestsList | internal/api/api.go:149 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/forward-dests/get | /paths/forward-dests/get | internal/api/api_forward_dests.go::onForwardDestsGet | internal/api/api.go:150 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/paths/static-sources/get/*name | /paths/static-sources/get/*name | internal/api/api_static_sources.go::onStaticSourcesGet | internal/api/api.go:151 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/paths/forward/list | /paths/forward/list | internal/api/api_forward_dests.go::onForwardDestsList | internal/api/api.go:154 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/paths/forward/get | /paths/forward/get | internal/api/api_forward_dests.go::onForwardDestsGet | internal/api/api.go:155 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/hls/muxers/list | /hls/muxers/list | internal/api/api_hls.go::onHLSMuxersList | internal/api/api.go:158 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/hls/muxers/get/*name | /hls/muxers/get/*name | internal/api/api_hls.go::onHLSMuxersGet | internal/api/api.go:159 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/hls/sessions/list | /hls/sessions/list | internal/api/api_hls.go::onHLSSessionsList | internal/api/api.go:160 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/hls/sessions/get/:id | /hls/sessions/get/:id | internal/api/api_hls.go::onHLSSessionsGet | internal/api/api.go:161 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/hls/sessions/kick/:id | /hls/sessions/kick/:id | internal/api/api_hls.go::onHLSSessionsKick | internal/api/api.go:162 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/hlsmuxers/list | /hlsmuxers/list | internal/api/api_hls.go::onHLSMuxersList | internal/api/api.go:165 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/hlsmuxers/get/*name | /hlsmuxers/get/*name | internal/api/api_hls.go::onHLSMuxersGet | internal/api/api.go:166 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/hlssessions/list | /hlssessions/list | internal/api/api_hls.go::onHLSSessionsList | internal/api/api.go:167 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/hlssessions/get/:id | /hlssessions/get/:id | internal/api/api_hls.go::onHLSSessionsGet | internal/api/api.go:168 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/hlssessions/kick/:id | /hlssessions/kick/:id | internal/api/api_hls.go::onHLSSessionsKick | internal/api/api.go:169 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsp/conns/list | /rtsp/conns/list | internal/api/api_rtsp.go::onRTSPConnsList | internal/api/api.go:173 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsp/conns/get/:id | /rtsp/conns/get/:id | internal/api/api_rtsp.go::onRTSPConnsGet | internal/api/api.go:174 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtsp/conns/kick/:id | /rtsp/conns/kick/:id | internal/api/api_rtsp.go::onRTSPConnsKick | internal/api/api.go:175 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsp/sessions/list | /rtsp/sessions/list | internal/api/api_rtsp.go::onRTSPSessionsList | internal/api/api.go:176 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsp/sessions/get/:id | /rtsp/sessions/get/:id | internal/api/api_rtsp.go::onRTSPSessionsGet | internal/api/api.go:177 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtsp/sessions/kick/:id | /rtsp/sessions/kick/:id | internal/api/api_rtsp.go::onRTSPSessionsKick | internal/api/api.go:178 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspconns/list | /rtspconns/list | internal/api/api_rtsp.go::onRTSPConnsList | internal/api/api.go:181 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspconns/get/:id | /rtspconns/get/:id | internal/api/api_rtsp.go::onRTSPConnsGet | internal/api/api.go:182 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspsessions/list | /rtspsessions/list | internal/api/api_rtsp.go::onRTSPSessionsList | internal/api/api.go:183 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspsessions/get/:id | /rtspsessions/get/:id | internal/api/api_rtsp.go::onRTSPSessionsGet | internal/api/api.go:184 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/rtspsessions/kick/:id | /rtspsessions/kick/:id | internal/api/api_rtsp.go::onRTSPSessionsKick | internal/api/api.go:185 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsps/conns/list | /rtsps/conns/list | internal/api/api_rtsp.go::onRTSPSConnsList | internal/api/api.go:189 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsps/conns/get/:id | /rtsps/conns/get/:id | internal/api/api_rtsp.go::onRTSPSConnsGet | internal/api/api.go:190 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtsps/conns/kick/:id | /rtsps/conns/kick/:id | internal/api/api_rtsp.go::onRTSPSConnsKick | internal/api/api.go:191 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsps/sessions/list | /rtsps/sessions/list | internal/api/api_rtsp.go::onRTSPSSessionsList | internal/api/api.go:192 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtsps/sessions/get/:id | /rtsps/sessions/get/:id | internal/api/api_rtsp.go::onRTSPSSessionsGet | internal/api/api.go:193 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtsps/sessions/kick/:id | /rtsps/sessions/kick/:id | internal/api/api_rtsp.go::onRTSPSSessionsKick | internal/api/api.go:194 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspsconns/list | /rtspsconns/list | internal/api/api_rtsp.go::onRTSPSConnsList | internal/api/api.go:197 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspsconns/get/:id | /rtspsconns/get/:id | internal/api/api_rtsp.go::onRTSPSConnsGet | internal/api/api.go:198 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspssessions/list | /rtspssessions/list | internal/api/api_rtsp.go::onRTSPSSessionsList | internal/api/api.go:199 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtspssessions/get/:id | /rtspssessions/get/:id | internal/api/api_rtsp.go::onRTSPSSessionsGet | internal/api/api.go:200 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/rtspssessions/kick/:id | /rtspssessions/kick/:id | internal/api/api_rtsp.go::onRTSPSSessionsKick | internal/api/api.go:201 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtmp/conns/list | /rtmp/conns/list | internal/api/api_rtmp.go::onRTMPConnsList | internal/api/api.go:205 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtmp/conns/get/:id | /rtmp/conns/get/:id | internal/api/api_rtmp.go::onRTMPConnsGet | internal/api/api.go:206 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtmp/conns/kick/:id | /rtmp/conns/kick/:id | internal/api/api_rtmp.go::onRTMPConnsKick | internal/api/api.go:207 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtmpconns/list | /rtmpconns/list | internal/api/api_rtmp.go::onRTMPConnsList | internal/api/api.go:210 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtmpconns/get/:id | /rtmpconns/get/:id | internal/api/api_rtmp.go::onRTMPConnsGet | internal/api/api.go:211 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/rtmpconns/kick/:id | /rtmpconns/kick/:id | internal/api/api_rtmp.go::onRTMPConnsKick | internal/api/api.go:212 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtmps/conns/list | /rtmps/conns/list | internal/api/api_rtmp.go::onRTMPSConnsList | internal/api/api.go:216 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/rtmps/conns/get/:id | /rtmps/conns/get/:id | internal/api/api_rtmp.go::onRTMPSConnsGet | internal/api/api.go:217 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/rtmps/conns/kick/:id | /rtmps/conns/kick/:id | internal/api/api_rtmp.go::onRTMPSConnsKick | internal/api/api.go:218 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtmpsconns/list | /rtmpsconns/list | internal/api/api_rtmp.go::onRTMPSConnsList | internal/api/api.go:221 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/rtmpsconns/get/:id | /rtmpsconns/get/:id | internal/api/api_rtmp.go::onRTMPSConnsGet | internal/api/api.go:222 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/rtmpsconns/kick/:id | /rtmpsconns/kick/:id | internal/api/api_rtmp.go::onRTMPSConnsKick | internal/api/api.go:223 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/webrtc/sessions/list | /webrtc/sessions/list | internal/api/api_webrtc.go::onWebRTCSessionsList | internal/api/api.go:227 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/webrtc/sessions/get/:id | /webrtc/sessions/get/:id | internal/api/api_webrtc.go::onWebRTCSessionsGet | internal/api/api.go:228 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/webrtc/sessions/kick/:id | /webrtc/sessions/kick/:id | internal/api/api_webrtc.go::onWebRTCSessionsKick | internal/api/api.go:229 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/webrtcsessions/list | /webrtcsessions/list | internal/api/api_webrtc.go::onWebRTCSessionsList | internal/api/api.go:232 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/webrtcsessions/get/:id | /webrtcsessions/get/:id | internal/api/api_webrtc.go::onWebRTCSessionsGet | internal/api/api.go:233 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/webrtcsessions/kick/:id | /webrtcsessions/kick/:id | internal/api/api_webrtc.go::onWebRTCSessionsKick | internal/api/api.go:234 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/srt/conns/list | /srt/conns/list | internal/api/api_srt.go::onSRTConnsList | internal/api/api.go:238 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/srt/conns/get/:id | /srt/conns/get/:id | internal/api/api_srt.go::onSRTConnsGet | internal/api/api.go:239 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/srt/conns/kick/:id | /srt/conns/kick/:id | internal/api/api_srt.go::onSRTConnsKick | internal/api/api.go:240 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/srtconns/list | /srtconns/list | internal/api/api_srt.go::onSRTConnsList | internal/api/api.go:243 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/srtconns/get/:id | /srtconns/get/:id | internal/api/api_srt.go::onSRTConnsGet | internal/api/api.go:244 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/srtconns/kick/:id | /srtconns/kick/:id | internal/api/api_srt.go::onSRTConnsKick | internal/api/api.go:245 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/moq/sessions/list | /moq/sessions/list | internal/api/api_moq.go::onMoQSessionsList | internal/api/api.go:249 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/moq/sessions/get/:id | /moq/sessions/get/:id | internal/api/api_moq.go::onMoQSessionsGet | internal/api/api.go:250 | action api |
|  | github.com/bluenviron/mediamtx | POST | /v3/moq/sessions/kick/:id | /moq/sessions/kick/:id | internal/api/api_moq.go::onMoQSessionsKick | internal/api/api.go:251 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/moqsessions/list | /moqsessions/list | internal/api/api_moq.go::onMoQSessionsList | internal/api/api.go:254 | action api |
| legacy | github.com/bluenviron/mediamtx | GET | /v3/moqsessions/get/:id | /moqsessions/get/:id | internal/api/api_moq.go::onMoQSessionsGet | internal/api/api.go:255 | action api |
| legacy | github.com/bluenviron/mediamtx | POST | /v3/moqsessions/kick/:id | /moqsessions/kick/:id | internal/api/api_moq.go::onMoQSessionsKick | internal/api/api.go:256 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/recordings/list | /recordings/list | internal/api/api_recordings.go::onRecordingsList | internal/api/api.go:259 | action api |
|  | github.com/bluenviron/mediamtx | GET | /v3/recordings/get/*name | /recordings/get/*name | internal/api/api_recordings.go::onRecordingsGet | internal/api/api.go:260 | action api |
|  | github.com/bluenviron/mediamtx | DELETE | /v3/recordings/segments/delete | /recordings/segments/delete | internal/api/api_recordings.go::onRecordingsSegmentsDelete | internal/api/api.go:261 | action api |
| legacy | github.com/bluenviron/mediamtx | DELETE | /v3/recordings/deletesegment | /recordings/deletesegment | internal/api/api_recordings.go::onRecordingsSegmentsDelete | internal/api/api.go:264 | action api |
|  | github.com/bluenviron/mediamtx | GET | /list |  | internal/playback/on_list.go::onList | internal/playback/server.go:55 | action playback on the path |
|  | github.com/bluenviron/mediamtx | GET | /get |  | internal/playback/on_get.go::onGet | internal/playback/server.go:56 | action playback on the path |
|  | github.com/bluenviron/mediamtx | GET | /metrics |  | internal/metrics/metrics.go::onMetrics | internal/metrics/metrics.go:137 | action metrics |
|  | github.com/bluenviron/mediamtx | ANY | /debug/pprof/* | pprof.Register | internal/pprof/pprof.go:54 | internal/pprof/pprof.go:54 | action pprof |
|  | github.com/bluenviron/mediamtx | OPTIONS | /{path}/whep | /(whip\|whep) | internal/servers/webrtc/http_server.go::onWHIPOptions | internal/servers/webrtc/http_server.go:41 | action read on the path |
|  | github.com/bluenviron/mediamtx | POST | /{path}/whep | /(whip\|whep) | internal/servers/webrtc/http_server.go::onWHIPPost | internal/servers/webrtc/http_server.go:41 | action read on the path |
|  | github.com/bluenviron/mediamtx | OPTIONS | /{path}/whip | /(whip\|whep) | internal/servers/webrtc/http_server.go::onWHIPOptions | internal/servers/webrtc/http_server.go:41 | action publish on the path |
|  | github.com/bluenviron/mediamtx | POST | /{path}/whip | /(whip\|whep) | internal/servers/webrtc/http_server.go::onWHIPPost | internal/servers/webrtc/http_server.go:41 | action publish on the path |
|  | github.com/bluenviron/mediamtx | PATCH | /{path}/whep/{session} | /(whip\|whep)/ | internal/servers/webrtc/http_server.go::onWHIPPatch | internal/servers/webrtc/http_server.go:42 | session secret in the URL |
|  | github.com/bluenviron/mediamtx | DELETE | /{path}/whep/{session} | /(whip\|whep)/ | internal/servers/webrtc/http_server.go::onWHIPDelete | internal/servers/webrtc/http_server.go:42 | session secret in the URL |
|  | github.com/bluenviron/mediamtx | PATCH | /{path}/whip/{session} | /(whip\|whep)/ | internal/servers/webrtc/http_server.go::onWHIPPatch | internal/servers/webrtc/http_server.go:42 | session secret in the URL |
|  | github.com/bluenviron/mediamtx | DELETE | /{path}/whip/{session} | /(whip\|whep)/ | internal/servers/webrtc/http_server.go::onWHIPDelete | internal/servers/webrtc/http_server.go:42 | session secret in the URL |
| page | github.com/bluenviron/mediamtx | GET | /{path}/ | onPage | internal/servers/webrtc/http_server.go::onPage | internal/servers/webrtc/http_server.go:448 | action read on the path |
|  | github.com/bluenviron/mediamtx | GET | /{path}/publisher.js | /publisher.js | internal/servers/webrtc/http_server.go::onRequest | internal/servers/webrtc/http_server.go:424 | none |
|  | github.com/bluenviron/mediamtx | GET | /{path}/reader.js | /reader.js | internal/servers/webrtc/http_server.go::onRequest | internal/servers/webrtc/http_server.go:430 | none |
| page | github.com/bluenviron/mediamtx | GET | /{path}/publish | /publish | internal/servers/webrtc/http_server.go::onPage | internal/servers/webrtc/http_server.go:441 | action publish on the path |
|  | github.com/bluenviron/mediamtx | GET | /{path}/hls.min.js | /hls.min.js | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:160 | none |
|  | github.com/bluenviron/mediamtx | GET | /{path}/index.m3u8 | index.m3u8 | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:173 | session from the page, or the CDN secret |
|  | github.com/bluenviron/mediamtx | GET | /{path}/{playlist}.m3u8 | .m3u8 | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:170 | session from the page, or the CDN secret |
|  | github.com/bluenviron/mediamtx | GET | /{path}/{segment}.mp4 | .mp4 | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:180 | session from the page, or the CDN secret |
|  | github.com/bluenviron/mediamtx | GET | /{path}/{segment}.ts | .ts | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:179 | session from the page, or the CDN secret |
|  | github.com/bluenviron/mediamtx | GET | /{path}/{segment}.mp | .mp | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:181 | session from the page, or the CDN secret |
| page | github.com/bluenviron/mediamtx | GET | /{path}/ | hlsIndex | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:241 | action read on the path |
|  | github.com/bluenviron/mediamtx | GET | /{path}/authmirror | /authmirror | internal/servers/moq/http_server.go::onAuthMirror | internal/servers/moq/http_server.go:285 | none |
|  | github.com/bluenviron/mediamtx | GET | /{path}/fingerprint | /fingerprint | internal/servers/moq/http_server.go::onFingerprint | internal/servers/moq/http_server.go:288 | none |
|  | github.com/bluenviron/mediamtx | GET | /{path}/reader.js | /reader.js | internal/servers/moq/http_server.go::onRequestHTTPS2 | internal/servers/moq/http_server.go:291 | none |
|  | github.com/bluenviron/mediamtx | GET | /{path}/publisher.js | /publisher.js | internal/servers/moq/http_server.go::onRequestHTTPS2 | internal/servers/moq/http_server.go:297 | none |
| page | github.com/bluenviron/mediamtx | GET | /{path}/publish | /publish | internal/servers/moq/http_server.go::onPage | internal/servers/moq/http_server.go:307 | action publish on the path |
| page | github.com/bluenviron/mediamtx | GET | /{path}/ | onPage | internal/servers/moq/http_server.go::onPage | internal/servers/moq/http_server.go:315 | action read on the path |
| webtransport | github.com/bluenviron/mediamtx | CONNECT | /{path} | ctx.Request.URL.Path[1:] | internal/servers/moq/http_server.go::onRequestHTTPS3 | internal/servers/moq/http_server.go:326 | action read or publish on the path |
| legacy | github.com/bluenviron/mediamtx | CONNECT | /{path}/moq | /moq | internal/servers/moq/http_server.go::onRequestHTTPS3 | internal/servers/moq/http_server.go:329 | action read or publish on the path |

### page

| module | template | route | rendered_by | at |
| --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | internal/servers/webrtc/read_index.html | /{path}/ | internal/servers/webrtc/http_server.go::onPage | internal/servers/webrtc/http_server.go:448 |
| github.com/bluenviron/mediamtx | internal/servers/webrtc/publish_index.html | /{path}/publish | internal/servers/webrtc/http_server.go::onPage | internal/servers/webrtc/http_server.go:441 |
| github.com/bluenviron/mediamtx | internal/servers/hls/index.html | /{path}/ | internal/servers/hls/http_server.go::onRequest | internal/servers/hls/http_server.go:241 |
| github.com/bluenviron/mediamtx | internal/servers/moq/read_index.html | /{path}/ | internal/servers/moq/http_server.go::onPage | internal/servers/moq/http_server.go:315 |
| github.com/bluenviron/mediamtx | internal/servers/moq/publish_index.html | /{path}/publish | internal/servers/moq/http_server.go::onPage | internal/servers/moq/http_server.go:308 |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| publish | internal/servers/webrtc/publish_index.html | internal/servers/webrtc/publish_index.html:151 | creates the WHIP publisher (line 188), which sends OPTIONS and POST whip | internal/servers/webrtc/publish_index.html:454 |
| publish | internal/servers/moq/publish_index.html | internal/servers/moq/publish_index.html:156 | creates the MoQ publisher (line 198), which reads authmirror and fingerprint and opens a WebTransport session | internal/servers/moq/publish_index.html:486 |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/bluenviron/mediamtx | main.go::main | go run . or the mediamtx binary; argument: the configuration path; flags --version, --check-version, --upgrade, --validate-conf |
| github.com/bluenviron/mediamtx | internal/core/versiongetter/main.go::main | go generate (internal/core/core.go:45): writes internal/core/VERSION from the git tags |
| github.com/bluenviron/mediamtx | internal/servers/hls/hlsjsdownloader/main.go::main | go generate (internal/servers/hls/http_server.go:23): downloads hls.min.js |
| github.com/bluenviron/mediamtx | internal/staticsources/rpicamera/mtxrpicamdownloader/main.go::main | go generate (internal/staticsources/rpicamera/downloader.go:3): downloads the mtxrpicam builds |
| github.com/bluenviron/mediamtx | internal/apidocsgen/main.go::main | make apidocs, or with --check from make lint-apidocs |
| github.com/bluenviron/mediamtx | internal/core/test_on_demand/main.go::main | a helper program the core tests run as an on-demand command |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | deletion of recorded segments older than recordDeleteAfter | internal/recordcleaner/cleaner.go::run | internal/recordcleaner/cleaner.go:64 | 30 minutes, or half of the shortest recordDeleteAfter | internal/core/core.go:697 |

### event

| module | what | at | handler |
| --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | RTSP or RTSPS connection | internal/servers/rtsp/server.go:178 | internal/servers/rtsp/conn.go |
| github.com/bluenviron/mediamtx | RTMP or RTMPS connection | internal/servers/rtmp/server.go:115 | internal/servers/rtmp/conn.go |
| github.com/bluenviron/mediamtx | SRT connection | internal/servers/srt/server.go:138 | internal/servers/srt/conn.go |
| github.com/bluenviron/mediamtx | WebRTC ICE traffic on the local UDP port | internal/servers/webrtc/server.go:289 | internal/servers/webrtc/session.go |
| github.com/bluenviron/mediamtx | native MoQ QUIC connection | internal/servers/moq/native_listener.go:47 | internal/servers/moq/session.go |
| github.com/bluenviron/mediamtx | change of the configuration file | internal/confwatcher/confwatcher.go:39 | internal/core/core.go:417 |
| github.com/bluenviron/mediamtx | interrupt signal | internal/core/core.go:406 | internal/core/core.go::run |

### test

| module | at | runner | files | tags |
| --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | internal/api/api_config_global_test.go:18 | go test | 16 |  |
| github.com/bluenviron/mediamtx | internal/auth/credentials_test.go:13 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/certloader/certloader_test.go:15 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/conf/conf_test.go:69 | go test | 5 |  |
| github.com/bluenviron/mediamtx | internal/conf/env/env_test.go:35 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/conf/jsonwrapper/unmarshal_test.go:18 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/conf/yamlwrapper/unmarshal_test.go:11 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/confwatcher/confwatcher_test.go:14 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/core/api_conf_legacy_test.go:11 | go test | 12 |  |
| github.com/bluenviron/mediamtx | internal/counterdumper/dumper_test.go:12 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/defs/api_path_track_test.go:15 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/errordumper/dumper_test.go:11 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/externalcmd/cmd_test.go:18 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/formatlabel/label_test.go:13 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/forward/dest_handler_test.go:9 | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/forward/moq/dest_test.go:361 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/forward/rtmp/dest_test.go:26 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/forward/rtsp/dest_test.go:51 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/forward/srt/dest_test.go:23 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/forward/webrtc/dest_test.go:128 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/hooks/hooks_test.go:30 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/linters/conf/conf_test.go:33 | go test | 1 | enable_linters |
| github.com/bluenviron/mediamtx | internal/linters/docslinks/docslinks_test.go:247 | go test | 1 | enable_linters |
| github.com/bluenviron/mediamtx | internal/linters/docsorder/docsorder_test.go:27 | go test | 1 | enable_linters |
| github.com/bluenviron/mediamtx | internal/logger/logger_test.go:14 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/metrics/metrics_test.go:523 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/ntpestimator/estimator_test.go:10 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/packetdumper/conn_test.go:46 | go test | 4 |  |
| github.com/bluenviron/mediamtx | internal/playback/muxer_mp4_test.go:16 | go test | 5 |  |
| github.com/bluenviron/mediamtx | internal/pprof/pprof_test.go:18 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/hls/from_stream_test.go:18 | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/protocols/httpp/handler_filter_requests_test.go:16 | go test | 8 |  |
| github.com/bluenviron/mediamtx | internal/protocols/httpp3/server_test.go:19 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/client_test.go:298 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/controlmessage/message_test.go:216 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/namespace/namespace_test.go:41 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/parameter/parameter_test.go:44 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/property/property_test.go:33 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/rawconn/quic_test.go | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/reorderer/reorderer_test.go:41 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/subgroup/subgroup_test.go:77 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/varint/varint_test.go:64 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/moq/version/version_test.go:9 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/mpegts/from_stream_test.go:23 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/protocols/proxy/listener_test.go:27 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/rtmp/from_stream_test.go:58 | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/protocols/rtsp/credentials_test.go:12 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/protocols/tls/make_config_test.go:65 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/udp/listener_test.go:36 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/unix/listener_test.go:12 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/webrtc/from_stream_test.go:25 | go test | 4 |  |
| github.com/bluenviron/mediamtx | internal/protocols/websocket/serverconn_test.go:14 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/protocols/whip/client_test.go:37 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/recordcleaner/cleaner_reload_test.go:15 | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/recorder/recorder_test.go:30 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/recordstore/path_test.go:101 | go test | 3 |  |
| github.com/bluenviron/mediamtx | internal/servers/hls/server_test.go:31 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/servers/moq/server_test.go:107 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/servers/rtmp/server_test.go:48 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/servers/rtsp/server_test.go:56 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/servers/srt/server_test.go:29 | go test | 2 |  |
| github.com/bluenviron/mediamtx | internal/servers/webrtc/server_test.go:47 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/handler_test.go:9 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/hls/source_test.go:136 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/moq/source_test.go:390 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/mpegts/source_test.go:38 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/rpicamera/mtxrpicamdownloader/main_test.go:8 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/rtmp/source_test.go:20 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/rtp/source_test.go:36 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/rtsp/source_test.go:50 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/srt/source_test.go:20 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/staticsources/webrtc/source_test.go:29 | go test | 1 |  |
| github.com/bluenviron/mediamtx | internal/stream/format_updater_test.go:14 | go test | 5 |  |
| github.com/bluenviron/mediamtx | internal/teste2e/build_images_test.go:22 | go test | 4 | enable_e2e_tests |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | OPTIONS | /{path}/whep | internal/servers/webrtc/reader.js:505 | internal/servers/webrtc/http_server.go::onWHIPOptions |
| github.com/bluenviron/mediamtx | POST | /{path}/whep | internal/servers/webrtc/reader.js:552 | internal/servers/webrtc/http_server.go::onWHIPPost |
| github.com/bluenviron/mediamtx | PATCH | /{path}/whep/{session} | internal/servers/webrtc/reader.js:621 | internal/servers/webrtc/http_server.go::onWHIPPatch |
| github.com/bluenviron/mediamtx | DELETE | /{path}/whep/{session} | internal/servers/webrtc/reader.js:421 | internal/servers/webrtc/http_server.go::onWHIPDelete |
| github.com/bluenviron/mediamtx | OPTIONS | /{path}/whip | internal/servers/webrtc/publisher.js:329 | internal/servers/webrtc/http_server.go::onWHIPOptions |
| github.com/bluenviron/mediamtx | POST | /{path}/whip | internal/servers/webrtc/publisher.js:375 | internal/servers/webrtc/http_server.go::onWHIPPost |
| github.com/bluenviron/mediamtx | PATCH | /{path}/whip/{session} | internal/servers/webrtc/publisher.js:447 | internal/servers/webrtc/http_server.go::onWHIPPatch |
| github.com/bluenviron/mediamtx | DELETE | /{path}/whip/{session} | internal/servers/webrtc/publisher.js:297 | internal/servers/webrtc/http_server.go::onWHIPDelete |
| github.com/bluenviron/mediamtx | GET | /{path}/index.m3u8 | internal/servers/hls/index.html:125 | internal/servers/hls/http_server.go::onRequest |
| github.com/bluenviron/mediamtx | GET | /{path}/hls.min.js | internal/servers/hls/index.html:75 | internal/servers/hls/http_server.go::onRequest |
| github.com/bluenviron/mediamtx | GET | /{path}/authmirror | internal/servers/moq/read_index.html:78 | internal/servers/moq/http_server.go::onAuthMirror |
| github.com/bluenviron/mediamtx | GET | /{path}/fingerprint | internal/servers/moq/read_index.html:85 | internal/servers/moq/http_server.go::onFingerprint |
| github.com/bluenviron/mediamtx | GET | /{path}/authmirror | internal/servers/moq/publish_index.html:461 | internal/servers/moq/http_server.go::onAuthMirror |
| github.com/bluenviron/mediamtx | GET | /{path}/fingerprint | internal/servers/moq/publish_index.html:199 | internal/servers/moq/http_server.go::onFingerprint |
| github.com/bluenviron/mediamtx | GET | /{path}/reader.js | internal/servers/webrtc/read_index.html:41 | internal/servers/webrtc/http_server.go::onRequest |
| github.com/bluenviron/mediamtx | GET | /{path}/publisher.js | internal/servers/webrtc/publish_index.html:86 | internal/servers/webrtc/http_server.go::onRequest |
| github.com/bluenviron/mediamtx | GET | /{path}/reader.js | internal/servers/moq/read_index.html:60 | internal/servers/moq/http_server.go::onRequestHTTPS2 |
| github.com/bluenviron/mediamtx | GET | /{path}/publisher.js | internal/servers/moq/publish_index.html:86 | internal/servers/moq/http_server.go::onRequestHTTPS2 |
| github.com/bluenviron/mediamtx | CONNECT | /{path} | internal/servers/moq/reader.js:224 | internal/servers/moq/http_server.go::onRequestHTTPS3 |
| github.com/bluenviron/mediamtx | CONNECT | /{path} | internal/servers/moq/publisher.js:191 | internal/servers/moq/http_server.go::onRequestHTTPS3 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| External authentication server | POST of each access request as JSON when authMethod is http | internal/auth/manager.go:312 |
| JWT identity provider | GET of the JWKS when authMethod is jwt | internal/auth/manager.go:409 |
| github | list of the release tags of the repository | internal/upgrade/upgrade.go:31 |
| github | download of the release archive for --upgrade | internal/upgrade/upgrade.go:83 |
| github | download of hls.js at go generate | internal/servers/hls/hlsjsdownloader/main.go:33 |
| github | download of the mtxrpicam builds at go generate | internal/staticsources/rpicamera/mtxrpicamdownloader/main.go:100 |
| Remote media source | RTSP client of a static source; the other protocols have their own source package | internal/staticsources/rtsp/source.go:279 |
| Forward destination | RTSP client of a forward destination; the other protocols have their own dest package | internal/forward/rtsp/dest.go:110 |
| External command | child process of a hook | internal/externalcmd/cmd_os_other.go:25 |
| Raspberry Pi camera component | child process mtxrpicam | internal/staticsources/rpicamera/camera_arm_.go:214 |
| Syslog | log destination syslog | internal/logger/destination_syslog_other.go:18 |
| STUN or TURN server | ICE servers given to the peer connections and to the pages | internal/servers/webrtc/server.go:527 |
| codecov | coverage upload | .github/workflows/test.yml:23 |
| docker-hub | push of the standard image; the other variants at lines 17, 25 and 33 | scripts/dockerhub.mk:41 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| file/recordings | fMP4 or MPEG-TS segment files under recordPath, one folder per path | mediamtx.yml:578 | filesystem | internal/recorder/format_fmp4_segment.go:177, internal/recorder/format_mpegts_segment.go:62, internal/recordcleaner/cleaner.go:134, internal/api/api_recordings.go:151 | internal/recordstore/segment.go:39, internal/playback/on_get.go:40, internal/playback/on_list.go:198, internal/recordcleaner/cleaner.go:127, internal/api/api_recordings.go:48 |
| file/configuration | YAML file, optionally encrypted; the API changes only the copy in memory | mediamtx.yml | filesystem |  | internal/conf/conf.go:621, internal/confwatcher/confwatcher.go:39 |
| file/hls | HLS segments under hlsDirectory, only when it is set | mediamtx.yml:359 | filesystem | internal/servers/hls/muxer_instance.go:86 |  |
| file/log | log file | mediamtx.yml:16 | filesystem | internal/logger/destination_file.go:18 |  |
| file/tls | PEM key and certificate; generated when missing | mediamtx.yml:459 | filesystem | internal/certloader/certloader.go:134, internal/certloader/certloader.go:138 | internal/certloader |
| file/pcapng | one capture per connection when dumpPackets is on | mediamtx.yml:20 | filesystem | internal/packetdumper/conn.go:99 |  |
| file/VERSION | version string written at go generate and embedded | internal/core/core.go:45 | filesystem | internal/core/versiongetter/main.go:113 | internal/core/core.go:47, scripts/binaries.mk:20, scripts/binaries.mk:24 |

## 13. Configuration

| declared_in | what | key | reads |
| --- | --- | --- | --- |
| internal/conf/conf.go:633 | key that decrypts an encrypted configuration file | MTX_CONFKEY | internal/conf/conf.go:633 |
| internal/conf/conf.go:626 | legacy name of MTX_CONFKEY | RTSP_CONFKEY | internal/conf/conf.go:626 |
| internal/conf/conf.go:594 | any setting of the configuration file, by its name in upper case, paths as MTX_PATHS_<NAME>_<FIELD> | MTX_* | internal/conf/env/env.go:300 |
| internal/conf/conf.go:589 | legacy prefix of the same overrides | RTSP_* | internal/conf/env/env.go:300 |
| internal/externalcmd/cmd.go:61 | a hook command expands variables from the server's environment when the hook does not set them | $VARIABLE in run* commands | internal/externalcmd/cmd.go:61 |

## 14. Commands the project declares

| kind | unit | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | shell | also_in | env | from_docs | before | configured_in | port | port_in | ports | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/bluenviron/mediamtx |  | . | make, test | ci | dichiarato | .github/workflows/test.yml:21 | make test | Runs every Go test with the race detector on amd64, inside Docker. | go test | unit | `{"tools": [{"name": "docker", "at": "scripts/test.mk:26"}, {"name": "make", "at": "Makefile:28"}]}` | make test builds a golang:1.27-alpine image and runs make test-nodocker in it with the checkout mounted at /s; the next step of the job (codecov-action, test.yml:23) uploads the coverage files with CODECOV_TOKEN. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-32 | ci | dichiarato | .github/workflows/test.yml:35 | make test-32 | Runs every Go test on an i386 image, without the race detector. | go test | unit | `{"tools": [{"name": "docker", "at": "scripts/test.mk:33"}, {"name": "make", "at": "Makefile:28"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-e2e-nodocker | ci | dichiarato | .github/workflows/test.yml:49 | make test-e2e-nodocker | Runs the end-to-end tests that publish and read with real clients in containers. | go test | integration | `{"tools": [{"name": "go", "at": ".github/workflows/test.yml:47"}, {"name": "docker", "at": "internal/teste2e/build_images_test.go:15"}]}` | go generate ./... then go test -v -race -tags enable_e2e_tests ./internal/teste2e; the tests build FFmpeg, GStreamer and VLC images and need network access. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-nodocker | project | dichiarato | scripts/test.mk:13 | test-nodocker: test-internal test-core | Runs make test-internal and make test-core on the host. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gcc", "at": "scripts/test.mk:18"}]}` | -race is added only on 64-bit hosts (scripts/test.mk:1); the race detector needs cgo and a C compiler. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-internal | project | dichiarato | scripts/test.mk:5 | test-internal: | Runs the tests of every package except internal/core. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | Runs go generate ./... first, then go test -v $(RACE) -coverprofile=coverage-internal.txt on every package of internal/ but core. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx | scripts/test.mk:10 | . | go, test, -v, $(RACE), -coverprofile=coverage-core.txt, ./internal/core | project | dichiarato | scripts/test.mk:11 | ./internal/core | Runs the tests of the core, which start the server. | go test | integration | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | make test-core; the core tests start whole servers on the default ports and run internal/core/test_on_demand as a hook. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-e2e | project | dichiarato | scripts/test-e2e.mk:15 | test-e2e: | Runs the end-to-end tests inside Docker. | go test | integration | `{"tools": [{"name": "docker", "at": "scripts/test-e2e.mk:18"}]}` | Builds an image with docker-cli and runs make test-e2e-nodocker in it with the host's Docker socket and network. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test | project | dichiarato | scripts/test.mk:25 | test: | Runs every Go test with the race detector on amd64, inside Docker. | go test | unit | `{"tools": [{"name": "docker", "at": "scripts/test.mk:26"}]}` | Builds the test image (golang:1.27-alpine with make, gcc and musl-dev) and runs make test-nodocker in it with the checkout mounted at /s. | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-32 | project | dichiarato | scripts/test.mk:32 | test-32: | Runs every Go test on an i386 image, without the race detector. | go test | unit | `{"tools": [{"name": "docker", "at": "scripts/test.mk:33"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-e2e-nodocker | project | dichiarato | scripts/test-e2e.mk:1 | test-e2e-nodocker: | Runs go generate and the end-to-end tests on the host. | go test | integration | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "docker", "at": "internal/teste2e/build_images_test.go:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx |  | . | make, test-core | project | dichiarato | scripts/test.mk:10 | test-core: | Runs the tests of internal/core. | go test | integration | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx | scripts/test.mk:5 | . | go, test, -v, $(RACE), -coverprofile=coverage-internal.txt, $$(go, list, ./internal/..., \|, grep, -v, /core) | project | dichiarato | scripts/test.mk:7 | -coverprofile=coverage-internal.txt | Runs the tests of every package of internal/ except internal/core, with coverage. | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | The package list is on the continuation line scripts/test.mk:8. | not measured | yes |  |  |  |  |  |  |  |  |  |
| tests | github.com/bluenviron/mediamtx | scripts/test-e2e.mk:1 | . | go, test, -v, -race, -tags, enable_e2e_tests, ./internal/teste2e | project | dichiarato | scripts/test-e2e.mk:3 | -tags enable_e2e_tests ./internal/teste2e | Runs the end-to-end test package, behind its build tag. | go test | integration | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "docker", "at": "internal/teste2e/build_images_test.go:15"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/bluenviron/mediamtx |  | . | go, generate, ./... | ci | dichiarato | .github/workflows/lint.yml:25 | go generate ./... | Generates the version file and downloads the assets the binary embeds. |  |  | `{"tools": [{"name": "go", "at": ".github/workflows/lint.yml:23"}, {"name": "git", "at": "internal/core/versiongetter/main.go:113"}], "services": [{"name": "GitHub", "at": "internal/servers/hls/hlsjsdownloader/main.go:33"}]}` | Writes internal/core/VERSION from the git tags, downloads hls.min.js and the mtxrpicam builds from GitHub releases; the build embeds them. | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/bluenviron/mediamtx |  | . | go, mod, download | project | dichiarato | scripts/test.mk:21 | RUN go mod download | Downloads the Go modules into the build image. |  |  |  | A RUN of the Dockerfiles that the make targets write inline; WORKDIR /s. | not measured |  | scripts/binaries.mk:8, scripts/test-e2e.mk:10 |  |  |  |  |  |  |  |  |
| prepares | github.com/bluenviron/mediamtx | scripts/test.mk:5 | . | go, generate, ./... | project | dichiarato | scripts/test.mk:6 | go generate ./... | Generates the version file and downloads the assets the binary embeds. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "git", "at": "scripts/binaries.mk:5"}]}` | The same line opens make test-e2e-nodocker (test-e2e.mk:2) and is a RUN of the inline build Dockerfile of make binaries (binaries.mk:14). | not measured |  | scripts/test-e2e.mk:2, scripts/binaries.mk:14 |  |  |  |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | go, build, . | project | dichiarato | docs/7-misc/1-compile.md:13 | CGO_ENABLED=0 go build . | Builds the mediamtx binary for the host. |  |  | `{"tools": [{"name": "go", "at": "docs/7-misc/1-compile.md:5"}, {"name": "git", "at": "docs/7-misc/1-compile.md:5"}]}` |  | not measured |  |  | `{"CGO_ENABLED": "0"}` | yes | `[{"root": ".", "argv": ["go", "generate", "./..."], "declared_in": "docs/7-misc/1-compile.md:12"}]` |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | make, binaries | ci | dichiarato | .github/workflows/release.yml:23 | make binaries | Builds the release archives for every supported platform. |  |  | `{"tools": [{"name": "docker", "at": "scripts/binaries.mk:58"}]}` | A multi-stage Dockerfile written inline runs go generate and GOOS/GOARCH go build for windows amd64, linux amd64, armv6, armv7, arm64 and darwin amd64, arm64, then packs binaries/*.tar.gz and .zip. | not measured |  | .github/workflows/nightly_binaries.yml:18 |  |  |  |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | docker, build, ., -f, docker/standard.Dockerfile, -t, my-mediamtx | project | dichiarato | docs/7-misc/1-compile.md:112 | docker build . -f docker/standard.Dockerfile | Builds the container image from the built binaries. |  |  | `{"tools": [{"name": "docker", "at": "docs/7-misc/1-compile.md:91"}]}` | The Dockerfile only copies the archives of binaries/; the other variants are docker/ffmpeg.Dockerfile, rpi.Dockerfile and ffmpeg-rpi.Dockerfile. | not measured |  |  |  | yes | `[{"root": ".", "argv": ["make", "binaries"], "declared_in": "docs/7-misc/1-compile.md:106"}]` |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | make, dockerhub | ci | dichiarato | .github/workflows/release.yml:151 | make dockerhub | Builds and publishes the container images. |  |  | `{"tools": [{"name": "docker buildx", "at": "scripts/dockerhub.mk:9"}], "env": [{"name": "DOCKER_USER", "at": ".github/workflows/release.yml:153"}, {"name": "DOCKER_PASSWORD", "at": ".github/workflows/release.yml:154"}], "services": [{"name": "Docker Hub", "at": "scripts/dockerhub.mk:41"}]}` | Logs in to Docker Hub, then builds the four image variants for several platforms and pushes them; needs the archives of make binaries. | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | make, binaries | project | dichiarato | scripts/binaries.mk:57 | binaries: | Builds the release archives for every supported platform. |  |  | `{"tools": [{"name": "docker", "at": "scripts/binaries.mk:58"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/bluenviron/mediamtx |  | . | make, dockerhub | project | dichiarato | scripts/dockerhub.mk:3 | dockerhub: | Builds and publishes the container images. |  |  | `{"tools": [{"name": "docker buildx", "at": "scripts/dockerhub.mk:9"}], "env": [{"name": "DOCKER_USER", "at": "scripts/dockerhub.mk:6"}, {"name": "DOCKER_PASSWORD", "at": "scripts/dockerhub.mk:6"}], "services": [{"name": "Docker Hub", "at": "scripts/dockerhub.mk:41"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/bluenviron/mediamtx |  | . | go, run, . | project | dichiarato | docs/7-misc/1-compile.md:43 | go run . | Runs the server from the source. |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | Reads mediamtx.yml from the working folder; the API (9997), metrics (9998), pprof (9999) and playback (9996) servers are off by default. | not measured |  |  |  | yes | `[{"root": ".", "argv": ["go", "generate", "./..."], "declared_in": "docs/7-misc/1-compile.md:35"}]` | mediamtx.yml | 8554 | mediamtx.yml:245 | `[{"service": "RTSP", "port": 8554, "port_in": "mediamtx.yml:245"}, {"service": "RTMP", "port": 1935, "port_in": "mediamtx.yml:290"}, {"service": "HLS", "port": 8888, "port_in": "mediamtx.yml:311"}, {"service": "WebRTC HTTP", "port": 8889, "port_in": "mediamtx.yml:374"}, {"service": "WebRTC ICE (UDP)", "port": 8189, "port_in": "mediamtx.yml:395"}, {"service": "SRT (UDP)", "port": 8890, "port_in": "mediamtx.yml:434"}, {"service": "MoQ WebTransport", "port": 8892, "port_in": "mediamtx.yml:446"}, {"service": "MoQ QUIC (UDP)", "port": 8893, "port_in": "mediamtx.yml:451"}]` |  |
| starts |  |  | . | ./mediamtx | project | dichiarato | docs/1-kickoff/2-install.md:17 | ./mediamtx | Starts the whole product, all its servers in one process. |  |  |  | The documentation starts a binary downloaded from the releases page; built from the repository, it is the binary of go build. One process is the whole system. | not measured |  |  |  | yes | `[{"root": ".", "argv": ["go", "generate", "./..."], "declared_in": "docs/7-misc/1-compile.md:12"}, {"root": ".", "argv": ["go", "build", "."], "declared_in": "docs/7-misc/1-compile.md:13"}]` |  | 8554 | mediamtx.yml:245 |  | yes |
| starts | github.com/bluenviron/mediamtx |  | docker | /mediamtx | project | dichiarato | docker/standard.Dockerfile:14 | ENTRYPOINT [ "/mediamtx" ] | Starts the server in the container image. |  |  |  | The image has no WORKDIR, so the server runs from /; the release archive copied into the image (standard.Dockerfile:4, binaries.mk:24) holds mediamtx.yml, which lands at /mediamtx.yml, one of the default configuration paths (internal/core/core.go:54). MTX_ variables override it. | not measured |  | docker/ffmpeg.Dockerfile:16, docker/rpi.Dockerfile:45, docker/ffmpeg-rpi.Dockerfile:49 |  |  | `[{"root": ".", "argv": ["make", "binaries"], "declared_in": "docs/7-misc/1-compile.md:106"}, {"root": ".", "argv": ["docker", "build", ".", "-f", "docker/standard.Dockerfile", "-t", "my-mediamtx"], "declared_in": "docs/7-misc/1-compile.md:112"}]` |  | 8554 | mediamtx.yml:245 |  |  |
| starts | github.com/bluenviron/mediamtx |  | . | docker, run, --rm, -it, -e, MTX_RTSPTRANSPORTS=tcp, -e, MTX_WEBRTCADDITIONALHOSTS=192.168.x.x, -p, 8554:8554, -p, 1935:1935, -p, 8888:8888, -p, 8889:8889, -p, 8892:8892, -p, 8890:8890/udp, -p, 8189:8189/udp, -p, 8892:8892/udp, -p, 8893:8893/udp, bluenviron/mediamtx:1 | project | dichiarato | docs/1-kickoff/2-install.md:27 | docker run --rm -it | Starts the published container with the ports of every protocol. |  |  | `{"tools": [{"name": "docker", "at": "docs/1-kickoff/2-install.md:27"}], "env": [{"name": "MTX_RTSPTRANSPORTS", "at": "docs/1-kickoff/2-install.md:28"}, {"name": "MTX_WEBRTCADDITIONALHOSTS", "at": "docs/1-kickoff/2-install.md:29"}]}` | Runs the published image, not one built from the checkout; MTX_WEBRTCADDITIONALHOSTS must be the host's address. | not measured |  |  |  | yes |  |  | 8554 | docs/1-kickoff/2-install.md:30 |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/bluenviron/mediamtx | . | dlv, debug, . | proposal | proposto | Runs the server from the source under the Delve debugger. | The project ships no debugger configuration; Delve is the attach convention of the Go runtime, and dlv debug builds and runs the same main package that the from-source start runs with go run . after go generate. | docs/7-misc/1-compile.md:43, docs/7-misc/1-compile.md:35, go.mod:1, main.go:10 | `[{"root": ".", "argv": ["go", "generate", "./..."], "declared_in": "docs/7-misc/1-compile.md:35"}]` | `{"tools": [{"name": "dlv", "at": "go.mod:1"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MTX_CONFKEY | Key that decrypts an encrypted configuration file. | yes | github.com/bluenviron/mediamtx | starts | internal/conf/conf.go:633 | no | encrypted configuration file |  |  |
| RTSP_CONFKEY | Legacy name of MTX_CONFKEY. | yes | github.com/bluenviron/mediamtx | starts | internal/conf/conf.go:626 | no | encrypted configuration file |  |  |
| MTX_RTSPTRANSPORTS | Overrides rtspTransports; tcp turns off the UDP transport behind Docker's network. | no | github.com/bluenviron/mediamtx | starts | internal/conf/env/env.go:300 | no |  |  | `[{"where": "docs", "at": "docs/1-kickoff/2-install.md:28", "how": "literal"}]` |
| MTX_WEBRTCADDITIONALHOSTS | Overrides webrtcAdditionalHosts: the address clients use to reach the server. | no | github.com/bluenviron/mediamtx | starts | internal/conf/env/env.go:300 | no | WebRTC through Docker's network |  | `[{"where": "docs", "at": "docs/1-kickoff/2-install.md:29", "how": "literal"}]` |
| MTX_PPROF | Overrides pprof: turns the profiling server on. | no | github.com/bluenviron/mediamtx | starts | internal/conf/env/env.go:300 | no | profiling endpoint | mediamtx.yml:193 |  |
| CODECOV_TOKEN | Token of the Codecov upload in the test workflow. | yes | github.com/bluenviron/mediamtx | tests | .github/workflows/test.yml:25 | no | coverage upload |  | `[{"where": "ci", "at": ".github/workflows/test.yml:25", "how": "secret"}]` |
| GITHUB_TOKEN | Token with which the release workflow creates the release, uploads the archives and comments on the issues. | yes | github.com/bluenviron/mediamtx | release | .github/workflows/release.yml:48 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:48", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:99", "how": "secret"}]` |
| DOCKER_USER | Docker Hub user of make dockerhub. | yes | github.com/bluenviron/mediamtx | builds | .github/workflows/release.yml:153, scripts/dockerhub.mk:6 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:153", "how": "secret"}]` |
| DOCKER_PASSWORD | Docker Hub password of make dockerhub. | yes | github.com/bluenviron/mediamtx | builds | .github/workflows/release.yml:154, scripts/dockerhub.mk:6 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:154", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/bluenviron/mediamtx |  | basic | authMethod: internal | The default internal user any, with no password, may publish, read and play back from any address; credentials come as HTTP Basic, Bearer user:pass, RTSP authentication or the query. | mediamtx.yml:62 | internal/auth/manager.go:240 | `{"from": "seed", "env": [], "at": "mediamtx.yml:69", "user": "any"}` | Publish a stream over RTSP, Read a stream with a media player, Watch a stream in the browser over WebRTC, Publish from the browser over WebRTC, Watch a stream over HLS, Watch a stream over MoQ in the browser, Publish a stream over RTMP or SRT, Play back a recording |  |
| github.com/bluenviron/mediamtx |  | basic | user: any | A second default user any, with no password, limited to 127.0.0.1 and ::1, holds the api, metrics and pprof permissions. | mediamtx.yml:90 | internal/api/api.go:373 | `{"from": "seed", "env": [], "at": "mediamtx.yml:90", "user": "any"}` | Change a path through the control API, Inspect and kick clients through the control API, Manage recordings through the control API, Scrape the metrics |  |
|  |  | external provider | authenticateHTTP | With authMethod http, an external server of the operator accepts or refuses each request. | internal/auth/manager.go:273 | internal/auth/manager.go:312 | `{"from": "external", "env": [], "at": "mediamtx.yml:104"}` | Check a client's access, Publish a stream over RTSP, Read a stream with a media player, Watch a stream in the browser over WebRTC, Watch a stream over HLS, Play back a recording, Change a path through the control API | External authentication server |
| github.com/bluenviron/mediamtx |  | token | authenticateJWT | With authMethod jwt, a JWT from an identity provider whose keys are read from authJWTJWKS; its claim lists the permissions. | internal/auth/manager.go:351 | internal/auth/manager.go:375 | `{"from": "external", "env": [], "at": "mediamtx.yml:130"}` | Check a client's access with a JWT, Publish a stream over RTSP, Read a stream with a media player, Watch a stream in the browser over WebRTC, Watch a stream over HLS, Play back a recording, Change a path through the control API | JWT identity provider |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ is owned by no node | documentation: the Markdown pages of the manual, cited only as hints |
| the root files README.md, SECURITY.md, LICENSE, logo.png, .golangci.yml, .gitignore and .dockerignore are owned by no node | documentation, licence, a binary image and tooling configuration |

### Of the graph

| what | class |
| --- | --- |
| the control API routes are registered on a /v3 group: the literal of each route has no /v3 prefix | path_prefix |
| the WebRTC, HLS and MoQ servers route by matching the URL path in code, not with router patterns: their paths are written with {path} and their literal is the suffix the code matches, or for the read pages and the WebTransport route a token of the dispatch line (onPage, hlsIndex, ctx.Request.URL.Path[1:]) | path_prefix |
| no caller in the repository for the control API, the playback server, the metrics and pprof: they are called by operators, scripts, Prometheus and players | external_caller |
| the routes of pprof.Register (/debug/pprof/...) come from gin-contrib/pprof and are not listed | not_enumerated |
| static sources and forward destinations have one client per protocol; external_calls lists the RTSP one of each | not_enumerated |
| the per-path timers (sourceOnDemandStartTimeout, sourceOnDemandCloseAfter, runOnDemandStartTimeout, runOnDemandCloseAfter), the HLS muxer close timer, retry pauses of forward destinations, hooks and recorder, and the certificate rotation of HTTP/3 are timeouts, not schedules: they are not in scheduled | not_enumerated |
| hls.min.js and the mtxrpicam builds are downloaded by go generate and not committed | generated_or_data |
| the go test entries give the first test of the first test file of each package; internal/protocols/moq/rawconn/quic_test.go has no test function of its own | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/bluenviron/mediamtx | the read and publish pages of WebRTC, HLS and MoQ have no tests | no test runner for HTML or JavaScript in the repository | no_ui_tests |
| github.com/bluenviron/mediamtx | make lint (golangci-lint in Docker, go mod tidy -diff, the conf, docslinks and docsorder linters as go test -tags enable_linters, apidocsgen --check with Redocly, prettier --check), make format and make apidocs | linters, formatting and documentation generation are none of the five kinds; CI runs them in lint.yml | other_kind |
| github.com/bluenviron/mediamtx | the documented ./mediamtx and docker run start a released binary or the published image | docs/1-kickoff/2-install.md downloads them; built from the checkout they are go build and the Dockerfiles | outside_repository |
| github.com/bluenviron/mediamtx | make dockerhub needs a Docker Hub account and the release workflow a GitHub token | scripts/dockerhub.mk logs in before pushing | external_account_required |
| github.com/bluenviron/mediamtx | every setting of the configuration can be overridden by a variable named MTX (or the legacy RTSP, internal/conf/conf.go:589) plus _ and the upper-case JSON name of the field (internal/conf/env/env.go:181-182); entries of a map such as paths add an upper-case key (MTX_PATHS_<NAME>_<FIELD>, env.go:136-163) and items of a list their index (env.go:259): only the variables a command or document sets are listed | env.go builds the names by reflection over the configuration struct; no file writes the full list | not_established |
| github.com/bluenviron/mediamtx | internal/core/test_on_demand/main.go, a hook the core tests run, reads MTX_QUERY, MTX_PATH and RTSP_PORT (set by the server for every hook, internal/core/path.go:844-846, internal/hooks/on_demand.go:27), ON_DEMAND (set by the hook command written in internal/core/path_test.go:64) and G1 (test_on_demand/main.go:18), the first capture group of a regular-expression path, set by the server for the hook (internal/core/path.go:851) | none is set by a person before a command, so they are not environment entries | not_established |
