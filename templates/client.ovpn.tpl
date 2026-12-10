client
dev tun
proto udp
remote {{REMOTE_HOST}} {{REMOTE_PORT}}
resolv-retry infinite
nobind
persist-key
persist-tun
remote-cert-tls server
verb 3

<ca>
{{CA_CRT}}
</ca>
<cert>
{{CLIENT_CRT}}
</cert>
<key>
{{CLIENT_KEY}}
</key>
<tls-crypt>
{{TLS_CRYPT}}
</tls-crypt>
