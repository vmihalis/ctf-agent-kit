# MetaCTF June Flash CTF (2026-06-25) - Agent Tooling Recommendation

## Executive summary

For a 2-hour jeopardy event driven by Claude Code (Opus 4.8), Codex CLI (GPT-5.5), and opencode, the winning move is NOT a heavyweight standalone solver framework. It is a thin layer that plugs into the agents you already run: one knowledge/skill pack plus a handful of category-specific MCP servers, all pre-installed and smoke-tested before Thursday.

The single highest-leverage pick is **ctf-skills (ljagiello)** - a native Agent Skills pack that installs into all three agents with one `npx skills add` command and injects deep, category-spanning CTF technique knowledge plus a `/solve-challenge` orchestrator. It is the only verified item that covers every likely category and is genuinely cross-agent. Everything else is a targeted accelerator for one category.

Layer onto that: **ghidra-mcp (bethington)** or **radare2-mcp** for reverse engineering (radare2 is the lighter, faster-to-stand-up choice; Ghidra-MCP gives better decompilation if you pre-stage the version-pinned install), **mcp-wireshark** for pcap forensics, **CyberChef-MCP** for crypto/encoding (via its working GHCR Docker image), and optionally **Burp Suite MCP (PortSwigger)** as a power-tool for gnarly web challenges. For crypto-math, skip the dedicated MCP and just let the agent `pip install z3-solver` and script directly - it is faster than any solver-MCP's incremental interface.

Hard rule for a 2-hour event: every container build, decompiler install, and MCP registration must be done on 2026-06-24, never during the window. Anything that needs a multi-GB Docker build or a paid license you do not already own is out of scope.

## Comparison table

| Tool | What it is for | Integration | Maintained? | Stars | Flash-CTF fit | Verdict |
|---|---|---|---|---|---|---|
| ctf-skills (ljagiello) | Cross-category CTF technique pack + orchestrator | Agent Skills, all 3 agents via `npx skills add` | Quiet since 2026-05-01, not abandoned | 2,440 | Excellent (the one universal pick) | **TOP PICK** |
| radare2-mcp (official) | Reverse engineering + static pwn triage | Native MCP, all 3 (Codex first-class plugin) | First-tier, last commit 2026-06-03 | 253 | Strong (lightest RE stand-up) | **TOP PICK** |
| ghidra-mcp (bethington) | Reverse engineering (best decompilation) | Native MCP, all 3 (stdio) | Top-tier, last commit 2026-06-18 | 2,512 | Strong if pre-staged (version-pin risk) | **KEEP** |
| ida-pro-mcp (mrexodia) | Reverse engineering (best, if you own IDA) | Native MCP + Claude plugin, all 3 | Best-in-class, last commit 2026-06-06 | 9,476 | Strong only if you already own IDA Pro | KEEP (license-gated) |
| ReVa (cyberkaida) | RE/pwn with bundled CTF skills | Native MCP + Claude Code skills | Very active, last commit 2026-06-16 | 753 | Strong (Ghidra+JDK21 pre-stage) | KEEP |
| mcp-wireshark | Network/pcap forensics | Native MCP, all 3 (pip + tshark) | Active, v0.4.0 2026-05-26 | 42 | Good for the pcap slice; ~5min setup | **TOP PICK (forensics)** |
| CyberChef-MCP (doublegate) | Crypto/encoding/forensics (Magic auto-detect) | Native MCP, all 3 (GHCR Docker); ALL 463+ tools, NOT filterable | Human dev stalled Feb 2026, bot-synced | 9 | Moderate, pre-stage via GHCR image | KEEP-WITH-CAVEAT (downgraded) |
| Burp Suite MCP (PortSwigger) | Web exploitation (HTTP/2, WebSocket; OOB Pro-only) | Native MCP (SSE+stdio proxy), all 3 | Official, active, last commit 2026-06-12 | 925 | Situational web power-tool | KEEP-WITH-CAVEAT |
| pwno-mcp | Binary exploitation (stateful GDB+pwndbg) | Native MCP, all 3 (Docker, needs run step + SYS_PTRACE) | Dormant ~14 weeks, non-OSS license | 270 | Specialist; amd64-on-ARM emulation | KEEP-WITH-CAVEAT |
| mcp-solver (szeider) | Z3/SMT/SAT constraint solving | Native MCP, all 3 | Frozen since 2025-09 | 170 | Low - agent scripts Z3 faster itself | KEEP-WITH-CAVEAT |
| volatility-mcp (Gaffx) | Memory-dump forensics | Native MCP + separate FastAPI backend | Stale ~14 months | 49 | Low - `vol` via Bash covers more | KEEP-WITH-CAVEAT |
| Claude-OSINT (elementalsouls) | OSINT/recon playbook | Claude Code skill ONLY (not cross-agent) | Active but cooling | 1,753 | Weak-to-moderate, Claude-only | KEEP-WITH-CAVEAT |
| communitytools (Transilience) | Web/crypto/rev/forensics skill suite | Claude Code only (clone + `cd projects/ctf`) | Active, last commit 2026-06-09 | 357 | Strong web/crypto for Claude driver | KEEP-WITH-CAVEAT |
| mcp-shodan (w0h1v) | OSINT host/CVE recon | Native MCP, all 3 (needs API key) | Quiet since 2026-03-31 | 138 | Low/situational for jeopardy | KEEP-WITH-CAVEAT |
| awesome-osint-mcp-servers | OSINT MCP discovery catalog | Catalog only (points to mcp-maigret etc.) | Active, last commit 2026-06-15 | 255 | Pre-event bookmark, not a tool | KEEP-WITH-CAVEAT |
| ST3GG (stegg) | Steganography triage | CLI + Claude Code skill (MCP is vaporware) | Bursty single-maintainer | 1,586 | Moderate supplementary stego helper | KEEP-WITH-CAVEAT |
| FuzzingLabs/mcp-security-hub | 38 Dockerized security tool MCPs | Native MCP per tool (Docker, all 3) | Dormant since 2026-04-08 | 578 | Medium if cherry-picked + pre-built | KEEP-WITH-CAVEAT |
| HexStrike AI | Offensive pentest framework (150+ tools) | Native MCP but heavyweight | OSS frozen Sept 2025 | 9,727 | Poor (wrong shape, macOS gaps) | SKIP for this event |
| ctf-agent (Veria Labs) | Autonomous multi-model CTF solver | Standalone framework (NOT a plugin) | Frozen since 2026-03-29 | 576 | Poor (CTFd-coupled, replaces agent) | SKIP for this event |
| CAI (Alias Robotics) | Standalone agentic security CLI | MCP client, NOT a server/plugin | Active source, frozen PyPI | 9,161 | Poor (rival agent, not a plugin) | SKIP for this event |
| agentic-malware-analysis | Malware RE Docker env | Wires up Binary Ninja/Ghidra MCP | One-shot, untouched ~3mo | 222 | Poor (heavy, malware-shaped) | SKIP (mine the wiring) |
| foxibu/CTF-Solver | Kali toolchain over MCP | Native MCP + Flask Kali backend | Stale fork (upstream alive) | 36 | Conditional, multi-GB Kali build | SKIP (use upstream) |
| WireMCP (0xKoda) | Network/pcap forensics | Native MCP, all 3 | Dormant ~14mo, open RCE issue | 509 | Narrow; mcp-wireshark is better | SKIP (prefer mcp-wireshark) |

## Per-category guidance

**Binary exploitation (pwn).** The hardest category for LLMs because it needs live, stateful debugging. Best agent-pluggable option is **pwno-mcp** (keeps a GDB+pwndbg session alive across tool calls), but it is dormant, non-OSS, and runs an amd64 Docker container that emulates on Apple Silicon - only worth it if you pre-stage and expect a meaty pwn binary. Note: you must `docker run` the container (with `--cap-add=SYS_PTRACE --cap-add=SYS_ADMIN` and unconfined seccomp/apparmor) before the MCP-add will connect to anything - a bare `docker pull` starts no server. For most flash-tier pwn, let the agent `pip install pwntools` and drive `gdb`/`pwndbg` via Bash, augmented by ctf-skills' `ctf-pwn` technique pack and radare2-mcp for static gadget/ROP triage. Do not rely on a single tool here.

