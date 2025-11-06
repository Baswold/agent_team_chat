# 🚀 Publishing Guide - Agent Team Chat Enhanced

## 📦 Building the Package

### Local Build
```bash
# Install build tools
pip install build twine

# Build the package
python -m build

# Check the build
twine check dist/*

# Test install locally
pip install dist/agent_team_chat_enhanced-*.whl
```

### What Gets Included
The package includes:
- ✅ Python source code (`src/agent_team_chat/`)
- ✅ Frontend files (`src/agent_team_chat/frontend_files/`)
- ✅ Examples (`examples/`)
- ✅ Documentation (`README.md`, `INSTALL.md`, etc.)
- ✅ Configuration files

## 🎯 Publishing to PyPI

### 1. Manual Publishing

```bash
# Build
python -m build

# Upload to Test PyPI first
twine upload --repository testpypi dist/*

# Test installation from Test PyPI
pip install --index-url https://test.pypi.org/simple/ agent-team-chat-enhanced

# Upload to real PyPI
twine upload dist/*
```

### 2. Automated Publishing (GitHub Actions)

The repository includes a GitHub Actions workflow that automatically publishes to PyPI when you create a release.

**Setup:**
1. Get a PyPI API token from https://pypi.org/manage/account/token/
2. Add it as `PYPI_API_TOKEN` secret in your GitHub repository
3. Create a release on GitHub - the package will be automatically published

## 📋 Pre-Publishing Checklist

### Version Management
- [ ] Update version in `pyproject.toml`
- [ ] Update version in `src/agent_team_chat/__init__.py`
- [ ] Tag the release: `git tag v0.1.0`

### Quality Checks
```bash
# Test the package installation
pip install -e .

# Test both commands work
agent-team-chat --help
agent-team-chat-web &

# Run comprehensive tests
python smoke_test.py

# Check frontend works
curl http://localhost:5000/api/health
```

### Documentation
- [ ] Update `README.md` with latest features
- [ ] Update `INSTALL.md` if installation changes
- [ ] Update `CHANGELOG.md` with release notes
- [ ] Verify all example code works

## 🏷️ Version Strategy

This project uses semantic versioning:

- **Major** (1.0.0): Breaking changes
- **Minor** (0.1.0): New features, backwards compatible
- **Patch** (0.1.1): Bug fixes

### Typical Release Process
```bash
# For a new feature release
git checkout main
git pull origin main

# Update version in pyproject.toml (e.g., 0.1.0 -> 0.2.0)
# Update CHANGELOG.md

git add .
git commit -m "Release v0.2.0"
git tag v0.2.0
git push origin main --tags

# Create GitHub release (triggers automatic PyPI publishing)
```

## 📊 Package Statistics

### Size Expectations
- Source package: ~100-200 KB
- Wheel: ~150-300 KB
- Installed size: ~500 KB - 1 MB

### Dependencies
The package has minimal dependencies:
- Core: `mcp`, `fastapi`, `uvicorn`, `httpx`
- Frontend: `flask`, `flask-cors`
- Development: `pytest`, `black`, `isort`, `mypy`

## 🔍 Testing Before Release

### Local Testing
```bash
# Create fresh virtual environment
python -m venv test-env
source test-env/bin/activate

# Install from built package
pip install dist/agent_team_chat_enhanced-*.whl

# Test basic functionality
agent-team-chat-web &
curl http://localhost:5000/api/health

# Test with Claude Desktop
# (Add to MCP config and verify)
```

### Test PyPI
```bash
# Upload to test repository
twine upload --repository testpypi dist/*

# Install from test PyPI
pip install --index-url https://test.pypi.org/simple/ agent-team-chat-enhanced

# Verify everything works
```

## 🚨 Troubleshooting

### Common Build Issues

**Missing files in package:**
```bash
# Check MANIFEST.in includes all needed files
python -m build --sdist
tar -tzf dist/agent-team-chat-enhanced-*.tar.gz | head -20
```

**Import errors after installation:**
```bash
# Check package structure
pip show -f agent-team-chat-enhanced

# Verify entry points
agent-team-chat --help
agent-team-chat-web --help
```

**Upload errors:**
```bash
# Clear old builds
rm -rf dist/ build/ *.egg-info/

# Rebuild
python -m build

# Check with twine
twine check dist/*
```

### Version Conflicts
```bash
# If version already exists on PyPI
# Update version in pyproject.toml
# Rebuild and upload new version
```

## 📈 Post-Release

### Verification
1. **Test installation**: `pip install agent-team-chat-enhanced`
2. **Check PyPI page**: https://pypi.org/project/agent-team-chat-enhanced/
3. **Verify downloads**: Monitor download statistics
4. **Update documentation**: Link to PyPI in README

### Maintenance
- Monitor issues and bug reports
- Plan next release based on feedback
- Keep dependencies updated
- Maintain compatibility with latest MCP versions

## 🔗 Useful Links

- **PyPI Project**: https://pypi.org/project/agent-team-chat-enhanced/
- **Test PyPI**: https://test.pypi.org/project/agent-team-chat-enhanced/
- **GitHub Releases**: https://github.com/your-username/agent-team-chat-enhanced/releases
- **Documentation**: https://github.com/your-username/agent-team-chat-enhanced#readme

---

**🎉 Ready to share your Agent Team Chat system with the world!**

Follow this guide to publish to PyPI and make your agent collaboration platform available to everyone via `pip install agent-team-chat-enhanced`.