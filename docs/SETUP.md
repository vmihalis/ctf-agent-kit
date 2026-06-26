# Setup reference

`./setup.sh` provisions everything below into this checkout and is safe to re-run. This document
covers what it installs, how to verify, and the optional heavy pieces it deliberately does not
auto-install.

## Installed automatically by setup.sh

- Workspace dirs: `challenges/`, `scratch/`, `tools/` (all gitignored)
- Python venv `.venv`: `pwntools`, `z3-solver`, `pycryptodome`, `sympy`, `gmpy2`, `volatility3` (`vol`),
  `mcp-wireshark`, `scapy`
- Command-line tools (via Homebrew): `radare2`, `binwalk`, `exiftool`, `gdb`, `openjdk@21`, `wireshark` (`tshark`)
- Ruby gem: `zsteg`
- `r2mcp` (radare2-mcp) via `r2pm -Uci r2mcp`
- `ctf-skills` (third-party: ljagiello/ctf-skills) via the `skills` CLI, into `.agents/skills/`,
  with a `.claude/skills` symlink so Claude Code discovers them
- CyberChef MCP Docker image (only if Docker is running)
- Launchers symlinked onto PATH at `~/.local/bin/ctf-codex` and `~/.local/bin/ctf-claude`

## Verify

```bash
ctf-codex mcp list          # should show r2 + wireshark
ctf-claude -p "list your mcp tools"   # should show mcp__r2__* and mcp__wireshark__* and nothing global
python selftest/gen_artifacts.py && ctf-codex exec --skip-git-repo-check "solve challenges/dryrun"
```

Note: `claude mcp list` does NOT reflect a session's `--mcp-config`. Confirm Claude's servers with a
`-p` tool-list prompt or `/mcp` inside a session, not with `claude mcp list`.

## Good-to-know gotchas

- The Volatility 3 binary is `vol`, not `vol3`.
- `steghide` and `stegseek` are NOT in Homebrew (see the stego section below).
- The pip package is `z3-solver`; you import it as `z3`.
- Codex has no native skill discovery, so the skills are referenced explicitly from `AGENTS.md`
  (Codex auto-loads `AGENTS.md`, which tells it to read the matching `SKILL.md`).
- The CyberChef image is amd64-only; on Apple Silicon the launchers pass `--platform linux/amd64`
  so it runs under emulation.

## Optional heavy pieces (install only if you expect the category)

### Ghidra MCP (better decompiled C than r2; RE heavyweight)
The version pin is the risk - do this dry-run early, never during an event.
1. `brew install --cask ghidra` or download a Ghidra build that matches the MCP extension (needs JDK 21,
   installed by setup.sh as `openjdk@21`).
2. Download the matching `GhidraMCP` release from https://github.com/bethington/ghidra-mcp/releases and
   install it as a Ghidra extension.
3. In Ghidra: Tools > GhidraMCP > Start MCP Server (binds 127.0.0.1:8089).
4. Put the bridge at `tools/ghidra-mcp/bridge_mcp_ghidra.py` (from that repo).
5. Launch with `CTF_GHIDRA=1 ctf-codex` (or `ctf-claude`).

### Burp Suite MCP (hard web challenges)
Requires Burp Suite (commercial software; Community works for HTTP/2, WebSockets, Repeater/Intruder;
OOB/Collaborator needs Pro).
1. Install and launch Burp Suite.
2. BApp Store > install "MCP Server", enable it on 127.0.0.1:9876.
3. Put the stdio proxy jar at `tools/mcp-proxy-all.jar` (provided by the Burp MCP extension).
4. Launch with `CTF_BURP=1 ctf-codex` (or `ctf-claude`).
See https://github.com/PortSwigger/mcp-server.

### Maigret MCP (OSINT username enumeration; free, no key)
Needs Docker running + Node 18+. `mkdir -p ~/maigret-reports && npm install -g mcp-maigret`, then add a
stdio MCP entry pointing at it. Low priority for a flash event.

### Stego CLIs not in Homebrew
- `steghide`: `sudo port install steghide` (MacPorts) or build the `glorelvalle/steghide-osx` fork.
- `stegseek`: install the GitHub `.deb` (Linux) or build from source (`RickdeJager/stegseek`).
- `binwalk`, `exiftool`, `zsteg` are already installed and cover most stego triage.

## Event-day checklist

- Start Docker Desktop only if you plan to use CyberChef / a pwn container / Maigret.
- `ctf-codex mcp list` to confirm servers are live.
- Confirm the flag format from the event rules. If the platform is not CTFd, submit each flag manually.
- Do not install anything new during a timed window. Provision the day before.
