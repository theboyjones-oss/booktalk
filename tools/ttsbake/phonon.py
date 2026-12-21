import os, subprocess, ptts
from common import TEXTS, record, timed
os.environ.setdefault('OMP_NUM_THREADS', '2')
try: print(subprocess.run(['ptts', '--list-voices'], capture_output=True, text=True, timeout=300).stdout[:3000])
except Exception as e: print('list-voices failed', e)
tts = ptts.TTS(lang='en'); tts.synth("Warm up.")
voices = [None]
try:
    import inspect; print('synth signature:', inspect.signature(tts.synth))
except Exception: pass
for v in ['Zoey', 'default']:
    pass
for k, t in TEXTS.items():
    a, s = timed(lambda: tts.synth(t)); record('Phonon31m', 'default', k, a, 24000, s)
# other voices via the CLI (Python takes voice names too, but the CLI is documented)
import re
lst = subprocess.run(['ptts', '--list-voices'], capture_output=True, text=True).stdout
names = [n for n in re.findall(r'^\s*([A-Z][A-Za-z_-]+)', lst, re.M)][:40]
picked = [n for n in names if n not in ('Voices', 'Name')][:3] or ['Zoey']
for v in picked:
    for k, t in TEXTS.items():
        import time; f = f'/tmp/ph_{v}_{k}.wav'; t0 = time.time()
        r = subprocess.run(['ptts', '--lang', 'en', '--voice', v, t, '-o', f], capture_output=True, text=True)
        if r.returncode: print('voice', v, 'failed', r.stderr[-300:]); break
        import soundfile as sf; a, sr = sf.read(f); record('Phonon31m', v, k, a, sr, time.time() - t0)
