# Installing Blender and the tools

Use this when a check in [checks.md](checks.md) shows that something is missing. For V-Ray or another renderer, use [renderers.md](renderers.md). Install only what is missing, and only after a yes.

The commands come from the official pages listed at the end, read in December 2026. **No install command here has been run while testing this skill, on Windows or on a Mac.** Only the commands that look for programs were run, on one Windows PC. Version numbers go out of date, so look up the current one before you name it to the user.

## Ask first

Look before you offer, using "What is needed" below. Then put everything missing into one question (header `Install`), in plain words:

> "[Blender and ffmpeg] are missing. Shall I install them?"

| Option | Description to show |
|---|---|
| Yes, do it for me | [What each one is for, version, download size, official source, and whether a password or pop-up will appear] |
| Show me how | I'll give you the steps and wait. |
| Not now | I'll stop here. Your choices are saved. |

- A yes covers the items you listed. Ask again for anything else, including a different source or version.
- The user answers administrator prompts, passwords, license questions and macOS security messages. Never ask for a password in chat. If an installer shows license terms, let the user read and accept them, and don't add options that accept terms for them.
- Never turn off a security feature or get around a company rule. If one blocks the install, stop and say what blocked it.
- Use only the sources on this page. Don't take Blender or its connector from a mirror, a forum link or a package with a similar name.
- Don't remove or replace a Blender the user already has. Versions can sit side by side, and an open Blender may hold unsaved work.
- **Make it easy.** After a yes, run the steps yourself. Don't hand the user commands to type unless they chose "Show me how". Before each pop-up, say what it will look like and what to click. After each program, say in one line that it works, or what went wrong and what you will do next.
- Commands you run can't type a password. If a step needs one, open the installer window and let the user finish there.
- If they choose "Show me how", give the steps for their system from this page, one at a time.

## What is needed

| Program | Needed for | How to look |
|---|---|---|
| Blender 5.1 or newer | Everything | Run it with `--version` |
| ffmpeg and ffprobe | Reading photos and videos, making videos | `ffmpeg -version`, `ffprobe -version` |
| Blender connector | Working in the open Blender | A real call, as in [checks.md](checks.md) |
| uv | Setting up and starting the connector | `uv --version` |
| Python 3.10 or newer | The connector only. uv can bring its own | `uv python find ">=3.10"` |
| Git | Optional, one way to download the connector | `git --version` |

Run each program instead of trusting where it is. On Windows, `python` can be a placeholder that only opens the Microsoft Store, and a real Python can sit in the same folder. On a Mac, `git` and `python3` can open a window offering Apple's developer tools. Check with `xcode-select -p` first: an error means they aren't installed. If the connector already answers, skip uv, Python and Git.

**On a Mac, choose the route first.** Run `command -v brew || ls /opt/homebrew/bin/brew`.

- **Homebrew is there:** use the `brew` lines below. They need no password in most cases.
- **It isn't:** Blender, uv, Python and the connector can all be installed without it. Only ffmpeg is awkward. Offer Homebrew for that, as its own item in the question. Its official installer is the `.pkg` file on <https://github.com/Homebrew/brew/releases/latest>. It needs Apple silicon and a recent macOS (15 or newer when checked). Download it, open it, and let the user click through and enter their password.

## 1. Blender

The connector needs Blender 5.1 or newer. This skill was tested with 5.3.1. The download is about 260 to 430 MB.

### Windows

Show the user what would be installed, then install it. The installer needs administrator rights, so tell the user that Windows will ask.

```powershell
winget show --id BlenderFoundation.Blender --exact --source winget
```

```powershell
winget install --id BlenderFoundation.Blender --exact --source winget
```

Check it. The folder name carries the version:

```powershell
Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" | ForEach-Object { & $_.FullName --version }
```

**Without administrator rights,** use the ZIP, which needs none. On a computer with an ARM processor, take the `windows-arm64` file instead of `windows-x64`.

```powershell
$v = "5.3.1"; $f = "blender-$v-windows-x64.zip"; $u = "https://download.blender.org/release/Blender5.3"; $d = "$env:USERPROFILE\Downloads"
Invoke-WebRequest "$u/$f" -OutFile "$d\$f"
Invoke-WebRequest "$u/blender-$v.sha256" -OutFile "$d\blender-$v.sha256"
$want = ((Select-String -Path "$d\blender-$v.sha256" -Pattern $f -SimpleMatch).Line -split "\s+")[0]
if ((Get-FileHash "$d\$f" -Algorithm SHA256).Hash -eq $want) { Expand-Archive "$d\$f" "$env:USERPROFILE\Blender" } else { "The file does not match its checksum. Do not use it." }
```

