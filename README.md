# Lahza APK service

The image serves the signed Lahza 1.3.0 APK on container port 80. Use a dedicated Coolify application and hostname. TLS belongs to the external ingress. The container needs no host port mapping, mounts, database, or credentials.

- Download page `/`
- APK and checksum `/Lahza.apk` and `/Lahza.apk.sha256`
- Health endpoint `/healthz`

The APK is the published 49,650-byte release artifact. SHA-256 is `319a49a4c015cc08aa3c291d3170be3821a626796ef2ae5a24f10d72431fdf0e`.

## Coolify and external routing

This branch supplies a single static NGINX service on internal port 80.
It publishes no host ports and includes no tunnel credentials or volumes.
Use the existing Cloudflare wildcard transport to the Coolify proxy, and
create a domain scoped only to the new service, with the internal origin
using HTTP on port 80. Cloudflare terminates the public HTTPS connection
on `lahza-download.adsmino.com`. Leave the existing tunnel and DNS as they
are.

The outside-check workflow runs only after a commit updates
`.verify-outside` on this branch. It independently downloads the APK
from the public HTTPS endpoint and verifies its SHA-256 on a GitHub runner.
