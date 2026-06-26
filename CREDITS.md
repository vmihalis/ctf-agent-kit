# Credits

This kit is a curation and an integration layer. Almost all of the actual CTF-solving
capability comes from other people's work: a skills pack, a set of MCP servers, and a
stack of well-known command-line tools. This repository wires them together, scopes them
to a focused session, and documents how to drive them - it does not reimplement them.

Thank you to everyone listed below. If you maintain one of these and want the wording,
attribution, or a link changed, please open an issue.

Licenses below are to the best of my knowledge as of June 2026. Each project is the
authoritative source for its own terms - check the linked repository.

## Knowledge layer (the CTF brain)

- **ctf-skills** - by **ljagiello**. The cross-category CTF technique pack and the
  `solve-challenge` orchestrator that this kit relies on for triage and method. Installed by
  `setup.sh` (`npx skills add ljagiello/ctf-skills`), not vendored into this repo.
  License: MIT. https://github.com/ljagiello/ctf-skills

## MCP servers

- **radare2-mcp (r2mcp)** - by **radareorg** (the radare2 project). Reverse-engineering MCP
  server. Installed via `r2pm -Uci r2mcp`. License: MIT. https://github.com/radareorg/radare2-mcp
- **mcp-wireshark** - by **khuynh22**. tshark-backed pcap/network-forensics MCP server.
  Installed from PyPI into the venv. License: MIT. https://github.com/khuynh22/mcp-wireshark
- **CyberChef-MCP** - by **doublegate** (wrapping GCHQ's CyberChef). Crypto/encoding/forensics MCP.
  Optional; pulled as a Docker image from GHCR. License: Apache-2.0.
  https://github.com/doublegate/CyberChef-MCP
- **ghidra-mcp** - by **bethington**. Ghidra-backed decompilation MCP. Optional; user-installed.
  License: Apache-2.0. https://github.com/bethington/ghidra-mcp
- **Burp Suite MCP Server** - by **PortSwigger** (official). Web-exploitation MCP. Optional;
  requires Burp Suite (commercial software, separate license) plus this extension.
  Extension license: GPL-3.0. https://github.com/PortSwigger/mcp-server

## Underlying tools (installed by setup.sh)

CLIs and Python libraries the agent shells out to or scripts against. Each keeps its own license.

- **radare2** (LGPL-3.0) - https://github.com/radareorg/radare2
- **pwntools** (MIT) - https://github.com/Gallopsled/pwntools
- **Volatility 3** (Volatility Software License v1.0) - https://github.com/volatilityfoundation/volatility3
- **Z3** / z3-solver (MIT) - https://github.com/Z3Prover/z3
- **PyCryptodome** (BSD-2-Clause / public domain) - https://github.com/Legrandin/pycryptodome
- **SymPy** (BSD-3-Clause) - https://github.com/sympy/sympy
- **gmpy2** (LGPL-3.0) - https://github.com/aleaxit/gmpy
- **binwalk** (MIT) - https://github.com/ReFirmLabs/binwalk
- **ExifTool** (Perl Artistic / GPL) - https://exiftool.org
- **zsteg** (MIT) - https://github.com/zed-0xff/zsteg
- **Wireshark / tshark** (GPL-2.0-or-later) - https://www.wireshark.org
- **Scapy** (GPL-2.0) - https://github.com/secdev/scapy

## Runtime / platform

- **Codex CLI** (OpenAI) and **Claude Code** (Anthropic) - the coding agents this kit drives.
- **Agent Skills** and the **`skills` CLI** (Vercel) - the spec and installer used to add ctf-skills
  to both agents. https://github.com/vercel-labs/skills

## What is original to this repository

For the avoidance of doubt, the only files I wrote are the glue and the writeup:

- `bin/ctf-codex`, `bin/ctf-claude` - the launchers and the per-session MCP isolation pattern
- `setup.sh` - the provisioner
- `AGENTS.md` - the category playbook / routing
- `config/` - the MCP and Codex-home configuration templates
- `selftest/` - the self-test challenge generator
- `RESEARCH.md` - my survey of agent-CTF tooling
- `README.md`, `docs/`, `CREDITS.md`, `LICENSE`

These are MIT-licensed (see LICENSE). Everything in the lists above belongs to its respective authors.
