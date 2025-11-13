# Agent Team Chat - TODO List

This document contains bugs, improvements, and discrepancies between documentation and implementation that need to be addressed.

## 🐛 Critical Bugs

### Configuration & Environment
- [ ] **Missing .env.example file** - README.md (line 40) and agent-team-chat-enhanced/README.md (line 56) both reference copying `.env.example` to `.env`, but the file does not exist in the repository
  - Location: Root should have `.env.example` with sample configuration
  - Impact: Users cannot easily configure the application
  - Fix: Create `.env.example` with documented environment variables

### Port Conflicts & Documentation Mismatch
- [ ] **Port number inconsistency** - Multiple port conflicts across codebase
  - README.md line 63: Says frontend is at `http://localhost:5000`
  - agent-team-chat-enhanced/README.md line 74: Says `http://localhost:5001`
  - frontend/api-bridge.py line 450: Uses port `5001`
  - src/agent_team_chat/frontend.py line 227: Defaults to port `5000`
  - start_ui.py line 58: Sets port to `5001`
  - Impact: User confusion about which port to use
  - Fix: Standardize on port 5001 everywhere (to avoid macOS AirPlay conflict on 5000)

### Dependency Issues
- [ ] **Missing flask-socketio in pyproject.toml**
  - Location: pyproject.toml line 24-31
  - Issue: `flask-socketio>=5.3.0` is in requirements.txt but NOT in pyproject.toml dependencies
  - Impact: WebSocket functionality breaks when installed via pip install (not -r requirements.txt)
  - Fix: Add `flask-socketio>=5.3.0` to pyproject.toml dependencies

### Function Signature Mismatches
- [ ] **upload_image_base64 parameter mismatch**
  - frontend/api-bridge.py line 275: Calls `upload_image_base64(ctx, image_data=image_data, filename=filename)`
  - src/agent_team_chat/tools.py line 262: Function signature is `upload_image_base64(ctx: ToolContext, base64_data: str, filename_hint: Optional[str] = None)`
  - Impact: API endpoint will fail with incorrect parameter name
  - Fix: Change api-bridge.py line 275 to use `base64_data` instead of `image_data`

- [ ] **upload_image_base64 missing filename parameter**
  - frontend/api-bridge.py line 275: Passes `filename=filename`
  - src/agent_team_chat/tools.py line 262: Parameter is named `filename_hint` not `filename`
  - Impact: Filename parameter is ignored, will use default
  - Fix: Change api-bridge.py to use `filename_hint` or update tools.py to accept `filename`

### Hardcoded Values vs Configuration
- [ ] **Image size limits inconsistent**
  - src/agent_team_chat/tools.py line 267: Hardcoded 8MB check `if len(data) > 8 * 1024 * 1024`
  - src/agent_team_chat/tools.py line 34-40: ToolContext has configurable `max_image_mb`
  - Impact: Configuration is ignored, always uses 8MB limit
  - Fix: Use `ctx.max_image_bytes` instead of hardcoded value

## 📚 Documentation Issues

### README Inaccuracies
- [ ] **Tool count claim unverified**
  - README.md line 14: Claims "MCP-friendly, stateless tool design"
  - server.py claims "16 tools available" but doesn't document what the 16 are
  - Actual tools in tools.py: ~23 core functions (need proper audit)
  - Fix: Document exact tool count and list all available tools

- [ ] **Missing installation step for requirements.txt**
  - README.md lines 26-29: Shows `pip install -e .` but doesn't mention requirements.txt
  - requirements.txt exists with additional dependencies
  - Impact: Users may miss critical dependencies like flask-socketio
  - Fix: Add step to install from requirements.txt or ensure pyproject.toml is complete

- [ ] **CLI entry point not documented properly**
  - pyproject.toml line 50: Defines `agent-team-chat-web` entry point
  - No documentation in README about what this does or how to use it
  - Fix: Document both CLI entry points (agent-team-chat and agent-team-chat-web)

