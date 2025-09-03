# YouTube Video Processing Script - Design Document

## 1. Overview

This document describes the design of an all-in-one Python script that processes YouTube videos by:
1. Downloading a video from a given URL
2. Extracting timestamped subtitles from the YouTube page
3. Splitting the video into shorter segments based on these timestamps
4. Performing local speech-to-text transcription on each segment with timestamps
5. Further splitting videos based on spoken words
6. Organizing output files in subdirectories named after the content of the spoken text

## 2. Architecture

The script will be structured as a single Python file with the following components:

```mermaid
graph TD
    A[Youtube URL Input] --> B[Video Download]
    B --> C[Subtitle Extraction]
    C --> D[Video Splitting by Timestamps]
    D --> E[Speech-to-Text Transcription]
    E --> F[Word-based Video Splitting]
    F --> G[File Organization]
```

### 2.1 Component Description

1. **Video Download Module**: Uses `yt-dlp` to download YouTube videos
2. **Subtitle Extraction Module**: Extracts timestamped subtitles from the video
3. **Video Splitting Module**: Splits videos based on subtitle timestamps using `ffmpeg`
4. **Speech-to-Text Module**: Uses `whisper` for local speech-to-text transcription
5. **Word-based Splitting Module**: Further splits videos based on transcribed words
6. **File Organization Module**: Organizes output files in appropriately named directories

## 3. Workflow

### 3.1 Main Processing Flow

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Script
    participant Y as YouTube
    participant F as File System
    participant W as Whisper
    
    U->>M: Provide YouTube URL
    M->>Y: Download video with yt-dlp
    Y-->>M: Return video file
    M->>M: Extract timestamped subtitles
    M->>F: Split video by subtitle timestamps
    F-->>M: Return timestamped video segments
    M->>W: Transcribe each segment with Whisper
    W-->>M: Return transcribed words with timestamps
    M->>F: Split segments by word timestamps
    F-->>M: Return word-based video files
    M->>F: Organize files in subdirectories
```

### 3.2 Detailed Steps

1. **Video Download**:
   - Accept YouTube URL as input parameter
   - Use `yt-dlp` to download the highest quality video with audio
   - Save to temporary location

2. **Subtitle Extraction**:
   - Extract automatically generated or manually created subtitles
   - Parse timestamps for each subtitle segment

3. **Video Splitting by Subtitles**:
   - Use `ffmpeg` to split the video at subtitle timestamps
   - Create individual video files for each subtitle segment

4. **Speech-to-Text Transcription**:
   - Load each video segment
   - Extract audio and convert to compatible format
   - Use Whisper to transcribe with word-level timestamps

5. **Word-based Video Splitting**:
   - For each transcribed segment, extract word timestamps
   - Use `ffmpeg` to create video clips for each word

6. **File Organization**:
   - Create directory structure based on transcribed content
   - Handle duplicate filenames with numbering scheme

## 4. Data Models

### 4.1 Video File Structure
```
output/
├── original_video.mp4
├── segmented_videos/
│   ├── segment_1.mp4
│   ├── segment_2.mp4
│   └── ...
└── word_videos/
    ├── word1/
    │   ├── word1.mp4
    │   └── word1_1.mp4
    ├── word2/
    │   └── word2.mp4
    └── ...
```

### 4.2 Data Structures

1. **Subtitle Data**:
   ```python
   {
       "start": float,  # Start time in seconds
       "end": float,    # End time in seconds
       "text": string   # Subtitle text
   }
   ```

2. **Word Timestamp Data**:
   ```python
   {
       "word": string,  # Transcribed word
       "start": float,  # Start time in seconds
       "end": float     # End time in seconds
   }
   ```

## 5. API Endpoints/Functions

### 5.1 Main Functions

1. `download_video(url)`:
   - Downloads video from YouTube URL
   - Returns path to downloaded video file

2. `extract_subtitles(video_path)`:
   - Extracts timestamped subtitles from video
   - Returns list of subtitle segments

3. `split_video_by_subtitles(video_path, subtitles)`:
   - Splits video at subtitle timestamps
   - Returns list of segment file paths

4. `transcribe_segments(segment_paths)`:
   - Transcribes each segment with Whisper
   - Returns word-level timestamp data

5. `split_by_words(segment_paths, word_data)`:
   - Splits segments into word-based videos
   - Returns organized file structure

6. `organize_files(word_videos)`:
   - Organizes files in directory structure
   - Handles duplicate filenames

## 6. Dependencies

### 6.1 External Libraries

1. **yt-dlp**: For downloading YouTube videos
2. **whisper/whisper_timestamped**: For speech-to-text transcription
3. **ffmpeg**: For video processing and splitting
4. **ffprobe**: For media file analysis

### 6.2 System Requirements

1. Python 3.7+
2. FFmpeg installed and accessible in PATH
3. Internet connection for YouTube downloads

## 7. Error Handling

1. **Network Issues**:
   - Retry mechanism for video downloads
   - Graceful handling of connection failures

2. **File Operations**:
   - Check for sufficient disk space
   - Handle permission errors
   - Validate file integrity

3. **Processing Failures**:
   - Log errors with context
   - Continue processing other segments when possible
   - Provide meaningful error messages

## 8. Performance Considerations

1. **Memory Management**:
   - Process videos sequentially to limit memory usage
   - Clean up temporary files after processing

2. **Processing Time**:
   - Whisper transcription is CPU-intensive
   - Consider using GPU acceleration if available
   - Progress reporting for long-running operations

3. **Disk Usage**:
   - Temporary files are cleaned up after processing
   - Output files are compressed where possible

## 9. Security Considerations

1. **Input Validation**:
   - Validate YouTube URLs
   - Sanitize file paths to prevent directory traversal

2. **Resource Limits**:
   - Limit maximum video size
   - Set timeouts for network operations

3. **File Handling**:
   - Use secure temporary file creation
   - Validate file extensions

## 10. Testing Strategy

### 10.1 Unit Tests

1. **Video Download Function**:
   - Test with valid and invalid URLs
   - Verify downloaded file integrity

2. **Subtitle Extraction**:
   - Test with videos that have subtitles
   - Test with videos without subtitles

3. **Video Splitting**:
   - Verify correct timestamp parsing
   - Check output file count and durations

4. **Speech-to-Text**:
   - Test transcription accuracy
   - Verify timestamp extraction

### 10.2 Integration Tests

1. **End-to-End Workflow**:
   - Test complete processing pipeline
   - Verify output directory structure

2. **Error Handling**:
   - Test behavior with network failures
   - Test behavior with corrupted files

## 11. Implementation Plan

### 11.1 Phase 1: Basic Functionality
- Implement video downloading
- Implement subtitle extraction
- Implement basic video splitting

### 11.2 Phase 2: Speech Processing
- Integrate Whisper for transcription
- Implement word-level timestamp extraction
- Implement word-based video splitting

### 11.3 Phase 3: File Organization
- Implement directory structure creation
- Implement duplicate file handling
- Add progress reporting

### 11.4 Phase 4: Optimization
- Optimize performance
- Add error handling and logging
- Comprehensive testing