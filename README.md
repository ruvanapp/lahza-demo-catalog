# Lahza APK service

The image serves the signed Lahza 1.3.0 APK on container port 80. Use a dedicated Coolify application and hostname. TLS belongs to the external ingress. The container needs no host port mapping, mounts, database, or credentials.

- Download page `/`
- APK and checksum `/Lahza.apk` and `/Lahza.apk.sha256`
- Health endpoint `/healthz`

The APK is the published 49,650-byte release artifact. SHA-256 is `319a49a4c015cc08aa3c291d3170be3821a626796ef2ae5a24f10d72431fdf0e`.

## Coolify and external routing

Use a dedicated Coolify project and one new Compose resource. The only two
containers are `lahza-web` and `lahza-tunnel`. They need only the automatic
network for this resource. Keep Predefined Network off. The Compose file has
no host port mappings, mounts, or persistent data.

Create a separate Cloudflare Tunnel for this resource and enter its token
as a new Coolify runtime secret called `LAHZA_TUNNEL_TOKEN`. Assign
`lahza-download.adsmino.com` only after confirming there is no explicit
existing route for that hostname. Set its origin service to
`http://lahza-web:80`. Keep the current Coolify proxy, tunnels, Access
policies, and applications in place.

The outside-check workflow does not run on the first branch push. After
the URL is live, committing a new `.verify-outside` marker to this branch
triggers one download from a GitHub-hosted runner and checks the APK hash.

- [Coolify service networking](https://coolify.io/docs/services/configuration/networking)
- [Cloudflare Tunnel public hostnames](https://developers.cloudflare.com/tunnel/concepts/routing/)
