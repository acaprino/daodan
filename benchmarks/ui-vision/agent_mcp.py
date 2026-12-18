"""Private, short-lived MCP transport for one benchmark session."""
import asyncio
import json
import secrets
import socket
from contextlib import asynccontextmanager, suppress

import uvicorn
from mcp import types
from mcp.server import Server
from mcp.server.mcpserver import Image


def application(session, path, *, scripted):
    # MCPServer.tool drops extra arguments before the call. The SDK's Server passes the
    # original mapping so the same strict schema can reject the entire gesture.
    tools = [types.Tool(name=name, description=model.__doc__, input_schema=model.model_json_schema())
             for name, model in session.commands.items()]

    async def list_tools(ctx, params):
        return types.ListToolsResult(tools=tools)

    async def call_tool(ctx, params):
        data, png = await session.call(params.name, **(params.arguments or {}))
        content = [types.TextContent(type="text", text=json.dumps(data, ensure_ascii=False))]
        if png:
            content.append(Image(data=png, format="png").to_image_content())
        return types.CallToolResult(content=content)

    server = Server("daodan", on_list_tools=list_tools, on_call_tool=call_tool)
    app = server.streamable_http_app(streamable_http_path=path + "/mcp", json_response=True, stateless_http=True)
    if scripted:
        from scripted import respond
        app.add_route(path + "/v1/chat/completions", respond, methods=["POST"])
    return app


@asynccontextmanager
async def serve(session, *, scripted):
    path = "/" + secrets.token_urlsafe(24)
    app = application(session, path, scripted=scripted)
    config = uvicorn.Config(app, log_config=None, log_level="critical", access_log=False, ws="none",
                            timeout_graceful_shutdown=3)
    server = uvicorn.Server(config)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        task = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not server.started:
                    if task.done():
                        raise RuntimeError("MCP startup failed")
                    await asyncio.sleep(.01)
            yield f"http://127.0.0.1:{sock.getsockname()[1]}{path}"
        finally:
            server.should_exit = True
            if server.started:
                await asyncio.wait_for(task, 5)
            else:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
