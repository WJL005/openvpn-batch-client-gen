# OpenVPN batch client generator

批量签发客户端证书、绑定固定 IP、生成内嵌证书的 ovpn 文件。适合一次生成几十到几百个客户端。

全部为占位符示例，**不包含任何真实证书或私钥**。

## 设计要点

1. **CN 显式传入**：easy-rsa 的 `vars` 常写死 `EASYRSA_REQ_CN=server`，必须用 `--req-cn=<name>` 覆盖，否则签出同名证书
2. **固定 IP 绑定**：`staticclients/<client>` 写 `ifconfig-push <IP> <MASK>`
3. **modulus 校验**：签完检查证书与私钥 modulus 一致，避免"证书私钥不匹配"
4. **容器内直接调用 easyrsa**：不要把脚本放进容器后又 `docker exec`（容器里没有 docker）
5. **误签只删 index.txt 条目**：绝不 `revoke server`

## 目录

- `gen_clients.py` — 主生成器（渲染 ovpn + 写 staticclients + 校验）
- `scripts/sign_client.sh` — 容器内签发单个客户端
- `templates/client.ovpn.tpl` — ovpn 模板（占位符）
- `examples/config.example.json` — 配置示例

## 使用

```bash
# 1. 复制示例配置，改成自己的参数
cp examples/config.example.json config.json

# 2. 在容器内逐个签发（或用自己的 PKI 流程）
EASYRSA_DIR=/usr/share/easy-rsa PKI_DIR=/etc/openvpn/pki \
  scripts/sign_client.sh cl100

# 3. 生成 ovpn 与固定 IP 映射（--dry-run 只看不写）
python3 gen_clients.py --config config.json --dry-run
python3 gen_clients.py --config config.json

# 4. 校验证书与私钥是否匹配
python3 gen_clients.py --config config.json --verify
```

## 配置字段

| 字段 | 说明 |
|---|---|
| `server_host` | 服务端域名/IP（占位符 `vpn-a.example.com`） |
| `server_port` | UDP 端口，如 910 |
| `start` / `count` | 客户端序号起止，如 100 / 100 |
| `subnet_prefix` | 网段前三段，如 `10.10.71` |
| `pki_dir` | easy-rsa PKI 目录 |
| `staticclients_dir` | 固定 IP 映射目录 |
| `output_dir` | ovpn 输出目录 |
| `tls_crypt_key` | tls-crypt 密钥文件名 |

## 安全提示

生成的 ovpn 内嵌**明文私钥**，按敏感文件保管，绝不提交到 git（`.gitignore` 已排除 `*.ovpn`）。

## License

MIT
