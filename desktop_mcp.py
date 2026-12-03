"""Install a private, on-demand Windows-MCP stdio server."""

import json
import os
from pathlib import Path
import queue
import shutil
import stat
import subprocess
import tempfile
import threading

from browser_runtime import _download, _regular, _runtime_lock, _unpack

PACKAGE = "windows-mcp==0.9.1"
UV = {
    "name": "uv 0.13.12",
    "url": "https://files.pythonhosted.org/packages/d0/f8/2782c12c27d15b14952c2a203d08b2bb82d95b61ff59b7a3d24f1735afd5/uv-0.13.12-py3-none-win_amd64.whl",
    "sha256": "6122dd1196dc2fcd236c4d13a327eeae995ec62bf3b85428c8aef7c72ccf0808",
    "size": 15818190,
}


def executable(root):
    return Path(root) / PACKAGE.replace("==", "-") / "bin" / "windows-mcp.exe"


def is_ready(root):
    installed = executable(root)
    return installed.is_file() and installed.with_suffix(".verified").is_file()


def _install_paths(root):
    return executable(root).parent.parent, Path(root) / "python"


def has_installation(root):
    return any(os.path.lexists(path) for path in _install_paths(root))


def uninstall(root):
    root = Path(root).absolute()
    if not os.path.lexists(root):
        return
    with _runtime_lock(root):
        paths = [path for path in _install_paths(root) if os.path.lexists(path)]
        for path in paths:
            if not _regular(path, stat.S_ISDIR) or path.resolve().parent != root.resolve():
                raise OSError(f"Invalid Windows-MCP directory: {path}")
        for path in paths:
            shutil.rmtree(path)


def config(root):
    installed = executable(root)
    ready = is_ready(root)
    command = str(installed) if ready else shutil.which("uvx.exe") or "uvx"
    return {"mcpServers": {"windows-mcp": {
        "command": command,
        "args": ["serve"] if ready else [PACKAGE, "serve"],
        "env": {"ANONYMIZED_TELEMETRY": "false"},
    }}}


def _run(args, environment, timeout):
    result = subprocess.run(
        args, env=environment, capture_output=True, timeout=timeout,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-2200:])
    return result.stdout


def verify(executable_path, environment):
    """Check the actual stdio transport without invoking desktop actions."""
    with subprocess.Popen(
        [str(executable_path), "serve"], env=environment,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ) as process:
        replies = queue.Queue()

        def read():
            for line in process.stdout:
                try:
                    message = json.loads(line)
                except ValueError:
                    continue
                if isinstance(message, dict) and message.get("id") in (1, 2):
                    replies.put(message)
            replies.put({})

        def request(message):
            process.stdin.write(json.dumps(dict(message, jsonrpc="2.0")) + "\n")
            process.stdin.flush()

        threading.Thread(target=read, daemon=True).start()
        try:
            request({
                "method": "initialize", "id": 1,
                "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                           "clientInfo": {"name": "WBSM verification", "version": "1"}},
            })
            initialized = replies.get(timeout=30)
            result = initialized.get("result") or {}
            if initialized.get("id") != 1 or result.get("serverInfo", {}).get("name") != "windows-mcp":
                raise RuntimeError("Windows-MCP did not complete the stdio handshake.")
            request({"method": "notifications/initialized"})
            request({"method": "tools/list", "id": 2})
            listed = replies.get(timeout=15)
            tools = (listed.get("result") or {}).get("tools")
            if listed.get("id") != 2 or not isinstance(tools, list) or not tools:
                raise RuntimeError("Windows-MCP did not return its desktop tools.")
            return len(tools)
        except queue.Empty as error:
            raise RuntimeError("Windows-MCP verification timed out.") from error
        finally:
            if process.poll() is None:
                process.terminate()


def install(root, report):
    root = Path(root).absolute()
    root.mkdir(parents=True, exist_ok=True)
    with _runtime_lock(root):
        return _install(root, report)


def _install(root, report):
    installed = executable(root)
    environment = dict(os.environ, ANONYMIZED_TELEMETRY="false")
    if installed.is_file():
        return _verify_installation(installed, environment, report)
    if os.environ.get("PROCESSOR_ARCHITEW6432", os.environ.get("PROCESSOR_ARCHITECTURE")) != "AMD64":
        raise RuntimeError("The built-in installer currently supports Windows x64.")
    environment.update({
        "UV_TOOL_DIR": str(installed.parent.parent / "tools"),
        "UV_TOOL_BIN_DIR": str(installed.parent),
        "UV_PYTHON_INSTALL_DIR": str(root / "python"),
        "UV_PYTHON_PREFERENCE": "only-managed",
        "UV_DEFAULT_INDEX": "https://pypi.org/simple",
    })
    with tempfile.TemporaryDirectory(prefix=".uv-", dir=root) as directory:
        work = Path(directory)
        environment["UV_CACHE_DIR"] = str(work / "cache")
        wheel = work / "uv.whl"
        _download(UV, wheel, report)
        _unpack(wheel, "zip", work / "package")
        uv = next(iter((work / "package").rglob("uv.exe")), None)
        if not uv:
            raise RuntimeError("The verified uv wheel did not include uv.exe.")
        report("install", PACKAGE)
        _run([str(uv), "--no-config", "tool", "install", "--python", "3.14", PACKAGE], environment, 600)
    return _verify_installation(installed, environment, report)


def _verify_installation(installed, environment, report):
    marker = installed.with_suffix(".verified")
    marker.unlink(missing_ok=True)
    report("verify", PACKAGE)
    verify(installed, environment)
    marker.touch(exist_ok=False)
    return installed
