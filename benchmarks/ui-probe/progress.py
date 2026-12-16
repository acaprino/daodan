"""Show only phase and action counts from this pilot while a model is running on Modal."""
import json
import subprocess
from collections import Counter
from datetime import datetime, timedelta, timezone

since = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
for app in json.loads(subprocess.check_output(["modal", "app", "list", "--json"], text=True)):
    app = {k.lower().replace(" ", "_"): v for k,v in app.items()}
    if app["description"] != "daodan-ui-probe" or str(app["created_at"])[:10] < since[:10]:
        continue
    if app.get("state") != "ephemeral":
        continue
    counts = Counter()
    result = subprocess.run(["modal", "app", "logs", app["app_id"], "--since", since],
                            timeout=40, capture_output=True, text=True)
    lines = result.stdout.splitlines()
    errors = [line[:220] for line in lines if any(s in line for s in ("ModuleNotFoundError", "ImportError",
              "FileNotFoundError", "ValueError:", "RuntimeError:", "TypeError:", "AttributeError:", "InvalidError:"))]
    for key in ["Traceback", "worker", "Timeout", "failed", "error", "UI ", "Starting", "Unhealthy"]:
        counts[key] = sum(key in line for line in lines)
    print("::notice title=UI diagnostics::", len(lines), str(errors[-1:]).replace("%", "%25"))
    if counts["Traceback"]:
        trace = [s[:200] for s in lines[-36:] if not any(w in s.lower() for w in ("key","token","https","secret","password"))]
        print("::notice title=UI stack::" + str(trace).replace("%", "%25")[-3400:])
    for line in lines:
        if "UI {" not in line:
            continue
        try:
            row, _ = json.JSONDecoder().raw_decode(line[line.index("UI {") + 3:])
        except ValueError:
            continue
        if row.get("kind") == "vm":
            counts[row["event"]["kind"]] += 1
        else:
            counts[row.get("arm","?") + "." + row.get("kind", "?")] += 1
    print("::notice title=UI progress::", app["created_at"], app.get("state"), result.returncode, dict(counts))
