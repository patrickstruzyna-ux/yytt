import os
import string
import whisper_timestamped as whisper

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)
def rip_inwords(datei, yt_id):
    punctuations = string.punctuation + '«»""'
    audio = whisper.load_audio(datei)
    model = whisper.load_model("tiny", device="cpu")
    result = whisper.transcribe(model, audio, language="de")
    text = ' '.join([word['text'] for segment in result['segments'] for word in segment['words']])
    if text:
        no_punct = ''.join(char for char in text if char not in punctuations)
        new_filename = f"{no_punct}.mp4"
        os.rename(datei, new_filename)
        print(f"Datei umbenannt zu: {new_filename}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Bitte geben Sie einen Pfad an.")
        sys.exit(1)

    path = sys.argv[1]
    yt_id = "123456"  # Hier können Sie eine andere ID angeben, falls erforderlich

    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith(".mp4"):
                file_path = os.path.join(root, file)
                rip_inwords(file_path, yt_id)