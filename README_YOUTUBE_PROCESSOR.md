# YouTube Video Processor

This is an all-in-one Python script that processes YouTube videos by:
1. Downloading a video from a given URL
2. Extracting timestamped subtitles from the YouTube page
3. Splitting the video into shorter segments based on these timestamps
4. Performing local speech-to-text transcription on each segment with timestamps
5. Further splitting videos based on spoken words
6. Organizing output files in subdirectories named after the content of the spoken text

## Features

- Downloads YouTube videos with subtitles
- Splits videos based on subtitle timestamps
- Performs local speech-to-text transcription using Whisper
- Further splits videos based on individual spoken words
- Organizes output in a structured directory format

## Requirements

- Python 3.7+
- yt-dlp
- whisper_timestamped
- FFmpeg

Install required packages:
```bash
pip install yt-dlp whisper_timestamped
```

FFmpeg needs to be installed and accessible in your PATH.

## Usage

```bash
python youtube_video_processor.py <YouTube_URL>
```

Example:
```bash
python youtube_video_processor.py https://www.youtube.com/watch?v=example
```

## Output Structure

The script will create a directory structure like this:

```
youtube_processing/
├── video_id.mp4                 # Original downloaded video
├── video_id.de.vtt              # Downloaded subtitles
├── segments/                    # Video segments split by subtitles
│   ├── segment_000.mp4
│   ├── segment_001.mp4
│   └── ...
└── word_videos/                 # Word-based video clips
    ├── word1/                   # Directory named after spoken word
    │   ├── word1.mp4            # First occurrence of word
    │   └── word1_1.mp4          # Subsequent occurrences
    ├── word2/
    │   └── word2.mp4
    └── ...
```

## How It Works

1. **Video Download**: Uses `yt-dlp` to download the YouTube video and subtitles
2. **Subtitle Parsing**: Extracts timestamped subtitles from the VTT file
3. **Video Splitting**: Uses `ffmpeg` to split the video at subtitle timestamps
4. **Speech-to-Text**: Uses `whisper_timestamped` for local speech-to-text transcription with word-level timestamps
5. **Word-based Splitting**: Further splits video segments based on transcribed words
6. **File Organization**: Organizes output files in appropriately named directories

## Configuration

The script uses the "small" Whisper model by default. You can change this in the `transcribe_segments` function by modifying:
```python
model = whisper.load_model("small", device="cpu")
```

Available models: "tiny", "base", "small", "medium", "large"

## Troubleshooting

- If you get permission errors, make sure FFmpeg is properly installed and in your PATH
- If subtitle extraction fails, try manually downloading subtitles with yt-dlp
- For better transcription accuracy, use a larger Whisper model (requires more memory)
- For faster processing, use a smaller Whisper model or limit video length