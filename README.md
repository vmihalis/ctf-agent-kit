# ctf-agent-kit

A thin, verified harness for solving CTF challenges with coding agents - **Codex CLI** and
**Claude Code**. It does not replace your agent and it is not a new solver. It loads a curated
CTF toolchain and a focused set of MCP servers into a lean, isolated session, points the agent
at a battle-tested skills pack, and gets out of the way.

Built for and used in a live 2-hour jeopardy CTF.

## What this is (and isn't)

- **It is:** two launchers, a per-session MCP isolation pattern, a category playbook, an
  idempotent provisioner, and a research report on which agent-CTF tools are worth using.
- **It isn't:** a new model, a new agent, or a reimplementation of any tool. The CTF capability
  comes from (a) the coding agent you already run and (b) third-party skills, MCP servers, and
  command-line tools that this kit installs and credits. See [CREDITS.md](CREDITS.md).

The honest one-liner: this is glue and curation. The skills pack ([ctf-skills by ljagiello](https://github.com/ljagiello/ctf-skills))
is the brain; the MCP servers and CLIs are the hands; this repo is the workbench that arranges
them and keeps the session clean.

## Quickstart

```bash
git clone <your-fork-url> ctf-agent-kit
cd ctf-agent-kit
./setup.sh                     # installs the toolchain + third-party skills/MCP servers into this checkout
# make sure ~/.local/bin is on your PATH

ctf-codex                      # launch Codex (lean), or:
ctf-claude                     # launch Claude Code (lean)
```

Then point the agent at a challenge:

```bash
ctf-codex challenges/foo       # work inside a specific challenge dir
# or, from inside a session: "solve the challenge in challenges/foo"
```

Put each challenge's files in its own dir under `challenges/`. Use `scratch/` for working files.
(Both are gitignored - your challenge data never lands in the repo.)

## How it works: per-session MCP isolation

If you already run coding agents day to day, your global MCP config is probably full of servers
that are noise for a CTF (and a big chunk of the model's tool budget). This kit keeps them out:

- **Codex:** `ctf-codex` (lean, the default) points `CODEX_HOME` at a generated `.codex-home/` that
  declares **only** the CTF servers (`r2`, `wireshark`). None of your global Codex servers load.
  `CTF_FULL=1 ctf-codex` instead uses your normal `~/.codex` and injects the CTF servers on top.
- **Claude Code:** `ctf-claude` runs with `--strict-mcp-config` plus a generated config that lists
  **only** the CTF servers, so your global Claude servers are ignored for that session.

Nothing is written to your global config. The isolation is per-launch.

## What gets installed

`setup.sh` provisions everything into this checkout (all gitignored):

- **ctf-skills** (11 skills incl. a `solve-challenge` orchestrator) - third-party, installed not vendored.
- **r2 MCP** (radare2-mcp) - reverse engineering, always on.
- **wireshark MCP** (mcp-wireshark) - pcap forensics, always on.
- **Python venv** - pwntools, z3-solver, pycryptodome, sympy, gmpy2, volatility3 (`vol`), scapy.
- **CLIs** - radare2/r2/rabin2, binwalk, exiftool, gdb, tshark, zsteg.

### Opt-in heavier MCP servers (start the backend first, then set the flag)

```bash
CTF_CYBERCHEF=1 ctf-codex   # CyberChef MCP (Docker must be running). Registers a large tool set.
CTF_GHIDRA=1   ctf-codex    # Ghidra MCP   - start Ghidra + "Start MCP Server" (:8089) first
CTF_BURP=1     ctf-codex    # Burp MCP     - start Burp + the MCP extension (:9876) first
```

The same flags work with `ctf-claude`. Install instructions for the opt-in pieces are in
[docs/SETUP.md](docs/SETUP.md).

## Self-test

Prove the toolchain end to end before you rely on it:

```bash
python selftest/gen_artifacts.py
ctf-codex exec --skip-git-repo-check "solve challenges/dryrun"
```

This generates three tiny challenges (an XOR'd RE crackme, a forensics pcap, and an RSA crypto
file) with known flags. A correctly provisioned kit recovers all three using the r2 MCP, the
wireshark MCP, and the Python crypto stack.

## What's original here

Only the integration is mine; see [CREDITS.md](CREDITS.md) for the boundary in detail.

- `bin/ctf-codex`, `bin/ctf-claude` - launchers + the per-session MCP isolation pattern
- `setup.sh` - the provisioner
- `AGENTS.md` - the category playbook / routing (Claude reads it via the `CLAUDE.md` symlink)
- `config/` - MCP and Codex-home configuration templates
- `selftest/` - the self-test
- `RESEARCH.md` - my survey of agent-CTF tooling: what to use, what to skip, and why

## Notes / limitations

- Primary target is **macOS on Apple Silicon** with Homebrew. Most of it works on Linux; swap the
  `brew install` line in `setup.sh` for your package manager.
- This is a workbench, not magic. It is only as good as the agent, the skills, and the tools it loads.
- `steghide`/`stegseek` are not on Homebrew; `binwalk`/`exiftool`/`zsteg` cover most stego triage.
  See [docs/SETUP.md](docs/SETUP.md).

## License

MIT for the original files listed above - see [LICENSE](LICENSE). The installed dependencies keep
their own licenses; see [CREDITS.md](CREDITS.md).
