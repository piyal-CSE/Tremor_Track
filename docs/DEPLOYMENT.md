# Production deployment

Preferred: one Linux VM with Docker Engine + Compose, a public DNS name pointing to the VM, and inbound TCP 80/443. No accounts, AI or managed database required. The VM/domain may cost money. Do not expose port 8000 publicly. Caddy terminates TLS. The private Docker subnet is 172.29.48.0/24; if it conflicts with existing networks change both the subnet and the trusted proxy IP together. Only Caddy's specific private IP is trusted for forwarded client IPs.

1. Run `npm ci`, `npm test`, `npm run build`, `python -m pytest -q`, `npm audit --audit-level=high`, and `python -m pip_audit -r requirements.txt` (install pip-audit first). Resolve findings before deployment.
2. Push clean source to GitHub; clone it on the VM. Set `SITE_DOMAIN` and `PUBLIC_ORIGIN` in a local `.env` file. Example: `SITE_DOMAIN=tremor.example.com`, `PUBLIC_ORIGIN=https://tremor.example.com`. Replace with your domain. Ensure DNS and firewall are correct.
3. Run `docker compose -f compose.production.yaml up -d --build`. Inspect `docker compose -f compose.production.yaml ps` and `docker compose -f compose.production.yaml logs --tail=100`.
4. Visit `https://YOUR_DOMAIN/` and `https://YOUR_DOMAIN/api/health`. Verify live data, impact and a temporary regional subscription. Check browser devtools on narrow screens, HTTPS and no service-worker errors.
5. Back up SQLite using its online backup API or stop the app before copying the database volume. Test restore; do not use `down -v` unless intending to destroy data. Keep browser storage and origin unchanged to preserve access to browser-specific subscriptions. Existing local databases are not automatically migrated to the VM. Monitor disk space and upstream errors; catalogue and inbox retention needs an operator policy.
6. Deploy updates with `git pull` followed by compose `up -d --build`; retain previous tagged version and backup for rollback. Do not run multiple polling instances.

Alternative: GitHub Pages frontend plus separately hosted HTTPS backend. Set repository Actions variable VITE_API_URL to the HTTPS API base ending in /api and CORS_ORIGINS on backend to the exact Pages origin. GitHub Pages cannot run Python or provide Caddy security headers. Hosting credentials are needed for actual deployment. The Pages workflow is optional if using the single-host deployment; disable it if not needed.

No live deployment, container build, PostgreSQL integration or browser smoke test was performed for this release in the creation environment.
