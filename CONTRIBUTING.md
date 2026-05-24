# Contributing to StealthPilot 🦞

Thank you for your interest in contributing to StealthPilot!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/StealthPilot.git`
3. Install dependencies: `pip install -e ".[dev]"`
4. Install Playwright browsers: `playwright install chromium`

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Code Style

- Follow PEP 8
- Use type hints
- Add docstrings to public functions/classes
- Keep functions focused and small

## Commit Messages

Follow [Angular Commit Convention](https://github.com/angular/angular/blob/master/CONTRIBUTING.md#commit):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `refactor:` Refactoring
- `test:` Tests
- `chore:` Tooling

## Pull Request Process

1. Update documentation if needed
2. Add tests for new features
3. Ensure all tests pass: `pytest tests/ -v`
4. Submit PR with clear description
