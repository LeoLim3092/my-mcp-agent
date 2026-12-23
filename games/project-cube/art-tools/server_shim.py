# Start the server unchanged, with two optional settings for art runs (see README.md).
import os
import runpy
from my_mcp_agent import config
if os.environ.get("ART_BLENDER"):
    config.BLENDER_EXECUTABLE = os.environ["ART_BLENDER"]
if os.environ.get("ART_MAX_FILES"):
    config.SNAPSHOT_MAX_FILES = int(os.environ["ART_MAX_FILES"])
    config.SNAPSHOT_MAX_BYTES = 600_000_000
runpy.run_module("my_mcp_agent.server", run_name="__main__")
