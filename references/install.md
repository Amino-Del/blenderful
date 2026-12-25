# Installing Blender and the tools

Use this when a check in [checks.md](checks.md) shows that something is missing. For V-Ray or another renderer, use [renderers.md](renderers.md). Install only what is missing, and only after a yes.

The commands come from the official pages listed at the end, read in December 2026. **None of them has been run while testing this skill.** Version numbers go out of date, so look up the current one before you name it to the user.

## Ask first

Look before you offer. The program may be there but not on PATH, or Blender may be an older version. Then put everything missing into one question (header `Install`):

> "[Blender and ffmpeg] are missing. Shall I install them?"

| Option | Description to show |
|---|---|
| Yes, install them | [Name, version, download size, source, where it goes, and whether an administrator prompt will appear] |
| Show me how | I'll give you the steps and wait. |
| Not now | I'll stop here. Your choices are saved. |

- A yes covers the items you listed. Ask again for anything else, including a different source or version.
- The user answers administrator prompts, passwords, license questions and macOS security messages. Never ask for a password in chat. If an installer shows license terms, let the user read and accept them, and don't add options that accept terms for them.
- Never turn off a security feature or get around a company rule. If one blocks the install, stop and say what blocked it.
- Use only the sources on this page. Don't take Blender or its connector from a mirror, a forum link or a package with a similar name.
- Don't remove or replace a Blender the user already has. Versions can sit side by side, and an open Blender may hold unsaved work.
- If they choose "Show me how", give the steps for their system from this page, one at a time.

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

If it isn't, don't install Homebrew just for this. Use the official disk image:

```bash
cd ~/Downloads && v=5.3.1 && u=https://download.blender.org/release/Blender5.3
curl -fLO "$u/blender-$v-macos-arm64.dmg" && curl -fLO "$u/blender-$v.sha256"
grep "macos-arm64.dmg" "blender-$v.sha256" | shasum -a 256 -c - && open "blender-$v-macos-arm64.dmg"
```

Then ask the user to drag Blender into Applications and open it once. macOS may ask them to confirm. Check it:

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

On a Mac without Homebrew, follow the macOS link on <https://ffmpeg.org/download.html>. Afterward, `ffmpeg -version` and `ffprobe -version` must both answer in a new terminal.

## 3. The Blender connector

This is Blender Lab's own MCP server. It has two halves: an add-on inside Blender, and a small server that Claude Code starts. Other projects have similar names, so check the address. Tell the user, before they agree, that it lets Claude run any Python code inside Blender.

It needs Git and uv. If they are missing, include them in the question:

```powershell
winget install --id Git.Git --exact --source winget
winget install --id astral-sh.uv --exact --source winget
```

```bash
brew install git uv
```

**The server.** Look up the newest release at <https://projects.blender.org/lab/blender_mcp/releases> and use its number in place of `v1.0.3`. If the `blender_mcp` folder already exists, look inside before doing anything to it. The second command downloads the server's own Python packages, so that its first start isn't slow.

```bash
git clone --branch v1.0.3 https://projects.blender.org/lab/blender_mcp.git "$HOME/blender_mcp"
uv --directory "$HOME/blender_mcp/mcp" sync
claude mcp add --scope user blender -- uv --directory "$HOME/blender_mcp/mcp" run blender-mcp
```

These work in PowerShell, Git Bash and zsh. `--scope user` makes the connector available in every project, and leaving it out limits it to the current one. If the `claude` command isn't available, the project's Setup page shows the same settings as a configuration file.

**The add-on.** Download the `mcp-<version>.zip` file from the same release page. The `.mcpb` file there is for another program. Then guide the user:

1. In Blender, open Edit > Preferences > Get Extensions. On a Mac, Preferences is in the Blender menu.
2. Open the small menu at the top right, choose **Install from Disk**, and pick the ZIP file.
3. Under System, turn on **Allow Online Access**. The connector refuses to start without it. It applies to other add-ons too, so leave that switch to the user.
4. Under Add-ons, find **MCP** and check that it is turned on and its server is running. It starts by itself with Blender unless Auto Start is off.

**Load it.** Claude Code finds a new connector only when it starts. Before asking for a restart, write `job.md` with every choice so far and the next step. Then tell the user: keep Blender open, restart Claude Code, open the same folder, type `/model-3d` and say "continue".

## 4. Check, then carry on

Run the program checks in [checks.md](checks.md) again. An installer that reports success isn't proof. The connector passes only when a real call returns Blender's version. Write the versions and full paths in `job.md`, then ask for the references.

| Problem | Try |
|---|---|
| "Command not found" right after installing | Open a new terminal, or restart Claude Code. The old one doesn't know the new path. Until then, use the full path |
| `winget` is missing | It comes with Microsoft's App Installer from the Microsoft Store. Or use the official download page |
| The connector is listed but doesn't answer | Is Blender open? Is Allow Online Access on? Is the server running in the add-on's settings? |
| It answers from the wrong Blender | Only one Blender can use the port, 9876 by default. Ask the user to close the other one |
| It fails at the first start | Run the `uv ... sync` line and read its message. The server needs Python 3.10 or newer |
| The checksum differs | Delete that download and get it again from the official address. If it differs twice, stop |

## Official sources

- Blender: [download](https://www.blender.org/download/), [all releases and checksums](https://download.blender.org/release/), and the manual for [Windows](https://docs.blender.org/manual/en/latest/getting_started/installing/windows.html), [macOS](https://docs.blender.org/manual/en/latest/getting_started/installing/macos.html) and [Linux](https://docs.blender.org/manual/en/latest/getting_started/installing/linux.html)
- Blender connector: [guide](https://www.blender.org/lab/mcp-server/), [setup](https://projects.blender.org/lab/blender_mcp/wiki/Setup) and [releases](https://projects.blender.org/lab/blender_mcp/releases)
- [ffmpeg](https://ffmpeg.org/download.html), [uv](https://docs.astral.sh/uv/getting-started/installation/), [Git](https://git-scm.com/downloads)
- [Claude Code: connecting MCP servers](https://code.claude.com/docs/en/mcp)
