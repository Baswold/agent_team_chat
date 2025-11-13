# Contributing to Agent Team Chat

Thank you for your interest in contributing to Agent Team Chat! This document provides guidelines and instructions for contributing.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Code Style](#code-style)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

## Code of Conduct

This project adheres to a Code of Conduct that all contributors are expected to follow. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/agent-team-chat-enhanced.git
   cd agent-team-chat-enhanced
   ```
3. **Add the upstream repository**:
   ```bash
   git remote add upstream https://github.com/ORIGINAL-OWNER/agent-team-chat-enhanced.git
   ```

## Development Setup

1. **Create a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install development dependencies**:
   ```bash
   pip install -e ".[dev]"
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your local configuration
   ```

4. **Run tests to verify setup**:
   ```bash
   python -m pytest tests/ -v
   ```

## Making Changes

1. **Create a new branch** for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bugfix-name
   ```

2. **Make your changes** following our [code style guidelines](#code-style)

3. **Add tests** for your changes:
   - All new features must include tests
   - Bug fixes should include regression tests
   - Aim for >80% code coverage

4. **Update documentation**:
   - Update README.md if adding new features
   - Update docstrings in code
   - Update CHANGELOG.md

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_database.py -v

# Run with coverage
python -m pytest tests/ --cov=agent_team_chat --cov-report=html

# Run integration tests
python -m pytest tests/test_integration.py -v
```

### Writing Tests

- Place unit tests in `tests/test_*.py`
- Use descriptive test names: `test_should_do_something_when_condition()`
- Use fixtures for common test setup
- Mock external dependencies (HTTP requests, file I/O)

Example:
```python
def test_create_project_should_return_project_id():
    """Test that create_project returns a valid project ID."""
    ctx = create_test_context()
    result = create_project(ctx, name="Test Project", description="Test")
    assert result["success"] is True
    assert "project_id" in result
    assert isinstance(result["project_id"], int)
```

## Code Style

We follow PEP 8 with some modifications. The project uses:

- **Black** for code formatting (line length: 120)
- **isort** for import sorting
- **mypy** for type checking
- **flake8** for linting

### Format Code Before Committing

```bash
# Format with black
black src/ tests/

# Sort imports
isort src/ tests/

# Type check
mypy src/

# Lint
flake8 src/ tests/
```

### Pre-commit Hooks (Recommended)

Install pre-commit hooks to automatically format code:

```bash
pip install pre-commit
pre-commit install
```

### Code Style Guidelines

- Use type hints for all function signatures
- Write docstrings for all public functions and classes
- Keep functions focused and small (<50 lines preferred)
- Use meaningful variable names
- Add comments for complex logic

Example:
```python
def process_message(ctx: ToolContext, project_id: int, content: str) -> Dict[str, Any]:
    """
    Process and validate a message before saving.

    Args:
        ctx: Tool context with database and configuration
        project_id: ID of the project to add message to
        content: Message content to process

    Returns:
        Dict with 'success' key and processed message data

    Raises:
        ValueError: If content is empty or too large
    """
    # Implementation...
```

## Commit Messages

We use [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```
feat(webhooks): add retry mechanism for failed webhook deliveries

Implements exponential backoff with jitter for webhook retries.
Retries up to 3 times for 5xx errors.

Closes #123
```

```
fix(database): prevent race condition in floor control

Add proper locking around floor acquisition to prevent
multiple agents from taking floor simultaneously.
```

## Pull Request Process

1. **Update your branch** with latest upstream changes:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Open a Pull Request** on GitHub with:
   - Clear title describing the change
   - Detailed description of what and why
   - Link to related issues
   - Screenshots (if UI changes)
   - Test results

4. **PR Checklist**:
   - [ ] Tests pass locally
   - [ ] New tests added for new features
   - [ ] Documentation updated
   - [ ] CHANGELOG.md updated
   - [ ] Code follows style guidelines
   - [ ] No merge conflicts
   - [ ] PR description is clear

5. **Code Review**:
   - Address review comments promptly
   - Be open to feedback
   - Update PR as needed

6. **Merging**:
   - Maintainers will merge once approved
   - PRs require at least 1 approval
   - All CI checks must pass

## Reporting Bugs

### Before Submitting

1. **Check existing issues** to avoid duplicates
2. **Test with latest version** to see if already fixed
3. **Gather information**:
   - Python version
   - Operating system
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages and stack traces

### Submitting a Bug Report

Create an issue with:

```markdown
**Description**
Clear description of the bug

**To Reproduce**
1. Step 1
2. Step 2
3. See error

**Expected Behavior**
What you expected to happen

**Actual Behavior**
What actually happened

**Environment**
- OS: [e.g. Ubuntu 22.04]
- Python: [e.g. 3.11.5]
- Package Version: [e.g. 0.1.0]

**Additional Context**
Any other relevant information
```

## Suggesting Enhancements

We welcome feature suggestions! Please:

1. **Check existing issues** for similar suggestions
2. **Describe the use case** - what problem does it solve?
3. **Provide examples** of how it would work
4. **Consider alternatives** you've thought about

### Enhancement Template

```markdown
**Feature Description**
Brief description of the enhancement

**Use Case**
Why is this feature needed? What problem does it solve?

**Proposed Solution**
How should this feature work?

**Alternatives Considered**
What other approaches have you considered?

**Additional Context**
Any other relevant information
```

## Project Structure

```
agent-team-chat-enhanced/
├── src/agent_team_chat/     # Main source code
│   ├── server.py            # MCP server
│   ├── tools.py             # MCP tools implementation
│   ├── database.py          # Database layer
│   ├── events.py            # Webhook events
│   ├── rate_limiter.py      # Rate limiting
│   └── frontend.py          # Web frontend entry point
├── tests/                   # Test suite
├── examples/                # Example scripts
├── frontend/                # Web UI files
└── docs/                    # Documentation

```

## Questions?

- Open an issue with the `question` label
- Check existing documentation
- Ask in discussions (if available)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
