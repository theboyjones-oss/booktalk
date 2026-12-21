import os, time, json, numpy as np, soundfile as sf
OUT = os.environ.get('OUT', 'out'); os.makedirs(OUT, exist_ok=True)
TEXTS = {
 'narration': "Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do. Once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it, and what is the use of a book, thought Alice, without pictures or conversations?",
 'dialogue': "\u201cWho are you?\u201d said the Caterpillar. Alice replied, rather shyly, \u201cI hardly know, sir, just at present. At least I know who I was when I got up this morning, but I think I must have been changed several times since then.\u201d",
}
def record(model, voice, kind, wav, sr, secs):
    dur = len(wav) / sr; fn = f"{model}__{voice}__{kind}.wav".replace(' ', '_')
    sf.write(os.path.join(OUT, fn), np.asarray(wav, dtype=np.float32).reshape(-1), sr)
    line = f"{model:12} {voice:14} {kind:9} audio {dur:5.1f}s  made in {secs:5.1f}s  = {dur/secs:5.2f}x real time (2 CPU cores)"
    print(line, flush=True)
    with open(os.path.join(OUT, 'results.txt'), 'a') as f: f.write(line + '\n')
def timed(fn):
    t = time.time(); r = fn(); return r, time.time() - t
