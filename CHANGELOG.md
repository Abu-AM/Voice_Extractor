# Changelog

All notable changes to the Voice Extractor project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Comprehensive test suite with pytest
- Code quality tools (black, flake8, mypy)
- Pre-commit hooks for automated code quality
- Docker containerization support
- GitHub Actions CI/CD pipeline
- Configuration management system
- Makefile for development tasks
- Contributing guidelines and documentation
- Type hints throughout the codebase
- Comprehensive docstrings and logging

### Changed
- Refactored main CLI tool for better modularity
- Improved error handling and user feedback
- Enhanced progress tracking and resume capability
- Better separation of concerns in code structure

### Fixed
- Memory management in audio processing
- Progress tracking reliability
- Error handling for edge cases

## [0.1.0] - 2024-01-XX

### Added
- Initial release of Voice Extractor
- Audio and video file support
- AI-powered vocal/accompaniment separation using Spleeter
- Chunked processing for large files
- Progress tracking with resume capability
- Video merging functionality
- Cross-platform compatibility
- Command-line interface with comprehensive options

### Features
- **Audio Processing**: Support for WAV, MP3, FLAC, AAC, OGG formats
- **Video Processing**: Support for MP4, AVI, MOV, MKV, WebM formats
- **AI Separation**: Uses Spleeter 2-stems model for high-quality separation
- **Chunked Processing**: Automatically splits large files into manageable chunks
- **Resume Capability**: Smart progress tracking to resume interrupted processing
- **Video Merging**: Option to merge extracted audio back with video files
- **Flexible Output**: Choose to keep or discard intermediate processing files

### Technical Details
- **Python Version**: 3.7+ (required for Spleeter compatibility)
- **Dependencies**: pydub, spleeter, tensorflow, numpy, scipy
- **External Requirements**: FFmpeg for video processing
- **Architecture**: Modular design with clear separation of concerns

---

## Version History

### Version 0.1.0
- **Release Date**: January 2024
- **Status**: Initial Release
- **Features**: Core audio/video processing functionality
- **Compatibility**: Python 3.7+, Windows/macOS/Linux

---

## Migration Guide

### From Unreleased to 0.1.0
This is the initial release, so no migration is required.

---

## Deprecation Policy

- **Deprecation Notice**: Features will be marked as deprecated for at least one minor version
- **Breaking Changes**: Will only occur in major versions (1.0.0, 2.0.0, etc.)
- **Migration Path**: Clear migration guides will be provided for breaking changes

---

## Support Policy

- **Current Version**: Full support and bug fixes
- **Previous Minor Version**: Security fixes only
- **Major Versions**: Security fixes for the last two major versions

---

## Contributing

To contribute to this changelog:
1. Add your changes under the appropriate section
2. Use the same format as existing entries
3. Include issue/PR numbers when applicable
4. Follow the semantic versioning guidelines

---

## Links

- [GitHub Repository](https://github.com/ORIGINAL_OWNER/Voice_Extractor)
- [Documentation](https://github.com/ORIGINAL_OWNER/Voice_Extractor/docs)
- [Issue Tracker](https://github.com/ORIGINAL_OWNER/Voice_Extractor/issues)
- [Release Notes](https://github.com/ORIGINAL_OWNER/Voice_Extractor/releases)
