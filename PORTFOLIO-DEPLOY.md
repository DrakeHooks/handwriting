# handwriting.drakehooks.com

The portfolio container uses the site's original design and TensorFlow checkpoint. It does not include the old Heroku or Spotify server configuration. No third-party keys are required to render handwriting.

## Install the verified build

Open the [build workflow](https://github.com/DrakeHooks/handwriting/actions/workflows/portfolio.yml?query=branch%3Aportfolio-deploy) and use the `handwriting-verified-image` artifact from the latest successful run. The artifact is private and requires repository access. Download and extract it to a dedicated directory on the Docker host, such as `/opt/handwriting`. The use of a prebuilt image avoids running a TensorFlow build on Proxmox.

Run from the extracted directory on the Docker host:

```sh
sha256sum -c SHA256SUMS && docker load -i handwriting-image.tar.gz && docker compose -f compose.portfolio.yml up -d --pull never --wait && curl -fsS http://127.0.0.1:8098/healthz
```

No database or persistent volume is needed. Leave the default loopback binding if Cloudflare Tunnel runs in this network namespace. If the existing tunnel is on another machine or outside this guest, set `HANDWRITING_BIND` to the Docker host’s LAN IP, limit ingress to the connector, and check health against that IP instead. Do not forward port 8098 on your router.

In the [Cloudflare dashboard](https://dash.cloudflare.com/), add a published application on the existing tunnel for `handwriting.drakehooks.com`, using HTTP and port 8098 at that origin. Only change the new hostname. For a locally managed tunnel, add an equivalent ingress entry before the catch-all and create the hostname’s DNS route. Do not change the apex site or unrelated routes.

## Verify

Visit the HTTPS homepage in a signed-out tab, type a short phrase, and check that it becomes handwriting. Run `HANDWRITING_URL=https://handwriting.drakehooks.com python3 tests/smoke_portfolio.py` from a repository checkout to check the model, assets and health end to end.

If the artifact expires, build from an authenticated checkout: `docker build -f Dockerfile.portfolio -t handwriting-portfolio:verified .` Then use the same Compose file with `--pull never`.
