import os
import re
import subprocess


def convert_filename(filename):
  match = re.search(r'(\d{3})\.mp4$', filename)
  if match: 
    minutes = int(match.group(1))
    hours = minutes // 60
    minutes = minutes % 60
    new_name = re.sub(r'\d{3}\.mp4$', f'{hours:02d}{minutes:02d}.mp4', filename)
    return new_name
  else:
    return filename


for root, dirs, files in os.walk('/home/pipi/YT/'):
  for file in files:
    if file.endswith('.bat'):
      file_path = os.path.join(root, file)
      print("1:", file_path)
      dateiname = os.path.basename(file_path)
      if re.match(r"^[a-zA-Z0-9_-]{11}\.bat$", dateiname):
        print("2:", file_path)
        with open(file_path, 'r') as f:
          lines = f.readlines()
          new_lines = []
        #print(file_path)
        for line in lines:
          if len(line) >= 96:
            new_line = line[:58] + line[67] + line[68] + line[70] + line[71] + line[58:]
            web_attrib = " -codec:v libx264 -profile:v main -preset slow -b:v 1500k -maxrate 1500k -bufsize 1000k -vf scale=1280:-2 -codec:a aac -b:a 128k "
            new_line2 = new_line[:71] + '00:00' + new_line[76:87] + '00:00' + new_line[92:98] + web_attrib + new_line[99:]
            new_lines.append(new_line2)
        folder_path = os.path.dirname(file_path)
        new_sh = folder_path + "/korriegierte.sh"
        with open(new_sh, 'w') as f:
          f.writelines(new_lines)
        
        file_name = os.path.splitext(os.path.basename(file_path))[0]
        ffmpeg_helper = folder_path + "/" + file_name
        ffmpeg_command = ["ffmpeg", "-i", f"{ffmpeg_helper}.mp4", "-f", "segment", "-segment_time", "60", "-reset_timestamps", "1", "-c", "copy", f"{ffmpeg_helper}%03d.mp4"]
        subprocess.call(ffmpeg_command)
        
        for root, dirs, files in os.walk(folder_path):
          for file in files:
            if file.endswith('.mp4'):
              file_path = os.path.join(root, file)
              new_name = convert_filename(file)
              if new_name != file:
                os.rename(file_path, os.path.join(root, new_name))
  
