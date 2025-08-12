# Voice Extractor

A powerful Python tool for extracting vocals and accompaniment from audio and video files using Spleeter. This tool processes large audio files by splitting them into manageable chunks, applies AI-powered audio separation, and then recombines the results.

## Features

- **Audio/Video Support**: Works with various audio formats (WAV, MP3, FLAC, AAC, OGG) and video formats (MP4, AVI, MOV, MKV, WebM)
- **Chunked Processing**: Automatically splits large files into manageable chunks to handle memory constraints
- **AI-Powered Separation**: Uses Spleeter's 2-stems model for high-quality vocal/accompaniment separation
- **Resume Capability**: Smart progress tracking with `done.txt` files to resume interrupted processing
- **Video Merging**: Option to merge extracted audio back with video files
- **Flexible Output**: Choose to keep or discard intermediate processing files
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Prerequisites

- **Python 3.7** (required for compatibility with Spleeter)
- **FFmpeg** (required for video processing)
- **Git** (for cloning the repository)

## Installation

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd Voice_Extractor
```

### 2. Create Virtual Environment
```bash
python -m venv venv37
```

### 3. Activate Virtual Environment

**Windows:**
```bash
venv37\Scripts\activate
```

**macOS/Linux:**
```bash
source venv37/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

This will install all required dependencies including:
- **pydub**: Audio file manipulation and processing
- **spleeter**: AI-powered audio source separation  
- **tensorflow**: Required by Spleeter for AI processing
- **numpy & scipy**: Scientific computing for audio processing
- **librosa & soundfile**: Additional audio analysis capabilities

### 5. Install FFmpeg

**Windows:**
- Download from [FFmpeg official website](https://ffmpeg.org/download.html)
- Add FFmpeg to your system PATH

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

## Usage

### Basic Audio Processing

```bash
python voiceextract.py input_audio.wav --input-type audio
```

### Video Processing with Audio Extraction

```bash
python voiceextract.py input_video.mp4 --input-type video --merge vocal --video-output output_vocal.mp4
```

### Advanced Options

```bash
python voiceextract.py input_file.mp3 \
    --input-type audio \
    --output-dir ./output \
    --chunk-length 15 \
    --keep-chunks \
    --model spleeter:2stems
```

## Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `input_file` | Input audio or video file | Required |
| `--input-type` | Specify if input is 'audio' or 'video' | Required |
| `--output-dir` | Output directory | Current directory |
| `--model` | Spleeter model to use | spleeter:2stems |
| `--chunk-length` | Chunk length in minutes | 10 |
| `--keep-chunks` | Keep intermediate processing files | False |
| `--merge` | Merge audio with video (vocal/accompaniment/none) | none |
| `--video-output` | Output video filename for merging | Auto-generated |

## Processing Workflow

1. **Input Validation**: Checks file type and FFmpeg availability
2. **Audio Extraction**: For video files, extracts audio using FFmpeg
3. **Chunking**: Splits audio into manageable chunks (default: 10 minutes)
4. **AI Separation**: Processes each chunk with Spleeter to separate vocals and accompaniment
5. **Recombination**: Combines all chunks back into complete vocal and accompaniment tracks
6. **Video Merging**: Optionally merges selected audio back with video
7. **Cleanup**: Removes intermediate files unless `--keep-chunks` is specified

## Output Files

- `vocal.wav` - Extracted vocal track
- `accompaniment.wav` - Extracted accompaniment track
- `*_extracted_audio.wav` - Audio extracted from video (if processing video)
- `*_noaudio.mp4` - Video without audio (if processing video)
- `*_vocal.mp4` or `*_accompaniment.mp4` - Final video with merged audio (if merging)

## Progress Tracking

The tool uses `done.txt` files to track progress:
- `chunks/done.txt` - Indicates audio chunking is complete
- `spleeter_chunks/done.txt` - Indicates AI separation is complete
- `done.txt` - Indicates final combination is complete
- `merge_done.txt` - Indicates video merging is complete (if applicable)

This allows you to resume processing if it's interrupted.

## Examples

### Extract Vocals from a Song
```bash
python voiceextract.py "My Song.mp3" --input-type audio --output-dir ./extracted
```

### Process a Music Video and Keep Vocals
```bash
python voiceextract.py "music_video.mp4" --input-type video --merge vocal --keep-chunks
```

### Process a Long Audio File with Custom Chunk Size
```bash
python voiceextract.py "long_audio.wav" --input-type audio --chunk-length 20 --output-dir ./long_audio_output
```

## Troubleshooting

### Common Issues

1. **FFmpeg not found**: Ensure FFmpeg is installed and in your system PATH
2. **Memory errors**: Reduce chunk length with `--chunk-length`
3. **Processing interrupted**: The tool will resume from where it left off
4. **Large file sizes**: Use `--keep-chunks` to inspect intermediate results

### Performance Tips

- Use SSD storage for better I/O performance
- Adjust chunk length based on available RAM
- Close other applications during processing
- Use `--keep-chunks` for debugging or inspection

## File Structure

```
Voice_Extractor/
├── voiceextract.py          # Main CLI tool
├── batch_spleeter.py        # Core processing logic
├── split_audio.py           # Audio chunking utilities
├── pyproject.toml           # Project configuration
├── setup.py                 # Package setup
├── .gitignore              # Git ignore rules
├── README.md               # This file
├── chunks/                 # Temporary audio chunks
├── spleeter_chunks/        # Temporary separation results
└── pretrained_models/      # Spleeter model files
```

## Dependencies

- **pydub**: Audio file manipulation and processing
- **spleeter**: AI-powered audio source separation
- **FFmpeg**: Video and audio processing (external dependency)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**MIT License**
```
MIT License

Copyright (c) 2024 Voice Extractor

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Acknowledgments

- [Spleeter](https://github.com/deezer/spleeter) by Deezer for the AI audio separation technology
- [FFmpeg](https://ffmpeg.org/) for video and audio processing capabilities
- [pydub](https://github.com/jiaaro/pydub) for Python audio manipulation

## Support

If you encounter issues or have questions:
1. Check the troubleshooting section above
2. Review the command line arguments
3. Ensure all prerequisites are installed
4. Check that input files are in supported formats
