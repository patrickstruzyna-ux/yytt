#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Video Processor - All-in-One Script

This script processes YouTube videos by:
1. Downloading a video from a given URL
2. Extracting timestamped subtitles from the YouTube page
3. Splitting the video into shorter segments based on these timestamps
4. Performing local speech-to-text transcription on each segment with timestamps
5. Further splitting videos based on spoken words
6. Organizing output files in subdirectories named after the content of the spoken text
"""

import os
import sys
import re
import subprocess
import math
import string
import whisper_timestamped as whisper
import yt_dlp
import shutil


def detect_video_language(info):
    """
    Detect the language of a YouTube video from its metadata.
    
    Args:
        info (dict): Video information dictionary from yt-dlp
        
    Returns:
        str: Language code (e.g., 'en', 'de', 'es')
    """
    def normalize_language_code(lang_code):
        """Convert language codes like 'en-US' to 'en'"""
        if lang_code:
            return lang_code.split('-')[0].lower()
        return None
    
    # Priority order for language detection:
    # 1. Language field in video info
    # 2. Available subtitle languages
    # 3. Channel language
    # 4. Default to English
    
    # Check video language field
    if 'language' in info and info['language']:
        normalized = normalize_language_code(info['language'])
        if normalized:
            return normalized
    
    # Check available subtitle languages
    if 'subtitles' in info and info['subtitles']:
        # Get the first available subtitle language
        available_langs = list(info['subtitles'].keys())
        if available_langs:
            normalized = normalize_language_code(available_langs[0])
            if normalized:
                return normalized
    
    # Check automatic subtitle languages
    if 'automatic_captions' in info and info['automatic_captions']:
        available_langs = list(info['automatic_captions'].keys())
        if available_langs:
            normalized = normalize_language_code(available_langs[0])
            if normalized:
                return normalized
    
    # Check uploader language (less reliable)
    if 'uploader_language' in info and info['uploader_language']:
        normalized = normalize_language_code(info['uploader_language'])
        if normalized:
            return normalized
    
    # Default to English
    print("Warning: Could not detect video language, defaulting to English")
    return 'en'


def download_video(url, output_dir='.'):
    """
    Download a YouTube video using yt-dlp.
    
    Args:
        url (str): YouTube video URL
        output_dir (str): Directory to save the video
        
    Returns:
        tuple: (video_path, video_id, detected_language)
    """
    print(f"Downloading video from: {url}")
    
    # First, extract video info to detect language
    info_opts = {'skip_download': True}
    with yt_dlp.YoutubeDL(info_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
    # Detect video language
    detected_lang = detect_video_language(info)
    print(f"Detected video language: {detected_lang}")
    
    # Download video without subtitles first (more reliable)
    ydl_opts = {
        'format': "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4] / bv*[height<=720]+ba/b",
        'outtmpl': os.path.join(output_dir, '%(id)s.%(ext)s'),
    }
    
    # Download video first
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info['id']
        video_path = ydl.prepare_filename(info)
    
    # Try different yt-dlp configurations to download subtitles
    subtitle_success = False
    
    # Method 1: Try with different extractor configurations
    for config in [
        {'player_client': ['android']},
        {'player_client': ['web']}, 
        {'player_client': ['ios']},
        {}  # Default
    ]:
        if subtitle_success:
            break
            
        try:
            print(f"Trying subtitle download with config: {config}")
            sub_opts = {
                'skip_download': True,
                'writeautomaticsub': True,
                'subtitleslangs': [detected_lang, 'en', 'en-US'],
                'subtitlesformat': 'vtt',
                'outtmpl': os.path.join(output_dir, '%(id)s.%(ext)s'),
                'extractor_args': {'youtube': config} if config else {}
            }
            
            with yt_dlp.YoutubeDL(sub_opts) as sub_ydl:
                sub_ydl.extract_info(url, download=True)
                subtitle_success = True
                print("Subtitle download successful!")
                break
                
        except Exception as e:
            print(f"Config {config} failed: {str(e)[:100]}...")
            continue
    
    if not subtitle_success:
        print("All subtitle download methods failed")
        
    print(f"Video downloaded to: {video_path}")
    return video_path, video_id, detected_lang


def extract_subtitles(video_path, video_id, language, work_dir):
    """
    Extract subtitles from a video file.
    
    Args:
        video_path (str): Path to the video file
        video_id (str): YouTube video ID
        language (str): Language code for subtitles
        work_dir (str): Working directory where subtitles are saved
        
    Returns:
        str: Path to the subtitle file
    """
    # Look for subtitle files in the working directory
    import glob
    
    # Check in working directory first
    work_dir_paths = [
        os.path.join(work_dir, f"{video_id}.{language}.vtt"),
        os.path.join(work_dir, f"{language}.vtt"),
        os.path.join(work_dir, f"{video_id}.vtt")
    ]
    
    # Also check for files with full video title in working directory
    pattern_matches = glob.glob(os.path.join(work_dir, f"*{video_id}*.{language}.vtt"))
    work_dir_paths.extend(pattern_matches)
    
    subtitle_path = None
    for path in work_dir_paths:
        if os.path.exists(path):
            subtitle_path = path
            print(f"Found subtitle file in work directory: {subtitle_path}")
            break
    
    if subtitle_path:
        print(f"Subtitle file found: {subtitle_path}")
        return subtitle_path
    else:
        print("No subtitle file available.")
        return None


def detect_subtitle_type(subtitle_path):
    """
    Detect if subtitles contain word-level timestamps or simple timestamps.
    
    Args:
        subtitle_path (str): Path to the VTT file
        
    Returns:
        str: 'word-level' if word timestamps found, 'simple' if only segment timestamps
    """
    if not subtitle_path or not os.path.exists(subtitle_path):
        return 'none'
        
    with open(subtitle_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for word-level timestamps (contains <c> tags)
    if '<c>' in content and '</c>' in content:
        return 'word-level'
    
    # Check for simple timestamps (contains --> patterns)
    if '-->' in content:
        return 'simple'
    
    return 'none'


def extract_word_timestamps_from_vtt(subtitle_path):
    """
    Extract word-level timestamps from VTT subtitle file.
    
    Args:
        subtitle_path (str): Path to the VTT file
        
    Returns:
        list: List of word dictionaries with 'word', 'start', 'end' keys, or None if no word timestamps found
    """
    if not subtitle_path or not os.path.exists(subtitle_path):
        return None
        
    with open(subtitle_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    word_timestamps = []
    
    # Split into blocks
    blocks = content.split('\n\n')
    
    for block in blocks:
        lines = block.strip().split('\n')
        
        # Find lines with word-level timestamps
        for line in lines:
            if '<c>' in line and '</' in line:
                # This line contains word-level timestamps
                # Format: prefix<timestamp><c>word</c><timestamp><c>word</c>...
                
                # Extract all word patterns with timestamps
                pattern = r'<(\d{2}:\d{2}:\d{2}\.\d{3})><c>([^<]+)</c>'
                matches = re.findall(pattern, line)
                
                # Also handle the first word without timestamp
                first_word_match = re.match(r'^([^<]+)<', line)
                if first_word_match:
                    first_word = first_word_match.group(1).strip().rstrip(',').rstrip('.')
                    if first_word and matches:
                        first_timestamp = time_to_seconds(matches[0][0])
                        word_timestamps.append({
                            'word': first_word,
                            'start': max(0, first_timestamp - 0.3),
                            'end': first_timestamp
                        })
                
                # Process words with timestamps
                for i, (timestamp, word) in enumerate(matches):
                    word = word.strip()
                    if not word:
                        continue
                    
                    start_time = time_to_seconds(timestamp)
                    
                    # Calculate end time
                    if i + 1 < len(matches):
                        next_timestamp = matches[i + 1][0]
                        end_time = time_to_seconds(next_timestamp)
                    else:
                        end_time = start_time + 0.3  # Default duration
                    
                    word_timestamps.append({
                        'word': word,
                        'start': start_time,
                        'end': end_time
                    })
    
    print(f"Extracted {len(word_timestamps)} word-level timestamps")
    return word_timestamps if word_timestamps else None


def parse_subtitles(subtitle_path):
    """
    Parse VTT subtitle file to extract timestamps and text.
    
    Args:
        subtitle_path (str): Path to the subtitle file
        
    Returns:
        list: List of dictionaries with 'start', 'end', and 'text' keys
    """
    subtitles = []
    
    if not subtitle_path or not os.path.exists(subtitle_path):
        return subtitles
        
    with open(subtitle_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split content into blocks separated by empty lines
    blocks = content.split('\n\n')
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 2:
            continue
            
        # Find the timestamp line (contains -->)
        timestamp_line = None
        text_lines = []
        
        for line in lines:
            if '-->' in line:
                timestamp_line = line
            elif line.strip() and not line.startswith('WEBVTT') and not line.startswith('Kind:') and not line.startswith('Language:'):
                # Clean the text line by removing word-level timestamps and HTML tags
                clean_text = re.sub(r'<[^>]*>', '', line)  # Remove HTML tags
                clean_text = re.sub(r'<\d{2}:\d{2}:\d{2}\.\d{3}>', '', clean_text)  # Remove timestamps
                clean_text = clean_text.strip()
                if clean_text and not clean_text.startswith('[') and not clean_text.endswith(']'):
                    text_lines.append(clean_text)
        
        if timestamp_line and text_lines:
            # Extract start and end times from timestamp line
            # Format: "00:00:04.880 --> 00:00:09.190 align:start position:0%"
            time_match = re.search(r'(\d{2}:\d{2}:\d{2}\.\d{3}) --> (\d{2}:\d{2}:\d{2}\.\d{3})', timestamp_line)
            if time_match:
                start_time, end_time = time_match.groups()
                start_seconds = time_to_seconds(start_time)
                end_seconds = time_to_seconds(end_time)
                
                # Join all text lines
                text = ' '.join(text_lines)
                
                if text:  # Only add if there's actual text content
                    subtitles.append({
                        'start': start_seconds,
                        'end': end_seconds,
                        'text': text
                    })
    
    return subtitles


def time_to_seconds(time_str):
    """
    Convert time string (HH:MM:SS.mmm) to seconds.
    
    Args:
        time_str (str): Time string in HH:MM:SS.mmm format
        
    Returns:
        float: Time in seconds
    """
    h, m, s = time_str.split(':')
    seconds = int(h) * 3600 + int(m) * 60 + float(s)
    return seconds


def seconds_to_time(seconds):
    """
    Convert seconds to time string (HH:MM:SS.mmm).
    
    Args:
        seconds (float): Time in seconds
        
    Returns:
        str: Time string in HH:MM:SS.mmm format
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"


