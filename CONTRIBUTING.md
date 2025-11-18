# Contributing to Video Chapter Generator

## 🤝 How to Contribute

We welcome contributions! Here's how you can help:

### 📋 Prerequisites
- Python 3.8+
- Git knowledge
- Familiarity with AI/ML concepts (optional)

### 🚀 Getting Started

1. **Fork the repository**
   ```bash
   git clone https://github.com/your-username/video-chapter-generator.git
   cd video-chapter-generator
   ```

2. **Set up development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements-prod.txt
   ```

3. **Run tests**
   ```bash
   python main.py --test
   ```

### 💻 Development Guidelines

#### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and small

#### Testing
- Write tests for new features
- Ensure all tests pass before submitting
- Test with different video formats and languages

#### Documentation
- Update README.md for new features
- Add examples for new functionality
- Document configuration options

### 🐛 Bug Reports

When reporting bugs, include:
- Python version
- Operating system
- Video file details (format, size, duration)
- Error messages and logs
- Steps to reproduce

### 💡 Feature Requests

For new features:
- Describe the use case
- Explain the expected behavior
- Consider implementation complexity
- Discuss potential alternatives

### 🔧 Pull Request Process

1. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes**
   - Follow coding standards
   - Add tests
   - Update documentation

3. **Test thoroughly**
   ```bash
   python main.py --test
   python main.py --demo
   ```

4. **Submit pull request**
   - Clear description of changes
   - Reference any related issues
   - Include test results

### 📚 Areas for Contribution

#### High Priority
- [ ] GPU acceleration optimization
- [ ] Additional export formats
- [ ] Performance improvements
- [ ] Multi-language UI support

#### Medium Priority
- [ ] Cloud service integrations
- [ ] Advanced AI models
- [ ] Batch processing features
- [ ] Video preview generation

#### Documentation
- [ ] Tutorial videos
- [ ] API documentation
- [ ] Performance benchmarks
- [ ] Troubleshooting guides

### 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Invited to join the core team (for significant contributions)

### 📞 Contact

- Create an issue for bugs/features
- Start a discussion for questions
- Email: team@videochapters.ai

Thank you for contributing! 🎉