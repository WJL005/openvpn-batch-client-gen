#!/bin/sh
# Sign one client inside the OpenVPN container.
# Run this INSIDE the container: docker cp it in and exec sh, do not docker exec from inside.
set -eu

EASYRSA_DIR=${EASYRSA_DIR:-/usr/share/easy-rsa}
PKI_DIR=${PKI_DIR:-/etc/openvpn/pki}
CLIENT=${1:-}

if [ -z "$CLIENT" ]; then
  echo "usage: $0 <client-name>" >&2
  exit 2
fi

cd "$EASYRSA_DIR"
export EASYRSA_BATCH=1

# --req-cn is mandatory: vars often hardcodes EASYRSA_REQ_CN=server
./easyrsa --pki-dir="$PKI_DIR" --req-cn="$CLIENT" gen-req "$CLIENT" nopass
./easyrsa --pki-dir="$PKI_DIR" sign-req client "$CLIENT"

echo "signed: $CLIENT"