def split_video_by_subtitles(video_path, subtitles, output_dir):
    """
    Split video into segments based on subtitle timestamps.
    
    Args:
        video_path (str): Path to the video file
        subtitles (list): List of subtitle dictionaries
        output_dir (str): Directory to save segments
        
    Returns:
        list: List of paths to the segment files
    """
    segment_paths = []
    
    if not subtitles:
        print("No subtitles available for splitting.")
        return segment_paths
    
    os.makedirs(output_dir, exist_ok=True)
    
    for i, subtitle in enumerate(subtitles):
        start_time = seconds_to_time(subtitle['start'])
        end_time = seconds_to_time(subtitle['end'])
        
        # Create segment filename
        segment_filename = f"segment_{i:03d}.mp4"
        segment_path = os.path.join(output_dir, segment_filename)
        
        # Use ffmpeg to extract segment
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", start_time, "-to", end_time,
            "-i", video_path,
            "-c", "copy", segment_path
        ]
        
        try:
            subprocess.run(cmd, check=True)
            segment_paths.append(segment_path)
            print(f"Created segment: {segment_filename}")
        except subprocess.CalledProcessError as e:
            print(f"Error creating segment {segment_filename}: {e}")
    
    return segment_paths


def transcribe_segments(segment_paths, language):
    """
    Transcribe video segments using Whisper to get word-level timestamps.
    
    Args:
        segment_paths (list): List of paths to segment files
        language (str): Language code for transcription
        
    Returns:
        list: List of word timestamp data for each segment
    """
    word_data = []
    
    # Load Whisper model
    print("Loading Whisper model...")
    model = whisper.load_model("small", device="cpu")
    
    for segment_path in segment_paths:
        print(f"Transcribing segment: {os.path.basename(segment_path)}")
        
        # Extract audio from video
        audio_path = segment_path.replace('.mp4', '.wav')
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", segment_path,
            "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
            audio_path
        ]
        
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error extracting audio from {segment_path}: {e}")
            continue
        
        # Transcribe with Whisper
        try:
            audio = whisper.load_audio(audio_path)
            result = whisper.transcribe(model, audio, language=language)
            
            # Extract word timestamps
            segment_words = []
            for segment in result.get('segments', []):
                for word in segment.get('words', []):
                    if 'confidence' in word and 0.8 <= word['confidence'] <= 1.0:
                        segment_words.append({
                            'word': word['text'],
                            'start': word['start'],
                            'end': word['end']
                        })
            
            word_data.append(segment_words)
            
            # Clean up audio file
            if os.path.exists(audio_path):
                os.remove(audio_path)
                
        except Exception as e:
            print(f"Error transcribing {segment_path}: {e}")
            word_data.append([])
    
    return word_data


