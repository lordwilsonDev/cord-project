# Contributing to CORD

Thank you for your interest in contributing to CORD! This document provides guidelines for contributing to the project.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/cord-project.git
   cd cord-project
   ```
3. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

## Development Workflow

1. **Create a branch** for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the coding standards below

3. **Run tests**:
   ```bash
   pytest
   ```

4. **Format your code**:
   ```bash
   black cord/
   ```

5. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Add feature: description"
   ```

6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request** on GitHub

## Coding Standards

### Python Style

- Follow PEP 8 guidelines
- Use Black for code formatting
- Use type hints where appropriate
- Write docstrings for all public functions and classes

### CORD Language

- Use clear, descriptive names for agents and swarms
- Always define interfaces for agents
- Set appropriate timeouts and budgets
- Include comments explaining complex logic

### Documentation

- Update README.md if adding new features
- Add docstrings to all new functions/classes
- Update language reference for syntax changes
- Include examples for new features

## Testing

- Write unit tests for new functionality
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage
- Test edge cases and error conditions

## Areas for Contribution

### High Priority

- **Runtime Integration**: Complete Temporal.io integration
- **LLM Providers**: Add support for more LLM providers
- **Protocol Library**: Implement additional protocols
- **Visualization**: Build web-based swarm visualizer
- **Documentation**: Expand tutorials and examples

### Medium Priority

- **Type System**: Enhance type inference
- **Error Messages**: Improve error reporting
- **Performance**: Optimize parser and validator
- **Testing**: Increase test coverage

### Good First Issues

- Add more example swarms
- Improve CLI help messages
- Fix typos in documentation
- Add more validation rules

## Reporting Bugs

When reporting bugs, please include:

1. **Description**: Clear description of the issue
2. **Steps to Reproduce**: Minimal example to reproduce
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Environment**: OS, Python version, CORD version
6. **CORD Code**: The .cord file that causes the issue

## Feature Requests

When requesting features, please include:

1. **Use Case**: Why is this feature needed?
2. **Proposed Solution**: How should it work?
3. **Alternatives**: Other approaches considered
4. **Examples**: Sample CORD code showing the feature

## Code Review Process

1. All PRs require at least one review
2. CI tests must pass
3. Code must follow style guidelines
4. Documentation must be updated
5. Maintainers will provide feedback

## Community Guidelines

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Follow the Code of Conduct

## Questions?

If you have questions:

- Open a GitHub Discussion
- Join our Discord server (coming soon)
- Email: cord@example.com

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing to CORD! 🚀
