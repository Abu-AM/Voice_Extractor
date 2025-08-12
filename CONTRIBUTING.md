# Contributing to Voice Extractor

Thank you for your interest in contributing to Voice Extractor! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Code Style](#code-style)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Release Process](#release-process)
- [Contact](#contact)

## Code of Conduct

This project and its participants are governed by our Code of Conduct. By participating, you are expected to uphold this code.

## Getting Started

### Prerequisites

- Python 3.7 or higher
- Git
- FFmpeg (for audio/video processing)
- Docker (optional, for containerized development)

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Voice_Extractor.git
   cd Voice_Extractor
   ```
3. Add the upstream remote:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/Voice_Extractor.git
   ```

## Development Setup

### 1. Create Virtual Environment

```bash
python -m venv venv37
source venv37/bin/activate  # On Windows: venv37\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
pip install -e .
```

### 3. Install Pre-commit Hooks

```bash
pre-commit install
```

### 4. Verify Setup

```bash
make help
make test-fast
```

## Contributing Guidelines

### Types of Contributions

We welcome various types of contributions:

- **Bug Reports**: Report bugs and issues
- **Feature Requests**: Suggest new features
- **Code Contributions**: Submit code improvements
- **Documentation**: Improve documentation
- **Testing**: Add or improve tests
- **Performance**: Optimize performance
- **Security**: Report security vulnerabilities

### Before You Start

1. Check existing issues and pull requests
2. Discuss major changes in an issue first
3. Ensure your changes align with project goals
4. Follow the established code style

## Code Style

### Python Code Style

We follow PEP 8 with some modifications:

- **Line Length**: 88 characters (Black default)
- **Import Sorting**: Use `isort` with Black profile
- **Formatting**: Use `black` for code formatting
- **Type Hints**: Use type hints for all functions
- **Docstrings**: Use Google-style docstrings

### Code Formatting

```bash
# Format code automatically
make format

# Check formatting
make lint
```

### Example Code Style

```python
"""Module docstring with clear description."""

from typing import List, Optional

import numpy as np
from pydub import AudioSegment


def process_audio(
    input_file: str, 
    output_dir: str, 
    chunk_size: Optional[int] = None
) -> List[str]:
    """
    Process audio file with specified parameters.
    
    Args:
        input_file: Path to input audio file
        output_dir: Directory for output files
        chunk_size: Size of audio chunks in milliseconds
        
    Returns:
        List of processed file paths
        
    Raises:
        FileNotFoundError: If input file doesn't exist
        ValueError: If chunk_size is invalid
    """
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    if chunk_size is not None and chunk_size <= 0:
        raise ValueError("Chunk size must be positive")
    
    # Process audio...
    return processed_files
```

## Testing

### Running Tests

```bash
# Run all tests with coverage
make test

# Run tests without coverage (faster)
make test-fast

# Run specific test file
pytest tests/test_split_audio.py

# Run tests with specific markers
pytest -m "unit"
pytest -m "integration"
pytest -m "slow"
```

### Writing Tests

- Write tests for all new functionality
- Use descriptive test names
- Follow AAA pattern (Arrange, Act, Assert)
- Use appropriate test markers
- Mock external dependencies

### Test Example

```python
"""Tests for audio processing functionality."""

import unittest
from unittest.mock import patch, MagicMock

from split_audio import process_audio


class TestAudioProcessing(unittest.TestCase):
    """Test cases for audio processing."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = "test_audio.wav"
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir)
    
    def test_process_audio_success(self):
        """Test successful audio processing."""
        # Arrange
        input_file = self.test_file
        output_dir = os.path.join(self.temp_dir, "output")
        
        # Act
        result = process_audio(input_file, output_dir)
        
        # Assert
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) > 0)
```

## Pull Request Process

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes

- Write clear, focused commits
- Follow conventional commit format
- Include tests for new functionality
- Update documentation as needed

### 3. Commit Messages

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

Examples:
```
feat(audio): add support for FLAC format
fix(processing): resolve memory leak in chunk processing
docs(readme): update installation instructions
```

### 4. Push and Create PR

```bash
git push origin feature/your-feature-name
```

Create a pull request with:
- Clear title and description
- Reference related issues
- Include test results
- Screenshots for UI changes

### 5. PR Review Process

- Address review comments
- Ensure CI checks pass
- Update PR as needed
- Maintain clean commit history

## Release Process

### Versioning

We use semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Breaking changes
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, backward compatible

### Release Steps

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create release branch
4. Run full test suite
5. Create GitHub release
6. Deploy to PyPI (if applicable)

## Development Workflow

### Daily Development

```bash
# Start development session
make dev-setup

# Make changes and test
make test-fast

# Format and lint before commit
make pre-commit

# Run full quality checks
make check
```

### Before Committing

```bash
# Ensure all tests pass
make test

# Check code quality
make lint

# Format code
make format
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure virtual environment is activated
2. **Test Failures**: Check dependencies and Python version
3. **Linting Errors**: Run `make format` to fix formatting
4. **Docker Issues**: Check Docker installation and permissions

### Getting Help

- Check existing issues and documentation
- Ask questions in GitHub discussions
- Create a detailed issue report
- Join our community channels

## Contact

- **GitHub Issues**: [Create an issue](https://github.com/ORIGINAL_OWNER/Voice_Extractor/issues)
- **Discussions**: [GitHub Discussions](https://github.com/ORIGINAL_OWNER/Voice_Extractor/discussions)
- **Email**: [Your email]

## Acknowledgments

Thank you to all contributors who have helped make Voice Extractor better!

---

**Note**: This document is a living guide. Please suggest improvements and updates as needed.