### Missing Documentation Files
- [ ] **No CONTRIBUTING.md** - Missing contribution guidelines
- [ ] **No CHANGELOG.md** - No version history or release notes
- [ ] **No LICENSE file** - pyproject.toml says MIT license but no LICENSE file exists
- [ ] **No CODE_OF_CONDUCT.md** - Missing community guidelines
- [ ] **No SECURITY.md** - No security policy or vulnerability reporting guidelines

## 🔧 Code Quality Issues

### Error Handling
- [ ] **Generic exception handling in frontend.py**
  - Multiple locations use bare `except Exception as e:` without specific error types
  - Lines: 47, 82, 98, 116, 139, 148, 175, 188, 207
  - Impact: Harder to debug, catches errors that should propagate
  - Fix: Use specific exception types where possible

- [ ] **Silent failure in server.py**
  - Line 187: `except Exception: pass` silently ignores seed document errors
  - Impact: Hard to debug if Agent Etiquette doc fails to seed
  - Fix: Log the error at minimum

### Database Concerns
- [ ] **Thread safety in database.py**
  - Line 20: Uses `check_same_thread=False` which can be dangerous
  - Mitigated by RLock but still risky
  - Fix: Document threading model and ensure all operations are thread-safe

- [ ] **No connection pooling**
  - Single connection per Database instance
  - Impact: May not scale well with high concurrency
  - Fix: Consider connection pooling for production deployments

### API Design
- [ ] **Inconsistent error response formats**
  - Some endpoints return different error structures
  - Fix: Standardize error response format across all endpoints

- [ ] **Missing request validation**
  - Several API endpoints don't validate input types/ranges
  - Fix: Add proper request validation with clear error messages

## ✨ Feature Improvements Needed

### Configuration
- [ ] **Create .env.example with all variables**
  ```
  ATC_DB_PATH=./agent-team-chat-enhanced/data.db
  ATC_IMAGE_DIR=./agent-team-chat-enhanced/images
  ATC_RATE_LIMIT_CAPACITY=5
  ATC_RATE_LIMIT_INTERVAL=60
  ATC_GLOBAL_RATE_LIMIT=60
  ATC_MAX_MESSAGE_KB=32
  ATC_MAX_IMAGE_MB=8
  ATC_LOG_JSON=false
  FLASK_HOST=0.0.0.0
  FLASK_PORT=5001
  FLASK_DEBUG=false
  ```

### Testing
- [ ] **No test coverage for API endpoints** - Only unit tests exist
- [ ] **No integration tests for webhooks** - Webhook delivery not tested end-to-end
- [ ] **No frontend tests** - HTML/JS has no automated testing
- [ ] **Add test for .env loading** - Ensure environment variables work correctly
- [ ] **Add test for port configuration** - Ensure port settings are respected

### Deployment
- [ ] **No Docker support** - Missing Dockerfile and docker-compose.yml
- [ ] **No production deployment guide** - Only development setup documented
- [ ] **No systemd service file** - Missing service configuration for Linux
- [ ] **No reverse proxy examples** - No nginx/Apache configuration examples
- [ ] **No health check endpoint documented** - Exists in code but not in docs

### Developer Experience
- [ ] **No development setup script** - Manual setup is error-prone
- [ ] **No pre-commit hooks** - No automated code quality checks
- [ ] **No CI/CD configuration** - No GitHub Actions or similar
- [ ] **No code formatting standards documented** - Mentions black/isort but no config
- [ ] **No API documentation** - No Swagger/OpenAPI spec

### Monitoring & Observability
- [ ] **Limited logging** - Minimal logging in critical paths
- [ ] **No metrics collection** - No Prometheus/StatsD integration
- [ ] **No request tracing** - Hard to debug issues in production
- [ ] **No performance monitoring** - performance_monitor.py exists but not fully integrated

## 🎯 Feature Enhancements

### Frontend Improvements
- [ ] **Add WebSocket reconnection logic** - Frontend doesn't handle disconnections well
- [ ] **Add message editing** - No way to edit sent messages
- [ ] **Add message deletion** - No way to delete messages
- [ ] **Add typing indicators** - Show when agents are composing messages
- [ ] **Add file upload UI** - Currently only supports images
- [ ] **Add emoji picker** - Improve message composition
- [ ] **Add search in messages** - No search UI for messages
- [ ] **Add project archive/delete** - No way to remove old projects

