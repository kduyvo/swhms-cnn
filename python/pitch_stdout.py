#!/usr/bin/env python3

#import time
#t0 = time.perf_counter_ns()
import sys
import struct
from pathlib import Path
from pitchCNN import SwiftF0CNN

import numpy as np
import torch
import torch.nn as nn

#t_import_libraries = time.perf_counter_ns()

torch.set_num_threads(1)

N_MELS = 64
CONTEXT = 0
N_CLASSES = 225
UNVOICED_CLASS = 224

F_MIN = 80.0
CENTS_PER_BIN = 20.0

# CHECKPOINT = "../tinyCNN_2.pt"

SCRIPT_DIR = Path(__file__).resolve().parent
CHECKPOINT = SCRIPT_DIR.parent / "best_swiftF0.pt"
DEVICE = "cpu"

def bin_to_freq(bin_id):
    cents = bin_id * CENTS_PER_BIN
    return F_MIN * (2.0 ** (cents / 1200.0))
#t_settings = time.perf_counter_ns()
model = SwiftF0CNN(N_CLASSES).to(DEVICE)
model.load_state_dict(torch.load(CHECKPOINT, map_location=DEVICE))
model.eval()
#t_load_model = time.perf_counter_ns()
#print(
#    f"Library load up time: {(t_import_libraries - t0)/1e6:.3f} ms\n", 
#    f"Configurations time: {(t_settings - t_import_libraries)/1e6:.3f} ms\n", 
#    f"Model load up time: {(t_load_model - t_settings)/1e6:.3f} ms\n", 

 #   file=sys.stderr, flush=True)
frames = []
#frame_count = 0
#total_t_read = 0
#total_t_proc = 0
#total_t_write = 0
# print("pitch_stdout.py started", file=sys.stderr, flush=True)
while True:
#    t0 = time.perf_counter_ns()
    raw = sys.stdin.buffer.read(N_MELS * 4)  # float32 = 4 bytes

    if len(raw) < N_MELS * 4:
        break
#    t_read = time.perf_counter_ns()

    frame = np.frombuffer(raw, dtype=np.float32).copy()
    frames.append(frame)

    if len(frames) < 2 * CONTEXT + 1:
        sys.stdout.buffer.write(struct.pack("<H", 0))
        sys.stdout.buffer.flush()
        continue

    context = np.stack(frames[-(2 * CONTEXT + 1):], axis=1)
    # shape: [64, 5]

    x = torch.from_numpy(context).float()
    x = x.unsqueeze(0).unsqueeze(0)
    # [1, 1, 64, 5]
    with torch.no_grad():
        logits = model(x)
        pred = logits.argmax(dim=1).item()

    if pred == UNVOICED_CLASS:
        freq_u16 = 0
    else:
        freq = bin_to_freq(pred)

        if freq > 65535:
            freq = 65535

        freq_u16 = int(round(freq))
 #   t_proc = time.perf_counter_ns()
    sys.stdout.buffer.write(struct.pack("<H", freq_u16))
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
#        avg_t_total = avg_t_read + avg_t_proc + avg_t_write
#        print(
#            f"SPEC "
#            f"avg read={(avg_t_read)/1e6:.3f}ms "
#            f"avg proc={(avg_t_proc)/1e6:.3f}ms "
#            f"avg write={(avg_t_write)/1e6:.3f}ms "
#            f"avg total={(avg_t_total)/1e6:.3f}ms",
#            file=sys.stderr,
#            flush=True
#        )
