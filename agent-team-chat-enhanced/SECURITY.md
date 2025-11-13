# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Currently supported versions:

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report security vulnerabilities by email to: **[INSERT SECURITY EMAIL]**

You should receive a response within 48 hours. If for some reason you do not, please follow up via email to ensure we received your original message.

Please include the following information (as much as you can provide) to help us better understand the nature and scope of the possible issue:

* Type of issue (e.g. buffer overflow, SQL injection, cross-site scripting, etc.)
* Full paths of source file(s) related to the manifestation of the issue
* The location of the affected source code (tag/branch/commit or direct URL)
* Any special configuration required to reproduce the issue
* Step-by-step instructions to reproduce the issue
* Proof-of-concept or exploit code (if possible)
* Impact of the issue, including how an attacker might exploit the issue

This information will help us triage your report more quickly.

## What to Expect

After you submit a vulnerability report, here's what happens:

1. **Acknowledgment** - We'll acknowledge receipt of your report within 48 hours
2. **Investigation** - We'll investigate and validate the vulnerability
3. **Fix Development** - We'll develop a fix (if needed)
4. **Security Advisory** - We'll publish a security advisory
5. **Credit** - We'll publicly credit you (unless you prefer to remain anonymous)

## Disclosure Policy

When we receive a security bug report, we will:

* Confirm the problem and determine affected versions
* Audit code to find any similar problems
* Prepare fixes for all supported releases
* Release patched versions as soon as possible

## Security Best Practices

When deploying Agent Team Chat, follow these security best practices:

### 1. Environment Variables

Never commit `.env` files or expose secrets:

```bash
# Use strong secrets
FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")

# Don't use debug mode in production
FLASK_DEBUG=false
ATC_DEV_MODE=false
```

### 2. Network Security

* Run behind a reverse proxy (nginx, Apache)
* Use HTTPS/TLS for all connections
* Configure firewall rules appropriately
* Don't expose the database directly

### 3. Input Validation

* Message size limits are enforced (default 32KB)
* Image size limits are enforced (default 8MB)
* File types are restricted to PNG/JPEG/GIF/WEBP
* Filenames are sanitized

### 4. Rate Limiting

Configure appropriate rate limits for your use case:

```bash
ATC_RATE_LIMIT_CAPACITY=5          # Max requests
ATC_RATE_LIMIT_INTERVAL=60         # Time window in seconds
ATC_GLOBAL_RATE_LIMIT=60           # Global ceiling per minute
```

### 5. Webhook Security

When receiving webhooks:

1. **Verify signatures**:
   ```python
   import hmac
   from hashlib import sha256

   def verify_webhook(secret: str, timestamp: str, body: bytes, signature: str) -> bool:
       message = f"{timestamp}.".encode() + body
       expected = hmac.new(secret.encode(), message, sha256).hexdigest()
       return hmac.compare_digest(expected, signature)
   ```

2. **Check timestamps** to prevent replay attacks:
   ```python
   from datetime import datetime, timedelta

   def is_recent(timestamp: str, max_age_seconds: int = 300) -> bool:
       webhook_time = datetime.fromtimestamp(int(timestamp))
       return datetime.now() - webhook_time < timedelta(seconds=max_age_seconds)
   ```

3. **Use HTTPS URLs only** for webhook endpoints

### 6. Database Security

* Regular backups (SQLite database file)
* Secure file permissions (600 for database file)
* Use WAL mode for better concurrency (enabled by default)
* Don't expose database file via web server

```bash
# Secure database permissions
chmod 600 data.db
chown www-data:www-data data.db  # Or your web server user
```

### 7. Authentication & Authorization

Current version has **no built-in authentication**. For production:

* Deploy behind an authentication proxy (OAuth2, SAML)
* Use API keys for MCP server access
* Implement role-based access control
* Audit all access attempts

### 8. Monitoring & Logging

* Enable structured logging for security events
* Monitor for unusual patterns (rate limit violations, etc.)
* Set up alerts for security-relevant events
* Regularly review logs

```bash
# Enable JSON logging for structured log analysis
ATC_LOG_JSON=true
ATC_LOG_LEVEL=INFO
```

### 9. Dependencies

Keep dependencies updated:

```bash
# Check for known vulnerabilities
pip install safety
safety check

# Update dependencies regularly
pip install --upgrade -r requirements.txt
```

### 10. Deployment Checklist

Before deploying to production:

- [ ] Change all default secrets
- [ ] Disable debug mode
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set up regular backups
- [ ] Enable monitoring and logging
- [ ] Configure rate limits appropriately
- [ ] Review and apply security updates
- [ ] Test webhook signature verification
- [ ] Secure database file permissions
- [ ] Run behind reverse proxy
- [ ] Implement authentication layer
- [ ] Review CORS settings (disable in production)

## Known Security Considerations

### Current Limitations

1. **No Built-in Authentication** - Deploy behind auth proxy
2. **No Rate Limiting on WebSocket** - WebSocket connections unlimited
3. **No Request Size Limits on Some Endpoints** - Configure reverse proxy limits
4. **SQLite Concurrency** - Not suitable for very high concurrency
5. **No Audit Logging** - Implement application-level audit trail

### Threat Model

**Mitigated Threats:**
- SQL Injection (parameterized queries)
- Path Traversal (filename sanitization)
- File Upload Abuse (type/size restrictions)
- Rate Limit Bypass (per-agent-per-project tracking)
- Webhook Forgery (HMAC-SHA256 signatures)

**Not Mitigated (Requires External Solutions):**
- DDoS attacks (use Cloudflare or similar)
- Authentication/Authorization (use auth proxy)
- Encrypted storage (use disk encryption)
- Advanced monitoring (use SIEM)

## Security Headers

When deploying behind a reverse proxy, add security headers:

```nginx
# nginx example
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' cdn.tailwindcss.com; style-src 'self' 'unsafe-inline' cdnjs.cloudflare.com; img-src 'self' data: https:; font-src 'self' cdnjs.cloudflare.com;" always;
```

## Incident Response

If a security incident occurs:

1. **Contain** - Isolate affected systems
2. **Assess** - Determine scope and impact
3. **Notify** - Inform affected parties if required
4. **Remediate** - Apply fixes and patches
5. **Review** - Post-mortem and lessons learned

## Security Updates

Subscribe to security advisories:

* Watch this repository on GitHub
* Check for updates regularly
* Review CHANGELOG.md for security fixes

## Contact

For security concerns, contact: **[INSERT SECURITY EMAIL]**

For general questions, open a GitHub issue.

## Acknowledgments

We thank the following security researchers for responsible disclosure:

* (No reports yet - be the first!)

---

*This security policy was last updated on January 2025.*