**Reverse engineering.** Strongest category for agent tooling. Pick ONE primary RE MCP: **radare2-mcp** (lightest to stand up: `brew install radare2` + `r2pm -Uci r2mcp`, Codex gets a first-class plugin via `make codex-plugin-install`) or **ghidra-mcp (bethington)** (better decompilation but needs Ghidra 12.1.2 exactly + JDK 21, ~400MB, version-pin is the big risk). If you already own IDA Pro, **ida-pro-mcp** is best-in-class. **ReVa** is a great alternative that bundles `ctf-rev` skills. Add r2ghidra ahead of time for readable C.

**Web exploitation.** For most flash web challenges the agent solving with `curl`/`python` directly is as fast as anything. Keep **Burp Suite MCP (PortSwigger, official)** loaded as the power-tool for the one or two gnarly challenges (HTTP/2, WebSockets). Burp Community is free and covers the core tools including Repeater/Intruder-style flows; only Active Scanner and Burp Collaborator (blind/OOB callbacks) are Pro-gated, so OOB testing specifically needs a Pro license. communitytools' web skills are strong if you drive Claude Code.

**Cryptography.** Do NOT stand up a dedicated crypto MCP. The agent's own sandbox plus `pip install z3-solver pycryptodome sympy` beats mcp-solver's incremental interface and avoids setup cost (verified live: z3-solver 4.16, pycryptodome 3.23, sympy 1.14, gmpy2 2.3 all install and run clean). Where a CyberChef-style tool helps is encoding/Magic auto-detect: load **CyberChef-MCP** via its working GHCR image and call its `cyberchef_bake` tool. Note you cannot expose only that one tool - the server auto-registers all 463+ operations and is not filterable server-side, so budget for a large tool surface (or allowlist at the MCP-client layer). Lean on ctf-skills' `ctf-crypto` pack for technique recall (RSA/lattice/LFSR/padding-oracle).

**Forensics.** Network/pcap is the most common forensics type - install **mcp-wireshark** (pip + `brew install --cask wireshark`, ~5 min, runs `check_installation` to confirm tshark). For memory dumps, skip volatility-mcp (stale, 3 tools, two-process) and just `pipx install volatility3` so the agent can run full plugins via Bash - the CLI binary is `vol` (there is no `vol3` binary), e.g. `vol -f dump.raw windows.pslist`. For stego, the canonical CLI toolkit (`zsteg`, `steghide`, `stegseek`, `binwalk`, `exiftool`) is the backbone - but note `steghide` and `stegseek` are NOT in Homebrew (steghide via MacPorts/apt, stegseek via its GitHub .deb or source); **ST3GG**'s `stegg-cli` + Claude Code skill is a useful first-pass triage add-on but does not wrap those tools.

**OSINT/recon.** Lowest expected hit-rate in a broad flash event (usually 1-2 challenges, often image-geolocation/EXIF/social which none of these tools cover well). The genuinely useful, free, no-API-key pick is **Maigret MCP** (BurtTheCoder/mcp-maigret, found via the awesome-osint-mcp-servers catalog) for username enumeration - but note it runs maigret via **Docker** (Docker is a hard prereq) and installs as a global npm binary, NOT via pip. **Claude-OSINT** is a fine Claude-only preinstall but is enterprise-recon shaped. **mcp-shodan** only pays off if a challenge points at a real public host - provision the key beforehand only if you want cheap insurance.

**Misc/programming.** No dedicated tool needed - the coding agents already excel here. ctf-skills' `ctf-misc` covers pyjails, esolangs, and sandbox escapes, and its `solve-challenge` orchestrator can auto-detect a CTFd instance for flag submission (note: MetaCTF runs its own platform, not CTFd, so submit flags manually).

## Verification notes

Every TOP PICK and recommended-stack item was re-checked against primary sources (GitHub API, package registries, project READMEs); several were tested live.

Confirmed clean, no correction:
- **ctf-skills (ljagiello)** - repo, the `npx skills add ... -a claude-code -a codex -a opencode` command, the underlying vercel-labs `skills` CLI flags, and the `/solve-challenge` orchestrator all verified. (Clarification: these are Agent Skills, not an MCP server.)
- **agent + z3/pycryptodome/sympy via Bash** - the exact `pip install z3-solver pycryptodome sympy gmpy2` was run in a clean venv and all four installed and executed real work. (Reminder: use `z3-solver`, not the unofficial `z3` package; pycryptodome imports as `Crypto` so use a clean env free of legacy `pycrypto`.)

