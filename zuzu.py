import yt_dlp

url = "https://www.youtube.com/watch?v=CJpUeMHtJG0&t=8168s"
subtitle_language = "de"

ydl_opts = {
    'outtmpl': '%(title)s.%(ext)s',
    'subtitleslangs': [subtitle_language],
    'writeautomaticsub': True,
    'skip_download': True
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([url])