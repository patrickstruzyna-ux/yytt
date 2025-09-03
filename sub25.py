#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Subtitle Extractor with Word-Level Timestamps

This script downloads YouTube videos and extracts word-level timestamps from subtitles.
"""

import os
import sys
import re
import yt_dlp
import shutil
import glob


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


def download_video_with_subtitles(url, output_dir='.'):
    """
    Download a YouTube video with subtitles using automatic language detection.
    
    Args:
        url (str): YouTube video URL
        output_dir (str): Directory to save the video and subtitles
        
    Returns:
        tuple: (video_path, video_id, detected_language, subtitle_path)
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
    
    # Find the downloaded subtitle file
    subtitle_path = find_subtitle_file(video_id, detected_lang, output_dir)
    
    return video_path, video_id, detected_lang, subtitle_path


def find_subtitle_file(video_id, language, work_dir):
    """
    Find the downloaded subtitle file in the working directory.
    
    Args:
        video_id (str): YouTube video ID
        language (str): Language code for subtitles
        work_dir (str): Working directory where subtitles are saved
        
    Returns:
        str: Path to the subtitle file or None if not found
    """
    # Look for subtitle files in the working directory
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


def save_word_timestamps_to_file(word_timestamps, output_file):
    """
    Save word-level timestamps to a text file.
    
    Args:
        word_timestamps (list): List of word timestamp dictionaries
        output_file (str): Path to output file
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("Word-Level Timestamps\n")
        f.write("=====================\n\n")
        
        for i, word_info in enumerate(word_timestamps):
            start_time = seconds_to_time(word_info['start'])
            end_time = seconds_to_time(word_info['end'])
            word = word_info['word']
            f.write(f"{i+1:4d}: {start_time} --> {end_time} | {word}\n")
    
    print(f"Word timestamps saved to: {output_file}")


def main():
    """
    Main function to extract word-level timestamps from YouTube video.
    """
    if len(sys.argv) < 2:
        print("Usage: python sub25.py <YouTube_URL>")
        sys.exit(1)
    
    youtube_url = sys.argv[1]
    
    # Create working directory
    work_dir = "subtitle_extraction"
    os.makedirs(work_dir, exist_ok=True)
    
    print("=== YouTube Subtitle Extractor with Word-Level Timestamps ===")
    
    # Step 1: Download video and subtitles
    video_path, video_id, detected_language, subtitle_path = download_video_with_subtitles(youtube_url, work_dir)
    
    # Step 2: Extract word-level timestamps
    if subtitle_path:
        word_timestamps = extract_word_timestamps_from_vtt(subtitle_path)
        
        if word_timestamps:
            print(f"\nSuccessfully extracted {len(word_timestamps)} word-level timestamps!")
            
            # Save timestamps to text file
            timestamps_file = os.path.join(work_dir, f"{video_id}_word_timestamps.txt")
            save_word_timestamps_to_file(word_timestamps, timestamps_file)
            
            print(f"\nResults:")
            print(f"- Video: {video_path}")
            print(f"- Subtitles: {subtitle_path}")
            print(f"- Word timestamps: {timestamps_file}")
            print(f"- Language: {detected_language}")
            
        else:
            print("No word-level timestamps found in subtitles")
    else:
        print("No subtitle file available for processing")
    
    print(f"\nProcessing complete! Results are in: {work_dir}")


if __name__ == "__main__":
    main()