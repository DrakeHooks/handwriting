# handwriting.drakehooks.com

The portfolio container uses the original site design and the original TensorFlow checkpoint. It does not import the Heroku or Spotify configuration. No third-party accounts or keys are required to render handwriting.

## Deploy to an existing Docker host

The `portfolio-deploy` workflow builds and smoke-tests the image before publishing it to the private GitHub Container Registry. Use a GitHub account that can read the package to log in to GHCR with a token scoped to `read:packages`. Keep the token out of shell history. Do not make the repository or image public.

From an authenticated checkout of this branch on the intended Docker host:

```sh
docker compose -f compose.portfolio.yml up -d --pull always --wait
curl -fsS http://127.0.0.1:8098/healthz
```

No database or persistent volume is needed. Keep the default loopback binding if Cloudflare Tunnel runs in the same network namespace. If the existing tunnel runs on another machine or outside this guest, use `HANDWRITING_BIND` with the Docker host's LAN IP and allow only the connector through the firewall. Do not forward port 8098 on your router.

In the [Cloudflare dashboard](https://dash.cloudflare.com/), add a published application on the existing tunnel for `handwriting.drakehooks.com`, using HTTP and port 8098 at that origin. Only change this new hostname. If your tunnel is locally managed, add the equivalent ingress entry before the catch-all and add the hostname's DNS route. Do not change the apex site or unrelated routes.

## Verify it

Visit the HTTPS homepage without signing in, type a short phrase, and check that it becomes handwriting. Also run `HANDWRITING_URL=https://handwriting.drakehooks.com python3 tests/smoke_portfolio.py` to check the model, assets and health end to end.

For a local build when the registry isn't available: `docker build -f Dockerfile.portfolio -t ghcr.io/drakehooks/handwriting-portfolio:portfolio .` then use the same Compose command with `--pull never`. A prebuilt image is preferred on the Proxmox host.
