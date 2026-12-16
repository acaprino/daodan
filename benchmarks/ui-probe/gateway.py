"""One private Daodan MCP server per ask. No project or model credentials are needed here."""
import json
import secrets
import sys
import socket
from typing import Literal
from pathlib import Path

sys.path.insert(0, "/repo")
from daodan.core.mcp_server import create_server


def counter(server, journal):
    expected = "start"
    count = 0

    @server.tool()
    def advance(ticket: str) -> dict:
        """Send 'start' first. Then call once with the latest next_ticket until done is true."""
        nonlocal expected, count
        if ticket != expected or count >= 40:
            return {"error": "Use the latest ticket exactly once."}
        count += 1
        expected = secrets.token_hex(4)
        journal.write_text(str(count))
        return {"done": True} if count == 40 else {"done": False, "next_ticket": expected, "completed": count}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    server = create_server(folder, allow_tools=set())
    if (folder / "ui").exists():
        from daodan.core import secret_mask

        @server.tool()
        def ui(op: Literal["email", "password", "click", "home", "back", "read"], ref: str = "") -> dict:
            """Use a current ref for click or to fill email/password. Home goes to /. Read refreshes controls."""
            if len(ref) > 24 or not ref.isascii():
                return {"error": "invalid ref"}
            with socket.socket(socket.AF_UNIX) as link:
                link.settimeout(25)
                link.connect(str(folder / "ui"))
                link.sendall(json.dumps({"op": op, "ref": ref}).encode() + b"\n")
                return secret_mask.tool_result(json.loads(link.makefile("rb").readline(65536)))
    else:
        counter(server, folder / "count")
    server.run(transport="stdio")
