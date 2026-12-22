"""Run Node checks against an isolated, temporary loopback server."""
from pathlib import Path
import subprocess
import tempfile
import threading
from shake_bake.gui import Controller, DEMO, WorkbenchServer

with tempfile.TemporaryDirectory() as tmp:
    controller = Controller({"starter-demo": DEMO},state_directory=Path(tmp)/"state")
    try:
        with WorkbenchServer(("127.0.0.1",0),controller) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                subprocess.run(["node","tools/check_lab_ui.cjs",f"http://127.0.0.1:{server.server_port}"],check=True,timeout=60)
            finally:
                server.shutdown()
    finally:
        controller.close()
