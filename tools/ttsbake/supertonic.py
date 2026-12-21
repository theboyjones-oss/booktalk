import os, sys, numpy as np, onnxruntime as ort
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'stprobe'))
from helper import TextToSpeech, load_cfgs, load_text_processor, load_voice_style
from common import TEXTS, record, timed
A = sys.argv[1]; onnx = os.path.join(A, 'onnx')
o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.inter_op_num_threads = 1
S = lambda n: ort.InferenceSession(os.path.join(onnx, n), sess_options=o, providers=['CPUExecutionProvider'])
tts = TextToSpeech(load_cfgs(onnx), load_text_processor(onnx), S('duration_predictor.onnx'), S('text_encoder.onnx'), S('vector_estimator.onnx'), S('vocoder.onnx'))
for nm, f in [('Edward', 'M5'), ('Bella', 'F2')]:
    st = load_voice_style([os.path.join(A, 'voice_styles', f + '.json')])
    for k, t in TEXTS.items():
        (w, d), s = timed(lambda: tts(t, 'en', st, 5)); record('Supertonic3', nm, k, w[0], tts.sample_rate, s)
