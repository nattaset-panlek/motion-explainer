# Transcribe a 16 kHz mono WAV with faster-whisper. Prints "[sec] text" lines to stdout.
# Decodes the WAV with the stdlib (avoids PyAV version issues).
import sys, wave
import numpy as np
from faster_whisper import WhisperModel

model, path = sys.argv[1], sys.argv[2]
w = wave.open(path)
audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, info = WhisperModel(model, device="cpu", compute_type="int8").transcribe(audio, vad_filter=True)
print(f"# language={info.language}")
for s in segs:
    print(f"[{int(s.start)}] {s.text.strip()}", flush=True)
