#!/bin/bash
# One arm of the webview benchmark (plan step T3.B.15) in Daodan's image (`indexers.typescript.IMAGE`, Ubuntu noble):
#   arm.sh <electron|tauri|wails> prepare            with the network: packages, toolchain, the project's build
#   arm.sh <electron|tauri|wails> drive <variant>    in a fresh container of the prepared image, with no network
# A variant ending in `env` sets the WebKitGTK variables a container may need; `dev...` (Wails) drives `wails dev`,
# `noname` (Wails) asks the session with an empty browser name.
# Prints `MEASURE <arm> <key> <value>`; a failed step's last log lines as `LOG <step>: ...`.
set -u
arm=$1 phase=$2 variant=${3:-plain}
export DEBIAN_FRONTEND=noninteractive HOME=/root GOTOOLCHAIN=local
export NODE_PATH=/drv/node_modules DAODAN_PLAYWRIGHT=/drv/node_modules/playwright-core
export PATH=/opt/node/bin:/opt/rust/bin:/opt/go/bin:/root/.cargo/bin:/root/go/bin:$PATH
NODE=https://nodejs.org/dist/v24.22.3/node-v24.22.3-linux-x64.tar.gz  # preparation.NODE
GO=https://go.dev/dl/go1.27.3.linux-amd64.tar.gz  # preparation.GO
RUST=https://static.rust-lang.org/dist/2026-10-15  # preparation.RUST, with rust-std to compile
RUSTV=1.99.1-x86_64-unknown-linux-gnu
PLAYWRIGHT=playwright-core@1.64.1  # dynamic.app.PLAYWRIGHT
SELENIUM=selenium-webdriver@4.52.0

m() { echo "MEASURE $arm $1 ${*:2}"; }
step() {  # step <name> <command...>: its seconds, its exit code, apt's download and disk lines; the log's tail on failure
  local name=$1; shift
  local s
  s=$(date +%s%N)
  "$@" > "/tmp/$name.log" 2>&1
  local c=$?
  m "$name.seconds" $(( ($(date +%s%N) - s) / 1000000000 ))
  m "$name.exit" $c
  grep -E "^(Need to get|After this operation)" "/tmp/$name.log" | while read -r line; do m "$name.apt" "$line"; done
  [ $c = 0 ] || tail -n 25 "/tmp/$name.log" | sed "s/^/LOG $name: /"
  return $c
}
fetch() { m "$1.bytes" "$(curl -fsSL -o "/tmp/$1" -w '%{size_download}' "$2")"; }  # fetch <name> <url>
size() { m "size.$1" "$(du -sb "$2" 2>/dev/null | cut -f1)"; }
apt_in() { local name=$1; shift; step "$name" apt-get install -y --no-install-recommends "$@"; }
node_in() { fetch node.tar.gz $NODE && mkdir -p /opt/node && tar -xzf /tmp/node.tar.gz -C /opt/node --strip-components=1; }
driver_libs() {  # the driver's own libraries, apart from the project
  mkdir -p /drv && cd /drv && step npm_driver npm install --no-audit --no-fund --loglevel=error "$@"
  size driver_node_modules /drv/node_modules
}
rust_in() {
  for c in rustc cargo rust-std; do
    fetch "$c.tar.xz" "$RUST/$c-$RUSTV.tar.xz" && tar -xJf "/tmp/$c.tar.xz" -C /tmp \
      && "/tmp/$c-$RUSTV/install.sh" --prefix=/opt/rust --disable-ldconfig > /dev/null
  done
}

