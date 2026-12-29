#!/usr/bin/env bash
# Worker toolchain preflight.
#
# The worker image runs the agent's Bash tool in sandbox mode, so every binary
# and wordlist the worker skills document must exist there, not only in the
# panel image. This script checks them without touching the network.
#
# Run against the worker image (as the runtime user 10001, with a writable HOME
# tmpfs like the runner gives it):
#   docker run --rm --read-only \
#     --tmpfs /tmp --tmpfs /home/exec:rw,uid=10001,gid=10001,mode=0755 \
#     -v "$PWD/scripts/worker-preflight.sh:/mnt/extra/worker-preflight.sh:ro" \
#     --entrypoint bash ghcr.io/baarai/artex-worker:0.7.2 /mnt/extra/worker-preflight.sh
#
# Exit code 0 = all present, 1 = at least one missing (printed as MISS).
set -u

missing=0
ok()   { printf 'ok    %s\n' "$*"; }
miss() { printf 'MISS  %s\n' "$*"; missing=1; }

# Web / recon / scan / credential / OSINT / binary / k8s / browser.
for b in nuclei httpx subfinder katana dalfox sqlmap ffuf nmap bbot \
         hydra hashcat john ncrack sshpass ssh-audit \
         whois dig curl wget jq git sqlite3 xxd \
         strings readelf objdump file strace gdb radare2 ltrace \
         kubectl trivy kube-bench \
         node npm playwright-cli \
         python3 perl; do
  if command -v "$b" >/dev/null 2>&1; then ok "bin $b"; else miss "bin $b"; fi
done

# Python modules used by scripts and skills (system python3).
python3 - <<'EOF' || missing=1
import importlib, sys
mods = ["requests", "bs4", "lxml", "yaml", "jinja2", "tqdm", "scapy", "impacket", "paramiko", "frida"]
bad = []
for m in mods:
    try:
        importlib.import_module(m)
    except Exception as e:
        bad.append("%s (%s)" % (m, type(e).__name__))
if bad:
    print("MISS  py-module " + ", ".join(bad))
    sys.exit(1)
print("ok    py-modules " + " ".join(mods))
EOF

# Data the skills document: baked nuclei templates, bundled + credential wordlists,
# sqlmap tree, bbot venv + shared deps.
for p in /opt/nuclei-templates /opt/sqlmap/sqlmap.py /opt/bbot/bin/bbot /opt/bbot-deps \
         /etc/kube-bench/cfg /opt/ms-playwright \
         /opt/wordlists/common.txt /opt/wordlists/api.txt \
         /opt/wordlists/params.txt /opt/wordlists/subdomains.txt \
         /opt/wordlists/passwords/10k-most-common.txt \
         /opt/wordlists/passwords/xato-100000.txt \
         /opt/wordlists/passwords/pwdb-top-100000.txt \
         /opt/wordlists/usernames/top-usernames-shortlist.txt \
         /opt/wordlists/usernames/cirt-default-usernames.txt; do
  if [ -e "$p" ]; then ok "path $p"; else miss "path $p"; fi
done

# nuclei must see its templates with no network and no $HOME.
t="$(nuclei -tl -silent -duc 2>/dev/null | wc -l)"
if [ "${t:-0}" -gt 10000 ]; then ok "nuclei templates visible: $t"; else miss "nuclei templates visible: ${t:-0}"; fi

# bbot must start with the preinstalled shared deps and load modules offline
# (dry-run only: no scan, no target contact).
if bbot --version >/dev/null 2>&1; then ok "bbot --version"; else miss "bbot --version"; fi
if timeout 120 bbot --dry-run -t example.com -m wayback,crt --no-deps >/dev/null 2>&1; then
  ok "bbot dry-run (wayback,crt)"
else
  miss "bbot dry-run (wayback,crt)"
fi

# Version-only checks for the binary/k8s/browser tools (no network, no kubeconfig).
for c in "kubectl version --client" "trivy --version" "kube-bench version" "node --version" "npm --version" "playwright-cli --help"; do
  if timeout 60 $c >/dev/null 2>&1; then ok "run $c"; else miss "run $c"; fi
done

exit "$missing"
