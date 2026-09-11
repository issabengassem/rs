# ReserveCut production deployment

The production host uses Nginx for the React SPA and proxies backend traffic to Spring Boot on `127.0.0.1:8080`.

## Required environment

Configure these values in the backend service environment rather than committing them:

- `DATABASE_URL`, `DB_USERNAME`, `DB_PASSWORD`
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- `ALLOWED_ORIGINS=https://reservecut.me,https://www.reservecut.me`
- `FRONTEND_URL=https://reservecut.me`
- `PORT=8080`
- Cloudinary and email credentials when those integrations are enabled

## Build and install

```bash
cd backend
./mvnw clean test package
sudo systemctl stop reservecut-backend
sudo install -m 0644 target/backend-0.0.1-SNAPSHOT.jar /opt/reservecut/backend.jar
sudo systemctl start reservecut-backend
```

Build the frontend and copy `frontend/build/` to `/var/www/reservecut/`. The frontend may use same-origin `/api`; Nginx owns the production proxy boundary.

Install the supplied Nginx configuration:

```bash
sudo install -m 0644 deploy/nginx/reservecut.conf /etc/nginx/sites-available/reservecut
sudo ln -sfn /etc/nginx/sites-available/reservecut /etc/nginx/sites-enabled/reservecut
sudo nginx -t
sudo systemctl reload nginx
```

If TLS is defined in a separate Certbot-managed server block, merge the three proxy locations from `deploy/nginx/reservecut.conf` into that HTTPS block. Do not put `try_files ... /index.html` inside `/api/`.

## Post-deploy smoke checks

```bash
curl -i -H 'Accept: application/json' https://reservecut.me/api/health
curl -i -H 'Accept: application/json' https://reservecut.me/api/users/999999
curl -i -X POST -H 'Accept: application/json' -H 'Content-Type: application/json' -d '{}' https://reservecut.me/api/reviews
```

Expected results are JSON `200`, JSON `401`, and JSON `401`. None may return `302` or `text/html`.

After deployment, generate a fresh JWT and update the TestSprite backend project's static Bearer credential immediately before rerunning. Static JWTs expire; recurring auto-auth is preferable when available.
