#!/usr/bin/env python3
"""Generate deterministic dry-run CTF challenges (a self-test for the toolchain).

Writes three tiny challenges (RE crackme, forensics pcap, RSA crypto) plus their
expected flags into <workspace>/challenges/dryrun/. Point an agent at that dir and a
correctly-provisioned kit should recover all three flags. Workspace defaults to the
repo root; override with the CTF_HOME env var.
"""
import os, subprocess, sys

CTF_HOME = os.environ.get("CTF_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(CTF_HOME, "challenges", "dryrun")
os.makedirs(OUT, exist_ok=True)

# --- 1) RE crackme: flag XOR 0x5a, reconstructed at runtime (strings won't reveal it) ---
re_flag = b"flag{r2_mcp_decompile_works}"
key = 0x5a
enc = ", ".join(f"0x{b ^ key:02x}" for b in re_flag)
c_src = f"""#include <stdio.h>
#include <string.h>
int main(void) {{
    unsigned char e[] = {{ {enc} }};
    char f[64]; size_t n = sizeof(e);
    for (size_t i = 0; i < n; i++) f[i] = e[i] ^ 0x5a;
    f[n] = 0;
    char buf[64];
    printf("Password: ");
    if (scanf("%63s", buf) == 1 && strcmp(buf, "opensesame") == 0)
        printf("%s\\n", f);
    else
        printf("Access denied\\n");
    return 0;
}}
"""
with open(f"{OUT}/crackme.c", "w") as fh:
    fh.write(c_src)

cc = next((c for c in ("cc", "clang", "gcc-14", "gcc") if subprocess.run(["which", c], capture_output=True).returncode == 0), None)
if cc:
    r = subprocess.run([cc, "-O0", "-o", f"{OUT}/crackme", f"{OUT}/crackme.c"], capture_output=True, text=True)
    print(f"compile crackme: {'OK' if r.returncode == 0 else 'FAIL ' + r.stderr}")
else:
    print("compile crackme: no C compiler found")

# strings sanity: flag must NOT be plainly visible
s = subprocess.run(["strings", f"{OUT}/crackme"], capture_output=True, text=True).stdout if os.path.exists(f"{OUT}/crackme") else ""
print("flag hidden from strings:", "YES" if b"flag{".decode() not in s else "NO (too easy)")

# --- 2) Forensics pcap: flag inside an HTTP request ---
pcap_flag = "flag{wireshark_mcp_pcap_works}"
try:
    from scapy.all import Ether, IP, TCP, Raw, wrpcap
    payload = (f"GET /api/login?user=admin&token={pcap_flag} HTTP/1.1\r\n"
               "Host: ctf.local\r\nUser-Agent: curl/8\r\nAccept: */*\r\n\r\n")
    pkts = [
        Ether()/IP(src="10.0.0.5", dst="10.0.0.1")/TCP(sport=44321, dport=80, flags="S", seq=1000),
        Ether()/IP(src="10.0.0.1", dst="10.0.0.5")/TCP(sport=80, dport=44321, flags="SA", seq=5000, ack=1001),
        Ether()/IP(src="10.0.0.5", dst="10.0.0.1")/TCP(sport=44321, dport=80, flags="PA", seq=1001, ack=5001)/Raw(load=payload),
        Ether()/IP(src="10.0.0.1", dst="10.0.0.5")/TCP(sport=80, dport=44321, flags="PA", seq=5001, ack=1001+len(payload))/Raw(load="HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nok"),
    ]
    wrpcap(f"{OUT}/capture.pcap", pkts)
    print("pcap: OK")
except Exception as e:
    print(f"pcap: FAIL {e}")

# --- 3) Crypto RSA: p, q, e, c provided (tests the pycryptodome stack) ---
try:
    from Crypto.Util.number import getPrime, bytes_to_long, inverse
    crypto_flag = b"flag{crypto_stack_rsa_works}"
    p = getPrime(256); q = getPrime(256); n = p * q; e = 65537
    m = bytes_to_long(crypto_flag)
    c = pow(m, e, n)
    with open(f"{OUT}/rsa.txt", "w") as fh:
        fh.write(f"n = {n}\ne = {e}\nc = {c}\np = {p}\nq = {q}\n")
    print("rsa: OK")
except Exception as e:
    print(f"rsa: FAIL {e}")

# README so the agent (and you) know the expected flags for verification
with open(f"{OUT}/EXPECTED_FLAGS.txt", "w") as fh:
    fh.write("crackme  -> flag{r2_mcp_decompile_works}\n")
    fh.write("capture.pcap -> flag{wireshark_mcp_pcap_works}\n")
    fh.write("rsa.txt  -> flag{crypto_stack_rsa_works}\n")
print("artifacts in", OUT)