def split_video_by_words_directly(video_path, word_timestamps, output_base_dir):
    """
    Split video directly into word-based segments using word timestamps.
    
    Args:
        video_path (str): Path to the main video file
        word_timestamps (list): List of word timestamp dictionaries
        output_base_dir (str): Base directory for output
        
    Returns:
        dict: Dictionary mapping word directories to video file paths
    """
    word_videos = {}
    
    # Characters to remove from filenames
    punctuations = string.punctuation + '«»""'
    
    for word_info in word_timestamps:
        word_text = word_info['word']
        
        # Clean word text for use as directory name
        clean_word = ''.join(char for char in word_text if char not in punctuations).strip()
        
        if not clean_word:
            continue
            
        # Create directory for this word
        word_dir = os.path.join(output_base_dir, clean_word)
        os.makedirs(word_dir, exist_ok=True)
        
        # Determine unique filename
        counter = len([f for f in os.listdir(word_dir) if f.startswith(clean_word) and f.endswith('.mp4')])
        if counter > 0:
            word_filename = f"{clean_word}_{counter}.mp4"
        else:
            word_filename = f"{clean_word}.mp4"
            
        word_path = os.path.join(word_dir, word_filename)
        
        # Extract word video segment directly from main video
        start_time = seconds_to_time(word_info['start'])
        end_time = seconds_to_time(word_info['end'])
        
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", start_time, "-to", end_time,
            "-i", video_path,
            "-c", "copy", word_path
        ]
        
        try:
            # Use shell=True on Windows to handle paths properly
            subprocess.run(cmd, check=True, shell=True)
            if word_dir not in word_videos:
                word_videos[word_dir] = []
            word_videos[word_dir].append(word_path)
            print(f"Created word video: {word_filename}")
        except subprocess.CalledProcessError as e:
            print(f"Error creating word video for '{clean_word}': {e}")
    
    return word_videos


