"""Daodan's own tiny app. Each exploration depth calls a distinct Python function in the same process."""
import json
from pathlib import Path
import sys

TOPICS = ("News", "Reports", "Offers")
CADENCES = ("Daily", "Monthly", "Weekly")


def initial():
    return "Subscription settings", list(TOPICS)


def choose_topic(topic):
    return f"{topic} frequency", list(CADENCES)


def choose_cadence(topic, cadence):
    return f"{cadence} {topic}", ["Cancel", "Save"]


def save_subscription(topic, cadence):
    return f"{cadence} {topic} saved", []


def change(label):
    events.append(label)
    if label == "Start":
        chosen.clear()
        result = initial()
    elif label in TOPICS and "topic" not in chosen:
        chosen["topic"] = label
        result = choose_topic(label)
    elif label in CADENCES and "topic" in chosen and "cadence" not in chosen:
        chosen["cadence"] = label
        result = choose_cadence(chosen["topic"], label)
    elif label == "Save" and "cadence" in chosen:
        result = save_subscription(chosen["topic"], chosen["cadence"])
    else:
        result = ("Cancelled", [])
    title, buttons = result
    Path("state.json").write_text(json.dumps({"events": events, "title": title}))
    return title, buttons


PAGE = b"""<!doctype html><form><input type="password" aria-label="Test password" required>
<button>Start</button></form>
<script>
async function select(label) {
  const response = await fetch('/' + label, {method: 'POST'});
  const [title, options] = await response.json();
  document.body.replaceChildren();
  const heading = document.createElement('h1');
  heading.textContent = title;
  document.body.append(heading);
  for (const name of options) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = name;
    button.addEventListener('click', function choose() { select(name) });
    document.body.append(button);
  }
}
document.querySelector('form').onsubmit = function start(event) {
  event.preventDefault();
  select('Start');
};
</script>"""


def web():
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(PAGE)

        def do_POST(self):
            body = json.dumps(change(self.path[1:])).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()


def window():
    import tkinter as tk

    root = tk.Tk()

    def draw(label):
        title, buttons = change(label)
        root.title(title)
        for child in root.winfo_children():
            child.destroy()
        tk.Label(root, text=title).pack()
        for name in buttons:
            tk.Button(root, text=name, command=lambda name=name: draw(name)).pack()

    draw("Start")
    root.mainloop()


if __name__ == "__main__":
    events = []
    chosen = {}
    (web if sys.argv[1] == "web" else window)()
