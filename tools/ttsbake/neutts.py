import os, torch
torch.set_num_threads(2)
from common import TEXTS, record, timed
from neutts import NeuTTS2E
tts = NeuTTS2E()
tts.infer("Warm up.", speaker="emily", emotion="neutral")
for sp in ['paul', 'emily', 'steven']:
    for k, t in TEXTS.items():
        a, s = timed(lambda: tts.infer(t, speaker=sp, emotion='neutral')); record('NeuTTS-2E', sp, k, a, 24000, s)
