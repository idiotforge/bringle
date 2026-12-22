import subprocess
from pathlib import Path
import os
from base64 import encodebytes
from yt_dlp import YoutubeDL
from random import randrange
from flask import Flask, render_template, send_from_directory
# collect all videos from bringus' channels
Videos = []
with YoutubeDL({
  'extract_flat': True,
  'quiet': True,
  'noprogress': True,
}) as ytdl:
  def collect(channelid):
    info = ytdl.extract_info(f'https://www.youtube.com/@{channelid}/videos', download=False)
    entries = info.get('entries')
    if entries:
      for entry in entries:
        title = entry.get('title')
        id = entry.get('id')
        duration = entry.get('duration')
        if title and duration and id:
          teststring = title.lower()
          # dont include shorts, stuff that's member only, the "[] to conk out to" videos
          if not (duration < 61 or "conk out" in teststring or "member cut" in teststring):
            Videos.append((title, duration, id))
  collect('BringusStudios')
  collect('JonBringus')
def getRandomFrame(video) -> str:
  second = randrange(30, video[1] - 60)
  filename = f'temp{randrange(0, 999999)}.png'
  link = 'https://youtu.be/' + video[2] + f'?t={second}'
  returncode = 727
  # retry until we get the image
  while True:
    ytdlp = subprocess.Popen(['yt-dlp', '-o', filename, '-f', 'bv*[height<=720]/b', '--download-sections', '*from-url', '--downloader-args', 'ffmpeg_o1:-c png -f image2 -update 1 -frames 1', link], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    returncode = ytdlp.wait()
    if returncode == 0:
      return filename
    else:
      print('ytdlp errored out, retrying...')

# flask web app slop
app = Flask("bringle")

@app.route("/bringle")
def bringle():
  return render_template('bringle.html', videos = Videos)

@app.route("/bringle/get_video")
def get_video():
  video = Videos[randrange(0, len(Videos) - 1)]
  framepath = getRandomFrame(video)
  framefile = open(framepath, 'rb')
  # encode the image as base64 so it can be removed from the server after it gets sent
  frame = encodebytes(framefile.read()).decode('utf-8')
  framefile.close()
  os.unlink(Path(framepath))
  return {
    'title': video[0],
    'img': frame
  }
@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'), 'favicon.ico', mimetype='image/vnd.microsoft.icon')
# "error handling"
@app.errorhandler(404)
def pagenotfound(error):
  return ''
@app.errorhandler(500)
def internal(error):
  return ''