**Without winget,** the user can get Blender from the Microsoft Store or from <https://www.blender.org/download/>.

### macOS

Blender 5 runs only on Macs with Apple silicon. Check first. `1` means Apple silicon:

```bash
sysctl -n hw.optional.arm64
```

On an Intel Mac, stop. The newest Blender for it is 4.5, which is too old for the connector. Say so, and suggest another computer.

If Homebrew is already installed:

```bash
brew install --cask blender
```

Otherwise use the official disk image. This downloads it, checks it, copies Blender into Applications and closes the image. It stops if a Blender is already there:

```bash
cd ~/Downloads && v=5.3.1 && u=https://download.blender.org/release/Blender5.3
curl -fLO "$u/blender-$v-macos-arm64.dmg" && curl -fLO "$u/blender-$v.sha256"
grep "macos-arm64.dmg" "blender-$v.sha256" | shasum -a 256 -c - && [ ! -e /Applications/Blender.app ] &&
  hdiutil attach -nobrowse -mountpoint /tmp/blender_image "blender-$v-macos-arm64.dmg" &&
  cp -R /tmp/blender_image/Blender.app /Applications/ && hdiutil detach /tmp/blender_image
```

If copying is refused, open the disk image with `open` and ask the user to drag Blender into Applications. Then check it, and ask the user to open Blender once, because macOS may ask them to confirm:

```bash
/Applications/Blender.app/Contents/MacOS/Blender --version
```

### Linux

This skill hasn't been tried on Linux. The official choices are the archive from <https://www.blender.org/download/>, unpacked into the user's home folder, or `snap install blender --classic`. Packages from the distribution can be old or lack graphics card support.

## 2. ffmpeg

ffmpeg.org publishes source code and links to ready-made builds. The Windows package below is one of the builds it links to.

```powershell
winget install --id Gyan.FFmpeg --exact --source winget
```

```bash
brew install ffmpeg
```

The second line is for a Mac with Homebrew. That version has no `zscale` or `drawtext` filter. The helper scripts don't need them. If HDR video must be converted for its color, offer `brew install ffmpeg-full`. Homebrew keeps it out of PATH, so use the full path it prints. Without it, offer Homebrew as described above, or let the user follow the macOS link on <https://ffmpeg.org/download.html>. Afterward, `ffmpeg -version` and `ffprobe -version` must both answer in a new terminal.

## 3. The Blender connector

This is Blender Lab's own MCP server. It has two halves: an add-on inside Blender, and a small server that Claude Code starts. Other projects have similar names, so check the address. Tell the user, before they agree, that it lets Claude run any Python code inside Blender.

### uv and Python

Install uv first:

```powershell
winget install --id astral-sh.uv --exact --source winget
```

```bash
brew install uv
```

On a Mac without Homebrew, use uv's own installer. It needs no password. Look through the file before you run it:

```bash
curl -LsSf https://astral.sh/uv/install.sh -o /tmp/uv-install.sh && cat /tmp/uv-install.sh
sh /tmp/uv-install.sh && "$HOME/.local/bin/uv" --version
```

**Python usually needs no step of its own.** Blender has its own Python inside. For the connector, uv uses a Python it finds, and otherwise downloads one by itself. Name that in the question too, because it is a download. To do it openly, on Windows or a Mac:

```bash
uv python find ">=3.10" || uv python install 3.14
```

In Windows PowerShell, run the two halves one after the other, because it doesn't know `||`. This Python is only for uv, needs no password, and doesn't change the `python` command.

**A standalone Python** is only needed if uv can't download one, for example on a restricted network, or if the user wants it for other things. Ask for it separately.

Windows:

```powershell
winget install --id Python.Python.3.14 --exact --source winget
```

Mac with Homebrew:

```bash
brew install python@3.14
```

Mac without Homebrew, using the official installer from python.org. Look up the newest 3.14 on <https://www.python.org/downloads/macos/> and put it in place of `3.14.11`. The second line must say the package is signed by the Python Software Foundation. If it doesn't, stop.

```bash
cd ~/Downloads && v=3.14.11 && curl -fLO "https://www.python.org/ftp/python/$v/python-$v-macos11.pkg"
pkgutil --check-signature "python-$v-macos11.pkg"
open "python-$v-macos11.pkg"
```

An installer window opens. Tell the user to click Continue, read and accept the license if they agree, click Install, and enter their Mac password there. Then check it with `python3.14 --version`.

### The server

Look up the newest release at <https://projects.blender.org/lab/blender_mcp/releases> and use its number in place of `1.0.3`. If the `blender_mcp` folder already exists, look inside before doing anything to it. With Git:

