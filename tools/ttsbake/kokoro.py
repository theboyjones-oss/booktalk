import sys, os, sherpa_onnx
from common import TEXTS, record, timed
d = sys.argv[1]
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
    model=os.path.join(d, 'model.onnx'), voices=os.path.join(d, 'voices.bin'), tokens=os.path.join(d, 'tokens.txt'),
    data_dir=os.path.join(d, 'espeak-ng-data'), lexicon=os.path.join(d, 'lexicon-us-en.txt')), num_threads=2))
tts = sherpa_onnx.OfflineTts(cfg)
tts.generate("Warm up.", sid=0, speed=1.0)
for name, sid in [('af_heart', 3), ('bf_emma', 21), ('bm_george', 26), ('bm_fable', 25)]:
    for k, t in TEXTS.items():
        a, s = timed(lambda: tts.generate(t, sid=sid, speed=1.0)); record('Kokoro', name, k, a.samples, a.sample_rate, s)
