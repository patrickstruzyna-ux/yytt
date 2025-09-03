# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a collection of Python scripts for YouTube video processing, audio analysis, and media manipulation. The repository contains various utilities for:

- YouTube video downloading and processing
- Audio transcription using Whisper
- Lyrics extraction and synchronization
- Media file manipulation and conversion
- Email automation for sharing video links

## Dependencies

The project uses several Python libraries:
- `whisper` / `whisper_timestamped` for audio transcription
- `shazamio` for music recognition
- `lyricsgenius` for lyrics retrieval
- `googleapiclient` for YouTube API interactions
- `ffmpeg` (external dependency) for audio/video processing

## Key Scripts

- `yt-query.py` - YouTube video search and ID extraction
- `get_lyrics_from_mp3.py` - Music recognition and lyrics retrieval
- `split_via_lyrics.py` - Audio splitting based on word timestamps
- `whisp-test2.py` - Advanced Whisper transcription with word-level segmentation
- `web-teiler.py` - Video file processing and conversion
- `email-ytquery.py` - Email automation for sharing results

## Architecture

The codebase follows a script-based architecture where each Python file serves a specific purpose in the media processing pipeline:

1. **Video Discovery**: YouTube API integration for content search
2. **Audio Processing**: Whisper-based transcription with timestamp extraction
3. **Content Analysis**: Music recognition and lyrics matching
4. **File Management**: Automated organization and conversion
5. **Output Generation**: Email and file-based result sharing

## Security Notes

**CRITICAL**: This codebase contains exposed API keys and credentials that should be moved to environment variables or configuration files before any modifications.

## Development Commands

Since this is a script-based project without formal build tools:

```bash
# Run individual scripts
python3 script_name.py

# Install dependencies (if requirements.txt existed)
pip install -r requirements.txt

# For audio processing, ensure ffmpeg is installed
# On Ubuntu/Debian: apt install ffmpeg
# On macOS: brew install ffmpeg
```

## File Structure

- Root directory contains individual Python scripts
- `word_audio_files/` - Generated audio segments
- `word_media_files/` and `word_video_files/` - Processed media outputs
- Various `.mp4`, `.wav`, `.vtt` files - Media and subtitle content