"""Drive the Solo Game Studio MCP server over stdio.

usage: python studio_call.py list
       python studio_call.py blender <script.py> [blend_file]
Prints the tool result JSON.
"""
import asyncio, json, os, sys
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

WT = os.environ.get("ART_REPO") or os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SHIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_shim.py")


async def main():
    params = StdioServerParameters(
        command=sys.executable, args=[SHIM], cwd=WT,
        env={**os.environ, "PYTHONPATH": WT + "/src"},
    )
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if sys.argv[1] == "list":
                tools = (await s.list_tools()).tools
                print(json.dumps(sorted(t.name for t in tools)))
                return
            args = {"script_content": open(sys.argv[2]).read()}
            if len(sys.argv) > 3:
                args["blend_file"] = sys.argv[3]
            res = await s.call_tool("run_blender_script", args)
            sc = getattr(res, "structured_content", None)
            if res.is_error or sc is None:
                print("TOOL ERROR:", [c.text for c in res.content if hasattr(c, "text")])
                return
            lines = [l for l in sc["stdout"].splitlines() if not l.startswith("Fra:")]
            print(json.dumps({k: sc[k] for k in ("exit_code", "timed_out", "exports", "stderr")}, indent=1))
            print("STDOUT (Fra: progress lines removed, last 120 lines):")
            print("\n".join(lines[-120:]))

asyncio.run(main())