prepare() {
  step apt_update apt-get update
  case $arm in
    electron)
      node_in; driver_libs $PLAYWRIGHT
      # Chromium's system libraries and Xvfb as the exploration installs them (`app.scripts`: Playwright's install-deps)
      step install_deps node /drv/node_modules/playwright-core/cli.js install-deps chromium
      cp -r /bench/fixtures/electron-greet /work && cd /work && step npm_install npm install --no-audit --no-fund
      # the package has no install script since Electron 4x: its binary comes on first use, or with its own command
      step electron_binary npx --no install-electron
      size electron_cache /root/.cache/electron
      size node_modules /work/node_modules
      ldd /work/node_modules/electron/dist/electron | grep 'not found' | sed 's/^/LOG ldd: /'
      apt_in electron_libs xvfb libgtk-3-0t64 libnss3 libgbm1 libasound2t64
      m electron.missing_libs "$(ldd /work/node_modules/electron/dist/electron | grep -c 'not found')" ;;
    tauri)
      # Tauri's prerequisites for Debian (v2.tauri.app/start/prerequisites), then WebKitGTK's WebDriver and Xvfb
      apt_in tauri_deps libwebkit2gtk-4.1-dev build-essential curl wget file libxdo-dev libssl-dev \
        libayatana-appindicator3-dev librsvg2-dev
      apt_in driver_deps webkit2gtk-driver xvfb
      rust_in; node_in; driver_libs $PLAYWRIGHT $SELENIUM
      step tauri_driver cargo install tauri-driver --locked --version 2.1.0
      size cargo_registry_driver /root/.cargo/registry/cache
      cp -r /bench/fixtures/sys-rust-tauri /work && cd /work/src-tauri
      if ! step cargo_build cargo build && grep -q "failed to open icon" /tmp/cargo_build.log; then
        # the fixture has no `icons/icon.png`, which tauri-codegen reads for the window icon on Linux
        m tauri.icon_missing 1
        mkdir -p icons && cp /bench/gen/icon.png icons/icon.png && step cargo_build_icon cargo build
      fi
      size cargo_registry /root/.cargo/registry/cache
      size target /work/src-tauri/target
      size binary /work/src-tauri/target/debug/notes-desk ;;
    tauri-pilot)
      # the arm of T3.B.16.4: the packages and crates alone, the build is `drive build-...`, under a memory limit
      apt_in tauri_deps libwebkit2gtk-4.1-dev build-essential curl wget file libxdo-dev libssl-dev \
        libayatana-appindicator3-dev librsvg2-dev
      apt_in driver_deps webkit2gtk-driver xvfb
      rust_in; node_in; driver_libs $PLAYWRIGHT $SELENIUM
      step tauri_driver cargo install tauri-driver --locked --version 2.1.0
      cp -r /bench/fixtures/sys-rust-tauri /work && cd /work && step npm_install npm install --no-audit --no-fund
      mkdir -p src-tauri/icons && cp /bench/gen/icon.png src-tauri/icons/icon.png
      cd src-tauri && step cargo_fetch cargo fetch
      m webkitgtk "$(dpkg-query -W -f '${Version}' libwebkit2gtk-4.1-0)" ;;
    tauri-react)
      # the same with a bundler and a framework: `mix-poly-firebase`, built and in its development window
      apt_in tauri_deps libwebkit2gtk-4.1-dev build-essential curl wget file libxdo-dev libssl-dev \
        libayatana-appindicator3-dev librsvg2-dev
      apt_in driver_deps webkit2gtk-driver xvfb
      rust_in; node_in; driver_libs $PLAYWRIGHT $SELENIUM
      cp -r /bench/fixtures/mix-poly-firebase /work && cd /work/react-app && step npm_install npm install --no-audit --no-fund
      (cd src-tauri && step cargo_fetch cargo fetch)
      npm exec -- tauri dev --help 2>&1 | sed 's/^/LOG dev-help: /'
      npm exec -- tauri --version | sed 's/^/LOG tauri: /' ;;
    wails)
      # what Wails v2 builds against on Linux (cgo, GTK 3, WebKitGTK 4.1 with the `webkit2_41` tag)
      apt_in wails_deps build-essential pkg-config libgtk-3-dev libwebkit2gtk-4.1-dev
      apt_in driver_deps webkit2gtk-driver xvfb
      fetch go.tar.gz $GO && tar -xzf /tmp/go.tar.gz -C /opt
      node_in; driver_libs $PLAYWRIGHT $SELENIUM
      # the browser of the `dev` variant (Daodan carries its own in, `app.BROWSER`; here Playwright fetches it)
      step chromium node /drv/node_modules/playwright-core/cli.js install --with-deps chromium-headless-shell
      size ms_playwright /root/.cache/ms-playwright
      cp -r /bench/fixtures/wails-greet /work && cd /work
      step go_mod go mod tidy
      step go_build go build -tags desktop,production,webkit2_41 -o build/bin/greet .
      step wails_cli go install github.com/wailsapp/wails/v2/cmd/wails@v2.17.1
      size go_mod_cache "$(go env GOMODCACHE)/cache/download"
      size binary /work/build/bin/greet ;;
  esac
  m prepare.cgroup_peak_bytes "$(cat /sys/fs/cgroup/memory.peak 2>/dev/null)"
}