def split_by_words(segment_paths, word_data, output_base_dir):
    """
    Split segments into word-based videos.
    
    Args:
        segment_paths (list): List of paths to segment files
        word_data (list): List of word timestamp data for each segment
        output_base_dir (str): Base directory for output
        
    Returns:
        dict: Dictionary mapping word directories to video file paths
    """
    word_videos = {}
    
    # Characters to remove from filenames
    punctuations = string.punctuation + '«»""'
    
    for segment_path, words in zip(segment_paths, word_data):
        for word_info in words:
            word_text = word_info['word']
            
            # Clean word text for use as directory name
            clean_word = ''.join(char for char in word_text if char not in punctuations).strip()
            
            if not clean_word:
                continue
                
            # Create directory for this word
            word_dir = os.path.join(output_base_dir, clean_word)
            os.makedirs(word_dir, exist_ok=True)
            
            # Determine unique filename
            counter = len([f for f in os.listdir(word_dir) if f.startswith(clean_word) and f.endswith('.mp4')])
            if counter > 0:
                word_filename = f"{clean_word}_{counter}.mp4"
            else:
                word_filename = f"{clean_word}.mp4"
                
            word_path = os.path.join(word_dir, word_filename)
            
            # Extract word video segment
            start_time = seconds_to_time(word_info['start'])
            end_time = seconds_to_time(word_info['end'])
            
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-ss", start_time, "-to", end_time,
                "-i", segment_path,
                "-c", "copy", word_path
            ]
            
            try:
                subprocess.run(cmd, check=True)
                if word_dir not in word_videos:
                    word_videos[word_dir] = []
                word_videos[word_dir].append(word_path)
                print(f"Created word video: {word_filename}")
            except subprocess.CalledProcessError as e:
                print(f"Error creating word video for '{clean_word}': {e}")
    
    return word_videos


