#!/usr/bin/env python3
"""Render inline ovpn files with fixed-IP mappings for a batch of clients."""
import argparse
import json
import os
import re
import subprocess
import sys

TPL_DEFAULT = os.path.join(os.path.dirname(__file__), "templates", "client.ovpn.tpl")


def render(template, values):
    out = template
    for key, value in values.items():
        out = out.replace("{{%s}}" % key, str(value))
    leftover = re.findall(r"\{\{(\w+)\}\}", out)
    if leftover:
        raise ValueError("unresolved template variables: %s" % sorted(set(leftover)))
    return out


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def modulus_of(path, cert=True):
    if cert:
        cmd = ["openssl", "x509", "-in", path, "-noout", "-modulus"]
    else:
        cmd = ["openssl", "rsa", "-in", path, "-noout", "-modulus"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", required=True)
    ap.add_argument("--template", default=TPL_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify", action="store_true", help="check cert/key modulus only")
    args = ap.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    template = read_file(args.template)
    pki = cfg["pki_dir"]
    static_dir = cfg["staticclients_dir"]
    out_dir = cfg["output_dir"]

    names = ["cl%d" % n for n in range(cfg["start"],
                                        cfg["start"] + cfg["count"])]
    problems = []

    for name in names:
        ip = "%s.%d" % (cfg["subnet_prefix"], int(name[2:]))
        crt = os.path.join(pki, "issued", name + ".crt")
        key = os.path.join(pki, "private", name + ".key")

        if args.verify:
            m1, m2 = modulus_of(crt), modulus_of(key)
            if not m1 or m1 != m2:
                problems.append("%s: cert/key modulus mismatch" % name)
            continue

        if args.dry_run:
            print("[dry-run] %s -> %s (%s)" % (name, ip, os.path.join(out_dir, name + ".ovpn")))
            continue

        content = render(template, dict(
            CA_CRT=read_file(os.path.join(pki, "ca.crt")),
            CLIENT_CRT=read_file(crt),
            CLIENT_KEY=read_file(key),
            TLS_CRYPT=read_file(os.path.join(pki, cfg["tls_crypt_key"])),
            REMOTE_HOST=cfg["server_host"],
            REMOTE_PORT=cfg["server_port"],
        ))
        os.makedirs(out_dir, exist_ok=True)
        os.makedirs(static_dir, exist_ok=True)
        with open(os.path.join(out_dir, name + ".ovpn"), "w", encoding="utf-8") as f:
            f.write(content)
        with open(os.path.join(static_dir, name), "w", encoding="utf-8") as f:
            f.write("ifconfig-push %s 255.255.255.0\n" % ip)

    if problems:
        for p in problems:
            print("ERROR: " + p, file=sys.stderr)
        return 1
    print("OK: %d client(s) processed" % len(names))
    return 0


if __name__ == "__main__":
    sys.exit(main())
