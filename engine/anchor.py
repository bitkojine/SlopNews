from show import order, script, takes
from pronunciation import phonemize_live, readings
import onnxruntime as rt
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, os

o = rt.SessionOptions()
o.intra_op_num_threads = 2
o.inter_op_num_threads = 1
k = Kokoro.from_session(
    rt.InferenceSession("kokoro.onnx", sess_options=o), "voices.bin"
)
voice = k.get_voice_style("am_michael") * 0.72 + k.get_voice_style("am_fenrir") * 0.28
for number, i in enumerate(order, 1):
    line = script[i][2].replace("|", " ").replace("~", " ")
    for x, y in [
        ("SlopNews", "Slop News"),
        ("GPT-6.3", "G P T six point three"),
        ("PINs", "pins"),
        ("DesignArena", "Design Arena"),
        ("xQc", "X Q C"),
        ("EU", "E U"),
        ("OpenAI", "Open AI"),
    ]:
        line = line.replace(x, y)
    f = f"bulletin/{i}.wav"
    if os.path.exists(f):
        continue
    values = readings(takes[i], number)
    phones = phonemize_live(line, values, k.tokenizer)
    audio_input = phones if values else line
    a, s = k.create(
        audio_input, voice=voice, speed=1.04 if i < 33 else 1.11,
        is_phonemes=bool(values),
    )
    ids = np.where(abs(a) > 0.009)[0]
    a = a[max(0, ids[0] - 1400) : ids[-1] + 2300]
    sf.write(f, a, s)
    print(i, round(len(a) / s, 2), phones, flush=True)
