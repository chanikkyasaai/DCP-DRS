# Contributing to DCP-DRS

Thank you for your interest in contributing to the Dark Channel Prior Dehazing & Restoration System! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please treat all contributors with respect and maintain a professional, inclusive environment.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** to avoid duplicates
2. **Create a new issue** with:
   - Clear, descriptive title
   - Detailed description of the bug
   - Steps to reproduce
   - Expected vs. actual behavior
   - Screenshots (if applicable)
   - Your environment (OS, Python version, etc.)

### Suggesting Enhancements

1. **Use the GitHub Issues tab** to suggest features
2. **Provide a clear description** of the enhancement
3. **Explain the use case** and benefits
4. **Include examples** if possible

### Submitting Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/chanikkyasaai/DCP-DRS.git
   cd DCP-DRS
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow PEP 8 style guidelines
   - Add docstrings to functions
   - Include type hints where applicable
   - Write clean, readable code

4. **Test your changes**
   ```bash
   python main_dehazing.py
   streamlit run app_frontend.py
   ```

5. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: clear description of changes"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Provide a clear description of changes
   - Reference any related issues
   - Include screenshots if GUI changes
   - Ensure all tests pass

## Development Guidelines

### Code Style
- Follow PEP 8
- Use meaningful variable names
- Add comments for complex logic
- Keep functions focused and modular

### Documentation
- Update README.md for user-facing changes
- Add docstrings to all functions
- Include parameter descriptions with types
- Provide usage examples

### Testing
- Test with various image sizes
- Verify parameter ranges
- Check error handling
- Test both CLI and web interfaces

### Performance
- Avoid unnecessary loops
- Use NumPy operations efficiently
- Profile code for bottlenecks
- Consider GPU acceleration for large batches

## Project Structure

Keep the following structure in mind:
```
DCP-DRS/
├── config.py              # Configuration parameters
├── data_utils.py          # Utility functions
├── dehazing_model.py      # Core algorithm
├── main_dehazing.py       # CLI interface
├── app_frontend.py        # Web interface
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

## Areas for Contribution

### High Priority
- GPU acceleration support
- Batch processing optimization
- Advanced parameter tuning algorithms
- Performance improvements

### Medium Priority
- Additional image formats support
- Enhanced error messages
- Automated testing suite
- CI/CD pipeline

### Low Priority
- Documentation improvements
- UI/UX enhancements
- Example notebooks
- Tutorial videos

## Getting Help

- **Issues**: Open a GitHub issue for questions
- **Discussions**: Use GitHub Discussions for ideas
- **Documentation**: Check README.md and code comments

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to DCP-DRS!** 🙏
