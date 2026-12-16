"""One private Daodan MCP server per ask. No project or model credentials are needed here."""
import json
import secrets
import sys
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
    counter(server, folder / "count")
    server.run(transport="stdio")