drive() {
  case $arm:$variant in  # the official debug build without bundles, offline, under the container's memory limit
    tauri-pilot:build-*|tauri-react:build-*)
      case $arm in tauri-react) cd /work/react-app ;; *) cd /work ;; esac
      export CARGO_NET_OFFLINE=true
      case $variant in *nodebug*) export CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 ;; esac
      step "$variant" npm exec -- tauri build --debug --no-bundle -- --message-format=json-render-diagnostics
      grep -o '"executable":"[^"]*"' "/tmp/$variant.log" | sort -u | while read -r line; do m "$variant.executable" "$line"; done
      m "$variant.json_lines" "$(grep -c '^{' "/tmp/$variant.log")"
      grep -v '^{' "/tmp/$variant.log" | tail -n 6 | sed "s/^/LOG $variant: /"
      size "$variant.target" "$PWD/src-tauri/target"
      m "$variant.cgroup_peak_bytes" "$(cat /sys/fs/cgroup/memory.peak 2>/dev/null)"
      return ;;
  esac
  Xvfb :99 -screen 0 1280x800x24 -nolisten tcp > /tmp/xvfb.log 2>&1 &
  export DISPLAY=:99
  for _ in $(seq 50); do [ -e /tmp/.X11-unix/X99 ] && break; sleep 0.1; done
  case $variant in
    *env) export WEBKIT_DISABLE_DMABUF_RENDERER=1 WEBKIT_DISABLE_COMPOSITING_MODE=1 \
            WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1 ;;
  esac
  case $arm:$variant in
    electron:*) node /bench/drive.cjs electron /work ;;
    tauri:*) node /bench/drive.cjs webdriver "tauri-driver --port 4444" 4444 \
      '{"browserName":"wry","tauri:options":{"application":"/work/src-tauri/target/debug/notes-desk"}}' ;;
    tauri-pilot:who) cd /work && node /bench/who.cjs > /tmp/who.log 2>&1 & sleep 1
      export HTTP_PROXY=http://127.0.0.1:3128 HTTPS_PROXY=http://127.0.0.1:3128 http_proxy=http://127.0.0.1:3128 https_proxy=http://127.0.0.1:3128 NO_PROXY=127.0.0.1,localhost CARGO_NET_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
      cd /work && timeout 60 npm run tauri -- dev --no-watch > /tmp/dev.log 2>&1
      sort /tmp/who.log | uniq -c | sed 's/^/LOG who: /'; tail -n 5 /tmp/dev.log | sed 's/^/LOG dev: /'; echo 'RESULT {}' ;;
    tauri-react:http) node /bench/inspect.cjs /work/react-app/src-tauri/target/debug/shop-desktop http ;;
    tauri-react:dev) cd /work/react-app && export CARGO_NET_OFFLINE=true CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
      node /bench/inspect.cjs "npm run tauri -- dev --no-watch" dev ;;
    tauri-pilot:http|tauri-pilot:wrap) node /bench/inspect.cjs /work/src-tauri/target/debug/notes-desk "$variant" ;;
    tauri-pilot:*) node /bench/pilot.cjs /work/src-tauri/target/debug/notes-desk "$variant" ;;
    wails:dev*) GOPROXY=off node /bench/drive.cjs page /work "wails dev -tags webkit2_41 -noreload" 34115 ;;
    # the same session with an empty browser name (Selenium asks for a string): the driver compares the one asked with the one the app declares
    wails:noname) node /bench/drive.cjs webdriver "WebKitWebDriver --port=4445" 4445 \
      '{"browserName":"","webkitgtk:browserOptions":{"binary":"/work/build/bin/greet","args":[]}}' ;;
    wails:*) node /bench/drive.cjs webdriver "WebKitWebDriver --port=4445" 4445 \
      '{"browserName":"greet","webkitgtk:browserOptions":{"binary":"/work/build/bin/greet","args":[]}}' ;;
  esac
}

"$phase"
