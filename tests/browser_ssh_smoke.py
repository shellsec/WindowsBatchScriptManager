"""Opt-in SSH/SFTP smoke test against an installed WBSM browser runtime."""

import argparse
import base64
import hashlib
import ipaddress
import json
from pathlib import Path, PureWindowsPath
import re
import subprocess
import tempfile
from uuid import uuid4


def literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def run(arguments, **kwargs):
    return subprocess.run(arguments, check=True, capture_output=True, timeout=120, **kwargs)


def verify_host(host, port, handoff, work):
    scanned = run(["ssh-keyscan", "-T", "5", "-p", str(port), "-t", "ed25519", host]).stdout
    key = work / "known_hosts"
    rows = [row for row in scanned.splitlines() if b" ssh-ed25519 " in row]
    if len(rows) != 1:
        raise ValueError("Expected one ED25519 host key for the selected IP.")
    key.write_bytes(rows[0] + b"\n")
    fingerprint = run(["ssh-keygen", "-lf", key.name], cwd=work).stdout.split()[1].decode("ascii")
    expected = {value for line in handoff["hostKeyFingerprints"] for value in line.split()
                if value.startswith("SHA256:")}
    if fingerprint not in expected:
        raise ValueError("SSH host fingerprint differs from the WBSM handoff.")


def smoke(handoff, host, identity):
    host = str(ipaddress.IPv4Address(host))
    account = handoff["account"]
    port = int(handoff["ports"][0])
    if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", account) or not 1 <= port <= 65535:
        raise ValueError("Invalid SSH account or port in the WBSM handoff.")
    browser = handoff["browserEnvironment"]
    if browser["status"] != "ready":
        raise ValueError("The WBSM connection information must report a ready browser.")
    runtime = PureWindowsPath(browser["playwrightModule"]).parent.parent
    fixture = Path(__file__).with_name("browser_automation_smoke.cjs")
    payload = base64.b64encode(fixture.read_bytes()).decode("ascii")
    filename = f"wbsm-ssh-smoke-{uuid4().hex}.png"
    script = f"""
$ErrorActionPreference = 'Stop'
$fixture = Join-Path $env:TEMP ({literal(filename)} + '.cjs')
$image = Join-Path (Join-Path $HOME 'WBSM-Screenshots') {literal(filename)}
try {{
    [IO.File]::WriteAllBytes($fixture, [Convert]::FromBase64String({literal(payload)}))
    & {literal(browser["nodeExecutable"])} $fixture {literal(runtime)} {literal(browser["browserExecutable"])} $image
    if ($LASTEXITCODE -ne 0) {{ exit $LASTEXITCODE }}
    (Get-FileHash -LiteralPath $image -Algorithm SHA256).Hash
}} finally {{
    Remove-Item -LiteralPath $fixture -ErrorAction SilentlyContinue
}}
"""
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    with tempfile.TemporaryDirectory(prefix="wbsm-ssh-smoke-") as temporary:
        work = Path(temporary)
        verify_host(host, port, handoff, work)
        options = [
            "-o", "StrictHostKeyChecking=yes", "-o", "UserKnownHostsFile=known_hosts",
            "-o", "GlobalKnownHostsFile=known_hosts",
            "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "IdentitiesOnly=yes",
            "-i", str(identity.resolve()),
        ]
        endpoint = f"{account}@{host}"
        result = run(
            ["ssh", *options, "-p", str(port), endpoint,
             "powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            cwd=work,
        )
        expected = result.stdout.splitlines()[-1].decode("ascii").strip().lower()
        remote_file = f"WBSM-Screenshots/{filename}"
        run(
            ["sftp", *options, "-P", str(port), "-b", "-", endpoint], cwd=work,
            input=f"get {remote_file} {filename}\n".encode("ascii"),
        )
        png = (work / filename).read_bytes()
        if png[:8] != b"\x89PNG\r\n\x1a\n" or hashlib.sha256(png).hexdigest() != expected:
            raise ValueError("Downloaded PNG differs from the image produced on the remote host.")
        print(f"Verified SSH headless browser and SFTP PNG: {remote_file} ({len(png)} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path, help="JSON saved from Copy AI Connection")
    parser.add_argument("host", help="reachable IPv4 address for this WBSM host")
    parser.add_argument("identity", type=Path, help="local private-key path for an already authorized SSH key")
    args = parser.parse_args()
    try:
        smoke(json.loads(args.handoff.read_text(encoding="utf-8-sig")), args.host, args.identity)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.decode(errors="replace").strip() or f"Command failed: {error.returncode}")
