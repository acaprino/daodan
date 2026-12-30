"""Discover explicit Clojure CLI invocations from the official tools.deps EDN model."""
from __future__ import annotations

import posixpath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes


NAME, VERSION, RANK = "clojure", "1.12.8.1686", "model"
MANIFEST = "deps.edn"
PROJECT_FILES = {"clojure": MANIFEST}
COMMAND_NODES = True
MODEL_FACETS = ("units",)
DOWNLOAD = (f"https://github.com/clojure/brew-install/releases/download/{VERSION}/clojure-tools-{VERSION}.tar.gz",
            "0615476c9e4f36212169653b7023a9a9703133c32c98d386b187bfb0c8f8d059", "clojure-tools.tar.gz")
DIST = f"{preparation.T}/clojure"
SETUP = (f"mkdir -p {DIST}/libexec {preparation.T}/bin && "
         f"tar -xzf {preparation.IN}/{DOWNLOAD[2]} -C {DIST} --strip-components=1 && "
         f"mv {DIST}/*.jar {DIST}/libexec/ && sed 's@PREFIX@{DIST}@g' {DIST}/clojure "
         f"> {preparation.T}/bin/clojure && chmod 755 {preparation.T}/bin/clojure")

# The bundled API reads only the project EDN. The convenience `-X:deps aliases` does not report
# invocation modes and includes classpath aliases. Each output row here is one CLI option.
HEADER = "clojure-cli-aliases/1"
MODEL = f"""(require '[clojure.string :as text] '[clojure.tools.deps.edn :as deps])
(let [aliases (get-in (deps/create-edn-maps {{:root nil :user nil}}) [:project :aliases])]
  (println "{HEADER}")
  (doseq [[alias data] (sort-by (comp str key) aliases)
          :when (and (keyword? alias) (map? data))]
    (let [main (:main-opts data) target (:exec-fn data)]
      (when (and (sequential? main) (#{{"-m" "--main"}} (first main))
                 (string? (second main)) (not (text/blank? (second main))))
        (println (str "-M" alias)))
      (when (and (symbol? target) (namespace target))
        (println (str "-X" alias))))))"""
LIST = ["java", "-cp", f"{DIST}/libexec/clojure-tools-{VERSION}.jar", "clojure.main", "-e", MODEL]


def commands(context: FactContext) -> list[NativeCommand] | None:
    return [{"tool": NAME, "cwd": posixpath.dirname(file) or ".", "argv": LIST, "phase": "execute"}
            for file in sorted(context.inventory.files) if posixpath.basename(file) == MANIFEST] or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    units, listings, gaps = [], [], []
    for command, result in zip(commands, results):
        root = command["cwd"]
        path = posixpath.normpath(posixpath.join(root, MANIFEST))
        lines = (result.get("stdout") or "").splitlines()
        options = lines[1:]
        if result["returncode"] != 0 or lines[:1] != [HEADER] or any(
                not option.startswith(("-M:", "-X:")) or len(option) <= 3
                or not option.isprintable() or len(option.split()) != 1 for option in options):
            detail = quoted(result.get("stderr"))[-300:]
            gaps.append({"kind": "model_failed", "path": path,
                         "detail": detail or "Clojure CLI did not return a readable project alias model"})
            continue
        units.append({"kind": "clojure-project", "root": root, "manifest": path})
        nodes = [command_nodes.tool_node(path, path, None, option, [NAME, "-Srepro", option])
                 for option in dict.fromkeys(options)]
        listings.append({"path": path, "nodes": nodes, "partial": False})
    return {"facts": {"units": units, "command_files": listings}, "gaps": gaps}
