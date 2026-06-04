#!/usr/bin/env python3

import sys
import numpy as np
import librosa
#import time

SR = 8000
N_FFT = 256
HOP = 128
N_MELS = 64
FMIN = 50
FMAX = 2000

mel_basis = librosa.filters.mel(
    sr=SR,
    n_fft=N_FFT,
    n_mels=N_MELS,
    fmin=FMIN,
    fmax=FMAX,
)

window = np.hanning(N_FFT).astype(np.float32)
buffer = np.zeros(N_FFT, dtype=np.float32)

#frame_count = 0
#total_t_read = 0
#total_t_proc = 0
#total_t_write = 0

# t0 = time.perf_counter_ns()
while True:
#    t0 = time.perf_counter_ns()
    raw = sys.stdin.buffer.read(HOP * 2)  # int16 = 2 bytes

    if len(raw) < HOP * 2:
        break

#    t_read = time.perf_counter_ns()
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    samples /= 32768.0

    buffer[:-HOP] = buffer[HOP:]
    buffer[-HOP:] = samples

    frame = buffer * window

    fft = np.fft.rfft(frame, n=N_FFT)
    power = np.abs(fft) ** 2

    mel = mel_basis @ power

    # log_mel = librosa.power_to_db(mel, ref=1.0)

    # simple per-frame normalization
    # log_mel = (log_mel - log_mel.mean()) / (log_mel.std() + 1e-8)
    log_mel = librosa.power_to_db(mel, ref=1.0)
    log_mel = (log_mel + 60.0) / 40.0

#    t_proc = time.perf_counter_ns()
    sys.stdout.buffer.write(log_mel.astype(np.float32).tobytes())
    sys.stdout.buffer.flush()
#    t_write = time.perf_counter_ns()
#    frame_count += 1

#    total_t_read += (t_read - t0)
#    total_t_proc += (t_proc - t_read)
#    total_t_write += (t_write - t_proc)

#    if frame_count % 100 == 0:
#        avg_t_read = total_t_read / frame_count
#        avg_t_proc = total_t_proc / frame_count
#        avg_t_write = total_t_write / frame_count
 #       avg_t_total = avg_t_read + avg_t_proc + avg_t_write
#        print(
 #           f"SPEC "
  #          f"avg read={(avg_t_read)/1e6:.3f}ms "
   #         f"avg proc={(avg_t_proc)/1e6:.3f}ms "
    #        f"avg write={(avg_t_write)/1e6:.3f}ms "
     #       f"avg total={(avg_t_total)/1e6:.3f}ms",
      #      file=sys.stderr,
       #     flush=True
       # )
