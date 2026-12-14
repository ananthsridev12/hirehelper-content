"""Split one recorded voice-over into 5 scene clips by the long pauses.
Usage: python3 split_voice.py recording.(m4a|mp3|wav) WORKDIR
Writes WORKDIR/s1.wav .. s5.wav, then run: python3 render_video.py WORKDIR
"""
import re, subprocess, sys
src, work = sys.argv[1], sys.argv[2]
log = subprocess.run(["ffmpeg", "-i", src, "-af", "silencedetect=noise=-35dB:d=1.0", "-f", "null", "-"], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
# keep the 4 longest pauses as scene breaks
pauses = sorted(zip(starts, ends[:len(starts)]), key=lambda p: p[1] - p[0], reverse=True)[:4]
cuts = sorted((a + b) / 2 for a, b in pauses)
if len(cuts) != 4:
    sys.exit(f"Found {len(cuts)} scene breaks, need 4. Re-record with longer pauses between scenes.")
bounds = [0] + cuts + [dur]
for i in range(5):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ss", str(bounds[i]), "-to", str(bounds[i + 1]),
                    "-af", "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse",
                    "-ar", "44100", "-ac", "1", f"{work}/s{i+1}.wav"], check=True)
print("ok: 5 scene clips written")