```bash
git clone --branch v1.0.3 https://projects.blender.org/lab/blender_mcp.git "$HOME/blender_mcp"
```

Without Git, which saves installing it. On Windows, write `curl.exe` instead of `curl`:

```bash
curl -fL https://projects.blender.org/lab/blender_mcp/archive/v1.0.3.tar.gz -o "$HOME/blender_mcp.tar.gz"
mkdir "$HOME/blender_mcp"
tar -xzf "$HOME/blender_mcp.tar.gz" -C "$HOME/blender_mcp" --strip-components 1
```

Then set it up. The first line downloads the server's own Python packages, so that its first start isn't slow:

```bash
uv --directory "$HOME/blender_mcp/mcp" sync
claude mcp add --scope user blender -- uv --directory "$HOME/blender_mcp/mcp" run blender-mcp
```

These work in PowerShell, Git Bash and zsh. If uv was installed a moment ago, use its full path in both lines, because Claude Code may not see the new one yet. `--scope user` makes the connector available in every project, and leaving it out limits it to the current one. If the `claude` command isn't available, the project's Setup page shows the same settings as a configuration file.

### The add-on

Download `mcp-<version>.zip` from the same release page. The `.mcpb` file there is for another program. With Blender closed, install and turn on the add-on for the user:

```bash
"<blender>" --command extension install-file -r user_default -e "<folder>/mcp-1.0.3.zip"
```

In PowerShell, put `&` in front. If that fails, guide the user: in Blender, open Edit > Preferences > Get Extensions (on a Mac, Preferences is in the Blender menu), open the small menu at the top right, choose **Install from Disk**, and pick the ZIP file. Then, in the open Blender window:

1. In Preferences, under System, turn on **Allow Online Access**. The connector refuses to start without it. It applies to other add-ons too, so leave that switch to the user.
2. Under Add-ons, find **MCP** and check that it is turned on and its server is running. It starts by itself with Blender unless Auto Start is off.

**Load it.** Claude Code finds a new connector only when it starts. Before asking for a restart, write `job.md` with every choice so far and the next step. Then tell the user: keep Blender open, restart Claude Code, open the same folder, type `/model-3d` and say "continue".

## 4. Check, then carry on

Run the program checks in [checks.md](checks.md) again. An installer that reports success isn't proof. The connector passes only when a real call returns Blender's version. Write the versions and full paths in `job.md`, then ask for the references.

| Problem | Try |
|---|---|
| "Command not found" right after installing | Open a new terminal, or restart Claude Code. The old one doesn't know the new path. Until then, use the full path |
| `winget` is missing | It comes with Microsoft's App Installer from the Microsoft Store. Or use the official download page |
| The connector is listed but doesn't answer | Is Blender open? Is Allow Online Access on? Is the server running in the add-on's settings? |
| It answers from the wrong Blender | Only one Blender can use the port, 9876 by default. Ask the user to close the other one |
| It fails at the first start | Run the `uv ... sync` line and read its message. The server needs Python 3.10 or newer, see "uv and Python" |
| A Mac opens a window about developer tools | A command used Apple's placeholder for Git or Python. Close it, and use uv's Python and the download without Git |
| macOS says an app can't be opened | Let the user decide in System Settings > Privacy & Security. Don't remove the warning with a command |
| The checksum differs | Delete that download and get it again from the official address. If it differs twice, stop |

## Official sources

- Blender: [download](https://www.blender.org/download/), [all releases and checksums](https://download.blender.org/release/), and the manual for [Windows](https://docs.blender.org/manual/en/latest/getting_started/installing/windows.html), [macOS](https://docs.blender.org/manual/en/latest/getting_started/installing/macos.html) and [Linux](https://docs.blender.org/manual/en/latest/getting_started/installing/linux.html)
- Blender connector: [guide](https://www.blender.org/lab/mcp-server/), [setup](https://projects.blender.org/lab/blender_mcp/wiki/Setup) and [releases](https://projects.blender.org/lab/blender_mcp/releases)
- [ffmpeg](https://ffmpeg.org/download.html), [uv](https://docs.astral.sh/uv/getting-started/installation/) and [how it handles Python](https://docs.astral.sh/uv/guides/install-python/), [Python for Windows](https://www.python.org/downloads/windows/) and [macOS](https://www.python.org/downloads/macos/), [Homebrew](https://docs.brew.sh/Installation), [Git](https://git-scm.com/downloads)
- [Claude Code: connecting MCP servers](https://code.claude.com/docs/en/mcp)