### Backend Enhancements
- [ ] **Add message pagination** - Currently loads all messages at once
- [ ] **Add message threading** - No concept of reply chains
- [ ] **Add user authentication** - Currently no auth system
- [ ] **Add permissions/roles** - No access control
- [ ] **Add audit logging** - No comprehensive audit trail
- [ ] **Add backup/restore** - No database backup utilities
- [ ] **Add export functionality** - No way to export chat history
- [ ] **Add webhook verification** - Receivers can't easily verify webhook signatures

### Rate Limiting
- [ ] **Add rate limit dashboard** - No visibility into rate limit status
- [ ] **Add rate limit bypass for admins** - No way to override limits
- [ ] **Add configurable rate limits per agent** - Currently global settings only

## 🔒 Security Improvements

### Input Validation
- [ ] **Add SQL injection protection audit** - Review all database queries
- [ ] **Add XSS protection audit** - Review all user input rendering
- [ ] **Add CSRF protection** - No CSRF tokens in forms
- [ ] **Add request size limits** - Prevent DoS via large requests
- [ ] **Add webhook URL validation** - Ensure webhooks only go to allowed destinations

### Authentication & Authorization
- [ ] **Add API key authentication** - No way to secure MCP server
- [ ] **Add webhook secret rotation** - No way to rotate webhook secrets
- [ ] **Add admin interface security** - No admin access controls

### Data Protection
- [ ] **Add encryption at rest** - Database is not encrypted
- [ ] **Add PII detection** - No automatic detection of sensitive data
- [ ] **Add data retention policies** - No automatic cleanup of old data
- [ ] **Add GDPR compliance helpers** - No data export/deletion for users

## 📦 Build & Package Issues

### Package Configuration
- [ ] **pyproject.toml URLs are placeholders**
  - Line 43-46: All URLs point to "your-username/agent-team-chat-enhanced"
  - Fix: Update with actual repository URLs

- [ ] **Missing package metadata**
  - No long_description in pyproject.toml
  - No project.urls.Documentation with actual docs
  - Fix: Add proper package metadata for PyPI

### Build System
- [ ] **No version bumping strategy** - Manual version updates required
- [ ] **No release automation** - No automated PyPI publishing
- [ ] **No build verification** - No check that package installs correctly

## 🧪 Testing Gaps

### Test Coverage
- [ ] **No tests for enhanced_tools.py** - New enhanced tools are untested
- [ ] **No tests for chat_improvements.py** - Chat improvements untested
- [ ] **No tests for health_check.py** - Health check functions untested
- [ ] **No tests for config.py** - Configuration loading untested
- [ ] **No tests for performance_monitor.py** - Performance monitoring untested

### Test Infrastructure
- [ ] **No test fixtures** - Tests don't use proper fixtures
- [ ] **No mocking strategy** - External dependencies not mocked
- [ ] **No coverage reporting** - No coverage.py configuration
- [ ] **No continuous testing** - No watch mode for tests

## 📱 Frontend Specific Issues

### HTML/CSS/JS
- [ ] **CDN dependencies** - Uses external CDNs (Tailwind, Font Awesome) - no offline mode
- [ ] **No build process** - Raw HTML/JS, no bundling/minification
- [ ] **No TypeScript** - JavaScript has no type safety
- [ ] **No component framework** - Vanilla JS is hard to maintain
- [ ] **No state management** - UI state is ad-hoc

### Browser Compatibility
- [ ] **No browser compatibility testing** - Untested on Safari, Firefox, Edge
- [ ] **No mobile optimization** - Claims responsive but untested
- [ ] **No accessibility audit** - No ARIA labels, screen reader testing
- [ ] **No offline support** - No service worker or offline mode

## 🚀 Performance Issues

### Database
- [ ] **No query optimization** - Some queries may be slow with large datasets
- [ ] **No indexing strategy documented** - Indexes exist but not explained
- [ ] **No vacuum/optimize schedule** - SQLite maintenance not automated

