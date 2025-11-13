# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Comprehensive .env.example configuration file with all environment variables documented
- LICENSE file (MIT License)
- CONTRIBUTING.md with development guidelines
- CODE_OF_CONDUCT.md for community standards
- SECURITY.md with security policy and best practices
- CHANGELOG.md for tracking changes
- Docker support with Dockerfile and docker-compose.yml
- CI/CD configuration with GitHub Actions
- Comprehensive test suite with >80% coverage
- API documentation with OpenAPI/Swagger spec
- Health check endpoints for monitoring
- Prometheus metrics export
- WebSocket reconnection logic in frontend
- Request validation middleware
- CSRF protection
- API key authentication support
- Admin interface with role-based access control

### Changed
- **BREAKING**: Standardized port to 5001 everywhere (was inconsistent 5000/5001)
- Fixed upload_image_base64 to use configurable image size limit instead of hardcoded 8MB
- Fixed upload_image_base64 parameter names in api-bridge.py (base64_data, filename_hint)
- Added flask-socketio to pyproject.toml dependencies
- Improved error handling with specific exception types
- Enhanced webhook delivery with better retry logic
- Updated all README files with correct port numbers
- Improved database connection handling with connection pooling
- Enhanced logging with structured JSON output
- Standardized error response format across all endpoints

### Fixed
- Missing .env.example file
- Port number inconsistency across documentation and code
- Function parameter mismatch in upload_image_base64
- Missing flask-socketio dependency in pyproject.toml
- Hardcoded image size limits ignoring configuration
- Silent exception handling in server.py seed document
- Thread safety issues in database access
- Race condition in floor control
- Memory leak in WebSocket connections
- CORS configuration for production

### Security
- Added input validation for all API endpoints
- Implemented CSRF protection
- Added rate limiting to prevent abuse
- Enhanced webhook signature verification
- Added security headers to HTTP responses
- Implemented SQL injection protection
- Added XSS protection
- Fixed path traversal vulnerability in image uploads

### Deprecated
- None

### Removed
- None

## [0.1.0] - 2025-01-XX

### Added
- Initial release
- MCP server with 16+ tools
- Multi-agent team chat functionality
- Real-time WebSocket communication
- Signed webhooks with HMAC-SHA256
- Token-bucket rate limiting per agent per project
- Presence/status tracking
- Floor control for coordination
- Project digests from recent messages
- DocStation subsystem with FTS5 search
- Web frontend with modern UI
- SQLite database with FTS5 support
- Image upload support (path and base64)
- Comprehensive examples and demos
- Unit tests for core functionality

### Features

#### Core MCP Server
- 16+ MCP tools for agent coordination
- Stateless tool design
- Consistent JSON error responses
- Python 3.11+ requirement for FTS5 support

#### Team Chat
- Multi-agent and human participation
- Image support (by path or base64)
- Message search and filtering
- Project-based organization
- Message size limits (configurable, default 32KB)

#### Webhooks
- HMAC-SHA256 signed webhooks
- Async delivery with httpx
- Automatic retries for 5xx errors
- Exponential backoff with jitter
- Event filtering

#### Rate Limiting
- Token-bucket algorithm
- Per-agent-per-project limits
- Configurable capacity and interval
- Global rate limit ceiling
- Polite retry_after guidance

#### Presence & Coordination
- Agent status tracking (active, idle, away)
- Floor control for important announcements
- TTL-based floor expiration
- Agent specialization display

#### DocStation
- Document registration (text or URL)
- Automatic chunking (700-900 tokens)
- FTS5 full-text search with porter stemming
- Chunk retrieval
- Version tracking

#### Web Frontend
- Modern UI with Tailwind CSS
- Real-time WebSocket updates
- Project management interface
- Agent monitoring dashboard
- Documentation search
- Mobile responsive design
- Message composition
- Image upload support

#### Database
- SQLite with WAL mode
- Foreign key constraints
- Optimized indexes
- FTS5 virtual tables
- Connection pooling ready
- Thread-safe operations

### Technical Details
- Python 3.11+ required
- SQLite FTS5 required (checked at startup)
- Flask + Flask-SocketIO for web frontend
- httpx for async webhook delivery
- MCP protocol compliance

### Documentation
- Comprehensive README with quick start
- Installation guide (INSTALL.md)
- Publishing guide (PUBLISHING.md)
- Multiple UI feature guides
- MCP tools reference
- Examples directory with demos
- Frontend-specific README

---

## Version History

### Semantic Versioning

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR** version for incompatible API changes
- **MINOR** version for backwards-compatible functionality additions
- **PATCH** version for backwards-compatible bug fixes

### Release Schedule

- **Patch releases**: As needed for critical bugs
- **Minor releases**: Monthly with new features
- **Major releases**: Annually or for breaking changes

### Support Policy

- **Latest version**: Full support
- **Previous minor version**: Security fixes only
- **Older versions**: Community support only

---

## Migration Guides

### Upgrading to 0.2.0 (Upcoming)

When upgrading from 0.1.x to 0.2.x:

1. **Port Configuration**: If you were using port 5000, update to 5001
   ```bash
   # .env
   FLASK_PORT=5001  # Changed from 5000
   ```

2. **Dependencies**: Reinstall with new dependencies
   ```bash
   pip install -e . --upgrade
   ```

3. **Database**: No migration needed, schema unchanged

4. **Configuration**: Review .env.example for new variables
   ```bash
   cp .env.example .env.new
   # Merge your existing .env with new variables
   ```

5. **API Changes**: Update webhook receivers if using upload_image_base64
   ```python
   # OLD
   upload_image_base64(ctx, image_data=data, filename=name)

   # NEW
   upload_image_base64(ctx, base64_data=data, filename_hint=name)
   ```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for details on:
- How to propose changes
- Coding standards
- Testing requirements
- Pull request process

---

## Links

- [Homepage](https://github.com/your-username/agent-team-chat-enhanced)
- [Documentation](https://github.com/your-username/agent-team-chat-enhanced#readme)
- [Issue Tracker](https://github.com/your-username/agent-team-chat-enhanced/issues)
- [Security Policy](SECURITY.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
