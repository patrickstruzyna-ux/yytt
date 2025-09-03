from pytube import YouTube

def mp4down(youtube_id):
    url = f'https://www.youtube.com/watch?v={youtube_id}'
    yt = YouTube(url)

    # Suche nach dem besten Video-Stream mit einer Auflösung von 1080p
    video = yt.streams.filter(res="1080p").first()

    # Falls kein 1080p-Stream verfügbar ist, nehme den besten 720p-Stream
    if not video:
        video = yt.streams.filter(res="720p").first()

    # Falls immer noch kein Stream gefunden wurde, nehme den besten verfügbaren Stream
    if not video:
        video = yt.streams.get_highest_resolution()

    # Download des Video-Streams
    output_file = video.download(output_path='/home/pipi/YT')

    print(f'Video downloaded: {output_file}')

# Beispielaufruf
mp4down("vgYi3Wr7v_g")