### Caching
- [ ] **No response caching** - API responses not cached
- [ ] **No static asset caching** - Frontend assets not cached
- [ ] **No CDN strategy** - No CDN for static assets

### Scalability
- [ ] **Single-threaded webhook delivery** - May be bottleneck
- [ ] **No horizontal scaling support** - Can't run multiple instances
- [ ] **No load balancing guide** - No documentation for scaling

## 📝 Examples & Documentation

### Examples
- [ ] **Example files not fully documented** - examples/ directory lacks comprehensive README
- [ ] **No quickstart video or GIF** - README would benefit from visual demo
- [ ] **No architecture diagram** - Hard to understand system design
- [ ] **No sequence diagrams** - Webhook flow, message flow not visualized

### API Documentation
- [ ] **No OpenAPI/Swagger spec** - REST API not formally documented
- [ ] **No MCP tool documentation** - MCP tools not documented outside code
- [ ] **No webhook documentation** - Webhook format/verification not clearly documented

## 🔄 Maintenance & Operations

### Monitoring
- [ ] **No alerting strategy** - No guidance on production monitoring
- [ ] **No health check schedule** - Health checks exist but no monitoring integration
- [ ] **No log aggregation guidance** - No ELK/Splunk integration examples

### Backup & Recovery
- [ ] **No backup strategy** - No automated SQLite backups
- [ ] **No disaster recovery plan** - No documentation for data recovery
- [ ] **No migration scripts** - No schema migration strategy

## 🎨 UI/UX Improvements

### Usability
- [ ] **No keyboard shortcuts** - Keyboard navigation limited
- [ ] **No dark mode toggle** - UI claims modern design but no theme switching
- [ ] **No customization options** - Can't customize colors, fonts, layout
- [ ] **No user preferences** - No way to save user settings

### Accessibility
- [ ] **No WCAG compliance** - Accessibility not tested
- [ ] **No high contrast mode** - Low vision users not considered
- [ ] **No screen reader support** - Visually impaired users can't use effectively

## 💻 Development Workflow

### Developer Tools
- [ ] **No debugger configuration** - No VS Code launch.json or similar
- [ ] **No development database seeding** - No easy way to populate test data
- [ ] **No hot reload for Python** - Backend requires manual restart
- [ ] **No API testing collection** - No Postman/Insomnia collection

### Code Quality
- [ ] **No type hints in all files** - Incomplete type coverage
- [ ] **No docstring standards** - Inconsistent documentation
- [ ] **No linting configuration** - Mentions tools but no config files
- [ ] **No complexity metrics** - No tracking of code complexity

---

## Priority Levels

### 🔴 High Priority (Fix Immediately)
1. Missing .env.example file
2. Port number inconsistency
3. Missing flask-socketio in pyproject.toml
4. upload_image_base64 parameter mismatch
5. Image size limits inconsistent

### 🟡 Medium Priority (Fix Soon)
1. Documentation inaccuracies
2. Missing LICENSE file
3. Generic exception handling
4. Missing API documentation
5. No Docker support

### 🟢 Low Priority (Nice to Have)
1. UI/UX improvements
2. Advanced monitoring
3. Performance optimizations
4. Additional features

---

## Notes for Future Agents

- Most bugs are **documentation vs implementation mismatches**
- Core functionality appears to work, but **setup experience is broken**
- Frontend exists but **lacks real-time WebSocket integration in production**
- Security is **minimal** - okay for development, not production-ready
- Testing exists but **coverage is incomplete**
- Package structure is good but **metadata needs updating**

## Quick Wins

These can be fixed quickly with high impact:

1. ✅ Create .env.example file
2. ✅ Fix port numbers to 5001 everywhere
3. ✅ Add flask-socketio to pyproject.toml
4. ✅ Fix upload_image_base64 parameter names
5. ✅ Create LICENSE file
6. ✅ Document all 16+ MCP tools clearly
7. ✅ Add basic health check to README
8. ✅ Update repository URLs in pyproject.toml
