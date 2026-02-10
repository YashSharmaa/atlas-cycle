# Contributing to Atlas Cycle

Thank you for your interest in contributing to Atlas Cycle!

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/atlas-cycle/atlas-cycle.git
   cd atlas-cycle
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**
   ```bash
   make install-dev
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Development Workflow

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write code following the project style (enforced by ruff)
   - Add type hints for all functions
   - Write docstrings for public APIs

3. **Run checks locally**
   ```bash
   make check  # Runs lint, typecheck, and fast tests
   ```

4. **Add tests**
   - Unit tests in `tests/unit/`
   - Integration tests in `tests/integration/`
   - Aim for >80% coverage

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```
   Follow [Conventional Commits](https://www.conventionalcommits.org/)

6. **Push and create a pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

## Code Style

- **Formatting**: Use `ruff format` (max line length: 100)
- **Linting**: Use `ruff check`
- **Type hints**: Required for all public functions
- **Docstrings**: Use Google style for public APIs

## Testing

```bash
# Run all tests
make test

# Run only unit tests
make test-unit

# Run only integration tests
make test-integration

# Run with coverage
make test-coverage

# Skip slow tests
make test-fast
```

## Pull Request Process

1. Ensure all checks pass (`make check`)
2. Update documentation if needed
3. Add entry to CHANGELOG.md
4. Request review from maintainers
5. Address review feedback
6. Maintainers will merge when approved

## Reporting Issues

- Use GitHub Issues
- Include minimal reproducible example
- Specify OS, Python version, and atlas-cycle version
- Check if issue already exists

## Questions?

- Open a GitHub Discussion
- Tag issues with `question` label

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
