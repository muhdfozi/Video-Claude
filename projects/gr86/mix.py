"""Gabung video bahagian + VO studio + muzik (ducking) + SFX dari build/sfx.json.
  python3 projects/gr86/mix.py <t0> <t1> <output.mp4> [video=build/part_video.mp4]"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
SFXDIR = os.path.join(HERE, "raw", "sfx", "Sound Effect")
SFX = {
    "flashwhoosh": "01_AzisJS_Free_SFX_Vol1/07 - Flash Whoosh.wav", "swoosh": "05_JayBendon_SFX_Breakdown/13 - Swoosh.wav",
    "whoosh2": "03_Editverse_SFX_Breakdown/05 - Short Whoosh.wav", "swish": "03_Editverse_SFX_Breakdown/09 - Mixkit Swish.wav",
    "pop": "05_JayBendon_SFX_Breakdown/15 - Pop.wav", "click": "05_JayBendon_SFX_Breakdown/07 - Click.wav", "tap": "05_JayBendon_SFX_Breakdown/05 - Tap.wav",
    "hit": "03_Editverse_SFX_Breakdown/03 - MA Original Sound (Hit).wav", "glitch": "02_AuraFX_Sound_Effects_For_Motion/04 - Glitch.wav",
    "flash": "02_AuraFX_Sound_Effects_For_Motion/03 - Camera Flash.wav", "riser": "02_AuraFX_Sound_Effects_For_Motion/06 - Riser.wav",
    "shine": "02_AuraFX_Sound_Effects_For_Motion/01 - Glass Shine.wav", "thunder": "02_AuraFX_Sound_Effects_For_Motion/08 - Thunder.wav",
    "lowrise": "02_AuraFX_Sound_Effects_For_Motion/07 - Low Rise.wav", "shutter": "05_JayBendon_SFX_Breakdown/09 - Shutter.wav",
    "count": "01_AzisJS_Free_SFX_Vol1/09 - Digital Counting.wav", "notif": "01_AzisJS_Free_SFX_Vol1/10 - iPhone Notification.wav",
}
MUSIC = os.path.join(HERE, "raw", "Music", "v24044gl0000cthro1vog65gunpi1teg.mp4")
MUSIC_OFF = 1.0      # mula lagu pertama
def dec(path, ss=0.0, t=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def main():
    t0, t1, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    vid = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HERE, "build", "part_video.mp4")
    n = int((t1 - t0) * SR)
    sfx = np.zeros((n, 2), np.float32)
    for t, k, g in json.load(open(os.environ.get("SFXJSON") or os.path.join(HERE, "build", "sfx.json"))):
        if k not in SFX or t < t0 - 2 or t > t1: continue
        a = dec(os.path.join(SFXDIR, SFX[k])) * g
        i = int((t - t0) * SR); j0 = max(0, -i); i = max(0, i)
        m = min(len(a) - j0, n - i)
        if m > 0: sfx[i:i + m] += a[j0:j0 + m]
    sfx_p = os.path.join(HERE, "build", "sfx_part.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sfx_p], input=sfx.tobytes(), check=True)
    fade = f"afade=t=out:st={max(0, t1 - t0 - 1.5)}:d=1.5" if out.endswith("final.mp4") or t1 > 125 else "anull"
    mute = "1"
    mp = os.environ.get("MUTEJSON") or os.path.join(HERE, "build", "music_mute.json")
    for a, b in (json.load(open(mp)) if os.path.exists(mp) else []):
        a, b = a - t0, b - t0
        mute += f"*(1-min(1,max(0,(t-({a:.3f}))/0.12))*min(1,max(0,(({b:.3f})-t)/0.12)))"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid,
                    "-ss", str(MUSIC_OFF + t0), "-t", str(t1 - t0), "-i", MUSIC,
                    "-i", sfx_p, "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(HERE, "vo", "vo_studio.wav"),
                    "-filter_complex",
                    "[3:a]aformat=channel_layouts=stereo,apad,asplit[vo][key];"
                    "[1:a]aformat=channel_layouts=stereo,volume=0.30,volume='" + mute + "':eval=frame[m];[m][key]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=350[md];"
                    "[2:a]volume=0.55[s];[vo][md][s]amix=inputs=3:normalize=0:duration=first," + fade + ",alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(t1 - t0), "-movflags", "+faststart", out], check=True)
    print("->", out)
if __name__ == "__main__":
    main()
