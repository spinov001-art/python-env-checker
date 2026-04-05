# Python Env Checker

Zero-dependency .env file validator — find missing vars, detect secrets, generate .env.example.

> **The Story:** Production went down because someone deployed with `DATABASE_URL=`. The value was empty. No error at startup, just silent failures at 3 AM. This tool catches that before deploy.

## Features

- **Validate .env format** — detect spaces, empty values, duplicates, missing quotes
- **Compare .env vs .env.example** — find missing variables before deploy
- **Generate .env.example** — auto-strip secrets, keep structure
- **Check required vars** — CI/CD gate for mandatory config
- **Secrets audit** — find sensitive values, check .gitignore
- **Zero dependencies** — pure Python 3

## Quick Start

```bash
# Check .env for issues
python env_checker.py check .env

# Compare .env.example with .env
python env_checker.py compare .env.example .env

# Generate .env.example from .env (strips secrets)
python env_checker.py generate .env

# Verify required variables exist and have values
python env_checker.py required .env DATABASE_URL API_KEY SECRET_KEY

# Audit for sensitive values
python env_checker.py secrets .env
```

## Output Example

```
📋 Environment Check: .env
   Variables found: 12

⚠️  Warnings (2):
   Line 5: space_around_equals — DB_HOST = localhost
   Line 9: empty_value — REDIS_URL=

✅ Variables:
   API_KEY=sk-***yz
   DATABASE_URL=postgres://localhost:...
   DEBUG=true
   REDIS_URL=
```

## Use Cases

- **CI/CD pipeline** — gate deployments on required env vars
- **Onboarding** — new devs run `compare` to see what's missing
- **Security review** — audit `.env` for leaked secrets
- **Documentation** — auto-generate `.env.example` for README
- **Pre-deploy check** — catch empty values before they cause outages

## More Python Tools

- [python-backup-tool](https://github.com/spinov001-art/python-backup-tool) — incremental backups
- [python-hash-checker](https://github.com/spinov001-art/python-hash-checker) — file integrity verification
- [python-system-monitor](https://github.com/spinov001-art/python-system-monitor) — system monitoring
- [awesome-cli-tools-2026](https://github.com/spinov001-art/awesome-cli-tools-2026) — 50+ CLI tools

## License

MIT


---

## Need a Custom Tool Built?

I build **production-ready scrapers, APIs, and data tools** — 78+ deployed on Apify, 270+ open-source repos.

📧 **[spinov001@gmail.com](mailto:spinov001@gmail.com)** — **$250 flat rate, 48h delivery.** Describe your project, get a free estimate in 2 hours.

🔧 **[Browse 78+ ready-made tools on Apify →](https://apify.com/knotless_cadence)**

