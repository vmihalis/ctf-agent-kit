#!/usr/bin/env bash
# Idempotent provisioner for the CTF kit. Installs the toolchain plus the third-party skills
# and MCP servers INTO this checkout (self-contained). Safe to re-run.
#
# Primary target: macOS (Homebrew + Apple Silicon). Most of it works on Linux too; swap the
# `brew install` line for your package manager. Heavy optional pieces (Ghidra MCP, Burp MCP)
# are NOT auto-installed - see docs/SETUP.md.
#
# Nothing here is my software: this script downloads and wires up tools other people wrote.
# See CREDITS.md for who and under what license.
set -uo pipefail

CTF_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$CTF_HOME/.venv"
say() { printf "\n=== %s ===\n" "$*"; }

say "workspace dirs"
mkdir -p "$CTF_HOME"/{challenges,scratch,tools}

say "python venv (3.12 preferred for wheel compatibility)"
PYBIN=""; for c in python3.12 python3.13 python3.11 python3; do command -v "$c" >/dev/null 2>&1 && PYBIN="$c" && break; done
[ -n "$PYBIN" ] || { echo "no python3 found - install Python 3.11+ first"; exit 1; }
[ -d "$VENV" ] || "$PYBIN" -m venv "$VENV"
"$VENV/bin/python" -m pip install -q --upgrade pip
# crypto + pwn + forensics python stack, the wireshark MCP server, and scapy (used by the self-test)
"$VENV/bin/pip" install -q z3-solver pycryptodome sympy gmpy2 pwntools volatility3 mcp-wireshark scapy
"$VENV/bin/python" -c "import z3,Crypto,sympy,gmpy2,pwn; print('py stack OK')"

say "command-line tools"
# NOTE: the Volatility 3 binary is 'vol' (not vol3). steghide/stegseek are NOT in Homebrew (see docs/SETUP.md).
if command -v brew >/dev/null 2>&1; then
  brew install radare2 binwalk exiftool gdb openjdk@21 wireshark
else
  echo "Homebrew not found - install these via your package manager: radare2 binwalk exiftool gdb wireshark (+ JDK 21)"
fi

say "ruby gem: zsteg (PNG/BMP LSB stego)"
gem install --user-install zsteg >/dev/null 2>&1 || gem install zsteg >/dev/null 2>&1 || echo "zsteg install skipped (install ruby/gem first)"

say "radare2-mcp (r2mcp) - third-party, installed via r2pm"
if command -v r2pm >/dev/null 2>&1; then
  r2pm -U >/dev/null 2>&1 || true
  r2pm -l 2>/dev/null | grep -q r2mcp || r2pm -Uci r2mcp
  r2pm -l 2>/dev/null | grep -q r2mcp && echo "r2mcp OK"
else
  echo "r2pm not found - install radare2 first, then re-run"
fi

say "ctf-skills - third-party (ljagiello/ctf-skills, MIT). Installed, NOT vendored into this repo."
if command -v npx >/dev/null 2>&1; then
  ( cd "$CTF_HOME" && npx -y skills add ljagiello/ctf-skills -a codex -a claude-code )
  # Also expose the skills to Claude Code's project skill loader.
  if [ -d "$CTF_HOME/.agents/skills" ]; then
    mkdir -p "$CTF_HOME/.claude"
    [ -e "$CTF_HOME/.claude/skills" ] || ln -s ../.agents/skills "$CTF_HOME/.claude/skills"
  fi
else
  echo "npx (Node.js) not found - install Node 18+ then run: npx -y skills add ljagiello/ctf-skills -a codex -a claude-code"
fi

say "CyberChef MCP image (optional; third-party; needs Docker running)"
if docker info >/dev/null 2>&1; then
  docker pull --platform linux/amd64 ghcr.io/doublegate/cyberchef-mcp_v1:latest >/dev/null && echo "cyberchef image OK (amd64, emulated on Apple Silicon)"
else
  echo "Docker down - skipped (pull before you need it)"
fi

say "launchers on PATH"
chmod +x "$CTF_HOME/bin/ctf-codex" "$CTF_HOME/bin/ctf-claude"
mkdir -p "$HOME/.local/bin"
ln -sf "$CTF_HOME/bin/ctf-codex"  "$HOME/.local/bin/ctf-codex"
ln -sf "$CTF_HOME/bin/ctf-claude" "$HOME/.local/bin/ctf-claude"

say "done"
echo "Make sure ~/.local/bin is on your PATH, then:"
echo "  ctf-codex                       # launch Codex (lean), or: ctf-claude"
echo "  ctf-codex mcp list              # should list r2 + wireshark"
echo "  python selftest/gen_artifacts.py && ctf-codex exec --skip-git-repo-check 'solve challenges/dryrun'"
