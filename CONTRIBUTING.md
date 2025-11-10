# Contributing to LiveSpeak

Thank you for your interest in contributing to LiveSpeak! This document provides guidelines for contributing to the project.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/yourusername/livespeak/issues)
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Features

1. Check existing [Feature Requests](https://github.com/yourusername/livespeak/issues?q=is%3Aissue+label%3Aenhancement)
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/livespeak.git
   cd livespeak
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the coding standards (see below)
   - Add tests for new functionality
   - Update documentation as needed

4. **Test your changes**
   ```bash
   # Run tests
   pytest tests/
   
   # Run linting
   flake8 src/
   black src/
   
   # Run type checking
   mypy src/
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```
   
   Use conventional commit messages:
   - `feat:` - New feature
   - `fix:` - Bug fix
   - `docs:` - Documentation changes
   - `test:` - Test changes
   - `refactor:` - Code refactoring
   - `perf:` - Performance improvements
   - `chore:` - Maintenance tasks

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Provide a clear description
   - Link related issues
   - Add screenshots/videos if applicable

## Coding Standards

### Python

- Follow [PEP 8](https://pep8.org/) style guide
- Use [Black](https://black.readthedocs.io/) for formatting
- Use type hints where possible
- Write docstrings for all functions/classes
- Maximum line length: 100 characters

Example:
```python
def transcribe_audio(
    audio: np.ndarray,
    language: str = "en",
    model: str = "whisper-medium"
) -> Dict[str, Any]:
    """
    Transcribe audio to text.
    
    Args:
        audio: Audio data as numpy array
        language: Target language code
        model: ASR model to use
        
    Returns:
        Dictionary containing transcription and metadata
    """
    # Implementation
    pass
```

### JavaScript/React

- Use ES6+ syntax
- Follow [Airbnb Style Guide](https://github.com/airbnb/javascript)
- Use functional components with hooks
- Use TypeScript where possible

### Documentation

- Update README.md for significant changes
- Add/update API documentation
- Include code examples
- Update CHANGELOG.md

## Testing

### Unit Tests

- Write tests for all new functionality
- Aim for >80% code coverage
- Use pytest for Python tests
- Mock external dependencies

```python
def test_asr_engine():
    engine = ASREngine(model="whisper-base")
    audio = np.random.randn(16000)
    result = engine.transcribe(audio)
    assert "text" in result
```

### Integration Tests

- Test end-to-end workflows
- Test API endpoints
- Test WebSocket connections

### Performance Tests

- Benchmark critical paths
- Ensure latency targets are met
- Profile memory usage

## Development Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

2. **Install pre-commit hooks**
   ```bash
   pre-commit install
   ```

3. **Run in development mode**
   ```bash
   python src/cloud/asr_service.py
   ```

## Project Structure

```
livespeak/
├── src/
│   ├── cloud/          # Cloud ASR services
│   ├── edge/           # Edge processing
│   ├── multilingual/   # Language processing
│   ├── streaming/      # Real-time streaming
│   └── utils/          # Utilities
├── tests/              # Test files
├── web/                # Web interface
├── scripts/            # Utility scripts
├── config/             # Configuration files
├── k8s/                # Kubernetes configs
└── docs/               # Documentation
```

## Review Process

1. All PRs require at least one review
2. CI/CD checks must pass
3. Code coverage should not decrease
4. Documentation must be updated

## Release Process

1. Update version in `__init__.py`
2. Update CHANGELOG.md
3. Create release tag
4. Build and push Docker images
5. Update documentation

## Questions?

- Open a [Discussion](https://github.com/yourusername/livespeak/discussions)
- Join our [Discord](https://discord.gg/livespeak)
- Email: dev@livespeak.ai

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
