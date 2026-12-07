# Whisper-WebUI (`whisper-webui`)

Written by `python tests/references/case_pages.py` from the references in `examples/whisper-webui/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jhj0517/Whisper-WebUI |
| commit | c3bb3b18e959826b28b1192486a8d5b361b6a4e0 |
| licence | Apache-2.0 |
| why | Python Gradio web UI and companion FastAPI REST API backend for audio/video transcription, VAD, BGM separation, speaker diarization, and subtitle translation, sharing a modules package across two unnamed requirements.txt units, Docker/Compose/Nginx deployment, SQLite task polling, and external AI/media services (Hugging Face, YouTube, DeepL). |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 54 |
| flows | 20 |
| flow steps | 111 |
| modules | 2 |
| entry points | 51 |
| routes joined to callers | 6 |
| external calls | 19 |
| stores | 9 |
| declared commands | 25 |
| proposed commands | 3 |
| environment variables | 8 |
| of which secret | 6 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Whisper-WebUI | altro |  |  |  | The whole system: a Gradio web interface and companion FastAPI REST API for audio/video transcription, VAD, background music separation, speaker diarization, and subtitle translation, plus Colab, Docker, Nginx, and CI tooling. | . | `[{"at": "app.py:24", "has": "class App:"}, {"at": "backend/main.py:58", "has": "app = FastAPI("}]` |  |  |  |  |  |  |
| User | attore | external |  |  | A person using the Gradio Web UI or Colab notebook to transcribe media, translate subtitles, or separate background music. |  | `[{"at": "app.py:116", "has": "Upload File here"}]` | app.py:114, notebook/whisper-webui.ipynb:50 |  |  |  |  |  |
| Developer | attore | external |  |  | A person who installs dependencies, runs test suites, builds container images, or configures deployment. |  | `[{"at": "Install.sh:11", "has": "pip install -r requirements.txt"}]` | Install.sh:1, .github/workflows/ci.yml:6 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser rendering the Gradio Web UI and the FastAPI Swagger/ReDoc documentation. |  | `[{"at": "app.py:348", "has": "'--inbrowser'"}]` | app.py:28, app.py:348, backend/main.py:61 |  |  |  |  |  |
| Microphone | dispositivo | external |  |  | The audio capture device used on the Mic tab to record speech for transcription. |  | `[{"at": "app.py:178", "has": "gr.Microphone("}]` | app.py:178 |  |  |  |  |  |
| Host machine | dispositivo | external |  |  | The local workstation, server, or container host (CPU, NVIDIA CUDA, Intel XPU, or Apple MPS) running Python, FFmpeg, Gradio, Uvicorn, and Nginx. |  | `[{"at": "modules/whisper/base_transcription_pipeline.py:510", "has": "torch.cuda.is_available()"}, {"at": "Dockerfile:20", "has": "ffmpeg"}]` | Dockerfile:20, modules/whisper/base_transcription_pipeline.py:510, app.py:327 |  |  |  |  |  |
| API client | applicazione | external |  |  | Any external application or script that submits audio jobs to the REST API and polls for task results; only pytest TestClient calls exist in the repository. |  | `[{"at": "backend/routers/transcription/router.py:95", "has": "@transcription_router.post("}]` | backend/main.py:61, backend/routers/transcription/router.py:95 | piattaforma di integrazione | external client consuming the FastAPI REST API | HTTP multipart uploads and task polling requests |  |  |
| Hugging Face | servizio o API | external |  |  | Remote model repository from which Whisper/Faster-Whisper/Insanely-Fast-Whisper, NLLB-200, and gated pyannote diarization models are downloaded on first use. |  | `[{"at": "modules/whisper/faster_whisper_inference.py:142", "has": "huggingface_hub.snapshot_download("}]` | modules/whisper/faster_whisper_inference.py:142, modules/whisper/insanely_fast_whisper_inference.py:201, modules/translation/nllb_inference.py:55, modules/diarize/diarize_pipeline.py:25 | provider | model hub hosting Whisper, NLLB-200, and pyannote diarization weights | HTTPS downloads via huggingface_hub, transformers, faster-whisper, and pyannote.audio | huggingface |  |
| Youtube | servizio o API | external |  |  | External video service queried for thumbnail, title, description, and audio-only streams on the Youtube tab. |  | `[{"at": "modules/utils/youtube_manager.py:11", "has": "yt = YouTube(link)"}]` | modules/utils/youtube_manager.py:1, modules/utils/youtube_manager.py:11 | piattaforma di integrazione | video platform supplying metadata and audio streams for transcription | HTTPS requests via pytubefix | youtube |  |
| DeepL | servizio o API | external |  |  | External translation API used by the DeepL subtab and translation tests to translate subtitle segments in batches. |  | `[{"at": "modules/translation/deepl_api.py:190", "has": "https://api.deepl.com/v2/translate"}]` | modules/translation/deepl_api.py:190, modules/translation/deepl_api.py:199 | provider | cloud translation API for subtitle files | HTTPS POST requests with DeepL-Auth-Key header to free or pro endpoint | deepl |  |
| SQLite | database | external |  |  | Default database engine storing asynchronous REST API task metadata, progress, and results in backend/records.db. |  | `[{"at": "backend/db/db_instance.py:16", "has": "sqlite:///backend/records.db"}]` | backend/db/db_instance.py:16, backend/configs/.env.example:2 | provider | embedded relational database engine for backend async task persistence | local SQLite file via SQLAlchemy and SQLModel (configurable via DB_URL) | sqlite |  |
| GitHub | servizio o API | external |  |  | Hosts forked dependencies (jhj0517-whisper, ultimatevocalremover_api, pyrubberband), the sample jfk.wav fixture downloaded by pytest, and CI/release workflow triggers. |  | `[{"at": "requirements.txt:15", "has": "git+https://github.com/jhj0517/jhj0517-whisper.git"}]` | requirements.txt:15, tests/test_config.py:11, .github/workflows/ci.yml:6 | provider | source of forked Python packages, test audio fixture, and CI triggers | pip VCS installs, raw HTTPS download in tests, and GitHub Actions events | github |  |
| PyPI | servizio o API | external |  |  | Python Package Index (together with the configured PyTorch wheel extra-index-url) supplying runtime and test packages. |  | `[{"at": "Dockerfile:14", "has": "pip install -U -r requirements.txt"}, {"at": "requirements.txt:1", "has": "https://download.pytorch.org/whl/cu128"}]` | Dockerfile:14, requirements.txt:1 | provider | package index for Python dependencies and PyTorch CUDA wheels | pip installs during local setup, CI runs, and container builds |  |  |
| Docker Hub | servizio o API | external |  |  | Provides the debian:bookworm-slim base image and receives published whisper-webui and whisper-webui-backend images. |  | `[{"at": "Dockerfile:1", "has": "FROM debian:bookworm-slim AS builder"}, {"at": ".github/workflows/publish-docker.yml:68", "has": "Log in to Docker Hub"}]` | Dockerfile:1, .github/workflows/publish-docker.yml:69 | provider | base image registry and target container image registry | Docker pull at image build and Docker push in release workflow | docker-hub |  |
| GitHub Container Registry | servizio o API | external |  |  | Container registry at ghcr.io receiving versioned and latest images for both whisper-webui and whisper-webui-backend. |  | `[{"at": ".github/workflows/publish-ghcr.yml:72", "has": "registry: ghcr.io"}]` | .github/workflows/publish-ghcr.yml:72, .github/workflows/publish-ghcr.yml:91 | provider | container registry publishing Web UI and backend Docker images | Docker push to ghcr.io from GitHub Actions |  |  |
| Google Colab | servizio o API | external |  |  | Cloud notebook runtime executing notebook/whisper-webui.ipynb to install dependencies and launch app.py with Colab options. |  | `[{"at": "notebook/whisper-webui.ipynb:82", "has": "from google.colab import drive"}]` | notebook/whisper-webui.ipynb:82, notebook/whisper-webui.ipynb:153 | provider | hosted GPU notebook environment for launching Whisper-WebUI | Jupyter notebook execution with Gradio --share tunnel |  |  |
| Google Drive | servizio o API | external |  |  | Optional user Google Drive mounted at /content/drive in the Colab notebook to read local input folders and persist outputs. |  | `[{"at": "notebook/whisper-webui.ipynb:84", "has": "drive.mount('/content/drive')"}]` | notebook/whisper-webui.ipynb:84, notebook/whisper-webui.ipynb:98 | piattaforma di integrazione | cloud storage mounted in Colab for media inputs and symlinked subtitle outputs | Colab drive.mount and filesystem symlink | google.drive |  |
| Web UI | applicazione |  | Whisper-WebUI | Browser, Host machine | The Gradio browser interface exposing file, YouTube, and microphone transcription, subtitle translation, and BGM separation tabs. | app.py, modules/ui, configs, start-webui.sh, start-webui.bat, user-start-webui.bat | `[{"at": "app.py:28", "has": "gr.Blocks("}]` |  |  |  |  |  |  |
| Inference engine | funzionalità |  | Whisper-WebUI | Host machine | Shared Python ML pipelines and media/subtitle utilities used by both the Gradio Web UI and the FastAPI REST API. | modules/whisper, modules/vad, modules/diarize, modules/uvr, modules/translation, modules/utils, models, outputs | `[{"at": "modules/whisper/whisper_factory.py:18", "has": "class WhisperFactory:"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | Whisper-WebUI | Host machine | Companion FastAPI HTTP service running on Uvicorn (port 8000) that queues transcription, VAD, and BGM separation jobs and serves task status and separated audio archives. | backend/main.py, backend/routers, backend/common, backend/configs, backend/cache | `[{"at": "backend/main.py:58", "has": "app = FastAPI("}]` |  |  |  |  |  |  |
| Task database | database |  | Whisper-WebUI | SQLite | Relational database layer (SQLAlchemy and SQLModel) storing queued, in-progress, completed, and failed REST API tasks. | backend/db | `[{"at": "backend/db/db_instance.py:15", "has": "def init_db():"}]` |  |  |  |  |  |  |
| Nginx proxy | gateway |  | Whisper-WebUI | Host machine | Optional Nginx reverse proxy listening on port 80 (up to 4G body size) and forwarding traffic to the FastAPI backend on 127.0.0.1:8000. | backend/nginx | `[{"at": "backend/nginx/nginx.conf:15", "has": "proxy_pass http://127.0.0.1:8000;"}]` |  |  |  |  |  |  |
| Colab notebook | applicazione |  | Whisper-WebUI | Google Colab | Google Colab Jupyter notebook that clones Whisper-WebUI, installs packages, optionally mounts Google Drive, and launches app.py with --share and --colab. | notebook/whisper-webui.ipynb | `[{"at": "notebook/whisper-webui.ipynb:153", "has": "python app.py --share --colab"}]` |  |  |  |  |  |  |
| Container setup | altro |  | Whisper-WebUI |  | Multi-stage Debian Dockerfiles and GPU-enabled Docker Compose files for building and running the Web UI and REST API containers. | Dockerfile, docker-compose.yaml, backend/Dockerfile, backend/docker-compose.yaml, .dockerignore | `[{"at": "Dockerfile:34", "has": "ENTRYPOINT [ \"python\", \"app.py\" ]"}, {"at": "backend/Dockerfile:36", "has": "uvicorn"}]` |  |  |  |  |  |  |
| Local install scripts | altro |  | Whisper-WebUI |  | Cross-platform virtual environment installers and pip requirements files for local Web UI and backend setup. | Install.sh, Install.bat, requirements.txt, backend/requirements-backend.txt | `[{"at": "Install.sh:5", "has": "python -m venv venv"}, {"at": "Install.bat:12", "has": "pip install -r requirements.txt"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Whisper-WebUI |  | GitHub Actions workflows running Python 3.10-3.12 test matrices, shell script smoke tests, and Docker Hub / GHCR image publication. | .github/workflows | `[{"at": ".github/workflows/ci.yml:16", "has": "test:"}, {"at": ".github/workflows/publish-ghcr.yml:1", "has": "Publish to GHCR"}]` |  |  |  |  |  |  |
| Test suites | altro |  | Whisper-WebUI |  | Pytest integration suites exercising Whisper/VAD/UVR/diarization/translation pipelines and FastAPI REST endpoints via TestClient. | tests, backend/tests | `[{"at": "tests/test_transcription.py:95", "has": "def test_transcribe("}, {"at": "backend/tests/test_backend_transcription.py:19", "has": "def test_transcription_endpoint("}]` |  |  |  |  |  |  |
| File tab | schermata |  | Web UI | Browser | Gradio tab for uploading media files (or specifying a local/Colab folder), configuring transcription/VAD/UVR/diarization options, generating subtitles, and opening the outputs folder. | app.py::App.launch, app.py::App.create_pipeline_inputs, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_file | `[{"at": "app.py:114", "has": "gr.TabItem(_(\"File\"))"}]` |  |  |  |  |  |  |
| Youtube tab | schermata |  | Web UI | Browser | Gradio tab that previews a YouTube video's thumbnail, title, and description and transcribes its audio into subtitles. | app.py::App.launch, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_youtube | `[{"at": "app.py:148", "has": "gr.TabItem(_(\"Youtube\"))"}]` |  |  |  |  |  |  |
| Mic tab | schermata |  | Web UI | Browser | Gradio tab capturing audio from the user's microphone and generating subtitle files. | app.py::App.launch, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_mic | `[{"at": "app.py:176", "has": "gr.TabItem(_(\"Mic\"))"}]` |  |  |  |  |  |  |
| T2T Translation tab | schermata |  | Web UI | Browser | Gradio tab with DeepL API and NLLB subtabs for translating uploaded subtitle files into another language. | app.py::App.launch, modules/ui/htmls.py::NLLB_VRAM_TABLE | `[{"at": "app.py:197", "has": "gr.TabItem(_(\"T2T Translation\"))"}]` |  |  |  |  |  |  |
| BGM Separation tab | schermata |  | Web UI | Browser | Gradio tab for separating uploaded audio files into instrumental and vocal tracks with audio preview players and output folder buttons. | app.py::App.launch, modules/uvr/music_separator.py::MusicSeparator.separate_files | `[{"at": "app.py:272", "has": "gr.TabItem(_(\"BGM Separation\"))"}]` |  |  |  |  |  |  |
| Web UI authentication | autenticazione |  | Web UI |  | Optional Gradio login gate enabled when --username and --password CLI arguments are both provided at launch. | app.py::App.launch | `[{"at": "app.py:314", "has": "auth=(args.username, args.password)"}]` |  |  |  |  |  |  |
| UI localisation | filesystem |  | Web UI |  | YAML translation catalogue (configs/translation.yaml) supplying 14 UI locales to gradio-i18n. | configs/translation.yaml, app.py::App.__init__, store:files/translation.yaml | `[{"at": "app.py:44", "has": "load_yaml(I18N_YAML_PATH)"}]` |  |  |  |  |  |  |
| Saved default parameters | filesystem |  | Web UI |  | YAML file (configs/default_parameters.yaml) read on UI startup and rewritten with the latest parameters after transcription, translation, or BGM separation. | configs/default_parameters.yaml, modules/utils/files_manager.py::load_yaml, modules/utils/files_manager.py::save_yaml, store:files/default_parameters.yaml | `[{"at": "app.py:45", "has": "load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)"}]` |  |  |  |  |  |  |
| UI shell and launcher | funzionalità |  | Web UI |  | CLI argument parser, Gradio CSS/HTML shell, OS folder opener (start), and shell/batch launcher scripts. | app.py::App.open_folder, modules/ui/htmls.py, modules/utils/cli_manager.py, modules/utils/constants.py, start-webui.sh, start-webui.bat, user-start-webui.bat | `[{"at": "app.py:325", "has": "def open_folder(folder_path: str):"}, {"at": "start-webui.sh:4", "has": "python app.py \"$@\""}]` |  |  |  |  |  |  |
| Transcription pipeline | funzionalità |  | Inference engine |  | Core ASR pipeline supporting faster-whisper, openai/whisper, and insanely-fast-whisper, orchestrating audio validation, optional UVR/VAD/diarization stages, parameter caching, and SRT/WebVTT/TXT/LRC writing. | modules/whisper, modules/utils/audio_manager.py, modules/utils/subtitle_manager.py, modules/utils/files_manager.py, modules/utils/logger.py, modules/utils/paths.py | `[{"at": "modules/whisper/base_transcription_pipeline.py:32", "has": "class BaseTranscriptionPipeline(ABC):"}]` |  |  |  |  |  |  |
| YouTube audio loader | funzionalità |  | Inference engine |  | Fetches YouTube video metadata and downloads audio streams via pytubefix, re-encoding through FFmpeg into temporary WAV files. | modules/utils/youtube_manager.py, store:files/yt_tmp.wav | `[{"at": "modules/utils/youtube_manager.py:15", "has": "def get_ytaudio(ytdata: YouTube):"}]` |  |  |  |  |  |  |
| Silero VAD filter | funzionalità |  | Inference engine |  | Voice Activity Detection wrapper over faster-whisper's Silero VAD model that detects speech timestamps, strips silence, and restores original segment timestamps. | modules/vad | `[{"at": "modules/vad/silero_vad.py:15", "has": "class SileroVAD:"}]` |  |  |  |  |  |  |
| Speaker diarizer | funzionalità |  | Inference engine |  | Post-processing speaker diarization stage loading pyannote/speaker-diarization-3.1, resampling audio with FFmpeg, and assigning speaker labels to transcribed segments. | modules/diarize | `[{"at": "modules/diarize/diarizer.py:15", "has": "class Diarizer:"}]` |  |  |  |  |  |  |
| BGM separator | funzionalità |  | Inference engine |  | Background music removal stage using ultimatevocalremover_api MDX models to split audio into instrumental and vocal tracks. | modules/uvr | `[{"at": "modules/uvr/music_separator.py:28", "has": "class MusicSeparator:"}]` |  |  |  |  |  |  |
| Subtitle translators | funzionalità |  | Inference engine |  | Text-to-text subtitle translation engines supporting DeepL cloud API and local Hugging Face Facebook NLLB-200 seq2seq models. | modules/translation | `[{"at": "modules/translation/deepl_api.py:87", "has": "class DeepLAPI:"}, {"at": "modules/translation/nllb_inference.py:9", "has": "class NLLBInference(TranslationBase):"}]` |  |  |  |  |  |  |
| Model cache | filesystem |  | Inference engine |  | Directory tree under models/ storing downloaded Whisper, Faster-Whisper, Insanely-Fast-Whisper, NLLB, Diarization, and UVR model files. | models, modules/utils/paths.py, store:files/models | `[{"at": "modules/utils/paths.py:4", "has": "MODELS_DIR = os.path.join(WEBUI_DIR, \"models\")"}]` |  |  |  |  |  |  |
| Output files | filesystem |  | Inference engine |  | Directory tree under outputs/ holding generated subtitles, translated subtitles (outputs/translations), and separated audio WAV files (outputs/UVR/instrumental, outputs/UVR/vocals). | outputs, modules/utils/paths.py, store:files/outputs | `[{"at": "modules/utils/paths.py:14", "has": "OUTPUT_DIR = os.path.join(WEBUI_DIR, \"outputs\")"}]` |  |  |  |  |  |  |
| API docs redirect | servizio o API |  | REST API |  | Root endpoint redirecting browsers and clients to FastAPI's Swagger UI at /docs (with /redoc also available). | backend/main.py::index | `[{"at": "backend/main.py:86", "has": "@app.get(\"/\""}]` |  |  |  |  |  | GET / |
| Transcription endpoint | servizio o API |  | REST API |  | Queues uploaded media files for background Faster-Whisper transcription and streams progress and segment JSON back into the task database. | backend/routers/transcription/router.py, backend/common/audio.py, backend/common/models.py | `[{"at": "backend/routers/transcription/router.py:26", "has": "prefix=\"/transcription\""}]` |  |  |  |  |  | POST /transcription/ |
| VAD endpoint | servizio o API |  | REST API |  | Queues uploaded audio or video files for asynchronous Silero VAD speech segment detection. | backend/routers/vad/router.py, backend/common/audio.py, backend/common/models.py | `[{"at": "backend/routers/vad/router.py:19", "has": "prefix=\"/vad\""}]` |  |  |  |  |  | POST /vad/ |
| BGM separation endpoint | servizio o API |  | REST API |  | Queues uploaded audio or video files for asynchronous UVR separation, writes WAV tracks into backend/cache/UVR, and records their SHA-256 hashes. | backend/routers/bgm_separation/router.py, backend/routers/bgm_separation/models.py, backend/common/audio.py, backend/common/compresser.py | `[{"at": "backend/routers/bgm_separation/router.py:26", "has": "prefix=\"/bgm-separation\""}]` |  |  |  |  |  | POST /bgm-separation/ |
| Task endpoints | servizio o API |  | REST API |  | Serves task polling status/result JSON and packages separated BGM WAV files into downloadable ZIP archives. | backend/routers/task/router.py, backend/common/compresser.py, backend/common/models.py | `[{"at": "backend/routers/task/router.py:24", "has": "prefix=\"/task\""}]` |  |  |  |  |  | GET /task/{identifier}, GET /task/file/{identifier} |
| Cache cleaner | lavoro a orario |  | REST API |  | Background daemon thread started in FastAPI lifespan that wakes every cache.frequency seconds (default 60s) to delete files in backend/cache older than cache.ttl seconds (default 600s). | backend/main.py::clean_cache_thread, backend/common/cache_manager.py | `[{"at": "backend/main.py:21", "has": "def clean_cache_thread("}, {"at": "backend/common/cache_manager.py:8", "has": "def cleanup_old_files("}]` |  |  |  |  |  |  |
| Backend config | filesystem |  | REST API |  | Server configuration YAML (Whisper, UVR, and cache TTL/frequency settings) and dotenv loader reading backend/configs/.env. | backend/configs/config.yaml, backend/configs/.env.example, backend/common/config_loader.py, store:files/backend_config.yaml | `[{"at": "backend/common/config_loader.py:10", "has": "def load_server_config("}]` |  |  |  |  |  |  |
| Backend cache | filesystem |  | REST API |  | Temporary storage directory (backend/cache) holding separated UVR WAV tracks and generated ZIP download archives until TTL expiry. | backend/cache, modules/utils/paths.py, store:files/backend_cache | `[{"at": "modules/utils/paths.py:22", "has": "BACKEND_CACHE_DIR = os.path.join(BACKEND_DIR_PATH, \"cache\")"}]` |  |  |  |  |  |  |
| Database file | filesystem |  | Task database |  | SQLite file at backend/records.db by default unless DB_URL points elsewhere. | backend/db/db_instance.py::init_db, store:files/records.db | `[{"at": "backend/db/db_instance.py:16", "has": "sqlite:///backend/records.db"}]` |  |  |  |  |  |  |
| Task | entità |  | Task database | Task database | Persisted REST API job record in table tasks holding UUID, status, task type, progress, duration, error, parameters, and result JSON or file hashes. | backend/db/task/models.py::Task, backend/db/task/dao.py, store:database/tasks | `[{"at": "backend/db/task/models.py:75", "has": "class Task(SQLModel, table=True):"}]` |  |  |  |  |  |  |

## 4. Flows

### Web UI authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Web UI authentication, File tab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web UI authentication | Gradio login form when --username and --password are set |

**Effects**

| node | what |
| --- | --- |
| File tab | the user accesses the Gradio interface |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Web UI authentication | username and password submitted to optional Gradio login form | attiva | app.py:314 | auth=(args.username, args.password) |
| 2 | Web UI authentication | File tab | authenticated session access to Web UI tabs | attiva | app.py:114 | gr.TabItem(_("File")) |

### File transcription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, File tab, Transcription pipeline, BGM separator, Silero VAD filter, Speaker diarizer, Model cache, Saved default parameters, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File tab | GENERATE SUBTITLE FILE button |

**Effects**

| node | what |
| --- | --- |
| Output files | subtitle files are written to outputs/ |
| Saved default parameters | default_parameters.yaml is updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File tab | uploaded media files or Colab folder path and pipeline options | attiva | app.py:134 | GENERATE SUBTITLE FILE |
| 2 | File tab | Transcription pipeline | media paths, subtitle format, and pipeline parameters | chiama | app.py:143 | self.whisper_inf.transcribe_file |
| 3 | Transcription pipeline | BGM separator | audio for optional background music removal | chiama | modules/whisper/base_transcription_pipeline.py:128 | self.music_separator.separate( |
| 4 | Transcription pipeline | Silero VAD filter | audio for optional silence filtering and timestamp restoration | chiama | modules/whisper/base_transcription_pipeline.py:161 | self.vad.run( |
| 5 | Model cache | Transcription pipeline | cached Whisper model weights | legge | modules/whisper/faster_whisper_inference.py:159 | faster_whisper.WhisperModel( |
| 6 | Transcription pipeline | Speaker diarizer | original audio and segments for optional speaker labelling | chiama | modules/whisper/base_transcription_pipeline.py:193 | self.diarizer.run( |
| 7 | Transcription pipeline | Saved default parameters | latest transcription and filter settings | scrive | modules/whisper/base_transcription_pipeline.py:202 | self.cache_parameters( |
| 8 | Transcription pipeline | Output files | generated subtitle file in SRT, WebVTT, TXT, or LRC | scrive | modules/whisper/base_transcription_pipeline.py:294 | generate_file( |
| 9 | Transcription pipeline | File tab | subtitle preview text and downloadable file paths | trasferisce | modules/whisper/base_transcription_pipeline.py:315 | return result_str, result_file_path |

### YouTube video metadata preview

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Youtube tab, YouTube audio loader, Youtube |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Youtube tab | Youtube Link textbox change event |

**Effects**

| node | what |
| --- | --- |
| Youtube tab | thumbnail, title, and description are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Youtube tab | YouTube URL typed into textbox | attiva | app.py:150 | gr.Textbox(label=_("Youtube Link")) |
| 2 | Youtube tab | YouTube audio loader | video link on input change | chiama | app.py:172 | tb_youtubelink.change(get_ytmetas |
| 3 | YouTube audio loader | Youtube | metadata lookup via pytubefix | chiama | modules/utils/youtube_manager.py:11 | yt = YouTube(link) |
| 4 | Youtube | YouTube audio loader | thumbnail URL, video title, and description | trasferisce | modules/utils/youtube_manager.py:12 | yt.thumbnail_url, yt.title, yt.description |
| 5 | YouTube audio loader | Youtube tab | preview thumbnail, title, and description | trasferisce | app.py:173 | outputs=[img_thumbnail, tb_title, tb_description] |

### YouTube transcription

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Youtube tab, Transcription pipeline, YouTube audio loader, Youtube, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Youtube tab | GENERATE SUBTITLE FILE button on Youtube tab |

**Effects**

| node | what |
| --- | --- |
| Output files | subtitle file is written and temporary yt_tmp.wav is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Youtube tab | YouTube link and subtitle generation click | attiva | app.py:161 | GENERATE SUBTITLE FILE |
| 2 | Youtube tab | Transcription pipeline | YouTube link, format, and pipeline parameters | chiama | app.py:169 | self.whisper_inf.transcribe_youtube |
| 3 | Transcription pipeline | YouTube audio loader | request to fetch and normalize YouTube audio | chiama | modules/whisper/base_transcription_pipeline.py:420 | audio = get_ytaudio(yt) |
| 4 | YouTube audio loader | Youtube | audio-only stream download request | chiama | modules/utils/youtube_manager.py:19 | get_audio_only().download( |
| 5 | Youtube | YouTube audio loader | downloaded audio stream converted via FFmpeg | trasferisce | modules/utils/youtube_manager.py:23 | subprocess.run([ |
| 6 | YouTube audio loader | Transcription pipeline | temporary WAV file path | trasferisce | modules/utils/youtube_manager.py:30 | return audio_path |
| 7 | Transcription pipeline | Output files | subtitle file named after sanitized video title | scrive | modules/whisper/base_transcription_pipeline.py:434 | generate_file( |
| 8 | Transcription pipeline | Youtube tab | subtitle text and downloadable file path | trasferisce | modules/whisper/base_transcription_pipeline.py:448 | return result_str, file_path |

### Microphone transcription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | User, Microphone, Mic tab, Transcription pipeline, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Microphone | microphone audio recording |
| controllo dell'interfaccia | Mic tab | GENERATE SUBTITLE FILE button on Mic tab |

**Effects**

| node | what |
| --- | --- |
| Output files | Mic subtitle file is saved in outputs/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Microphone | spoken voice recording | attiva | app.py:178 | gr.Microphone( |
| 2 | Microphone | Mic tab | recorded audio filepath | trasferisce | app.py:178 | type="filepath" |
| 3 | User | Mic tab | click on Generate Subtitle File | attiva | app.py:184 | GENERATE SUBTITLE FILE |
| 4 | Mic tab | Transcription pipeline | recorded audio path and pipeline parameters | chiama | app.py:192 | self.whisper_inf.transcribe_mic |
| 5 | Transcription pipeline | Output files | generated Mic subtitle file | scrive | modules/whisper/base_transcription_pipeline.py:368 | generate_file( |
| 6 | Transcription pipeline | Mic tab | subtitle preview and downloadable file path | trasferisce | modules/whisper/base_transcription_pipeline.py:378 | return result_str, file_path |

### DeepL subtitle translation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, T2T Translation tab, Subtitle translators, Saved default parameters, DeepL, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | T2T Translation tab | TRANSLATE SUBTITLE FILE button on DeepL API subtab |

**Effects**

| node | what |
| --- | --- |
| Output files | translated subtitle files are written to outputs/translations/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | T2T Translation tab | subtitle files, DeepL API key, languages, and Pro flag | attiva | app.py:220 | TRANSLATE SUBTITLE FILE |
| 2 | T2T Translation tab | Subtitle translators | subtitle paths and DeepL translation options | chiama | app.py:226 | self.deepl_api.translate_deepl |
| 3 | Subtitle translators | Saved default parameters | cached DeepL parameters | scrive | modules/translation/deepl_api.py:133 | self.cache_parameters( |
| 4 | Subtitle translators | DeepL | batches of up to 50 subtitle sentences with DeepL-Auth-Key header | chiama | modules/translation/deepl_api.py:199 | requests.post(url, headers=headers, data=data) |
| 5 | DeepL | Subtitle translators | translated text batch JSON | trasferisce | modules/translation/deepl_api.py:201 | return response["translations"] |
| 6 | Subtitle translators | Output files | translated subtitle file in outputs/translations | scrive | modules/translation/deepl_api.py:156 | generate_file( |
| 7 | Subtitle translators | T2T Translation tab | translated subtitle preview and file paths | trasferisce | modules/translation/deepl_api.py:174 | return [gr_str, output_file_paths] |

### NLLB subtitle translation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, T2T Translation tab, Subtitle translators, Saved default parameters, Model cache, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | T2T Translation tab | TRANSLATE SUBTITLE FILE button on NLLB subtab |

**Effects**

| node | what |
| --- | --- |
| Output files | translated subtitle files are saved and NLLB model is offloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | T2T Translation tab | subtitle files, NLLB model size, languages, and max length | attiva | app.py:254 | TRANSLATE SUBTITLE FILE |
| 2 | T2T Translation tab | Subtitle translators | subtitle paths and NLLB inference parameters | chiama | app.py:262 | self.nllb_inf.translate_file |
| 3 | Subtitle translators | Saved default parameters | cached NLLB parameters | scrive | modules/translation/translation_base.py:85 | self.cache_parameters( |
| 4 | Model cache | Subtitle translators | NLLB-200 seq2seq model and tokenizer weights | legge | modules/translation/nllb_inference.py:55 | AutoModelForSeq2SeqLM.from_pretrained( |
| 5 | Subtitle translators | Output files | translated subtitle file in outputs/translations | scrive | modules/translation/translation_base.py:106 | generate_file( |
| 6 | Subtitle translators | T2T Translation tab | translated subtitle preview and file paths | trasferisce | modules/translation/translation_base.py:124 | return [gr_str, output_file_paths] |

### Standalone BGM separation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, BGM Separation tab, BGM separator, Saved default parameters, Model cache, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | BGM Separation tab | SEPARATE BACKGROUND MUSIC button |

**Effects**

| node | what |
| --- | --- |
| Output files | instrumental and vocal WAV files are written under outputs/UVR/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | BGM Separation tab | audio files and UVR model, device, and segment settings | attiva | app.py:282 | SEPARATE BACKGROUND MUSIC |
| 2 | BGM Separation tab | BGM separator | audio paths and separation parameters | chiama | app.py:291 | separate_files |
| 3 | BGM separator | Saved default parameters | cached UVR model size and segment size | scrive | modules/uvr/music_separator.py:157 | self.cache_parameters( |
| 4 | Model cache | BGM separator | UVR MDX model weights | legge | modules/uvr/music_separator.py:70 | self.model = MDX( |
| 5 | BGM separator | Output files | separated instrumental and vocal WAV files in outputs/UVR | scrive | modules/uvr/music_separator.py:142 | sf.write(instrumental_output_path |
| 6 | BGM separator | BGM Separation tab | paths to instrumental and vocal preview audio files | trasferisce | modules/uvr/music_separator.py:168 | return file_paths |

### Model weight download from Hugging Face

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Transcription pipeline, Speaker diarizer, Subtitle translators, Hugging Face, Model cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Transcription pipeline | first-time load of an uncached Whisper model |
| avvio di un processo | Speaker diarizer | first-time load of pyannote diarization model |
| avvio di un processo | Subtitle translators | first-time load of an uncached NLLB-200 model |

**Effects**

| node | what |
| --- | --- |
| Model cache | downloaded weights are persisted under models/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transcription pipeline | Hugging Face | Whisper model repo snapshot or file download request | chiama | modules/whisper/faster_whisper_inference.py:142 | huggingface_hub.snapshot_download( |
| 2 | Hugging Face | Transcription pipeline | Whisper model weights and tokenizer files | trasferisce | modules/whisper/insanely_fast_whisper_inference.py:201 | hf_hub_download(repo_id=repo_id |
| 3 | Transcription pipeline | Model cache | downloaded Whisper model files under models/Whisper | scrive | modules/whisper/faster_whisper_inference.py:144 | local_dir=os.path.join(self.model_dir, model_size_dirname) |
| 4 | Speaker diarizer | Hugging Face | authenticated pyannote/speaker-diarization-3.1 request with HF token | chiama | modules/diarize/diarize_pipeline.py:25 | Pipeline.from_pretrained( |
| 5 | Hugging Face | Speaker diarizer | pyannote diarization pipeline weights | trasferisce | modules/diarize/diarize_pipeline.py:27 | use_auth_token=use_auth_token |
| 6 | Speaker diarizer | Model cache | cached pyannote diarization weights under models/Diarization | scrive | modules/diarize/diarize_pipeline.py:28 | cache_dir=cache_dir |
| 7 | Subtitle translators | Hugging Face | NLLB-200 model and tokenizer download request | chiama | modules/translation/nllb_inference.py:55 | AutoModelForSeq2SeqLM.from_pretrained( |
| 8 | Hugging Face | Subtitle translators | NLLB-200 seq2seq weights and tokenizer files | trasferisce | modules/translation/nllb_inference.py:58 | AutoTokenizer.from_pretrained( |
| 9 | Subtitle translators | Model cache | cached NLLB-200 model and tokenizer files under models/NLLB | scrive | modules/translation/nllb_inference.py:59 | cache_dir=os.path.join(self.model_dir, "tokenizers") |

### Web UI startup configuration load

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | UI localisation, Saved default parameters, Web UI, File tab |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web UI | App.__init__ on python app.py startup |

**Effects**

| node | what |
| --- | --- |
| File tab | UI widgets initialize with localized labels and persisted defaults |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | UI localisation | Web UI | 14-language translation catalogue | legge | app.py:44 | load_yaml(I18N_YAML_PATH) |
| 2 | Saved default parameters | Web UI | persisted user defaults for Whisper, VAD, diarization, UVR, and translation | legge | app.py:45 | load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH) |
| 3 | Web UI | File tab | initial form component values | trasferisce | app.py:50 | self.default_params["whisper"] |

### Local output folder open

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, File tab, UI shell and launcher, Output files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File tab | open folder button |

**Effects**

| node | what |
| --- | --- |
| Output files | output directory is opened in the host file manager or created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File tab | click on folder button | attiva | app.py:138 | btn_openfolder = gr.Button |
| 2 | File tab | UI shell and launcher | request to open outputs directory | chiama | app.py:146 | self.open_folder("outputs") |
| 3 | UI shell and launcher | Output files | opens or creates local outputs folder via OS start command | usa | app.py:327 | os.system(f"start {folder_path}") |

### API audio transcription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | API client, Transcription endpoint, Task, Transcription pipeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Transcription endpoint | POST /transcription/ |

**Effects**

| node | what |
| --- | --- |
| Task | transcription result and completion status are persisted in tasks table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Transcription endpoint | POST /transcription/ multipart media upload and pipeline query params | chiama | backend/routers/transcription/router.py:95 | @transcription_router.post( |
| 2 | Transcription endpoint | Task | new QUEUED transcription task record | scrive | backend/routers/transcription/router.py:122 | add_task_to_db( |
| 3 | Transcription endpoint | API client | HTTP 201 QueueResponse with task UUID | trasferisce | backend/routers/transcription/router.py:138 | return QueueResponse( |
| 4 | Transcription endpoint | Transcription pipeline | background Faster-Whisper transcription with progress callback | chiama | backend/routers/transcription/router.py:71 | get_pipeline().run( |
| 5 | Transcription pipeline | Transcription endpoint | transcribed segments and elapsed time | trasferisce | backend/routers/transcription/router.py:71 | segments, elapsed_time = |
| 6 | Transcription endpoint | Task | progress updates and COMPLETED segments JSON | scrive | backend/routers/transcription/router.py:81 | update_task_status_in_db( |

### API voice activity detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | API client, VAD endpoint, Task, Silero VAD filter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | VAD endpoint | POST /vad/ |

**Effects**

| node | what |
| --- | --- |
| Task | speech chunk timeline is stored in tasks table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | VAD endpoint | POST /vad/ multipart media upload and VAD options | chiama | backend/routers/vad/router.py:64 | @vad_router.post( |
| 2 | VAD endpoint | Task | new QUEUED VAD task record | scrive | backend/routers/vad/router.py:89 | add_task_to_db( |
| 3 | VAD endpoint | API client | HTTP 201 QueueResponse with task UUID | trasferisce | backend/routers/vad/router.py:99 | return QueueResponse( |
| 4 | VAD endpoint | Silero VAD filter | background speech chunk detection | chiama | backend/routers/vad/router.py:44 | get_vad_model().run( |
| 5 | Silero VAD filter | VAD endpoint | detected speech timestamp chunks | trasferisce | backend/routers/vad/router.py:44 | audio, speech_chunks = |
| 6 | VAD endpoint | Task | COMPLETED task status and speech chunks JSON | scrive | backend/routers/vad/router.py:50 | update_task_status_in_db( |

### API BGM separation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | API client, BGM separation endpoint, Task, BGM separator, Backend cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | BGM separation endpoint | POST /bgm-separation/ |

**Effects**

| node | what |
| --- | --- |
| Backend cache | separated WAV files are cached on disk |
| Task | file hashes are persisted in tasks table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | BGM separation endpoint | POST /bgm-separation/ multipart media upload and UVR params | chiama | backend/routers/bgm_separation/router.py:85 | @bgm_separation_router.post( |
| 2 | BGM separation endpoint | Task | new QUEUED BGM separation task record | scrive | backend/routers/bgm_separation/router.py:102 | add_task_to_db( |
| 3 | BGM separation endpoint | API client | HTTP 201 QueueResponse with task UUID | trasferisce | backend/routers/bgm_separation/router.py:117 | return QueueResponse( |
| 4 | BGM separation endpoint | BGM separator | background UVR separation with save_file=True | chiama | backend/routers/bgm_separation/router.py:57 | get_bgm_separation_inferencer().separate( |
| 5 | BGM separator | Backend cache | separated instrumental and vocal WAV files under backend/cache/UVR | scrive | backend/routers/bgm_separation/router.py:33 | os.path.join(BACKEND_CACHE_DIR, "UVR") |
| 6 | BGM separation endpoint | Task | COMPLETED task with SHA-256 hashes of separated tracks | scrive | backend/routers/bgm_separation/router.py:68 | update_task_status_in_db( |

### API task polling and file download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Task endpoints, Task, Backend cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Task endpoints | GET /task/{identifier} |
| rotta | Task endpoints | GET /task/file/{identifier} |

**Effects**

| node | what |
| --- | --- |
| API client | client receives task status, transcription/VAD JSON, or BGM ZIP archive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Task endpoints | GET /task/{identifier} or GET /task/file/{identifier} | chiama | backend/routers/task/router.py:27 | @task_router.get( |
| 2 | Task | Task endpoints | task status, progress, JSON result, or BGM file hashes | legge | backend/routers/task/router.py:41 | get_task_status_from_db( |
| 3 | Backend cache | Task endpoints | separated instrumental and vocal WAV files matched by hash | legge | backend/routers/task/router.py:69 | find_file_by_hash( |
| 4 | Task endpoints | Backend cache | compressed ZIP archive of separated tracks | scrive | backend/routers/task/router.py:78 | compress_files( |
| 5 | Task endpoints | API client | TaskStatusResponse JSON or application/zip FileResponse | trasferisce | backend/routers/task/router.py:82 | return FileResponse( |

### API documentation redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, API docs redirect |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API docs redirect | GET / |

**Effects**

| node | what |
| --- | --- |
| API client | client is redirected to /docs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API docs redirect | GET / request | chiama | backend/main.py:86 | @app.get("/" |
| 2 | API docs redirect | API client | redirect to /docs Swagger UI | trasferisce | backend/main.py:92 | return "/docs" |

### Backend startup and cache expiry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Backend config, REST API, Database file, Transcription pipeline, Silero VAD filter, BGM separator, Cache cleaner, Backend cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | REST API | FastAPI lifespan startup |
| orario | Cache cleaner | periodic sleep loop every cache.frequency seconds |

**Effects**

| node | what |
| --- | --- |
| Database file | SQLite schema is initialized |
| Backend cache | expired temporary files are removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend config | REST API | server YAML settings and DB_URL from .env | legge | backend/main.py:37 | load_server_config() |
| 2 | REST API | Database file | SQLModel table creation on SQLite records.db | scrive | backend/db/db_instance.py:18 | SQLModel.metadata.create_all(engine) |
| 3 | REST API | Transcription pipeline | preload default Faster-Whisper model | chiama | backend/main.py:42 | get_pipeline() |
| 4 | REST API | Silero VAD filter | preload Silero VAD model | chiama | backend/main.py:43 | get_vad_model() |
| 5 | REST API | BGM separator | preload default UVR model | chiama | backend/main.py:44 | get_bgm_separation_inferencer() |
| 6 | REST API | Cache cleaner | starts daemon cleanup loop with configured TTL and frequency | attiva | backend/main.py:48 | cache_thread.start() |
| 7 | Cache cleaner | Backend cache | deletes cached files older than TTL | scrive | backend/common/cache_manager.py:18 | os.remove(filepath) |

### Nginx reverse proxy forwarding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API client, Nginx proxy, REST API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Nginx proxy | HTTP port 80 location / |

**Effects**

| node | what |
| --- | --- |
| REST API | requests reach Uvicorn backend on port 8000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Nginx proxy | HTTP requests on port 80 up to 4GB body size | chiama | backend/nginx/nginx.conf:9 | listen 80; |
| 2 | Nginx proxy | REST API | proxied requests to 127.0.0.1:8000 with Host and X-Forwarded headers | chiama | backend/nginx/nginx.conf:15 | proxy_pass http://127.0.0.1:8000; |

### Colab notebook launch with Google Drive

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, devops |
| nodes | User, Colab notebook, GitHub, Google Drive, Web UI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Colab notebook | notebook cell execution in Google Colab |

**Effects**

| node | what |
| --- | --- |
| Web UI | public Gradio share UI starts with Google Drive output symlink |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Colab notebook | runs install, Drive mount, and launch cells in Google Colab | attiva | notebook/whisper-webui.ipynb:52 | git clone https://github.com/jhj0517/Whisper-WebUI.git |
| 2 | Colab notebook | GitHub | clones repository and installs forked GitHub packages | chiama | notebook/whisper-webui.ipynb:54 | git+https://github.com/jhj0517/jhj0517-whisper.git |
| 3 | Colab notebook | Google Drive | mounts /content/drive and symlinks outputs folder | usa | notebook/whisper-webui.ipynb:84 | drive.mount('/content/drive') |
| 4 | Colab notebook | Web UI | launches app.py with --share and --colab flags | attiva | notebook/whisper-webui.ipynb:153 | python app.py --share --colab |

### CI testing and container image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, CI and release workflows, PyPI, Test suites, Container setup, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release workflows | push, pull_request, release, or workflow_dispatch on GitHub |

**Effects**

| node | what |
| --- | --- |
| Test suites | Web UI, backend, and shell script suites are verified across Python 3.10-3.12 |
| Docker Hub | container images are published |
| GitHub Container Registry | container images are published to ghcr.io |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | pushes to master/intel-gpu, opens pull request, or publishes release | attiva | .github/workflows/ci.yml:6 | push: |
| 2 | GitHub | CI and release workflows | triggers CI test matrix and container publish jobs | attiva | .github/workflows/ci.yml:16 | test: |
| 3 | CI and release workflows | PyPI | installs requirements, pytest, pytest-asyncio, and jiwer | chiama | .github/workflows/ci.yml:39 | pip install -r requirements.txt pytest jiwer |
| 4 | CI and release workflows | Test suites | runs pytest on tests/ and backend/tests/ and smoke-tests Install.sh/start-webui.sh | attiva | .github/workflows/ci.yml:42 | python -m pytest -rs tests |
| 5 | Test suites | GitHub | downloads jfk.wav sample fixture for audio tests | chiama | tests/test_config.py:54 | response = requests.get(url) |
| 6 | CI and release workflows | Container setup | builds whisper-webui and whisper-webui-backend Dockerfiles | chiama | .github/workflows/publish-docker.yml:60 | DOCKERFILE=./Dockerfile |
| 7 | Docker Hub | Container setup | debian:bookworm-slim base image layers | legge | Dockerfile:1 | FROM debian:bookworm-slim AS builder |
| 8 | CI and release workflows | Docker Hub | pushes versioned and latest container images | scrive | .github/workflows/publish-docker.yml:79 | push: true |
| 9 | CI and release workflows | GitHub Container Registry | pushes versioned and latest images to ghcr.io | scrive | .github/workflows/publish-ghcr.yml:91 | docker push ghcr.io/ |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | requirements.txt |
| python-project | backend | backend/requirements-backend.txt |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | web | . | pip | requirements.txt |  | python, yaml, shell, batchfile, dockerfile, jupyter-notebook | `[{"tool": "python", "version": "3.10", "declared_in": ".github/workflows/ci.yml:20"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/ci.yml:20"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/ci.yml:20"}]` | python, gradio, gradio-i18n, pytorch, torchaudio, faster-whisper, ctranslate2, openai-whisper, transformers, huggingface-hub, pyannote-audio, ultimatevocalremover-api, silero-vad, pytubefix, deepl, ruamel-yaml, pyyaml, pydantic, fastapi, requests, numpy, pandas, scipy, soundfile, rich, matplotlib, pyrubberband, pytest, jiwer, ffmpeg, docker, docker-compose, bash, batch, jupyter, google-colab, github-actions | `{"command": "python app.py", "declared_in": "Dockerfile:34", "port": 7860}` | `{"command": "python -m pytest -rs tests", "declared_in": ".github/workflows/ci.yml:42", "runner": "pytest", "source": "ci"}` | yes | Gradio web interface for Whisper: transcribes files, YouTube links and microphone audio to subtitles, with voice activity detection, background music separation, speaker diarization and subtitle translation. |
|  | service | backend | pip | backend/requirements-backend.txt |  | python, yaml, dockerfile, nginx | `[{"tool": "python", "version": "3.10", "declared_in": ".github/workflows/ci.yml:48"}, {"tool": "python", "version": "3.11", "declared_in": ".github/workflows/ci.yml:48"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/ci.yml:48"}]` | python, fastapi, starlette, uvicorn, pydantic, sqlalchemy, sqlmodel, sqlite, python-dotenv, httpx, gradio, faster-whisper, silero-vad, ultimatevocalremover-api, pytorch, numpy, requests, pyyaml, pytest, pytest-asyncio, jiwer, nginx, ffmpeg, docker, docker-compose, github-actions | `{"command": "uvicorn backend.main:app --host 0.0.0.0 --port 8000", "declared_in": "backend/Dockerfile:36", "port": 8000}` | `{"command": "python -m pytest -rs backend/tests", "declared_in": ".github/workflows/ci.yml:71", "runner": "pytest", "source": "ci"}` | yes | FastAPI REST API over the same modules: transcription, VAD and background music separation tasks, polled through task records in a database. |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| includes ../requirements.txt and imports modules.* | backend | . | backend/requirements-backend.txt:2, backend/main.py:18, backend/common/config_loader.py:3, backend/routers/transcription/router.py:13, backend/routers/vad/router.py:12, backend/routers/bgm_separation/router.py:14 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | modules/whisper/faster_whisper_inference.py:142, modules/whisper/insanely_fast_whisper_inference.py:201, modules/translation/nllb_inference.py:55, modules/diarize/diarize_pipeline.py:25 | huggingface | modules/whisper/faster_whisper_inference.py::FasterWhisperInference.update_model, modules/whisper/insanely_fast_whisper_inference.py::InsanelyFastWhisperInference.download_model, modules/translation/nllb_inference.py::NLLBInference.update_model, modules/diarize/diarize_pipeline.py::DiarizationPipeline.__init__ |  |
|  | servizio o API | requirements.txt:20, modules/utils/youtube_manager.py:1 | youtube | modules/utils/youtube_manager.py::get_ytdata, modules/utils/youtube_manager.py::get_ytmetas, modules/utils/youtube_manager.py::get_ytaudio |  |
|  | servizio o API | modules/translation/deepl_api.py:190 | deepl | modules/translation/deepl_api.py::DeepLAPI.request_deepl_translate | https://api.deepl.com/v2/translate |
|  | database | backend/db/db_instance.py:16, backend/configs/.env.example:2 | sqlite | backend/db/db_instance.py::init_db |  |
|  | gateway | backend/nginx/nginx.conf:15 | nginx |  |  |
|  | servizio o API | requirements.txt:15, requirements.txt:23, requirements.txt:24, tests/test_config.py:11, backend/tests/test_backend_config.py:23 | github | tests/test_config.py::download_file, backend/tests/test_backend_config.py::setup_test_file, notebook/whisper-webui.ipynb |  |
| PyPI | servizio o API | Dockerfile:14, backend/Dockerfile:15, requirements.txt:1 |  | Dockerfile, backend/Dockerfile, Install.sh, Install.bat |  |
|  | servizio o API | Dockerfile:1, backend/Dockerfile:1, .github/workflows/publish-docker.yml:69 | docker-hub | Dockerfile, backend/Dockerfile, .github/workflows/publish-docker.yml |  |
| GitHub Container Registry | servizio o API | .github/workflows/publish-ghcr.yml:72 |  | .github/workflows/publish-ghcr.yml | ghcr.io |
| Google Colab | servizio o API | notebook/whisper-webui.ipynb:82 |  | notebook/whisper-webui.ipynb |  |
|  | servizio o API | notebook/whisper-webui.ipynb:84 | google.drive | notebook/whisper-webui.ipynb |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | backend | GET | / | backend/main.py::index | backend/main.py:86 |  |  |
|  | backend | POST | /transcription/ | backend/routers/transcription/router.py::transcription | backend/routers/transcription/router.py:96 | / | backend/routers/transcription/router.py:26 |
|  | backend | POST | /vad/ | backend/routers/vad/router.py::vad | backend/routers/vad/router.py:65 | / | backend/routers/vad/router.py:19 |
|  | backend | POST | /bgm-separation/ | backend/routers/bgm_separation/router.py::bgm_separation | backend/routers/bgm_separation/router.py:86 | / | backend/routers/bgm_separation/router.py:26 |
|  | backend | GET | /task/{identifier} | backend/routers/task/router.py::get_task | backend/routers/task/router.py:28 | /{identifier} | backend/routers/task/router.py:24 |
|  | backend | GET | /task/file/{identifier} | backend/routers/task/router.py::get_file_task | backend/routers/task/router.py:50 | /file/{identifier} | backend/routers/task/router.py:24 |
| Swagger UI served by FastAPI | backend | GET | /docs |  | backend/main.py:58 | FastAPI( |  |
| ReDoc documentation served by FastAPI | backend | GET | /redoc |  | backend/main.py:58 | FastAPI( |  |

### page

| kind | module | title | in | at |
| --- | --- | --- | --- | --- |
| Gradio TabItem | . | File | app.py | app.py:114 |
| Gradio TabItem | . | Youtube | app.py | app.py:148 |
| Gradio TabItem | . | Mic | app.py | app.py:176 |
| Gradio TabItem (with DeepL API subtab at app.py:201 and NLLB subtab at app.py:236) | . | T2T Translation | app.py | app.py:197 |
| Gradio TabItem | . | BGM Separation | app.py | app.py:272 |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| . | GENERATE SUBTITLE FILE (File) | app.py | app.py:143 | modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_file | runs transcription pipeline on uploaded files or Colab folder and writes subtitles |
| . | Open outputs folder (File) | app.py | app.py:146 | app.py::App.open_folder | opens outputs directory on host |
| . | GENERATE SUBTITLE FILE (Youtube) | app.py | app.py:169 | modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_youtube | downloads YouTube audio, transcribes it, and writes subtitles |
| . | Youtube Link change | app.py | app.py:172 | modules/utils/youtube_manager.py::get_ytmetas | loads YouTube thumbnail, title, and description preview |
| . | Open outputs folder (Youtube) | app.py | app.py:174 | app.py::App.open_folder | opens outputs directory on host |
| . | GENERATE SUBTITLE FILE (Mic) | app.py | app.py:192 | modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_mic | transcribes recorded microphone audio and writes subtitles |
| . | Open outputs folder (Mic) | app.py | app.py:195 | app.py::App.open_folder | opens outputs directory on host |
| . | TRANSLATE SUBTITLE FILE (DeepL API) | app.py | app.py:226 | modules/translation/deepl_api.py::DeepLAPI.translate_deepl | translates uploaded subtitle files via DeepL REST API |
| . | Open translations folder (DeepL API) | app.py | app.py:231 | app.py::App.open_folder | opens outputs/translations directory on host |
| . | TRANSLATE SUBTITLE FILE (NLLB) | app.py | app.py:262 | modules/translation/translation_base.py::TranslationBase.translate_file | translates uploaded subtitle files with local Facebook NLLB-200 model |
| . | Open translations folder (NLLB) | app.py | app.py:267 | app.py::App.open_folder | opens outputs/translations directory on host |
| . | SEPARATE BACKGROUND MUSIC | app.py | app.py:291 | modules/uvr/music_separator.py::MusicSeparator.separate_files | separates uploaded audio into instrumental and vocal WAV files |
| . | Open instrumental folder | app.py | app.py:295 | app.py::App.open_folder | opens outputs/UVR/instrumental directory on host |
| . | Open vocals folder | app.py | app.py:300 | app.py::App.open_folder | opens outputs/UVR/vocals directory on host |

### main

| kind | module | at | symbol |
| --- | --- | --- | --- |
| Gradio Web UI CLI entrypoint | . | app.py:371 | app.py::App.launch |
| FastAPI ASGI app run by Uvicorn | backend | backend/main.py:58 | backend/main.py::app |
| Unix venv installer script | . | Install.sh:1 |  |
| Windows venv installer script | . | Install.bat:1 |  |
| Unix launcher script | . | start-webui.sh:1 |  |
| Windows launcher script | . | start-webui.bat:1 |  |
| Windows customizable argument launcher | . | user-start-webui.bat:1 |  |
| Google Colab notebook launcher | . | notebook/whisper-webui.ipynb:153 |  |

### scheduled

| kind | module | at | handler |
| --- | --- | --- | --- |
| daemon thread looping every cache.frequency seconds (default 60s) to delete files past cache.ttl (default 600s) | backend | backend/main.py:21 | backend/common/cache_manager.py::cleanup_old_files |

### event

| kind | module | at | handler |
| --- | --- | --- | --- |
| FastAPI lifespan startup/shutdown handler | backend | backend/main.py:35 | backend/main.py::lifespan |
| FastAPI BackgroundTasks worker | backend | backend/routers/transcription/router.py:131 | backend/routers/transcription/router.py::run_transcription |
| FastAPI BackgroundTasks worker | backend | backend/routers/vad/router.py:97 | backend/routers/vad/router.py::run_vad |
| FastAPI BackgroundTasks worker | backend | backend/routers/bgm_separation/router.py:110 | backend/routers/bgm_separation/router.py::run_bgm_separation |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| . | tests/test_transcription.py:95 | tests/test_transcription.py::test_transcribe | pytest |
| . | tests/test_vad.py:20 | tests/test_vad.py::test_vad_pipeline | pytest |
| . | tests/test_vad.py:35 | tests/test_vad.py::test_vad | pytest |
| . | tests/test_bgm_separation.py:25 | tests/test_bgm_separation.py::test_bgm_separation_pipeline | pytest |
| . | tests/test_bgm_separation.py:46 | tests/test_bgm_separation.py::test_bgm_separation_with_vad_pipeline | pytest |
| . | tests/test_diarization.py:24 | tests/test_diarization.py::test_diarization_pipeline | pytest |
| . | tests/test_translation.py:13 | tests/test_translation.py::test_nllb_inference | pytest |
| . | tests/test_translation.py:39 | tests/test_translation.py::test_deepl_api | pytest |
| backend | backend/tests/test_backend_transcription.py:19 | backend/tests/test_backend_transcription.py::test_transcription_endpoint | pytest |
| backend | backend/tests/test_backend_vad.py:19 | backend/tests/test_backend_vad.py::test_transcription_endpoint | pytest |
| backend | backend/tests/test_backend_bgm_separation.py:22 | backend/tests/test_backend_bgm_separation.py::test_transcription_endpoint | pytest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| redirect from GET / | backend | GET | /docs | backend/main.py:92 |  |
| TestClient call (posts to /transcription, matched via FastAPI trailing-slash redirect) | backend | POST | /transcription/ | backend/tests/test_backend_transcription.py:27 | backend/routers/transcription/router.py::transcription |
| TestClient call (posts to /vad) | backend | POST | /vad/ | backend/tests/test_backend_vad.py:27 | backend/routers/vad/router.py::vad |
| TestClient call (posts to /bgm-separation) | backend | POST | /bgm-separation/ | backend/tests/test_backend_bgm_separation.py:30 | backend/routers/bgm_separation/router.py::bgm_separation |
| TestClient polling helper | backend | GET | /task/{identifier} | backend/tests/test_task_status.py:13 | backend/routers/task/router.py::get_task |
| TestClient file download helper | backend | GET | /task/file/{identifier} | backend/tests/test_task_status.py:24 | backend/routers/task/router.py::get_file_task |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| POST | /v2/translate | deepl | translates up to 50 subtitle segments per request against api.deepl.com or api-free.deepl.com | modules/translation/deepl_api.py:199 | modules/translation/deepl_api.py:151, app.py:226, tests/test_translation.py:46 |
|  |  | youtube | fetches YouTube video thumbnail, title, and description via pytubefix | modules/utils/youtube_manager.py:11 | app.py:172 |
|  |  | youtube | downloads audio-only stream via pytubefix into modules/yt_tmp.wav | modules/utils/youtube_manager.py:19 | modules/whisper/base_transcription_pipeline.py:420, tests/test_config.py:39 |
|  |  | huggingface | downloads custom Faster-Whisper model repository via huggingface_hub.snapshot_download | modules/whisper/faster_whisper_inference.py:142 | modules/whisper/faster_whisper_inference.py:72, backend/routers/transcription/router.py:49 |
|  |  | huggingface | downloads official Systran/faster-whisper model when not cached locally | modules/whisper/faster_whisper_inference.py:159 | modules/whisper/faster_whisper_inference.py:72, backend/routers/transcription/router.py:49 |
|  |  | huggingface | downloads openai/whisper-* or distil-whisper/* safetensors and tokenizer files via hf_hub_download | modules/whisper/insanely_fast_whisper_inference.py:201 | modules/whisper/insanely_fast_whisper_inference.py:137 |
|  |  | huggingface | downloads Facebook NLLB-200 seq2seq model weights via transformers | modules/translation/nllb_inference.py:55 | modules/translation/translation_base.py:91 |
|  |  | huggingface | downloads Facebook NLLB-200 tokenizer files via transformers | modules/translation/nllb_inference.py:58 | modules/translation/translation_base.py:91 |
|  |  | huggingface | downloads gated pyannote/speaker-diarization-3.1 pipeline using HF auth token | modules/diarize/diarize_pipeline.py:25 | modules/diarize/diarizer.py:120 |
| GET |  | arbitrary URL (unused file_url parameter) | downloads remote audio bytes via httpx.AsyncClient when file_url is supplied (no router passes file_url) | backend/common/audio.py:29 |  |
| GET |  | github | downloads jfk.wav sample audio fixture for pytest | tests/test_config.py:54 |  |
| GET |  | github | downloads jfk.wav sample audio fixture for backend pytest | backend/tests/test_backend_config.py:41 |  |
|  |  | docker-hub | pulls debian:bookworm-slim base image for Web UI container build | Dockerfile:1 |  |
|  |  | docker-hub | pulls debian:bookworm-slim base image for backend container build | backend/Dockerfile:1 |  |
|  |  | PyPI | installs requirements.txt packages (including PyTorch CUDA wheel index and GitHub VCS packages) | Dockerfile:14 |  |
|  |  | PyPI | installs backend/requirements-backend.txt packages | backend/Dockerfile:15 |  |
|  |  | docker-hub | pushes versioned and latest Web UI and backend Docker images | .github/workflows/publish-docker.yml:89 |  |
|  |  | GitHub Container Registry | pushes versioned and latest Web UI and backend images to ghcr.io | .github/workflows/publish-ghcr.yml:91 |  |
|  |  | google.drive | mounts Google Drive at /content/drive in Google Colab | notebook/whisper-webui.ipynb:84 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/tasks | SQLite/SQLModel table tasks | backend/db/task/models.py:75, backend/db/db_instance.py:18 | entità | backend/db/task/dao.py::add_task_to_db, backend/db/task/dao.py::update_task_status_in_db, backend/db/task/dao.py::delete_task_from_db | backend/db/task/dao.py::get_task_status_from_db, backend/db/task/dao.py::get_all_tasks_status_from_db | `{"writes": ["backend/routers/transcription/router.py::transcription", "backend/routers/transcription/router.py::run_transcription", "backend/routers/transcription/router.py::create_progress_callback", "backend/routers/vad/router.py::vad", "backend/routers/vad/router.py::run_vad", "backend/routers/bgm_separation/router.py::bgm_separation", "backend/routers/bgm_separation/router.py::run_bgm_separation"], "reads": ["backend/routers/task/router.py::get_task", "backend/routers/task/router.py::get_file_task"]}` |
| files/records.db | SQLite database file at backend/records.db by default unless DB_URL overrides it | backend/db/db_instance.py:16 | filesystem | backend/db/db_instance.py::init_db | backend/db/db_instance.py::init_db |  |
| files/default_parameters.yaml | YAML file configs/default_parameters.yaml storing last-used UI defaults | modules/utils/paths.py:12, configs/default_parameters.yaml | filesystem | modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.cache_parameters, modules/translation/deepl_api.py::DeepLAPI.cache_parameters, modules/translation/translation_base.py::TranslationBase.cache_parameters, modules/uvr/music_separator.py::MusicSeparator.cache_parameters | app.py::App.__init__, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.cache_parameters, modules/translation/deepl_api.py::DeepLAPI.cache_parameters, modules/translation/translation_base.py::TranslationBase.cache_parameters, modules/uvr/music_separator.py::MusicSeparator.cache_parameters |  |
| files/translation.yaml | YAML i18n message catalogue for 14 UI locales loaded by gradio-i18n | modules/utils/paths.py:13, configs/translation.yaml | filesystem |  | app.py::App.__init__ |  |
| files/backend_config.yaml | YAML server configuration at backend/configs/config.yaml; rewritten with tiny/float32 when TEST_ENV=true | modules/utils/paths.py:20, backend/configs/config.yaml | filesystem | backend/common/config_loader.py::load_server_config | backend/common/config_loader.py::load_server_config |  |
| files/models | local model cache tree under models/ for Whisper, Faster-Whisper, Insanely-Fast-Whisper, NLLB, Diarization, and UVR | modules/utils/paths.py:4 | filesystem | modules/whisper/faster_whisper_inference.py::FasterWhisperInference.update_model, modules/whisper/whisper_Inference.py::WhisperInference.update_model, modules/whisper/insanely_fast_whisper_inference.py::InsanelyFastWhisperInference.download_model, modules/translation/nllb_inference.py::NLLBInference.update_model, modules/diarize/diarize_pipeline.py::DiarizationPipeline.__init__, modules/uvr/music_separator.py::MusicSeparator.update_model | modules/whisper/faster_whisper_inference.py::FasterWhisperInference.get_model_paths, modules/whisper/faster_whisper_inference.py::FasterWhisperInference.update_model, modules/whisper/whisper_Inference.py::WhisperInference.update_model, modules/whisper/insanely_fast_whisper_inference.py::InsanelyFastWhisperInference.get_model_paths, modules/whisper/insanely_fast_whisper_inference.py::InsanelyFastWhisperInference.update_model, modules/translation/nllb_inference.py::NLLBInference.is_model_exists, modules/translation/nllb_inference.py::NLLBInference.update_model, modules/diarize/diarizer.py::Diarizer.update_pipe, modules/uvr/music_separator.py::MusicSeparator.update_model |  |
| files/outputs | output directory tree under outputs/ for subtitles, translations, and UVR separated WAV tracks | modules/utils/paths.py:14 | filesystem | modules/utils/subtitle_manager.py::ResultWriter.__call__, modules/uvr/music_separator.py::MusicSeparator.separate | modules/utils/subtitle_manager.py::generate_file, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_file | `{"writes": ["modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_file", "modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_mic", "modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_youtube", "modules/translation/deepl_api.py::DeepLAPI.translate_deepl", "modules/translation/translation_base.py::TranslationBase.translate_file", "modules/uvr/music_separator.py::MusicSeparator.separate_files"]}` |
| files/backend_cache | TTL-managed temporary directory backend/cache for separated UVR WAV tracks and download ZIPs | modules/utils/paths.py:22 | filesystem | backend/routers/bgm_separation/router.py::run_bgm_separation, backend/common/compresser.py::compress_files, backend/common/cache_manager.py::cleanup_old_files | backend/common/compresser.py::find_file_by_hash, backend/common/cache_manager.py::cleanup_old_files |  |
| files/yt_tmp.wav | temporary WAV files modules/yt_tmp.wav and modules/yt_tmp_fixed.wav written during YouTube audio conversion and removed after transcription | modules/utils/youtube_manager.py:19 | filesystem | modules/utils/youtube_manager.py::get_ytaudio, modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_youtube | modules/whisper/base_transcription_pipeline.py::BaseTranscriptionPipeline.transcribe_youtube, tests/test_config.py::is_pytube_detected_bot |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | backend/configs/.env.example:1 | HF_TOKEN | modules/whisper/base_transcription_pipeline.py:195 | fallback Hugging Face read token for pyannote diarization when not supplied in the UI |  |
|  | backend/configs/.env.example:2, backend/db/db_instance.py:16 | DB_URL | backend/main.py:38, backend/db/db_instance.py:16 |  | sqlite:///backend/records.db |
|  | .github/workflows/ci.yml:52 | TEST_ENV | backend/common/config_loader.py:11 | when true, rewrites backend/configs/config.yaml to tiny/float32 |  |
|  | .github/workflows/ci.yml:23, .github/workflows/ci.yml:51 | DEEPL_API_KEY | tests/test_translation.py:32, tests/test_translation.py:44 | used only by pytest DeepL test; Web UI takes API key from textbox |  |
| runtime environment override written by code | modules/whisper/whisper_factory.py:58 | KMP_DUPLICATE_LIB_OK |  |  | True |
| container runtime library path | Dockerfile:32, backend/Dockerfile:34 | LD_LIBRARY_PATH |  |  |  |
| CI release secret | .github/workflows/publish-docker.yml:71 | DOCKER_USERNAME | .github/workflows/publish-docker.yml:71, .github/workflows/publish-docker.yml:81, .github/workflows/publish-docker.yml:86, .github/workflows/publish-docker.yml:87, .github/workflows/publish-docker.yml:88, .github/workflows/publish-docker.yml:89 |  |  |
| CI release secret | .github/workflows/publish-docker.yml:72 | DOCKER_PASSWORD | .github/workflows/publish-docker.yml:72 |  |  |
| CI release secret | .github/workflows/publish-ghcr.yml:74 | GITHUB_TOKEN | .github/workflows/publish-ghcr.yml:74 |  |  |
| untracked dotenv file loaded by backend | modules/utils/paths.py:21 | backend/configs/.env | backend/common/config_loader.py:22 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | shell | port | env | also_in | from_docs | configured_in | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | python, -m, pytest, -rs, tests | ci | dichiarato | .github/workflows/ci.yml:42 | python -m pytest -rs tests | Runs the Whisper-WebUI pytest suite covering Whisper, VAD, BGM separation, diarization, NLLB, and DeepL pipelines. | pytest | integration | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "git", "ffmpeg"], "declared_in": ".github/workflows/ci.yml:36"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements.txt", "pytest", "jiwer"], "declared_in": ".github/workflows/ci.yml:39"}]` | `{"env": [{"name": "DEEPL_API_KEY", "at": ".github/workflows/ci.yml:23"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:31"}, {"name": "git", "at": ".github/workflows/ci.yml:36"}, {"name": "ffmpeg", "at": ".github/workflows/ci.yml:36"}]}` | Downloads jfk.wav from GitHub and model weights from Hugging Face; BGM separation and diarization tests skip without CUDA, DeepL tests skip without DEEPL_API_KEY, and YouTube tests skip if pytubefix detects bot blocking. | not measured |  |  |  |  |  |  |  |  |
| tests | . | Web UI |  | . | timeout, 60s, ./start-webui.sh, \|\|, true | ci | dichiarato | .github/workflows/ci.yml:100 | timeout 60s ./start-webui.sh \|\| true | Smoke-tests the Unix installer and Web UI startup script for up to 60 seconds in CI. | shell | integration | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "git", "ffmpeg"], "declared_in": ".github/workflows/ci.yml:90"}, {"root": ".", "argv": ["chmod", "+x", "./Install.sh"], "declared_in": ".github/workflows/ci.yml:94"}, {"root": ".", "argv": ["./Install.sh"], "declared_in": ".github/workflows/ci.yml:95"}, {"root": ".", "argv": ["chmod", "+x", "./start-webui.sh"], "declared_in": ".github/workflows/ci.yml:99"}]` | `{"tools": [{"name": "python", "at": ".github/workflows/ci.yml:85"}, {"name": "git", "at": ".github/workflows/ci.yml:90"}, {"name": "ffmpeg", "at": ".github/workflows/ci.yml:90"}]}` |  | not measured | yes |  |  |  |  |  |  |  |
| tests | backend |  |  | . | python, -m, pytest, -rs, backend/tests | ci | dichiarato | .github/workflows/ci.yml:71 | python -m pytest -rs backend/tests | Runs the FastAPI backend pytest suite against TestClient for transcription, VAD, BGM separation, and task polling endpoints. | pytest | integration | `[{"root": ".", "argv": ["sudo", "apt-get", "update", "&&", "sudo", "apt-get", "install", "-y", "git", "ffmpeg"], "declared_in": ".github/workflows/ci.yml:65"}, {"root": ".", "argv": ["pip", "install", "-r", "backend/requirements-backend.txt", "pytest", "pytest-asyncio", "jiwer"], "declared_in": ".github/workflows/ci.yml:68"}]` | `{"env": [{"name": "TEST_ENV", "at": ".github/workflows/ci.yml:52"}, {"name": "DEEPL_API_KEY", "at": ".github/workflows/ci.yml:51"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:60"}, {"name": "git", "at": ".github/workflows/ci.yml:65"}, {"name": "ffmpeg", "at": ".github/workflows/ci.yml:65"}]}` | TEST_ENV=true causes load_server_config to rewrite backend/configs/config.yaml to tiny/float32; BGM separation test skips without CUDA. | not measured |  |  | `{"TEST_ENV": "true"}` |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, -r, requirements.txt, pytest, jiwer | ci | dichiarato | .github/workflows/ci.yml:39 | pip install -r requirements.txt pytest jiwer | Installs Web UI dependencies plus pytest and jiwer for the CI test job. |  |  |  | `{"files": [{"name": "requirements.txt", "at": ".github/workflows/ci.yml:39"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:31"}, {"name": "git", "at": ".github/workflows/ci.yml:36"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | backend |  |  | . | pip, install, -r, backend/requirements-backend.txt, pytest, pytest-asyncio, jiwer | ci | dichiarato | .github/workflows/ci.yml:68 | pip install -r backend/requirements-backend.txt pytest pytest-asyncio jiwer | Installs backend and shared Web UI dependencies plus pytest, pytest-asyncio, and jiwer for the CI backend job. |  |  |  | `{"files": [{"name": "backend/requirements-backend.txt", "at": ".github/workflows/ci.yml:68"}, {"name": "requirements.txt", "at": "backend/requirements-backend.txt:2"}], "tools": [{"name": "python", "at": ".github/workflows/ci.yml:60"}, {"name": "git", "at": ".github/workflows/ci.yml:65"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | ./Install.sh | ci | dichiarato | .github/workflows/ci.yml:95 | ./Install.sh | Creates a local venv and installs requirements.txt on Unix systems. |  |  |  | `{"files": [{"name": "requirements.txt", "at": "Install.sh:11"}], "tools": [{"name": "python", "at": "Install.sh:5"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  | Install.sh | . | pip, install, -r, requirements.txt | project | dichiarato | Install.sh:11 | pip install -r requirements.txt | Installs Python packages from requirements.txt inside the virtual environment. |  |  |  | `{"files": [{"name": "requirements.txt", "at": "Install.sh:11"}], "tools": [{"name": "python", "at": "Install.sh:5"}]}` |  | not measured |  |  |  | Install.bat:12 |  |  |  |  |
| prepares | . |  | Dockerfile | . | pip, install, -U, -r, requirements.txt | project | dichiarato | Dockerfile:14 | pip install -U -r requirements.txt | Installs upgraded Web UI Python dependencies inside the builder container venv. |  |  |  | `{"files": [{"name": "requirements.txt", "at": "Dockerfile:10"}], "tools": [{"name": "python3", "at": "Dockerfile:4"}, {"name": "git", "at": "Dockerfile:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | backend |  | backend/Dockerfile | . | pip, install, -U, -r, backend/requirements-backend.txt | project | dichiarato | backend/Dockerfile:15 | pip install -U -r backend/requirements-backend.txt | Installs upgraded backend and shared Python dependencies inside the backend builder container venv. |  |  |  | `{"files": [{"name": "backend/requirements-backend.txt", "at": "backend/Dockerfile:15"}, {"name": "requirements.txt", "at": "backend/Dockerfile:11"}], "tools": [{"name": "python3", "at": "backend/Dockerfile:4"}, {"name": "git", "at": "backend/Dockerfile:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | backend |  |  | . | pip, install, -r, backend/requirements-backend.txt | project | dichiarato | backend/README.md:18 | pip install -r backend/requirements-backend.txt | Installs FastAPI backend and shared Web UI dependencies locally from the repository root. |  |  |  | `{"files": [{"name": "backend/requirements-backend.txt", "at": "backend/README.md:18"}]}` |  | not measured |  |  |  |  | yes |  |  |  |
| builds | . |  |  | . | docker, compose, build | project | dichiarato | README.md:62 | docker compose build | Builds the whisper-webui Docker image using docker-compose.yaml. |  |  |  | `{"files": [{"name": "Dockerfile", "at": "docker-compose.yaml:4"}], "tools": [{"name": "docker", "at": "docker-compose.yaml:1"}]}` |  | not measured |  |  |  |  | yes | docker-compose.yaml:4 |  |  |
| builds | . |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM debian:bookworm-slim AS builder | Builds the Web UI container image directly from the root Dockerfile. |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | backend |  |  | . | docker, compose, -f, backend/docker-compose.yaml, build | project | dichiarato | backend/README.md:73 | docker compose -f backend/docker-compose.yaml build | Builds the whisper-webui-backend Docker image using backend/docker-compose.yaml. |  |  |  | `{"files": [{"name": "backend/Dockerfile", "at": "backend/docker-compose.yaml:4"}], "tools": [{"name": "docker", "at": "backend/docker-compose.yaml:1"}]}` |  | not measured |  |  |  |  | yes | backend/docker-compose.yaml:4 |  |  |
| builds | backend |  |  | . | docker, build, -f, backend/Dockerfile, . | convention | dichiarato | backend/Dockerfile:1 | FROM debian:bookworm-slim AS builder | Builds the backend container image directly from the repository root context. |  |  |  | `{"tools": [{"name": "docker", "at": "backend/Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| starts | . | Web UI |  | . | python, app.py, --server_port, 7860, --server_name, 0.0.0.0 | project | dichiarato | docker-compose.yaml:21 | "--server_port", "7860" | Starts the Gradio Web UI bound to 0.0.0.0:7860 as configured in docker-compose.yaml. |  |  |  | `{"env": [{"name": "LD_LIBRARY_PATH", "at": "Dockerfile:32"}], "tools": [{"name": "ffmpeg", "at": "Dockerfile:20"}]}` |  | not measured |  | 7860 |  |  |  |  | docker-compose.yaml:21 | web |
| starts | . | Web UI |  | . | docker, compose, up | project | dichiarato | README.md:68 | docker compose up | Runs the containerized Gradio Web UI publishing port 7860. |  |  |  | `{"tools": [{"name": "docker", "at": "docker-compose.yaml:1"}]}` | docker-compose.yaml reserves NVIDIA GPU devices by default; remove deploy.resources for CPU-only hosts. | not measured |  | 7860 |  |  | yes | docker-compose.yaml:2 | docker-compose.yaml:16 | web |
| starts | . | Web UI |  | . | python, app.py | project | dichiarato | Dockerfile:34 | ENTRYPOINT [ "python", "app.py" ] | Starts the Gradio Web UI with default host and port settings. |  |  |  | `{"commands": [{"name": "pip install -r requirements.txt", "at": "Install.sh:11"}], "tools": [{"name": "ffmpeg", "at": "Dockerfile:20"}]}` |  | not measured |  |  |  |  |  |  |  | web |
| starts | . | Web UI |  | . | ./start-webui.sh | ci | dichiarato | .github/workflows/ci.yml:100 | ./start-webui.sh | Activates venv and launches the Gradio Web UI on Unix systems. |  |  |  | `{"commands": [{"name": "./Install.sh", "at": ".github/workflows/ci.yml:95"}]}` |  | not measured |  |  |  |  |  |  |  | web |
| starts | . | Web UI | start-webui.sh | . | python, app.py, $@ | project | dichiarato | start-webui.sh:4 | python app.py "$@" | The line of start-webui.sh that starts app.py forwarding CLI arguments. |  |  |  | `{"commands": [{"name": "pip install -r requirements.txt", "at": "Install.sh:11"}]}` |  | not measured | yes |  |  |  |  |  |  | web |
| starts | . | Web UI | start-webui.bat | . | python, app.py, %* | project | dichiarato | start-webui.bat:4 | python app.py %* | The line of start-webui.bat that starts app.py on Windows forwarding CLI arguments. |  |  |  | `{"commands": [{"name": "pip install -r requirements.txt", "at": "Install.bat:12"}]}` |  | not measured | yes |  |  |  |  |  |  | web |
| starts | . | Web UI | user-start-webui.bat | . | start-webui.bat, %SERVER_NAME_ARG%, %SERVER_PORT_ARG%, %USERNAME_ARG%, %PASSWORD_ARG%, %SHARE_ARG%, %THEME_ARG%, %API_OPEN%, %WHISPER_TYPE_ARG%, %WHISPER_MODEL_DIR_ARG%, %FASTER_WHISPER_MODEL_DIR_ARG%, %INSANELY_FAST_WHISPER_MODEL_DIR_ARG%, %DIARIZATION_MODEL_DIR_ARG% | project | dichiarato | user-start-webui.bat:60 | start-webui.bat %SERVER_NAME_ARG% | Windows wrapper that maps edited batch variables (including optional --username and --password) to start-webui.bat arguments. |  |  |  |  | Lines 5-16 reset all variables to empty strings; line 37 reads DISABLE_FASTER_WHISPER but line 60 never forwards DISABLE_FASTER_WHISPER_ARG. | not measured | yes |  |  |  |  |  |  | web |
| starts | . | Web UI |  | . | python, app.py, --share, --colab, --allowed_path, ['/content/Whisper-WebUI/outputs'] | project | dichiarato | notebook/whisper-webui.ipynb:155 | python app.py --share --colab | Starts the Gradio Web UI inside Google Colab with public share link, Colab folder options, and output allowlist. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | web |
| starts | backend |  |  | . | uvicorn, backend.main:app, --host, 0.0.0.0, --port, 8000 | project | dichiarato | backend/Dockerfile:36 | ENTRYPOINT ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"] | Starts the FastAPI REST API backend (and Swagger UI at /docs) on port 8000 from the repository root. |  |  |  | `{"commands": [{"name": "pip install -U -r backend/requirements-backend.txt", "at": "backend/Dockerfile:15"}], "env": [{"name": "DB_URL", "at": "backend/main.py:38"}], "tools": [{"name": "ffmpeg", "at": "backend/Dockerfile:21"}]}` |  | not measured |  | 8000 |  | backend/docker-compose.yaml:23, backend/README.md:23, backend/README.md:46 |  |  | backend/Dockerfile:36 |  |
| starts | backend |  |  | . | docker, compose, -f, backend/docker-compose.yaml, up | project | dichiarato | backend/README.md:77 | docker compose -f backend/docker-compose.yaml up | Runs the containerized FastAPI REST API backend publishing port 8000. |  |  |  | `{"tools": [{"name": "docker", "at": "backend/docker-compose.yaml:1"}]}` |  | not measured |  | 8000 |  |  | yes | backend/docker-compose.yaml:2 | backend/docker-compose.yaml:18 |  |
| starts | backend |  |  | backend/nginx | nginx, -c, /path/to/Whisper-WebUI/backend/nginx/nginx.conf | project | dichiarato | backend/README.md:41 | nginx -c "/path/to/Whisper-WebUI/backend/nginx/nginx.conf" | Starts the optional Nginx reverse proxy forwarding port 80 traffic to the backend on 127.0.0.1:8000. |  |  |  | `{"files": [{"name": "backend/nginx/nginx.conf", "at": "backend/README.md:41"}], "tools": [{"name": "nginx", "at": "backend/README.md:41"}]}` |  | not measured |  | 80 |  |  | yes | backend/nginx/nginx.conf:9 | backend/nginx/nginx.conf:9 |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | port | port_in | ports | surface | before | rests_on | in_daodan | needs | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web UI | . | python, app.py, --server_port, 7860, --server_name, 0.0.0.0 | proposal | proposto | Starts the FastAPI REST API on port 8000 in one terminal and the Gradio Web UI on port 7860 beside it. | No single Compose file or script starts both the Gradio Web UI and the FastAPI REST API together; the two servers are independent and share the repository root. | yes | 7860 | docker-compose.yaml:21 | `[{"service": "whisper-webui", "port": 7860, "port_in": "docker-compose.yaml:16"}, {"service": "whisper-webui-backend", "port": 8000, "port_in": "backend/docker-compose.yaml:18"}]` | web | `[{"root": ".", "argv": ["pip", "install", "-r", "backend/requirements-backend.txt"], "declared_in": "backend/README.md:18"}, {"root": ".", "argv": ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"], "declared_in": "backend/Dockerfile:36"}]` | docker-compose.yaml:21, backend/docker-compose.yaml:23, app.py:371, backend/main.py:58 | not measured |  |  |
| debug | . | Web UI | . | python, -m, debugpy, --listen, 5678, app.py | proposal | proposto | Starts the Gradio Web UI under debugpy listening on port 5678. | No debug configuration exists in the repository; debugpy is the standard Python remote debugger attached in front of app.py. |  |  |  |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "Install.sh:11"}]` | app.py:371, Dockerfile:34 | not measured | `{"tools": [{"name": "debugpy", "at": "app.py:371"}]}` | debugpy is not listed in requirements.txt and must be installed separately. |
| debug | backend | REST API | . | python, -m, debugpy, --listen, 5678, -m, uvicorn, backend.main:app, --host, 0.0.0.0, --port, 8000 | proposal | proposto | Starts the FastAPI REST API backend under debugpy listening on port 5678. | No debug configuration exists in the repository; debugpy attaches cleanly to uvicorn without a reloader process. |  | 8000 | backend/Dockerfile:36 |  | web | `[{"root": ".", "argv": ["pip", "install", "-U", "-r", "backend/requirements-backend.txt"], "declared_in": "backend/Dockerfile:15"}]` | backend/main.py:58, backend/Dockerfile:36 | not measured | `{"tools": [{"name": "debugpy", "at": "backend/main.py:58"}]}` | debugpy is not listed in backend/requirements-backend.txt and must be installed separately. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HF_TOKEN | Hugging Face read token used as fallback when downloading pyannote/speaker-diarization-3.1 without a UI token. | yes | ., backend | starts, tests | modules/whisper/base_transcription_pipeline.py:195 | no | downloading gated pyannote speaker diarization models |  | `[{"where": "template", "at": "backend/configs/.env.example:1", "how": "literal"}, {"where": "docs", "at": "backend/README.md:11", "how": "literal"}]` |
| DB_URL | SQLAlchemy connection string for the backend task database; defaults to sqlite:///backend/records.db. | yes | backend | starts, tests | backend/db/db_instance.py:16, backend/main.py:38 | no |  | backend/db/db_instance.py:16 | `[{"where": "template", "at": "backend/configs/.env.example:2", "how": "literal"}, {"where": "docs", "at": "backend/README.md:12", "how": "literal"}]` |
| TEST_ENV | When set to true, rewrites backend/configs/config.yaml to use the tiny Whisper model and float32 compute type. | no | backend | tests | backend/common/config_loader.py:11 | no | overriding backend Whisper settings to tiny/float32 for CPU tests | backend/common/config_loader.py:11 | `[{"where": "ci", "at": ".github/workflows/ci.yml:52", "how": "literal"}]` |
| DEEPL_API_KEY | DeepL API authentication key read by tests/test_translation.py (test skipped when unset); the Web UI accepts the key in its form. | yes | . | tests | tests/test_translation.py:32, tests/test_translation.py:44 | no | running DeepL API subtitle translation tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:23", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yml:51", "how": "secret"}]` |
| LD_LIBRARY_PATH | Shared library search path pointing to the container venv's NVIDIA cuBLAS and cuDNN directories. | no | ., backend | starts | Dockerfile:32, backend/Dockerfile:34 | no | locating NVIDIA cuBLAS and cuDNN shared libraries in Docker containers |  | `[{"where": "dockerfile", "at": "Dockerfile:32", "how": "literal"}, {"where": "dockerfile", "at": "backend/Dockerfile:34", "how": "literal"}]` |
| DOCKER_USERNAME | Docker Hub account name used by publish-docker.yml to log in and push images. | yes |  | release | .github/workflows/publish-docker.yml:71, .github/workflows/publish-docker.yml:81, .github/workflows/publish-docker.yml:86, .github/workflows/publish-docker.yml:87, .github/workflows/publish-docker.yml:88, .github/workflows/publish-docker.yml:89 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-docker.yml:71", "how": "secret"}]` |
| DOCKER_PASSWORD | Docker Hub password or access token used by publish-docker.yml. | yes |  | release | .github/workflows/publish-docker.yml:72 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-docker.yml:72", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token used by publish-ghcr.yml to push images to ghcr.io. | yes |  | release | .github/workflows/publish-ghcr.yml:74 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish-ghcr.yml:74", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web UI | form | auth=(args.username, args.password) | Optional Gradio username/password login form enabled only when both --username and --password CLI flags are supplied at startup; disabled by default. | app.py:314 | app.py:314 | `{"from": "none", "env": [], "at": "app.py:341"}` | Web UI authentication |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, backend/README.md, LICENSE, .gitignore, .github/FUNDING.yml, .github/ISSUE_TEMPLATE, and .github/pull_request_template.md | documentation and repository metadata, not runtime components |
| Gradio internal HTTP/WebSocket API endpoints, /gradio_api, and --share tunnel | generated at runtime by Gradio rather than declared as explicit routes in project code |
| FastAPI auto-generated /docs, /redoc, and /openapi.json routes | served automatically by FastAPI (backend/main.py:58) without explicit route handlers |
| remote URL download branch in backend/common/audio.py:27-32 | read_audio accepts file_url and downloads via httpx, but no router exposes or passes file_url |
| commented-out DELETE /task/{identifier} and GET /task/all endpoints in backend/routers/task/router.py:96,117 | decorators are commented out so the handlers are never registered on task_router |
| model download endpoints inside third-party libraries (openai/whisper .pt CDN, UVR MDX model URLs, Silero VAD ONNX assets) | resolved inside external libraries rather than declared in this repository |
| backend/configs/.env runtime environment file | gitignored and absent from the checkout; only backend/configs/.env.example is committed |
| dead helpers (remove_input_files, format_gradio_files, pad_or_trim, mel_filters, log_mel_spectrogram) and unused DISABLE_FASTER_WHISPER flag in user-start-webui.bat:37 | never reached by any UI or API flow in the checkout |

### Of the graph

| what | class |
| --- | --- |
| FastAPI routes are declared on APIRouter objects with prefixes (/transcription, /vad, /bgm-separation, /task) separate from each route decorator | prefix_elsewhere |
| the repository has no production HTTP client for the FastAPI backend: the only callers of /transcription/, /vad/, /bgm-separation/, /task/{identifier}, and /task/file/{identifier} are pytest TestClient calls in backend/tests/ | no_caller_in_repository |
| backend/routers/task/router.py::delete_task and get_all_tasks_status (lines 103, 124) have commented-out route decorators and no callers; backend/common/audio.py::read_audio accepts file_url (line 19) with an httpx download branch that no router invokes | no_caller_in_repository |
| remove_input_files (base_transcription_pipeline.py:540, translation_base.py:158), format_gradio_files (files_manager.py:85), and pad_or_trim and log_mel_spectrogram (which calls mel_filters at line 173) in audio_loader.py:88,115,132 are unreachable from any caller in the repository | no_caller_in_repository |
| Gradio's internal HTTP/WebSocket API routes, --share tunnel, and --api_open endpoints are created dynamically by Gradio rather than declared in project code | address_in_library |
| openai/whisper .pt model URLs (whisper_Inference.py:110), UVR MDX model URLs (music_separator.py:70), and Silero VAD ONNX model loading (silero_vad.py:213) are resolved inside third-party libraries | address_in_library |
| pytest, pytest-asyncio, and jiwer are installed only in .github/workflows/ci.yml (pytest and pytest-asyncio are commented out in backend/requirements-backend.txt:12-13; jiwer is absent from both manifests), and transitive packages (fastapi, pydantic, httpx, starlette, ctranslate2, huggingface_hub, numpy, pandas, requests, rich, scipy, soundfile, yaml) are imported directly without being declared in requirements.txt | dependency_outside_manifest |
| Gradio UI event handlers, FastAPI lifespan, FastAPI BackgroundTasks, and the cache-cleanup daemon thread are dispatched by the frameworks/runtime rather than direct static calls | framework_callback |
| observing all flows requires live external services and hardware: Hugging Face access (plus gated pyannote token), YouTube access (subject to bot checks), a DeepL API key, and CUDA GPU for BGM separation and diarization tests | needs_live_service |
| backend/tests/test_backend_transcription.py, test_backend_vad.py, and test_backend_bgm_separation.py all name their pytest function test_transcription_endpoint | note |
| Gradio UI actions write back user parameters (including DeepL api_key and HF hf_token) into configs/default_parameters.yaml, and backend/common/config_loader.py rewrites backend/configs/config.yaml when TEST_ENV=true | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | no browser or Gradio UI tests cover the Web UI tabs | tests/ invokes Python inference classes directly and ci.yml:100 only smoke-starts start-webui.sh with a 60s timeout | no_ui_tests |
| . | listening port of bare python app.py, start-webui.sh, start-webui.bat, user-start-webui.bat, and Colab launch | neither app.py nor the launcher scripts set a default port; Gradio's default 7860 is declared only in docker-compose.yaml:16,21 | port_not_declared |
|  | Docker image release jobs in .github/workflows/publish-docker.yml and .github/workflows/publish-ghcr.yml, plus nginx -s stop in backend/README.md:52 | container image publication and proxy shutdown are outside the five command kinds | other_kind |
| . | DeepL API key for DeepL subtitle translation and test_deepl_api | modules/translation/deepl_api.py:192 and tests/test_translation.py:44 require a user-supplied DeepL account key | external_account_required |
| . | Hugging Face account token and accepted model terms for pyannote speaker diarization | modules/diarize/diarizer.py:113 requires an HF token after accepting TOS on pyannote/speaker-diarization-3.1 and pyannote/segmentation-3.0 | external_account_required |
|  | Docker Hub credentials for publishing images | .github/workflows/publish-docker.yml:71-72 requires DOCKER_USERNAME and DOCKER_PASSWORD secrets | external_account_required |
| . | Pinokio one-click installer/launcher and CLI argument wiki documentation | README.md:43 and user-start-webui.bat:3 point to external Pinokio recipes and the GitHub wiki | outside_repository |
| backend | runtime values in backend/configs/.env and authentication for REST API | backend/configs/.env is gitignored (only .env.example is committed) and the FastAPI app declares no authentication middleware | not_established |
| . | execution of CUDA-gated and YouTube-dependent pytest cases without GPU or bot-free YouTube access | tests/test_bgm_separation.py, tests/test_diarization.py, and backend/tests/test_backend_bgm_separation.py skip without CUDA, and tests/test_config.py skips YouTube tests on bot detection | not_established |
