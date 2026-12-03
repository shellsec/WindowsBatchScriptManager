# WBSM

**WBSM** stands for **Windows Batch Script Manager**. It manages batch, Python, Node.js, PowerShell, and EXE tasks on Windows, with scheduling, queues, process supervision, and remote operation through HTTP API or MCP.

**Give Codex or Claude Code access to a Windows target.** Enable Remote Access in WBSM and copy the connection details so your AI coding agent can run PowerShell over SSH and transfer files over SFTP.

Before replacing the EXE manually, choose **Settings → Start only WBSM next time**. Maintenance mode skips task and service auto-start, startup restarts, schedules, keep-alive and task chains. Existing processes keep running. Select **Resume automation** to resume future scheduling with the saved settings.

Run `wbsm.exe -m` from CMD to enter maintenance mode for the current launch.

To migrate from v1.3.44 or earlier, exit the old app and extract `wbsm.exe` from the new ZIP into your existing configuration folder. Run `wbsm.exe -m` to inspect your task list. If you already use the extracted API script, restore the bundled MCP/API script in Settings, then restart the API. Use the in-app updater for subsequent versions.

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL%203.0-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/shellsec/wbsm)](https://github.com/shellsec/wbsm/releases/latest)

[简体中文](README.md) · [English](README.en-US.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja-JP.md) · [한국어](README.ko-KR.md) · [Deutsch](README.de-DE.md) · [Français](README.fr-FR.md) · [Español](README.es-ES.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru-RU.md)

[Download for Windows](https://github.com/shellsec/wbsm/releases) · [User guide](docs/USER_GUIDE.en-US.md) · [AI remote access](#ai-remote-access) · [API and MCP](docs/USER_GUIDE.en-US.md#remote-api-and-mcp)

## Support the project

[TOKEN2ROI (AI Top-Ups)](https://token2roi.com/) · [aiv123.com](https://aiv123.com/) · [Sponsor on Afdian](https://ifdian.net/a/shellsec) · [ofox.ai](https://ofox.io/x/aiv123)

![WBSM in English showing the task list, schedule settings, and API/MCP toolbar](docs/screenshots/en-US.jpg)

<details>
<summary>View maintenance mode</summary>

![WBSM shows Maintenance mode in its window title while keeping the task list visible](docs/screenshots/maintenance-en-US.png)

</details>

### Three ways to use WBSM in an AI workflow

1. **Operate Windows remotely.** Run Codex or Claude Code on your development machine. Enable SSH/SFTP in WBSM so the AI can run PowerShell commands, transfer files, and deploy code on Windows. The Windows account and directory permissions determine its access.
2. **Run the AI on Windows.** Run Codex or Claude Code alongside WBSM on the same Windows machine. Enable API/MCP and point the AI to the local MCP endpoint to manage WBSM tasks directly.
3. **Connect a custom agent to WBSM.** An external agent can use MCP to check task status, read logs, and start or stop configured tasks. WBSM provides the task tools. The agent framework handles decisions, approvals, and execution flow.

## When WBSM helps

Two main uses: manage ongoing script tasks on Windows, and give an AI agent SSH/SFTP access for deployment and maintenance. Use either independently.

| Your situation | How WBSM helps |
| --- | --- |
| An existing Windows machine already runs scanners, collectors, builds or other business workloads, and migrating its environment is impractical. | Manage scripts and configure remote access on the existing Windows installation. |
| Scripts are scattered across folders, with different startup commands, arguments and interpreters. | Keep task definitions together; use templates, folder import and per-task runtime settings. |
| Jobs need schedules, concurrency limits, automatic restart or a follow-up step after success/failure. | The running manager provides scheduling, queues, keep-alive and completion rules without configuring Windows Task Scheduler for each job. |
| Routine deployment and troubleshooting repeatedly require Remote Desktop sessions. | Enable OpenSSH and a dedicated account, then let Codex or Claude Code use SSH for commands and SFTP for files within that account's permissions. |
| Failures are hard to investigate across separate consoles. | Inspect recorded output, execution history and HTTP responses in the panel. File logging must be enabled for supported script types. |
| An AI client needs to operate tasks already registered in the panel. | The optional HTTP/MCP service lists tasks, checks process status and starts, stops or restarts them. |
| Restarting the manager during an update could launch startup tasks again. | The update restart skips launch-on-app-start tasks and checks saved process identities when restoring running tasks. This does not promise recovery after every system or process failure. |
| Several Windows machines each run their own workloads. | Keep task managers on each host and maintain hosts individually over SSH, using aliases to identify targets. No central multi-host dashboard is provided. |

**Runtime boundaries.** Scheduling, queue processing and keep-alive require the manager process to remain running; they do not continue merely because a script process survives. OpenSSH runs as a separate service, and disconnecting the maintenance client does not itself stop manager-owned tasks. Commands started directly over SSH have their own session and process behavior. GUI-only applications may still require an interactive desktop. A running process is not proof that its business work is healthy; application health checks and full SSH command auditing are not implied.

The standalone API Python script is optional for local task management and SSH/SFTP access. It is required for the HTTP API and task MCP service, with its own Python dependencies. See [task management](docs/TASK_MANAGEMENT.md) and [remote access](docs/WINDOWS_REMOTE_ACCESS.md).

## Enterprise use cases

For small operations and development teams maintaining existing Windows business machines: scanners, collectors, build hosts, scheduled data processing and backup scripts. Keep the existing OS and runtime environment, manage tasks locally, and use AI-assisted SSH maintenance when needed.

Task management, SSH maintenance and the optional task MCP are separate entry points. This is not a central fleet-management platform or a promise of unattended recovery. Validate permissions, update/recovery behavior and sustained operation in your own environment before production deployment.

## Quick start

1. Open [GitHub Releases](https://github.com/shellsec/wbsm/releases) and extract the Windows ZIP.
2. Run `wbsm.exe`. The desktop EXE includes its Python runtime.
3. Select **Add**, choose a script, then select **Start**. Python, Node.js, and other tasks use their configured interpreters.

When upgrading, keep your existing `WindowsBatchScriptManager_scripts.json` and other configuration files.

Starting with v1.3.7, use **Check for Updates** beside **Task tools** to check GitHub manually. After confirmation, the Windows single-file EXE downloads and verifies the ZIP, replaces itself, and restarts. The update restart skips tasks configured to launch at startup. Update the standalone API script separately when needed.

## What you can do

- Start, stop, and restart tasks in groups. View ports, logs, and execution history.
- When multiple WBSM installations run side by side, API controls match the service process to the current installation.
- API status checks also cache empty results. OpenSSH status is read directly from the Windows service manager.
- In Edit Script → Basic, enable **Restart when app starts** to restart an owned local task when WBSM opens or start it if stopped.
- Select a run in execution history and choose **Copy AI diagnostics** to copy its status, exit code, and linked log tail. Common credential patterns are masked. Review the output before sharing.
- Create tasks from templates, import a folder, or choose a Python virtual environment, Conda environment, or Node.js version.
- Set schedules, limit concurrent runs, and trigger follow-up tasks based on success or failure.
- Run HTTP tasks and inspect the status code and response body in the details pane.
- Enable SSH and SFTP on Windows, copy AI connection details, and sign in with a password or an imported SSH public key.
- Switch among ten interface languages. The first option follows the system language.

Schedules, queues, and follow-up tasks run while the desktop app is open. [Task management guide](docs/TASK_MANAGEMENT.md)

## C: drive cleanup
Starting with v1.3.9, **Clean up C: drive** removes recognized `.tmp` / `.temp` files without an age limit, thumbnail caches, supported browser and shader caches, inactive task logs, and crash dumps. Results appear in the lower log pane. Protected application/task paths and running browser caches are skipped; the Recycle Bin is kept.

**Disk cleanup preview** lists recognized cache locations on local fixed drives for the current user, rather than scanning arbitrary folders. Items are unchecked by default. Optional entries include Prefetch, individual system restore points, and disabling hibernation. Review the deletion impact before confirming. Right-click an entry to show its file/folder or copy its path; these actions are unavailable for restore points. Hibernation requires administrator permissions and also disables Fast Startup. If Windows leaves `hiberfil.sys` behind, the app reports the failure without counting the space as reclaimed; it does not forcibly delete the file.

To disable hibernation manually, right-click the hibernation item in **Disk cleanup preview** and select **Copy commands to disable hibernation**. Search for **Windows PowerShell** in Start, right-click it, select **Run as administrator**, then choose **Yes** at the prompt. In **Administrator: Windows PowerShell**, paste the three lines at the `PS>` prompt and press Enter.

```powershell
powercfg.exe /hibernate off
cmd.exe /d /c 'del /f /q /a "%SystemDrive%\hiberfil.sys"'
Get-Item -Force -LiteralPath "$env:SystemDrive\hiberfil.sys"
```

The first line disables hibernation and Fast Startup. The second tries to forcibly delete any remaining hibernation file. The third checks for the file. A path-not-found message means the file was removed.

## AI remote access

| Target OS | How to connect |
| --- | --- |
| **Windows** | Open **Remote Access → Enable** in WBSM and approve the administrator prompt. WBSM configures OpenSSH Server and a dedicated standard account. The offline build includes the installer. Select **Copy AI Connection** and share the details with Codex or Claude Code on your development machine. |
| **Linux / macOS** | Use the SSH/SFTP service already enabled on the target. The default port is **22**. No WBSM installation or platform-specific setup is needed. If the service uses a custom port, connect on that port. |

SSH and SFTP share TCP port 22 by default. In **Remote Access → Change Port**, change the port while OpenSSH is running. WBSM restarts OpenSSH, verifies the new listener, and rolls back on failure. **Copy AI Connection** includes the verified port and, when available, the password generated or changed in the current window. Treat that clipboard content as a credential. **Copy Password** prompts you to set or generate a password if none is available. The window shows the bundled OpenSSH installer version and offers official and faster download links.

Enabling Remote Access and changing the port use the same **Copy AI Connection** format. The copied JSON retains the full `aiInstructions` prompt, and changing the port updates the port and both connection commands.

Public IPv4 addresses configured on Windows network adapters appear in `publicAddresses` and the generated commands. Internet reachability depends on network configuration.

The copied JSON also includes the public egress address shown by WBSM as `outboundPublicIp` when available. Confirm the external SSH/SFTP endpoint and port separately. The AI prompt explains how to share the development machine’s `.pub` key for import into WBSM.

In **Remote Access → Grant Directory Access**, select a folder or drive root and grant the current remote account read-only or modify access. Modify includes deletion. Children can inherit the grant, while existing items with inheritance disabled may need separate permissions. **Copy AI Connection** includes the configured paths and permissions in `directories`.

The **Directory Access** window lists granted paths and permissions. Select an entry and click **Revoke Selected** to remove the permission granted by WBSM. The copied `directories` list updates after the operation.

The updater uses the SHA-256 digest from the official GitHub release API when available and falls back to the official checksum file. The downloaded package must pass SHA-256 verification before installation.

Under **Remote Access → Manage Keys**, view key comments and fingerprints, import a public key, or revoke a selected key for future logins. Existing sessions continue.

### Browser automation

Before an online or offline installation, WBSM checks the Windows edition, version, and architecture. The current runtime requires x64. Systems older than Windows 10 or Windows Server 2016 are stopped before downloading or extracting components. Playwright officially supports native Windows 11 and Windows Server 2019 or later. WBSM shows Ready only after the browser launches under the remote account. This release uses Node.js 24.15.0 and Playwright 1.65.2. WBSM tries installed Edge or Chrome first and reuses it after a successful launch check. The pinned fallback is Chrome for Testing 159.0.8154.6 (x64).

In **Remote Access**, select **Enable Browser Automation** or **Install from ZIP**. WBSM tries machine-wide Edge and Chrome first, then downloads the matching browser if needed. Packages are checked against pinned SHA-256 digests. WBSM automatically verifies a blank-page launch under the remote account using local OpenSSH and a short-lived key. It does not ask for the account password. Windows may prompt for elevation if WBSM is running without administrator privileges.

Once ready, **Copy AI Connection** includes a PowerShell screenshot example. Download the resulting PNG over SFTP from `WBSM-Screenshots` in the remote account's home folder. Named profiles are stored in `WBSM-Browser-Profiles`. Uninstalling the runtime preserves both folders. **Stop New Captures** pauses the built-in screenshot command and lets running captures finish.

AI clients on the same Windows host can use **Install Local Windows-MCP** and **Copy Configuration** for native apps and system dialogs. The optional integration uses stdio and requires an accessible interactive desktop session.

Directory Access can supplement an existing compatible Windows permission rule. Revoking restores the original rights when the rule still matches the one applied by WBSM.

Directory grants remain readable from older records. A JSON parsing error now identifies the affected record or request.

Directory Access lists saved WBSM grants and direct grants for the remote account at fixed-drive roots. External rules are labeled and can be managed in Windows Security.

Manage Keys can copy a public key alone or with AI instructions. Directory Access still shows readable drive-root rules if saved grant history is unavailable.

Use **Revoke All WBSM Grants** to remove directory grants managed by WBSM. **Revoke All Keys** removes the listed keys for new logins. Both operations require confirmation.

Copy AI Connection can include current authorized public-key fingerprints and comments for local key matching. Windows may prompt for administrator approval. Directory Access displays the account and can remove a selected external drive-root rule after confirmation.

### First-time setup

1. Open **Remote Access → Enable** on the Windows target and confirm the address and port your development machine can reach.
2. Click **Copy AI Connection** and paste the clipboard JSON into Codex or Claude Code. Invite it to verify the server fingerprint and match its local SSH key.
3. If no authorized key is usable, paste the development machine’s `.pub` into **Remote Access → Manage Keys → Import Key**. Retry with the same key. Verify SSH with `hostname`, SFTP with `pwd`, and access to the actual project directory separately.

### Day-to-day use

Send the AI the copied connection details and your task. Codex and Claude Code can reuse the same authorized key if both can access it on the development machine. Successful reads include the authorized fingerprints and comments in `authorizedKeys`. The window preview shows basic connection details. If the key list cannot be read, the basic clipboard option also omits that field.

For an internet connection, include the verified external endpoint when the generated commands use a private address. Example: “Use only the verified public SSH/SFTP endpoint `203.0.113.10:5020`; skip the private address.” Confirm the inbound endpoint separately from the detected egress address `outboundPublicIp`.

For production work, use **Remote Access → Copy Production Approval**, next to **Remove Remote Access**, and paste the instructions separately into the AI session. Read-only checks can proceed directly. Production changes require an operation plan and explicit approval. High-risk actions require an additional confirmation. The clipboard contains only the approval instructions; enforcement depends on the AI client and Windows permissions.

### Changing development machines or keys

If SSH reports `Server accepts key` but the client cannot sign, unlock the private key locally or load it into an SSH agent the client can use. If the new environment cannot use an authorized key, import its `.pub` once. Verify the replacement before revoking a retired key.

In **Directory Access → Add Grant**, add multiple folders or drive roots to the list, select one permission level, and apply the batch once. Results are reported for each path.

In the folder picker, Ctrl-select individual folders or use Shift or drag to select a range. Canceling preserves the draft in the current Remote Access window.

![Windows Remote Access window showing OpenSSH running and the Copy AI Connection button, with an example address.](docs/screenshots/remote-access-windows.png)

- **Deploy an app.** Update a Python script or EXE on your development machine, upload it with SFTP, then start it over SSH and check its health endpoint.
- **Troubleshoot or edit files.** Inspect processes, download readable logs, update scripts in writable directories, or check whether Python, Git, and Docker are available to the remote account.
- **Connect again.** Import your development machine's SSH public key on the target to sign in without typing a password. Windows account permissions determine which files and commands the agent can access.

Remote Access uses standard SSH and SFTP clients. The HTTP API and MCP below remain available for listing, starting, and stopping tasks configured in WBSM. [Windows remote access setup and verification](docs/WINDOWS_REMOTE_ACCESS.md)

## Remote API and MCP


Authenticated `GET /program/update` checks for updates. Send `POST /program/update` with no body and a custom API key to queue an update to the latest official release. The running Windows single-file desktop app checks the official release, waits for queued tasks and workflows, then installs and restarts if a newer release is available. HTTP 202 means the request is queued.
**Host Diagnostics**, beside **Ports/Processes**, collects CPU, available memory, disk space, boot time, RDP and OpenSSH service status, local TCP listeners, and task process status. Use the desktop report, authenticated `GET /host/diagnostics`, or MCP `get_host_diagnostics` with API authentication enabled. The report reflects the target host. Check client reachability and login from the development machine.

Open the API page, enter your API key in **Host Diagnostics**, and select **Refresh**. You can copy the report from the card.

**Load API Call Examples** adds an API health check and a **System Actions** group with Windows restart and shutdown entries. Loading creates templates. Select either system action individually and confirm its target before running it. These entries are skipped by batch starts, schedules, and task chains.

Use **Open API Page** after starting the local API. **Restart Running Tasks Only** confirms once in the desktop app and reports failures in the status bar. The same operation is available via HTTP `POST /restart-running` and the MCP `restart_running` tool. To use these endpoints with an older API script on disk, restore the bundled API/MCP script in Settings, then restart the API.

Run `wbsm.exe` on the server and click **Start API / MCP**. WBSM extracts its bundled `WindowsBatchScriptManager_api_server.py` beside the EXE on first use. The API server needs Python and the packages below. Choose a private API key before making the service reachable from another machine.

Use **Settings → Restore bundled MCP/API script** to back up the existing script and restore the bundled copy. API/MCP uses the restored script the next time it starts.

After installing the dependencies, select **Start API / MCP** in the **API / MCP** area of the main window. Once running, the status shows the MCP URL and **Copy MCP URL** copies it. If startup fails, check the script location and use **Check Runtime** to diagnose dependencies. You can also start it from PowerShell.

```powershell
python -m pip install fastapi "uvicorn[standard]"
python WindowsBatchScriptManager_api_server.py --host 0.0.0.0 --port 8765 --api-key "<your-key>"
```

API/MCP starts with **Access scope → Local only**, at `http://127.0.0.1:8765/mcp`. For remote access, select **Other machines**, restart the API, and copy the MCP URL. Use the `X-API-Key` header for HTTP requests. An API process left running during an upgrade needs a restart to apply the scope. [API and MCP reference](docs/USER_GUIDE.en-US.md#remote-api-and-mcp)

Starting with v1.3.13, WBSM provides read-only `get_task_logs` and `get_task_result` MCP tools. Update both the API script and manager source/EXE before using them. [Task diagnostics and limitations](docs/MCP_TASK_DIAGNOSTICS.md)

## Documentation

- [CLI and automation](docs/USER_GUIDE.en-US.md#command-line-cli)
- [Run from source on Windows, macOS, or Linux](docs/USER_GUIDE.en-US.md#how-to-run)
- [Build the Windows EXE](PYINSTALLER.md)
- [Contributing](CONTRIBUTING.md) · [AGPL-3.0 license](LICENSE) · [Notices](NOTICE)

AGPL-3.0-only applies from v1.3.13. Commercial use is permitted; distribution and modified network deployments have corresponding-source obligations. [License and dependency notices](THIRD_PARTY_NOTICES.md).