Verified with corrections applied below:
- **radare2-mcp** - install chain and Codex `make codex-plugin-install` confirmed. The `claude mcp add radare2 -- r2pm -r r2mcp` line is a correct derived translation (upstream shows only the JSON form). The verify step changed: `r2mcp -t` is undocumented upstream - use `r2pm -l | grep r2mcp` to confirm install instead.
- **ghidra-mcp (bethington)** - release v5.14.0, the GhidraMCP-5.14.0.zip asset, Ghidra 12.1.2 + JDK 21 pin, and requirements.txt all confirmed. Corrected: upstream's preferred prereq install is `python -m tools.setup ensure-prereqs --ghidra-path <PATH>` (pip install -r is the manual fallback), and the documented MCP registration uses `uv run --script bridge_mcp_ghidra.py`, not bare `python`.
- **pwno-mcp** - repo and amd64-only GHCR image confirmed. Corrected: `docker pull` does not start a server, so you must `docker run` the container first (with `--cap-add=SYS_PTRACE --cap-add=SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined`); it is not `--privileged`.
- **Burp Suite MCP (PortSwigger)** - official repo, BApp "MCP Server" v1.3.0, and 127.0.0.1:9876 default confirmed. Corrected: the `/sse` suffix is conditional (match the extension's MCP tab; retry without it), Claude Code's SSE transport is deprecated in favor of `--transport http`, and OOB/Collaborator is Pro-only (HTTP/2 and WebSockets work on Community).
- **mcp-wireshark** - PyPI package, the pip + `claude mcp add` commands, and the `check_installation` tool all confirmed verbatim. Corrected: on macOS use `brew install --cask wireshark` (the cask, not a plain formula). The Codex/opencode entries are generic stdio-MCP extrapolations, not project-documented.

Downgraded or fixed because a claim did not hold:
- **CyberChef-MCP (doublegate)** - install verified (GHCR `_v1` image + stdio is correct, and Docker Hub / npm paths genuinely do not exist), but the integration claim "expose only the cyberchef_bake tool" is FALSE - the server auto-registers all 463+ tools with no server-side filter. Downgraded to KEEP-WITH-CAVEAT and the role/install were corrected accordingly.
- **volatility3** - install command was wrong: there is no `vol3` binary; the console script is `vol`. Corrected to `vol -f dump.raw windows.pslist` throughout. Package, repo, and the "shell the CLI directly" pattern are otherwise correct.
- **stego CLIs + ST3GG** - install was partly wrong: `steghide` is not in Homebrew (use MacPorts/apt) and `stegseek` is neither a gem nor in Homebrew (use its .deb or source). Confirmed-correct: `brew install binwalk exiftool`, `gem install zsteg`, `pip install stegg`, and the ST3GG `stegg-cli` Claude Code skill (the MCP route is indeed not shipped - avoid it). Caveat: after pip-install, the skill's `python3 stegg_cli.py` call should be the `stegg-cli` console command.
- **Maigret MCP** - install was materially wrong: it does NOT use `pip install maigret` and is not run via `npx`. The canonical server (BurtTheCoder/mcp-maigret, the one the awesome-osint catalog links to) requires **Docker** as a hard prereq and installs via `npm install -g mcp-maigret` with a `MAIGRET_REPORTS_DIR` env var. Corrected in the stack and checklist; the free / no-API-key and username-enumeration claims hold.

---

## Recommended stack (install + smoke-test on 2026-06-24)

### Universal (all categories) - ctf-skills (ljagiello)
- **Role:** Cross-agent CTF technique pack + /solve-challenge orchestrator; the backbone that makes every category solve better
- **Install:** npx skills add ljagiello/ctf-skills -a claude-code -a codex -a opencode (then describe the challenge or run /solve-challenge). VERIFIED accurate.

### Reverse engineering - radare2-mcp (radareorg, official)
- **Role:** Primary RE + static pwn/ROP triage MCP for all three agents; lightest stand-up
- **Install:** brew install radare2 && r2pm -U && r2pm -Uci r2mcp ; then `claude mcp add radare2 -- r2pm -r r2mcp` (Codex: make codex-plugin-install). Optional: r2pm -ci r2ghidra. VERIFY with `r2pm -l | grep r2mcp` (not the undocumented `r2mcp -t`).

### Reverse engineering (heavier, better decompilation) - ghidra-mcp (bethington)
- **Role:** Secondary RE MCP for superior decompiled C when radare2's pdc is not enough
- **Install:** brew install openjdk@21 ; install Ghidra 12.1.2 EXACTLY ; install the GhidraMCP-5.14.0.zip extension (Tools > GhidraMCP > Start MCP Server, 127.0.0.1:8089) ; prereqs via upstream's `python -m tools.setup ensure-prereqs --ghidra-path <PATH>` (or manual `pip install -r requirements.txt`) ; register the bridge with `uv run --script /path/to/bridge_mcp_ghidra.py`. Dry-run on a sample binary before the event.

### Binary exploitation (pwn) - agent + pwntools/gdb via Bash (primary); pwno-mcp (optional)
- **Role:** Default: let the agent script pwntools and drive gdb/pwndbg in Bash; add pwno-mcp only if you want a live, stateful GDB session and expect a meaty pwn binary
- **Install:** pip install pwntools && brew install gdb (pre-stage; real pwn debugging runs inside the Linux container). For pwno-mcp (optional, pre-stage only): docker pull ghcr.io/pwno-io/pwno-mcp:latest THEN start it (a pull alone runs no server): docker run --rm -p 5500:5500 --cap-add=SYS_PTRACE --cap-add=SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined -v "$PWD/workspace:/workspace" ghcr.io/pwno-io/pwno-mcp:latest ; then `claude mcp add --transport http pwno-mcp http://127.0.0.1:5500/mcp`. Image is amd64-only (emulates on Apple Silicon); it needs SYS_PTRACE/SYS_ADMIN, NOT --privileged.

### Web exploitation - Burp Suite MCP Server (PortSwigger, official)
- **Role:** Power-tool MCP for hard web challenges (HTTP/2, WebSockets); the agent uses curl/python for easy ones; OOB/Collaborator needs Burp Pro
- **Install:** Install + launch Burp Suite (Community is free) ; BApp Store > install 'MCP Server' (v1.3.0) > enable on 127.0.0.1:9876 ; `claude mcp add --transport sse burp http://127.0.0.1:9876/sse` (the /sse path is conditional - match the extension's MCP tab, retry without it if it fails; SSE is deprecated, prefer --transport http where supported). Codex/opencode: run the bundled mcp-proxy-all.jar (java -jar mcp-proxy-all.jar --sse-url http://127.0.0.1:9876). Smoke-test before event.

### Cryptography - agent + z3/pycryptodome/sympy via Bash (primary)
- **Role:** Direct scripting beats any solver-MCP's incremental interface; fastest path for RSA/SMT/constraint crypto
- **Install:** pip install z3-solver pycryptodome sympy gmpy2 (pre-stage; VERIFIED to install + run clean - z3-solver 4.16, pycryptodome 3.23, sympy 1.14, gmpy2 2.3). Use `z3-solver` not `z3`; use a clean env (pycryptodome imports as Crypto). No MCP needed; lean on ctf-skills' ctf-crypto pack for technique recall.

### Crypto/encoding convenience - CyberChef-MCP (doublegate)
- **Role:** Magic auto-detect for nested encodings/ciphers via the cyberchef_bake tool. NOTE: the server exposes ALL 463+ tools and cannot be filtered to one tool server-side - budget for a large tool surface or allowlist at the MCP-client layer
- **Install:** docker pull ghcr.io/doublegate/cyberchef-mcp_v1:latest (the `_v1` suffix is correct; GHCR is the only working registry - Docker Hub and npm packages do not exist) ; register `docker run -i --rm ghcr.io/doublegate/cyberchef-mcp_v1:latest` as the stdio MCP command. stdio is the project default; HTTP is the newer, less-mature path.

### Forensics (network/pcap) - mcp-wireshark
- **Role:** Lets the agent drive tshark autonomously on a provided .pcap; the most common forensics type
- **Install:** brew install --cask wireshark && pip install mcp-wireshark ; `claude mcp add --transport stdio --scope user mcp-wireshark -- mcp-wireshark` (Codex/opencode: generic stdio-MCP entry, not project-documented). VERIFY: ask the agent to run check_installation and confirm it reports a tshark version.

### Forensics (memory) - agent + volatility3 via Bash
- **Role:** Full plugin coverage (malfind/dlllist/filescan/etc.) the way volatility-mcp's 3 tools cannot match
- **Install:** pipx install volatility3 (pre-stage; ensure ~/.local/bin is on PATH). The CLI binary is `vol`, NOT `vol3` - the agent shells `vol -f dump.raw windows.pslist` directly. For full symbol/plugin features: pip install 'volatility3[full]'. No MCP.

### Forensics (steganography) - canonical stego CLIs + ST3GG stegg-cli skill
- **Role:** CLI toolkit is the backbone; ST3GG adds a fast first-pass analyze/detect triage skill for Claude Code
- **Install:** brew install binwalk exiftool && gem install zsteg && pip install stegg ; copy ST3GG skills/stegg-cli/SKILL.md into ~/.claude/skills/. steghide is NOT in Homebrew - install via MacPorts (`sudo port install steghide`) or apt; stegseek is NOT a gem/brew - use its GitHub .deb or build from source. AVOID ST3GG's MCP route (not shipped). After pip-install, edit the skill to call `stegg-cli` instead of `python3 stegg_cli.py`, or run it from the repo checkout.

### OSINT/recon - Maigret MCP (BurtTheCoder/mcp-maigret; free, no API key)
- **Role:** Username enumeration across social networks - the single most common OSINT-CTF task; the one free pick worth pre-installing
- **Install:** PREREQS: Docker (running) AND Node 18+ - Docker is a HARD dependency (maigret runs in a container); pip is NOT used. mkdir -p ~/maigret-reports ; npm install -g mcp-maigret (bin: mcp-maigret) ; register stdio entry {"command":"mcp-maigret","env":{"MAIGRET_REPORTS_DIR":"/abs/path/to/reports"}} in each agent (catalog: soxoj/awesome-osint-mcp-servers). Alt: npx -y @smithery/cli install mcp-maigret --client claude. Optional: mcp-shodan if you provision a Shodan key beforehand.

---

## Top picks

### ctf-skills (ljagiello)
- https://github.com/ljagiello/ctf-skills
- **Use for:** Cross-category CTF technique knowledge + /solve-challenge orchestrator for ALL likely categories (pwn, rev, web, crypto, forensics, OSINT, misc)
- **Why:** VERIFIED (high confidence): the only item that is both genuinely cross-agent (one `npx skills add ljagiello/ctf-skills -a claude-code -a codex -a opencode` installs into all three via the vercel-labs `skills` CLI) and covers every category. Native Agent Skills (not an MCP server - nothing to babysit), installs in seconds, MIT, 2,440 stars; the /solve-challenge orchestrator and the per-category packs are real and present in the repo. The single highest-leverage, lowest-effort pick - install it first.

### radare2-mcp (radareorg, official)
- https://github.com/radareorg/radare2-mcp
- **Use for:** Reverse engineering (primary) and static pwn/ROP triage
- **Why:** VERIFIED (high confidence): best agent-pluggable RE tool with the lightest stand-up - no heavy Ghidra/JDK or paid license, just `brew install radare2` + `r2pm -Uci r2mcp`. Authored by radare2's own org (zero abandonment risk), ~85 structured tools incl. decompile/ROP-gadget/ESIL/vuln-scan, ships CTF prompts, and Codex gets a first-class plugin via `make codex-plugin-install`. Loads into all three agents over stdio. Verify install with `r2pm -l | grep r2mcp` (the previously-listed `r2mcp -t` is undocumented upstream).

### ghidra-mcp (bethington)
- https://github.com/bethington/ghidra-mcp
- **Use for:** Reverse engineering where you want the best decompilation output
- **Why:** VERIFIED (high confidence): most actively maintained Ghidra MCP in existence (release v5.14.0 published 2026-06-18, 2,512 stars), 200+ tools, P-code emulation, superior decompilation to radare2's pdc. The catch is the exact Ghidra 12.1.2 + JDK 21 version-pin, so it MUST be pre-staged and dry-run. Use upstream's preferred `python -m tools.setup ensure-prereqs --ghidra-path <PATH>` and register the bridge via `uv run --script bridge_mcp_ghidra.py`. Pair with, or substitute for, radare2-mcp.

### mcp-wireshark
- https://github.com/khuynh22/mcp-wireshark
- **Use for:** Network/pcap forensics - the most common forensics challenge type
- **Why:** VERIFIED (high confidence): native stdio MCP published to PyPI, ~5-minute setup (`pip install mcp-wireshark` + `brew install --cask wireshark`), 13 tshark-backed tools mapping 1:1 to the pcap workflow (follow_tcp/udp, decode_protocol, export_json), actively maintained (v0.4.0 2026-05-26). The pip + `claude mcp add --transport stdio --scope user mcp-wireshark -- mcp-wireshark` commands and the `check_installation` smoke-test are verbatim-correct. Lets the agent drive tshark autonomously on a provided .pcap.

### Burp Suite MCP Server (PortSwigger, official)
- https://github.com/PortSwigger/mcp-server
- **Use for:** Hard web-exploitation challenges (HTTP/2, WebSockets; OOB callbacks need Burp Pro)
- **Why:** VERIFIED (high confidence): official PortSwigger MCP, BApp 'MCP Server' v1.3.0, default 127.0.0.1:9876, bundled stdio proxy (mcp-proxy-all.jar) for Codex/opencode. The single best agent-tool when a web challenge outgrows curl/python. Runs free on Burp Community for the core tools (HTTP/2, WebSockets, Repeater/Intruder flows); only Active Scanner and Collaborator/OOB are Pro-gated. Caveats: the `/sse` path is conditional (match the extension's MCP tab) and Claude Code's SSE transport is deprecated in favor of `--transport http`. Keep it loaded as a power-tool, not a default dependency.

---

## What to skip (and why)

- **HexStrike AI** - Wrong tool shape for jeopardy CTF: it is an offensive live-target pentest framework (150+ network tools like nmap/masscan/amass that are useless when you only download files). OSS code frozen since Sept 2025, macOS Apple Silicon support exists only in unmerged PRs, no Docker in master - a multi-hour cold install that would eat your whole 2-hour window. Also publicly associated with malicious abuse (Storm-1575/Citrix), so vet it carefully before relying on it.
- **ctf-agent (Veria Labs)** - Inverse of the goal: a standalone autopilot that REPLACES your coding agent rather than plugging into it, with no MCP interface. Its autonomy is hard-coupled to CTFd polling + auto-submit, but MetaCTF runs its own platform, so the headline feature is dead out of the box. Frozen since 2026-03-29, needs Python 3.14 + multi-GB Docker + metered API keys. Mine its sandbox tool list and prompts for ideas; do not deploy it.
- **CAI (Alias Robotics)** - A rival agentic security CLI, NOT a plugin/MCP server - it is an MCP client that consumes other servers. Using it means using it INSTEAD of Claude Code/Codex/opencode. The benchmark-beating performance is gated behind the paid alias1 model (EUR 350/mo); the free edition is only as good as your own keys, and the pip-installable package is frozen at Dec 2025. Fails the 'plugs into my coding agent' criterion.
- **mcp-solver (szeider)** - Frozen since Sept 2025 and redundant: in Claude Code/Codex/opencode the agent can just `pip install z3-solver` and write a Z3 script directly (verified to install + run clean), which is faster and exposes the full API versus this MCP's clunky incremental add_item/replace_item interface (designed for chat-only clients with no code execution).
- **volatility-mcp (Gaffx)** - Stale ~14 months, only 3 tools (pslist/netscan/cmdline - missing malfind/filescan/dumpfiles/hashdump that real memory challenges need), and a brittle two-process design (separate FastAPI backend + Volatility install). The agent running `vol` directly via Bash covers ALL plugins with less setup.
- **WireMCP (0xKoda)** - More popular than mcp-wireshark (509 stars) but unmaintained ~14 months with an open, unpatched command-injection (fix PR ignored ~5 months) and a maxBuffer crash on large pcaps. mcp-wireshark is the better-maintained, PyPI-published, cleaner alternative for the same job (verified).
- **foxibu/CTF-Solver** - A stale, niche fork (36 stars) requiring a multi-GB Kali Docker build (15-40 min, with an Apple Silicon arm64 build break on a hardcoded x86_64 AWS CLI step) and the advertised SageMath is not even in the image. If you want a Kali-over-MCP toolbox, point at the actively-maintained upstream Wh0am123/MCP-Kali-Server instead. Too heavy for a 2-hour event.
- **ida-pro-mcp (skip ONLY if you lack IDA)** - Best-in-class RE MCP, but its value is entirely gated on already owning a paid IDA Pro 8.3+ license (IDA Free is explicitly unsupported). If you do not have IDA pre-installed, use radare2-mcp or ghidra-mcp instead - do not buy a license for one flash CTF.
- **agentic-malware-analysis / FuzzingLabs hub (as full deployments)** - Both are real and credible but the wrong granularity for a fast event. agentic-malware-analysis is an unmaintained one-shot Docker env tuned for deep malware triage (slow, Binary Ninja license preferred); FuzzingLabs/mcp-security-hub is 38 separate Docker images (building all is heavy, and most are live-network pentest tools irrelevant to jeopardy). If you want either, cherry-pick only the specific RE servers and pre-build them - but radare2-mcp/ghidra-mcp already cover that more cheaply.

---

## Pre-CTF prep checklist

- 1. (Now) Install ctf-skills into all three agents: `npx skills add ljagiello/ctf-skills -a claude-code -a codex -a opencode`. VERIFIED-correct command. This is the backbone - do it first.
- 2. Pre-stage the agent's own CTF toolbox so it can shell out. Pip: `pip install pwntools z3-solver pycryptodome sympy gmpy2 stegg` (crypto stack verified live) and `pipx install volatility3`. Homebrew: `brew install radare2 steghide-NOT-AVAILABLE? -> use binwalk exiftool gdb node` i.e. `brew install radare2 binwalk exiftool gdb node` and `brew install --cask wireshark`. Gems: `gem install zsteg`. NOTE: steghide is not in Homebrew (MacPorts/apt) and stegseek is not a gem/brew (GitHub .deb or source).
- 3. Install radare2-mcp: `r2pm -U && r2pm -Uci r2mcp` (optional `r2pm -ci r2ghidra`), then `claude mcp add radare2 -- r2pm -r r2mcp`; for Codex run `make codex-plugin-install`; for opencode add the stdio entry. Smoke-test with `r2pm -l | grep r2mcp` (NOT the undocumented `r2mcp -t`).
- 4. Install ghidra-mcp (the version-pin is the biggest risk): `brew install openjdk@21`, install Ghidra 12.1.2 EXACTLY, install the GhidraMCP-5.14.0.zip extension and start the MCP server (Tools > GhidraMCP > Start MCP Server, 127.0.0.1:8089), run prereqs via `python -m tools.setup ensure-prereqs --ghidra-path <PATH>` (or `pip install -r requirements.txt`), and register the bridge with `uv run --script /path/to/bridge_mcp_ghidra.py`.
- 5. Install mcp-wireshark: `brew install --cask wireshark` (the cask, not a plain formula), `pip install mcp-wireshark`, `claude mcp add --transport stdio --scope user mcp-wireshark -- mcp-wireshark` (plus generic stdio entries for Codex/opencode). Smoke-test: ask the agent to run check_installation and confirm it reports a tshark version.
- 6. Pull CyberChef-MCP via GHCR (the only working registry; Docker Hub + npm do not exist): `docker pull ghcr.io/doublegate/cyberchef-mcp_v1:latest` (the `_v1` is correct), register `docker run -i --rm ghcr.io/doublegate/cyberchef-mcp_v1:latest` as the stdio MCP. EXPECT all 463+ tools to register - you cannot limit it to cyberchef_bake server-side, so allowlist at the client layer if context budget matters.
- 7. Install + launch Burp Suite (Community is fine), add the official 'MCP Server' BApp (v1.3.0), enable it on 127.0.0.1:9876, and `claude mcp add --transport sse burp http://127.0.0.1:9876/sse` (the /sse path is conditional - retry without it if it fails; SSE is deprecated, prefer --transport http where supported). For Codex/opencode run the bundled mcp-proxy-all.jar. Confirm Burp shows the MCP server started. Remember OOB/Collaborator needs Burp Pro.
- 8. Install Maigret MCP for OSINT (free, no key): ensure Docker is installed and running (HARD prereq - maigret runs in a container; pip is NOT used), `mkdir -p ~/maigret-reports`, `npm install -g mcp-maigret`, and register the stdio entry with MAIGRET_REPORTS_DIR set in each agent. If you want Shodan insurance, create a Shodan account now and add SHODAN_API_KEY to the mcp-shodan config (do NOT sign up during the event).
- 9. (Optional, pwn only) If you expect a heavy pwn binary, pre-pull pwno-mcp's GHCR image AND test the run step (a pull starts no server): `docker run --rm -p 5500:5500 --cap-add=SYS_PTRACE --cap-add=SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined -v "$PWD/workspace:/workspace" ghcr.io/pwno-io/pwno-mcp:latest`, then `claude mcp add --transport http pwno-mcp http://127.0.0.1:5500/mcp`. Image is amd64-only - expect emulation slowness on Apple Silicon.
- 10. Verify every MCP loads: run `claude mcp list` (and `codex mcp list`) and confirm each server's tools appear without errors. Trim noisy servers (CyberChef alone adds 463+ tools) so you do not blow the agent's tool/context budget - keep only the ~6-8 you will actually use.
- 11. Dry-run on a real challenge: grab a retired pwn/rev/crypto/forensics/pcap challenge (e.g. a picoCTF or past MetaCTF binary + a sample .pcap) and run the full loop - `/solve-challenge <file>`, have the agent decompile via radare2/ghidra-mcp, run tshark via mcp-wireshark, run `vol -f dump.raw windows.pslist`, and bake an encoding via CyberChef. Confirm end-to-end before Thursday.
- 12. (Event day, before 5pm ET) Start Burp Suite and Docker Desktop, re-run `claude mcp list` to confirm everything is live, and remember MetaCTF is NOT CTFd - submit flags manually on the MetaCTF platform. Do NOT attempt any new install during the 2-hour window.

---

## Appendix A - recommended-pick verification results

### ctf-skills (ljagiello)
- install: PASS | integration: PASS | confidence: high
- notes: No correction needed to the command - it is accurate and current. The repo github.com/ljagiello/ctf-skills is real and active (2441 stars, 296 forks, created 2026-02-01, last pushed 2026-05-01, not archived). Its README confirms install via `npx skills add ljagiello/ctf-skills` and the existence of the `/solve-challenge` orchestrator skill (a real skill listed in the repo, alongside ctf-web/ctf-pwn/ctf-crypto/ctf-rev/ctf-forensics/ctf-misc/ctf-osint), which matches the claimed role as a cross-category technique pack.

The multi-agent install `npx skills add ljagiello/ctf-skills -a claude-code -a codex -a opencode` is valid: the `skills` CLI is the `skills` npm package by vercel-labs (v1.5.12, updated 2026-06-18, github.com/vercel-labs/skills). Its docs define `-a, --agent <agents...>`, show the exact-shape example `npx skills add vercel-labs/agent-skills -a claude-code -a opencode`, and list claude-code, codex, and opencode as supported agents with concrete install paths (.claude/skills, .codex/skills, .config/opencode/skills). So all three -a values are correct and repeatable -a flags work.

Two clarifying notes (not errors): (1) These are Agent Skills (agentskills.io spec / SKILL.md files), NOT an MCP server - the integration is via the skills loader, which the claimed role describes correctly. (2) The repo README itself only shows the bare `npx skills add ljagiello/ctf-skills`; the `-a claude-code -a codex -a opencode` flags come from the underlying `skills` CLI, so the composed command is correct even though the repo page doesn't print that exact line.

### radare2-mcp (radareorg/radare2-mcp, official)
- install: PASS | integration: PASS | confidence: high
- notes: Repo is real and official: github.com/radareorg/radare2-mcp (radareorg = the official radare2 org), 253 stars, last commit 2026-06-03, not archived, actively maintained. Package/binary is named r2mcp, run via `r2pm -r r2mcp`. Install chain is accurate: `brew install radare2` (radare2 is on Homebrew and bundles r2pm), `r2pm -U`, and `r2pm -Uci r2mcp` are all correct and match the README/DeepWiki verbatim. Optional `r2pm -ci r2ghidra` is a valid real package (decompiler; there is even an official-blog "radare2-mcp with r2ghidra" writeup). Codex: `make codex-plugin-install` is CORRECT and explicitly documented in the README ("creates a personal marketplace in your home, copies dist/codex-plugin"). Two soft spots, neither blocking: (1) The Claude Code command `claude mcp add radare2 -- r2pm -r r2mcp` WORKS and is the correct CLI translation of the documented stdio config (command=r2pm, args=[-r, r2mcp]), but it is a derived command - upstream README only shows the manual JSON form {"command":"r2pm","args":["-r","r2mcp"]}, not a `claude mcp add` line. (2) The verify command `r2mcp -t` is NOT in the README's documented flag list (README only lists -H/-X/-a/-A/-i/-e/-c); secondary sources describe -t as "list available tools," and -m as a reduce-tools flag, so it likely works as a smoke test, but it is undocumented upstream. A safer documented verification is `r2pm -l | grep r2mcp` (confirm install) or `r2pm -r r2mcp` (it launches and waits on stdio; Ctrl+C to exit) - note the README warns the binary is meant to be launched by the MCP host, not run interactively. Integration as an MCP stdio server is genuinely confirmed for Claude (Desktop + Code), Codex, OpenCode, VSCode, and Zed, with ~85 tools incl. disassembly, decompile, ROP-gadget search, ESIL, and vuln scanning - fully consistent with the "primary RE + static pwn/ROP triage, lightest stand-up" role.

### ghidra-mcp (bethington)
- install: PASS | integration: PASS | confidence: high
- notes: All major claims verified against the live primary source (authenticated GitHub API + raw README/requirements.txt). The repo is real and extremely active: github.com/bethington/ghidra-mcp, 2512 stars, 40 forks, Java, NOT archived, last pushed 2026-06-18 (one day before this check). Release v5.14.0 (tag v5.14.0, "GhidraMCP 5.14.0") published 2026-06-18T15:53Z; assets confirmed: GhidraMCP-5.14.0.zip (675KB), bridge_mcp_ghidra.py (80KB), requirements.txt (674B).

INSTALL claims accurate: (a) Java/JDK 21 LTS is the stated requirement, so `brew install openjdk@21` is correct. (b) Ghidra 12.1.2 is indeed the exact pinned version in README badge + text. (c) GhidraMCP-5.14.0.zip extension exists exactly as named. (d) Server is started via Ghidra menu Tools > GhidraMCP > Start MCP Server; default endpoint http://127.0.0.1:8089/. (e) requirements.txt exists and contains `mcp>=1.27.2,<2.0.0` and `requests>=2.32.0,<3.0.0`, so `pip install -r requirements.txt` works.

MINOR CORRECTIONS / NOTES (none are blockers):
1. The README's PREFERRED dependency-install path is `python -m tools.setup ensure-prereqs --ghidra-path <PATH>` (a setup helper that also handles build/deploy: preflight -> ensure-prereqs -> build -> deploy). `pip install -r requirements.txt` is still valid but is the manual alternative, not what the docs lead with.
2. The README's documented MCP server registration JSON uses `command: \"uv\", args: [\"run\",\"--script\",\"/path/to/bridge_mcp_ghidra.py\"]` (i.e. via `uv`), not bare `python bridge_mcp_ghidra.py`. Running `python bridge_mcp_ghidra.py` directly also works IF the mcp/requests deps are installed in that interpreter; with `uv run --script` the deps are resolved automatically. Recommend the uv form to match upstream docs.
3. Scale/context note: this bethington fork is a heavyweight superset (200+/249 tools, P-code emulation, live debugger, Docker, Ghidra Server) of the smaller original LaurieWired/GhidraMCP. For the stated CTF role (better decompiled C than radare2's pdc) it is more than sufficient but is a larger install; LaurieWired/GhidraMCP is the lighter alternative if a minimal footprint is preferred. The prompt explicitly names bethington, and its setup is what was verified.
4. The dry-run-on-a-sample-binary advice is sound and unverifiable remotely; keep it.

### agent + pwntools/gdb via Bash (primary); pwno-mcp (optional)
- install: PASS | integration: PASS | confidence: high
- notes: Install commands are accurate. `pip install pwntools` -> PyPI package `pwntools` v4.15.0 (correct). `brew install gdb` -> Homebrew formula `gdb` v17.2, not deprecated (correct command; caveat: native gdb on Apple-Silicon macOS is limited/codesign-painful, but the real pwn workflow runs gdb/pwndbg inside the Linux container anyway, so this is fine). pwno-mcp repo `pwno-io/pwno-mcp` is real and active (270 stars, 23 forks, last commit 2026-03-12, branch `main`, not archived). `docker pull ghcr.io/pwno-io/pwno-mcp:latest` is correct -> GHCR manifest confirms the image exists and is published linux/amd64 ONLY (no arm64), so the "amd64, emulates on Apple Silicon" note is accurate.

Two corrections to the optional pwno-mcp setup: (1) The MCP-add command is right but is missing the run step. `docker pull` alone does NOT start a server, so `claude mcp add --transport http pwno-mcp http://127.0.0.1:5500/mcp` will connect to nothing. You must first run the container, per official docs: `docker run --rm -p 5500:5500 --cap-add=SYS_PTRACE --cap-add=SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined -v "$PWD/workspace:/workspace" ghcr.io/pwno-io/pwno-mcp:latest`. The transport (http), endpoint (http://127.0.0.1:5500/mcp), and server-name placement all match the docs exactly (docs optionally add `--scope project`). A stdio variant also exists (`claude mcp add --transport stdio --scope project pwno-mcp -- docker run --rm -i ... ghcr.io/pwno-io/pwno-mcp:latest --stdio`). (2) "privileged" is slightly imprecise: it's not `--privileged`; the container needs `--cap-add=SYS_PTRACE --cap-add=SYS_ADMIN` plus unconfined seccomp/apparmor for ptrace-based debugging. Verify with `/mcp` in Claude Code after the container is up.

Sources: https://pypi.org/pypi/pwntools/json , https://formulae.brew.sh/api/formula/gdb.json , https://github.com/pwno-io/pwno-mcp , https://docs.pwno.io , https://docs.pwno.io/client-setup/claude-code , GHCR manifest for ghcr.io/pwno-io/pwno-mcp:latest (linux/amd64 only).

### Burp Suite MCP Server (PortSwigger, official)
- install: PASS | integration: PASS | confidence: high
- notes: Install/setup is accurate and current. Verified against primary sources:

REPO (gh api, primary): github.com/PortSwigger/mcp-server - official PortSwigger org, Kotlin, 925 stars, 156 forks, last commit 2026-06-12 (actively maintained), not archived.

BAPP STORE: Listing is real at portswigger.net/bappstore/9952290f04ed4f628e624d0aa9dccebc. Exact extension name is "MCP Server" (publisher: PortSwigger / Daniel S + Daniel Allen). Current version 1.3.0, updated 28 May 2026. So "BApp Store > install 'MCP Server'" is correct.

PORT/BIND: Confirmed default http://127.0.0.1:9876 with an "Enabled" checkbox in the extension's MCP tab. Correct.

STDIO PROXY (Codex/opencode): Confirmed - the extension bundles a stdio MCP proxy. Exact jar name is mcp-proxy-all.jar (source: github.com/PortSwigger/mcp-proxy). Invoke as: java -jar mcp-proxy-all.jar --sse-url http://127.0.0.1:9876 (needs Java/jar on PATH). The README's auto-installer targets Claude Desktop specifically.

CLAUDE CODE CMD: `claude mcp add --transport sse burp http://127.0.0.1:9876/sse` uses valid Claude Code syntax and works. TWO caveats:
1) The /sse suffix is CONDITIONAL. The official README explicitly says the endpoint "may be with or without the /sse path" depending on your client and extension config. Match the URL to what the extension's MCP tab shows; if connection fails, retry without /sse (i.e. http://127.0.0.1:9876).
2) Claude Code's SSE transport is now marked deprecated in favor of streamable HTTP (`--transport http`), though SSE still functions.

EDITIONS / "Community is free": Accurate - the BApp runs on Burp Community. BUT one feature caveat that matters for the claimed role: the claimed role lists OOB as a power feature, and OOB/Burp Collaborator payloads are Professional-only. HTTP/2, WebSockets, Repeater/Intruder-style flows work on Community; true OOB testing needs Burp Pro.

### agent + z3/pycryptodome/sympy via Bash (primary)
- install: PASS | integration: PASS | confidence: high
- notes: Install command is accurate and works as-is. Ran the exact `pip install z3-solver pycryptodome sympy gmpy2` in a clean venv - all four installed successfully with current versions: z3-solver 4.16.0.0, pycryptodome 3.23.0, sympy 1.14.0, gmpy2 2.3.0 (verified live on PyPI + local install, June 2026). Package names are all correct; notably `z3-solver` is the right name (the official Z3Prover distribution that imports as `import z3`), NOT the unofficial `z3` PyPI package. Integration claim is "no MCP, drive via agent + Bash" - verified functionally: each library ran real work through direct python3 scripting (z3 SMT solve, pycryptodome RSA roundtrip, sympy factorint, gmpy2 iroot). There is no MCP server by design, so "integrationVerified" reflects that the intended Bash-scripting mechanism works under Claude Code, which it does. Minor non-blocking notes for the user: (1) pycryptodome imports as `Crypto` and conflicts with legacy `pycrypto`/namespaced `pycryptodomex` - use a clean env; (2) gmpy2 ships prebuilt wheels (installed cleanly on macOS arm64 here) but falls back to source build needing GMP/MPFR/MPC dev headers on platforms lacking wheels. (3) The referenced "ctf-skills / ctf-crypto pack" is the author's own asset and was not independently verifiable, but it's an optional technique-recall aid, not part of the install/integration claim.

### CyberChef-MCP (doublegate) - github.com/doublegate/CyberChef-MCP
- install: PASS | integration: FLAG | confidence: high
- notes: REPO IS REAL AND ACTIVE: github.com/doublegate/CyberChef-MCP (a fork of GCHQ CyberChef wrapped as an MCP server). Small but live: 9 stars, 1 fork, created 2025-11-20, last commit 2026-06-14 (weekly upstream-sync commits through May/Jun 2026). Latest tagged release v1.9.0 (2026-02-05). Language is JavaScript/TypeScript. Exposes cyberchef_bake (the "Omni-tool" recipe runner, covers Magic/nested-encoding use) plus 463+ atomic operation tools.

INSTALL - ACCURATE (verified against primary sources):
- The claimed GHCR image `ghcr.io/doublegate/cyberchef-mcp_v1:latest` is EXACT and RESOLVES (registry manifest HTTP 200; full tag history 1.0.0 -> 1.9.0 present). Note the unusual `_v1` suffix in the package name is correct, not a typo.
- `docker run -i --rm <image>` is the correct stdio invocation per the README. stdio IS the server default (HTTP added in v1.9.0 via CYBERCHEF_TRANSPORT=http), so "use stdio" matches the project default. README registers it in MCP clients exactly as: {"mcpServers":{"cyberchef":{"command":"docker","args":["run","-i","--rm","<image>"]}}}.
- "NOT the broken Docker Hub mirror" is CORRECT: the Docker Hub path the README itself markets as "Primary" (`docker pull doublegate/cyberchef-mcp:latest`) does NOT exist - Docker Hub API/search returns no `doublegate/cyberchef-mcp` repo (only unrelated parobek/, mpepping/, etc.). So GHCR is in fact the only working registry. (Caveat: the README contradicts the recommendation by labeling Docker Hub as primary/recommended - the recommendation's steer is right, the README is wrong/stale here.)
- "NOT the slow npm build": npm has NO `cyberchef-mcp` package at all (registry 404; package.json name is just `cyberchef` v10.19.4, the upstream fork version). So there is no npm install path to be slow - avoiding npm is correct, but phrase it as "no npm package exists" rather than "slow npm build."

INTEGRATION - PARTLY WRONG (this is why integrationVerified=false):
- It IS a genuine, working stdio MCP server registrable in Claude Code / Claude Desktop / Cursor as a `docker run` command, and cyberchef_bake is a real tool. That part is fine.
- BUT the claimed role "expose only the cyberchef_bake tool to keep context lean" is NOT achievable. The server auto-registers ALL 463+ tools; the README explicitly states "individual tool exposure is not configurable via standard MCP mechanisms," and the full set of 33 CYBERCHEF_* env vars contains NO tool-filtering/allowlist option (no CYBERCHEF_TOOLS / ENABLE_TOOLS / TOOL_FILTER, etc.). So expect a large tool surface (463+), not a single lean tool. To keep context lean you'd have to filter at the MCP-client layer (if your client supports per-server tool allowlisting) - not via this server.
- "buggy HTTP transport": HTTP is the newest/least-mature path (added v1.9.0) so preferring stdio is reasonable, but "buggy" is an unverified characterization, not a documented fact - treat as opinion, not confirmed.

NET: install command is accurate and current (use the GHCR `_v1` image + stdio as stated); just drop/soften the "Docker Hub is broken vs npm is slow" framing details, and DO NOT promise single-tool exposure - that capability does not exist in this server.

### mcp-wireshark
- install: PASS | integration: PASS | confidence: high
- notes: Mostly accurate and current; two small fixes. (1) macOS prerequisite: the recommendation says `brew install wireshark`, but the project README never mentions Homebrew, and on macOS Wireshark is a cask - use `brew install --cask wireshark` (the plain formula installs CLI-only and is named differently in current Homebrew). The underlying requirement (Wireshark/tshark reachable on PATH) is correct. (2) The pip + Claude Code commands are verbatim-correct from the README: `pip install mcp-wireshark` then `claude mcp add --transport stdio --scope user mcp-wireshark -- mcp-wireshark`. The installed console script is `mcp-wireshark` (matches). It IS a real stdio MCP server. The "Verify: ask agent to run check_installation" step is accurate - `check_installation` is a genuinely exposed tool (one of 13: read_pcap, display_filter, summarize_pcap, follow_tcp/udp, expert_info, live_capture, export_json, etc.), and the README itself recommends running it (it prints the tshark version). (3) Codex/opencode: the README documents NEITHER. `codex mcp add mcp-wireshark -- mcp-wireshark` and an opencode.json mcp entry are generically valid for any stdio MCP server and will work, but they are extrapolations, not project-documented - phrase them as "generic stdio MCP setup" rather than official.

### agent + volatility3 via Bash (Forensics / memory)
- install: FLAG | integration: PASS | confidence: high
- notes: The package, repo, and approach are correct, but the CLI command name is wrong. There is NO `vol3` binary. The authoritative [project.scripts] in volatility3's pyproject.toml (github.com/volatilityfoundation/volatility3) defines exactly two console entry points: `vol = volatility3.cli:main` and `volshell = volatility3.cli.volshell:main`. Official docs (volatility3.readthedocs.io vol-cli.html) and the PyPI README both invoke it as `vol` (older tutorials use `python3 vol.py`). So `vol3 -f dump.raw windows.pslist` will fail with command-not-found.

CORRECT usage: `vol -f dump.raw windows.pslist` (also `windows.malfind`, `windows.dlllist`, `windows.filescan` - all confirmed present as plugin files, HTTP 200). Help: `vol -h`.

INSTALL: `pipx install volatility3` works (volatility3 is a real PyPI package, current v2.28.0 released 2026-04-30, Python >=3.8, and it ships the `vol` console script). Official docs recommend `pip install volatility3`; pipx is not in the official docs but is valid for a console-script CLI - just note pipx/pip --user installs land in ~/.local/bin, which must be on PATH. For full plugin/symbol features, install the extras: `pip install 'volatility3[full]'` (or clone + `pip install -e '.[full]'`).

VERIFIED CLAIMS: (1) Full plugin coverage is real - Vol3 has dozens of Windows/Linux/Mac plugins vs the ~3 tools a thin MCP wrapper (e.g. Gaffx/volatility-mcp, which exposes only pslist/netscan-type tools) surfaces. (2) The 'no MCP, agent shells the CLI directly via Bash' integration pattern is accurate and works in Claude Code/Codex/opencode. (3) Repo is healthy: volatilityfoundation/volatility3, 4,199 stars / 663 forks, not archived, last commit 2026-05-26, default branch `develop`.

Net: swap `vol3` -> `vol` everywhere; everything else stands.

### canonical stego CLIs + ST3GG stegg-cli skill (Forensics / steganography)
- install: FLAG | integration: PASS | confidence: high
- notes: INSTALL: Two errors. (1) `brew install steghide` does NOT work - steghide was removed from Homebrew core (outdated libmcrypt/mhash deps); confirmed absent from the full formulae.brew.sh index and API 404. On macOS install via MacPorts: `sudo port install steghide` (or build the glorelvalle/steghide-osx fork); on Linux `apt install steghide`. (2) The "stegseek via gem/brew as available" hedge is misleading: stegseek is NOT a Ruby gem and NOT in Homebrew core (confirmed absent). Install it from the GitHub .deb release (Linux) or build from source (RickdeJager/stegseek, latest v0.6); only zsteg is a gem.

CONFIRMED-CORRECT install bits: `brew install binwalk` (formula v3.1.0; note binwalk v3 is now Rust and dropped some v2 extractors - minor), `brew install exiftool` (formula v13.55), `gem install zsteg` (zsteg 0.2.14), `pip install stegg` (PyPI package `stegg` v3.0.0, uploaded 2026-04-01, links to github.com/elder-plinius/st3gg). So a corrected one-liner is roughly: `brew install binwalk exiftool && pip install stegg && gem install zsteg` then steghide via MacPorts/apt and stegseek via .deb/source.

INTEGRATION (verified correct): elder-plinius/ST3GG (1586 stars, 343 forks, last push 2026-06-15, primary lang HTML) really ships skills/stegg-cli/SKILL.md with valid Claude Code frontmatter (name: stegg-cli + description with trigger keywords stegg/steganography/LSB/etc). Copying it into ~/.claude/skills/ works. The "AVOID ST3GG's MCP route - it is not shipped" advice is CORRECT: pyproject.toml v3.0.0 has no [mcp] optional-dependency and no stegg-mcp entry point (scripts are only stegg, stegg-tui, stegg-web, stegg-cli); the MCP server is mentioned in SKILL.md prose but not packaged. CAVEAT: the SKILL.md body invokes `python3 stegg_cli.py <cmd>` (relative to repo CWD), while `pip install stegg` actually installs a `stegg-cli` console command - so after pip-install either run from the repo checkout or edit the skill to call `stegg-cli` instead of `python3 stegg_cli.py`.

### Maigret MCP (mcp-maigret by BurtTheCoder; npm: mcp-maigret)
- install: FLAG | integration: PASS | confidence: high
- notes: The MCP server is real and works as a Claude Desktop stdio MCP, but the claimed install/setup is materially wrong on two counts.

(1) WRONG RUNTIME: The claim says `pip install maigret`. The canonical server (BurtTheCoder/mcp-maigret, the one soxoj/awesome-osint-mcp-servers actually links to) runs maigret via DOCKER, not pip. Its README states "Docker is a required dependency" and shells out to a maigret Docker image. The recommendation omits Docker (the true hard prereq) and substitutes pip (unused). Following it literally would fail.

(2) WRONG INVOCATION: The claim says register an `npx -y mcp-maigret`-style stdio entry. The documented method is a GLOBAL install + bare binary command, not npx.

CORRECT SETUP (verified against the repo README + npm):
  - Prereqs: Node.js v18+ (brew install node is fine) AND Docker installed/running (Docker Desktop on macOS/Win, Docker Engine on Linux). Create a reports dir: mkdir -p ~/maigret-reports
  - Install: npm install -g mcp-maigret   (npm package name is exactly `mcp-maigret`, bin `mcp-maigret`; latest 1.0.12)
  - MCP config (Claude Desktop / claude_desktop_config.json):
    {
      "mcpServers": {
        "maigret": {
          "command": "mcp-maigret",
          "env": { "MAIGRET_REPORTS_DIR": "/abs/path/to/reports" }
        }
      }
    }
  - Alt one-shot install: npx -y @smithery/cli install mcp-maigret --client claude

ACCURATE PARTS OF THE CLAIM: free / no API key (true), discovery via soxoj/awesome-osint-mcp-servers (correct - it lists this exact repo), the username-enumeration role (correct), and the optional mcp-shodan note that you must provision a Shodan key beforehand (correct; that list flags Shodan as free-tier-limited + API-key-required).

Repo health (primary sources, 2026-06-19): github.com/BurtTheCoder/mcp-maigret ~245 stars, 37 forks, not archived; last npm publish 2025-03-03 (no newer npm release - somewhat stale but functional). Note there are forks (w0h1v, mikeysrecipes) but BurtTheCoder is the canonical/listed one.

---

## Appendix B - coverage gaps + caveats (from completeness critic)

Coverage judged complete: False

- FORENSICS / network: clearest hard gap. The current set has ZERO pcap/network-traffic tooling (volatility-mcp is memory-only; CyberChef barely touches it). Network/packet challenges are a CTF forensics staple. Fill with khuynh22/mcp-wireshark (fresh, Claude-Code-native) or 0xKoda/WireMCP (popular but ~11mo stale).
- OSINT / recon: weakest category overall. Only Claude-OSINT (Claude-Code-only, partial fit). No Shodan, no username-enumeration (Maigret), no DNS/geolocation MCP. Fill with w0h1v/mcp-shodan (explicit Claude Code + Codex support) + the soxoj/awesome-osint-mcp-servers catalog + FuzzingLabs hub's Maigret/DNSTwist servers. (Mitigant: flash-CTF OSINT is usually light, and the agents' native WebFetch/WebSearch help.)
- CRYPTO: no dedicated crypto-math MCP. The canonical CTF crypto stack (RsaCtfTool for automated RSA attacks; SageMath for Coppersmith/LLL/lattice/small_roots) has NO MCP in the current set - it is covered only by CyberChef (classical ciphers/encodings), mcp-solver (z3/SMT), and the agent shelling out to these tools via Bash guided by ctf-skills/communitytools. foxibu/CTF-Solver is the only MCP that wraps RsaCtfTool+SageMath. For a fast event the agent-shell-out path is viable, so this is a moderate (not critical) gap.
- WEB scanning/fuzzing: Burp MCP covers proxy/active testing well, but automated scanning/fuzzing (ffuf, gobuster, nuclei, sqlmap, nikto) is only available via the heavyweight all-in-one HexStrike. A modular collection (FuzzingLabs/mcp-security-hub, or the archived cyproxio/mcp-for-security forks) lets the user load just the needed scanner as a small stdio MCP.
- STEGANOGRAPHY (forensics sub-category): thin. No dedicated stego MCP - only CyberChef (partial), HexStrike (steghide/binwalk), and ctf-skills knowledge. elder-plinius/ST3GG ships stego MCP+skills+CLI, but it is encoding/embedding-oriented; for CTF extraction the agent + zsteg/steghide/stegsolve/binwalk is still the workhorse.
- POPULARITY-vs-MAINTENANCE trap: the most-starred security-tool MCP collection (cyproxio/mcp-for-security, 619 stars) is ARCHIVED/unmaintained, and the most-starred Wireshark MCP (0xKoda/WireMCP, 509 stars) is ~11 months stale. A naive 'most GitHub stars' pick would land on dead projects - recommend the maintained FuzzingLabs/mcp-security-hub and khuynh22/mcp-wireshark instead. Verify last-commit date, not just stars, before installing.
- CLAIM TO RECONCILE (Agent Skills portability): the ctf-skills profile asserts Codex CLI and opencode natively support the Agent Skills (SKILL.md) spec (true - all three are clients on agentskills.io and the vercel `skills` CLI targets claude-code/codex/opencode), yet the communitytools and Claude-OSINT profiles claim 'SKILL.md is a Claude-Code-specific format' usable only by Claude Code. These contradict. Accurate nuance: SKILL.md CONTENT is portable across all three, but Claude Code PLUGIN packaging (marketplace.json + slash commands, used by communitytools) is Claude-specific. So communitytools/Claude-OSINT are MORE portable to Codex/opencode than their write-ups state (point those agents at the skills/*/SKILL.md files or repackage via the skills CLI). Worth correcting before relying on the 'Claude-only' framing.
- CLAIM TO VERIFY (minor): the communitytools profile cites 'the XBOW web-CTF benchmark is the headline result' - XBOW is a separate autonomous-pentest product; whether Transilience's communitytools actually benchmarks on XBOW's web-CTF set is unverified and reads like marketing. Low impact, but flag before quoting it as evidence.

---

## Appendix C - dropped in verification

- **pentest-agents (Pentest Agent Suite) by H-mmer** (risk none, drop): NOT an integrity problem, but the decisive one: wrong domain - this is a bug-bounty automation suite, README/description never mention CTF; zero pwn/rev/crypto/forensics coverage and even its web/recon tooling is bounty-shaped (scope.yaml, platform creds, report submission, CVSS, never-submit lists). Profile's 'poor CTF fit' is correct.; Profile says '3 open issues'; the API open_issues_count=3 includes PR #19, so there are 2 real issues (#17 partnership inquiry, #18 codex skill bug). Trivial.; Profile says '11-13 skills'; the actual .claude/skills dir has 26 entries (which doubles as the '26 commands' - there is no separate commands/ directory). Component-count terminology is loose but ranges were hedged; not material.; main branch stale ~6 weeks; only June movement is unmerged AI-agent branches; no releases/tags = no pinned version; no SPDX license (rights unspecified) - all correctly disclosed by the profile.
- **cyproxio/mcp-for-security** (risk none, drop): Trivial undercount: profile says '~22 tools' but there are 23 tool directories (one, 'cero', lacks the -mcp suffix and may be a helper/library) - the '~' makes this defensible, not an error.; Minor framing: profile implies 'no issues' because archived; the repo actually has 26 OPEN issues, but they are frozen (read-only) so the practical point (no fixes/responses possible) stands.; Directory-name attribution is slightly loose: PulseMCP lists it as 'Security Tools Bridge' (not just Playbooks); both directories do list it, so the popularity claim holds.; No substantive inaccuracies found - every primary fact matched, several verbatim.

---

## Run stats

- discovered: 148, shortlisted: 17, profiled: 17, kept: 16, backfilled: 7, total kept: 23, dropped: 2
- agents: 72