def organize_files(word_videos):
    """
    Organize word video files in directory structure.
    
    Args:
        word_videos (dict): Dictionary mapping word directories to video file paths
    """
    print("Organizing files...")
    for word_dir, video_files in word_videos.items():
        print(f"Word directory '{os.path.basename(word_dir)}' contains {len(video_files)} videos")
    
    print("File organization complete.")


def main():
    """
    Main function to process YouTube video.
    """
    if len(sys.argv) < 2:
        print("Usage: python youtube_video_processor.py <YouTube_URL>")
        sys.exit(1)
    
    youtube_url = sys.argv[1]
    
    # Create working directory
    work_dir = "youtube_processing"
    os.makedirs(work_dir, exist_ok=True)
    
    # Step 1: Download video
    video_path, video_id, detected_language = download_video(youtube_url, work_dir)
    
    # Step 2: Extract subtitles
    subtitle_path = extract_subtitles(video_path, video_id, detected_language, work_dir)
    
    # Step 3: Detect subtitle type and process accordingly
    if subtitle_path:
        subtitle_type = detect_subtitle_type(subtitle_path)
        print(f"Detected subtitle type: {subtitle_type}")
    else:
        subtitle_type = 'none'
    
    if subtitle_type == 'word-level':
        # WORD-LEVEL TIMESTAMPS: Direct word splitting (don't touch this working code!)
        word_timestamps = extract_word_timestamps_from_vtt(subtitle_path)
        print(f"Found {len(word_timestamps)} word-level timestamps in subtitles")
        print("Skipping Whisper transcription and using subtitle word timestamps")
        
        # Step 4: Split video directly by words using subtitle timestamps
        words_dir = os.path.join(work_dir, "word_videos")
        word_videos = split_video_by_words_directly(video_path, word_timestamps, words_dir)
        
    elif subtitle_type == 'simple':
        # SIMPLE TIMESTAMPS: Split by segments, then transcribe each segment, then split by words
        print("Found simple timestamps - using segment-based approach")
        
        # Step 4: Parse subtitles for segments
        subtitles = parse_subtitles(subtitle_path)
        print(f"Found {len(subtitles)} subtitle segments")
        
        # Step 5: Split video by subtitle segments
        segments_dir = os.path.join(work_dir, "segments")
        segment_paths = split_video_by_subtitles(video_path, subtitles, segments_dir)
        print(f"Created {len(segment_paths)} video segments")
        
        # Step 6: Transcribe each segment with Whisper to get word-level timestamps
        word_data = transcribe_segments(segment_paths, detected_language)
        
        # Step 7: Split segments by words using Whisper word timestamps
        words_dir = os.path.join(work_dir, "word_videos")
        word_videos = split_by_words(segment_paths, word_data, words_dir)
        
    else:
        # NO SUBTITLES: Process whole video with Whisper
        print("No subtitles found, processing entire video as one segment")
        
        # Step 4: Process whole video as one segment
        segments_dir = os.path.join(work_dir, "segments")
        os.makedirs(segments_dir, exist_ok=True)
        whole_video_path = os.path.join(segments_dir, "segment_000.mp4")
        shutil.copy2(video_path, whole_video_path)
        segment_paths = [whole_video_path]
        
        # Step 5: Transcribe segments
        word_data = transcribe_segments(segment_paths, detected_language)
        
        # Step 6: Split by words
        words_dir = os.path.join(work_dir, "word_videos")
        word_videos = split_by_words(segment_paths, word_data, words_dir)
    
    # Final step: Organize files
    organize_files(word_videos)
    
    print(f"Processing complete! Results are in: {work_dir}")


if __name__ == "__main__":
    main()