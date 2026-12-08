# 把 Flow Music 生的整首配樂，切成一段「頭尾接起來聽不出接縫」的循環。
#
# 用法（在遊戲資料夾裡跑，例如 fatmao）：python tools/做配樂循環.py audio/src/chubby-cat-launch_a.wav [小節數]
# 擼貓拆彈也用這支：cd lumao 後 python ../fatmao/tools/做配樂循環.py audio/src/tiptoe-purr.mp3（原檔可以是 wav／mp3）
# 做法：
#   1. 從鼓點抓速度（BPM），一小節＝4 拍。
#   2. 試各種起點，找「起點附近」和「起點＋N 小節附近」聽起來最像的那一組（頻譜＋鼓點都比）。
#   3. 起點那 60 毫秒跟終點後面接著的聲音交叉淡化，所以從尾巴跳回開頭是連續的。
# 產出：
#   audio/bgm.mp3          遊戲用：前後各多放 1 秒（尾巴在前、開頭在後），遊戲用 Web Audio 從 1 秒處循環到 1 秒＋長度，
#                          mp3 解碼器開頭多出來的幾毫秒會讓頭尾一起位移，接點還是連續的。
#   audio/bgm.json         循環的起點、長度（秒），遊戲讀這個
#   audio/試聽_循環3次.mp3 把循環接 3 次，給用戶聽接縫
import json, subprocess, sys
import numpy as np
from scipy.io import wavfile

SRC = sys.argv[1]
BARS = [int(sys.argv[2])] if len(sys.argv) > 2 else [16, 24, 32]
import os
BR = os.environ.get('BR', '48k')   # 遊戲用 mp3 的位元率（2026-12-08 用戶嫌 96k 立體聲 640 KB 太大）
SR_OUT = os.environ.get('SR_OUT', '32000')
XF = 0.06          # 交叉淡化秒數
PAD = 1.0          # bgm.mp3 前後多放的秒數

if not SRC.lower().endswith('.wav'):          # Flow Music 下載成 mp3／m4a 也行：先轉成暫存 wav
    tmpwav = 'audio/_src_tmp.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', SRC, tmpwav], check=True)
    sr, x = wavfile.read(tmpwav); os.remove(tmpwav)
else:
    sr, x = wavfile.read(SRC)
x = x.astype(np.float32) / (32768.0 if x.dtype == np.int16 else 1.0)
if x.ndim == 1: x = x[:, None]
mono = x.mean(1)

# 去掉結尾的靜音
amp = np.abs(mono)
end = len(mono) - np.argmax(amp[::-1] > 0.01)
mono, x = mono[:end], x[:end]

# 特徵：每 hop 一格的對數頻譜（32 段）＋鼓點強度
hop, win = 512, 2048
n = (len(mono) - win) // hop
frames = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop][:n] * np.hanning(win)
spec = np.abs(np.fft.rfft(frames, axis=1))
edges = np.unique(np.geomspace(2, spec.shape[1] - 1, 33).astype(int))
bands = np.log1p(np.stack([spec[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1))
onset = np.maximum(0, np.diff(bands, axis=0, prepend=bands[:1])).sum(1)
onset = (onset - onset.mean()) / (onset.std() + 1e-9)

# 速度：鼓點自相關，限 110～190 BPM
fps = sr / hop
ac = np.correlate(onset, onset, 'full')[len(onset) - 1:]
lags = np.arange(len(ac))
bpm_of = 60 * fps / np.maximum(lags, 1)
ok = (bpm_of > 110) & (bpm_of < 190)
lag = lags[ok][np.argmax(ac[ok])]
# 用拋物線細調到小數格
a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
lagf = lag + 0.5 * (a - c) / (a - 2 * b + c)
beat = lagf / fps
print(f'BPM ≈ {60 / beat:.2f}')

# 找最像的起點／終點
W = int(round(beat * 8 * fps))            # 比對 2 小節長的窗
best = None
for bars in BARS:
    L = beat * 4 * bars
    Lf = L * fps
    for s in range(int(2 * fps), n - int(Lf) - W - 1):
        e = int(round(s + Lf))
        if e + W >= n: break
        d = np.mean((bands[s:s + W] - bands[e:e + W]) ** 2) + 0.3 * np.mean((onset[s:s + W] - onset[e:e + W]) ** 2)
        if best is None or d < best[0]:
            best = (d, bars, s, L)
d, bars, s, L = best
start = s * hop / sr
print(f'選 {bars} 小節，起點 {start:.3f}s，長度 {L:.3f}s，差異 {d:.4f}')

# 交叉淡化：開頭 XF 秒＝原本開頭淡入＋終點後面的聲音淡出
S0, N, X = int(round(start * sr)), int(round(L * sr)), int(XF * sr)
loop = x[S0:S0 + N].copy()
t = np.linspace(0, 1, X)[:, None]
loop[:X] = x[S0:S0 + X] * np.sin(t * np.pi / 2) + x[S0 + N:S0 + N + X] * np.cos(t * np.pi / 2)
peak = np.abs(loop).max()
loop *= 0.89 / peak                        # 頂到 -1 dB

def save_mp3(arr, path, br=BR, mono=True):
    tmp = path + '.tmp.wav'
    wavfile.write(tmp, sr, (np.clip(arr, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, *(['-ac', '1', '-ar', SR_OUT] if mono else []), '-c:a', 'libmp3lame', '-b:a', br, path], check=True)
    import os; os.remove(tmp)

P = int(PAD * sr)
save_mp3(np.concatenate([loop[-P:], loop, loop[:P]]), 'audio/bgm.mp3')
save_mp3(np.concatenate([loop, loop, loop]), f'audio/試聽_循環3次_{BR}.mp3')
json.dump({'loopStart': PAD, 'loopLen': round(N / sr, 6), 'bpm': round(60 / beat, 2), 'bars': bars, 'src': SRC, 'srcStart': round(start, 4)},
          open('audio/bgm.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('audio/bgm.mp3', os.path.getsize('audio/bgm.mp3'), 'bytes')
