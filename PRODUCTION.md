# Deployment candidate — not approved for public release

This revision retains Flask, SQLite, vanilla JavaScript and Waitress. It adds GitHub Actions CI, immutable commit-tagged GHCR images, Caddy HTTPS, Docker health checks and basic rollback. It does not implement the previously proposed Next.js/PostgreSQL architecture or all commercial features.

## Setup
1. Create a private GitHub repository and push these files to main. Create a production environment with required reviewer approval; do not approve public deployment until the release gates below are met.
2. Provision a Linux server with Docker Engine and Compose v2, SSH, and a domain pointing to its IP. Allow inbound 80/443 and restricted SSH. Create a deployment account with Docker access (equivalent to root privileges).
3. On the server create ~/fitledger/.env with DOMAIN=your.domain and USDA_API_KEY=your_key; chmod 600. Authenticate Docker to GHCR using a read-packages token if the image is private.
4. Configure GitHub production environment secrets DEPLOY_HOST, DEPLOY_USER, DEPLOY_SSH_KEY and DEPLOY_KNOWN_HOSTS (verified server host key). Never commit secrets.
5. Push main. The workflow tests, builds, publishes and waits for deployment approval. Caddy obtains HTTPS certificates when DNS and firewall are correct.
6. For local use: copy .env.example to .env, set USDA_API_KEY, then docker compose up --build -d; visit http://localhost:8000.

## Release gates still open
Runtime tests and Docker build have not run in the authoring environment. Verify CI, staging, browser tests, real USDA results and restore drills. Implement complete food reconciliation, adaptive coaching, recipe builder, barcode scanning, advanced training, admin, email verification, recovery, rate limiting, secure browser sessions, audit and privacy controls. Review dependencies and obtain independent security review. Do not accept public users before these gates are closed.

## Operations
The release script restores the previous image on failed app health checks, not the previous database or proxy configuration. Back up the SQLite database using SQLite online backup API before deployments; store encrypted copies offsite and test restores. The production compose project uses a persistent volume. Never run down -v on production. Monitor disk, errors and certificate renewal. The health check only verifies database access, not USDA availability.
