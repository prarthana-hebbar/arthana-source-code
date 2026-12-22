ARTHANA
Run:   python3 server.py      then open http://localhost:8000   (Python 3.8+, nothing to install)
Accounts and saved looks are stored in arthana.db (created on first run). Keep it private.
Password reset: the link prints in the terminal unless SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM are set.
Going online: needs a host that runs Python with a persistent disk, behind HTTPS. Set HOST=0.0.0.0, PORT and BASE_URL=https://your-domain.
Behind a proxy, all visitors share one login rate limit.
Images are in assets/. Open the site through server.py, not by double-clicking index.html.
