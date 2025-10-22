# Contributing to EYN Python

Thank you for your interest in contributing to EYN Python! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Commit Guidelines](#commit-guidelines)

## Development Setup

### Prerequisites

- Python 3.11 or higher
- Git
- FFmpeg (for media conversion features)
- Tesseract OCR (for OCR features)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/WilsonRIP/eyn-python.git
   cd eyn-python
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

5. **Install pre-commit hooks**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

6. **Install Playwright browsers** (if working on web scraping features)
   ```bash
   playwright install
   ```

## Code Style

We use several tools to maintain code quality:

- **Ruff**: For linting and formatting
- **MyPy**: For static type checking
- **Bandit**: For security checks

### Code Formatting

```bash
# Format code
ruff format .

# Run linter
ruff check . --fix

# Type check
mypy src/
```

### Style Guidelines

1. **Type Hints**: All functions should have type hints
   ```python
   def process_data(data: str, count: int = 10) -> dict[str, Any]:
       ...
   ```

2. **Docstrings**: Use Google-style docstrings
   ```python
   def example_function(param1: str, param2: int) -> bool:
       """
       Brief description of function.

       Args:
           param1: Description of param1
           param2: Description of param2

       Returns:
           Description of return value

       Raises:
           ValueError: When something goes wrong

       Examples:
           >>> example_function("test", 5)
           True
       """
   ```

3. **Line Length**: Maximum 100 characters
4. **Imports**: Use absolute imports, organize with `from __future__ import annotations`

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/eyn_python --cov-report=html

# Run specific test file
pytest tests/unit/test_config.py

# Run specific test
pytest tests/unit/test_config.py::TestAISettings::test_validate_api_key
```

### Writing Tests

1. **Location**: Place tests in `tests/unit/` or `tests/integration/`
2. **Naming**: Use `test_*.py` pattern
3. **Structure**: Group related tests in classes
4. **Fixtures**: Use pytest fixtures from `tests/conftest.py`

Example test:
```python
def test_example_function():
    """Test example function with valid input."""
    result = example_function("test", 5)
    assert result is True
```

### Test Coverage

- Aim for >80% code coverage
- All new features must include tests
- Bug fixes should include regression tests

## Pull Request Process

### Before Submitting

1. **Update your branch**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run pre-commit checks**
   ```bash
   pre-commit run --all-files
   ```

3. **Run tests**
   ```bash
   pytest
   ```

4. **Update documentation** if needed

### PR Guidelines

1. **Title**: Use descriptive title (e.g., "Add support for WebP image conversion")
2. **Description**: Explain what changes were made and why
3. **Link Issues**: Reference related issues (e.g., "Fixes #123")
4. **Keep it focused**: One feature/fix per PR
5. **Add tests**: Include tests for new functionality
6. **Update docs**: Update README or docs if needed

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests added/updated
- [ ] All tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings
```

## Commit Guidelines

### Commit Message Format

Use conventional commits:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
feat(media): add WebP support to image conversion

fix(download): handle network timeout errors gracefully

docs(readme): update installation instructions

test(validation): add tests for email validation
```

### Commit Best Practices

1. **Keep commits atomic**: One logical change per commit
2. **Write clear messages**: Explain what and why, not how
3. **Reference issues**: Include issue numbers when relevant
4. **Sign commits**: Use `git commit -s` for sign-off

## Security

### Reporting Vulnerabilities

Please report security vulnerabilities privately to the maintainers.

### Security Best Practices

1. **Never commit secrets**: Use environment variables
2. **Validate input**: Use validation module for user input
3. **Run security checks**: Use bandit and detect-secrets
4. **Keep dependencies updated**: Regular dependency updates

## Code Review Process

1. **Automated Checks**: CI must pass
2. **Peer Review**: At least one approval required
3. **Maintainer Review**: Final approval from maintainer
4. **Testing**: Changes tested in multiple environments

## Getting Help

- **Issues**: Open an issue for bugs or feature requests
- **Discussions**: Use GitHub Discussions for questions
- **Documentation**: Check README and inline documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to EYN Python! 🎉
