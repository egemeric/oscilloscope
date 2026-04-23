#!/usr/bin/env python3
"""Split-screen oscilloscope:
   LEFT  — X-Y Lissajous (CH1 vs CH2)
   RIGHT — time-domain with both channels overlaid"""

import numpy as np
import sounddevice as sd
import pygame
import multiprocessing as mp
from multiprocessing import shared_memory
import sys

SAMPLE_RATE = 16000
BLOCK_SIZE  = 1024
CHANNELS    = 2
WIDTH, HEIGHT = 1920, 1080

BG_COLOR    = (10,  10,  10)
AXIS_COLOR  = (40,  40,  40)
DIV_COLOR   = (30,  30,  30)
CH1_COLOR   = (0,   255, 136)   # green
CH2_COLOR   = (255, 170, 0)     # amber


# ── audio process ─────────────────────────────────────────────────────────────

def audio_worker(shm_name, shape, stop_event):
    shm = shared_memory.SharedMemory(name=shm_name)
    buf = np.ndarray(shape, dtype=np.float32, buffer=shm.buf)

    def callback(indata, frames, time, status):
        buf[:] = indata

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                        blocksize=BLOCK_SIZE, callback=callback):
        stop_event.wait()
    shm.close()


# ── renderer ──────────────────────────────────────────────────────────────────

def main():
    shape  = (BLOCK_SIZE, CHANNELS)
    nbytes = int(np.zeros(shape, dtype=np.float32).nbytes)
    shm    = shared_memory.SharedMemory(create=True, size=nbytes)
    buf    = np.ndarray(shape, dtype=np.float32, buffer=shm.buf)

    stop_event = mp.Event()
    proc = mp.Process(target=audio_worker,
                      args=(shm.name, shape, stop_event), daemon=True)
    proc.start()

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Oscilloscope")
    font      = pygame.font.SysFont("monospace", 14)
    fps_clock = pygame.time.Clock()

    # ── layout ────────────────────────────────────────────────────────────────
    PAD        = 20
    HALF       = WIDTH // 2          # 960

    # LEFT panel: largest centered square that fits in left half
    XY_SIZE    = HEIGHT - 2 * PAD
    XY_X0      = (HALF - XY_SIZE) // 2
    XY_Y0      = PAD

    # RIGHT panel: time-domain waveform
    TD_X0      = HALF + PAD
    TD_Y0      = PAD
    TD_W       = HALF - 2 * PAD
    TD_H       = HEIGHT - 2 * PAD

    def xy_to_screen(x, y):
        """[-1,1]×[-1,1] → left-panel pixels."""
        px = (XY_X0 + (x + 1.0) * 0.5 * XY_SIZE).astype(np.int32)
        py = (XY_Y0 + (1.0 - (y + 1.0) * 0.5) * XY_SIZE).astype(np.int32)
        np.clip(px, XY_X0, XY_X0 + XY_SIZE - 1, out=px)
        np.clip(py, XY_Y0, XY_Y0 + XY_SIZE - 1, out=py)
        return px, py

    def ch_to_screen(samples, channel_y0, channel_h):
        """[-1,1] amplitude → time-domain pixels inside a rect."""
        n   = len(samples)
        px  = (TD_X0 + np.linspace(0, TD_W - 1, n)).astype(np.int32)
        py  = (channel_y0 + (1.0 - (samples + 1.0) * 0.5) * channel_h).astype(np.int32)
        np.clip(px, TD_X0, TD_X0 + TD_W - 1, out=px)
        np.clip(py, channel_y0, channel_y0 + channel_h - 1, out=py)
        return px, py

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        screen.fill(BG_COLOR)

        # ── divider line ──────────────────────────────────────────────────────
        pygame.draw.line(screen, DIV_COLOR, (HALF, 0), (HALF, HEIGHT), 1)

        # ── LEFT: X-Y scope ───────────────────────────────────────────────────
        # border
        pygame.draw.rect(screen, DIV_COLOR,
                         (XY_X0, XY_Y0, XY_SIZE, XY_SIZE), 1)
        # axes
        cx = XY_X0 + XY_SIZE // 2
        cy = XY_Y0 + XY_SIZE // 2
        pygame.draw.line(screen, AXIS_COLOR, (cx, XY_Y0), (cx, XY_Y0 + XY_SIZE))
        pygame.draw.line(screen, AXIS_COLOR, (XY_X0, cy), (XY_X0 + XY_SIZE, cy))
        # label
        screen.blit(font.render("X-Y", True, (80, 80, 80)), (XY_X0 + 4, XY_Y0 + 4))

        snap   = buf.copy()
        px, py = xy_to_screen(snap[:, 0], snap[:, 1])
        pts    = list(zip(px.tolist(), py.tolist()))
        if len(pts) > 1:
            pygame.draw.lines(screen, CH1_COLOR, False, pts, 1)

        # ── RIGHT: time-domain, both channels on same graph ───────────────────
        # border
        pygame.draw.rect(screen, DIV_COLOR, (TD_X0, TD_Y0, TD_W, TD_H), 1)
        # zero line
        mid_y = TD_Y0 + TD_H // 2
        pygame.draw.line(screen, AXIS_COLOR, (TD_X0, mid_y), (TD_X0 + TD_W, mid_y))
        # labels
        screen.blit(font.render("CH1", True, CH1_COLOR), (TD_X0 + 4, TD_Y0 + 4))
        screen.blit(font.render("CH2", True, CH2_COLOR), (TD_X0 + 4, TD_Y0 + 20))

        # CH1
        px1, py1 = ch_to_screen(snap[:, 0], TD_Y0, TD_H)
        pts1 = list(zip(px1.tolist(), py1.tolist()))
        if len(pts1) > 1:
            pygame.draw.lines(screen, CH1_COLOR, False, pts1, 1)

        # CH2
        px2, py2 = ch_to_screen(snap[:, 1], TD_Y0, TD_H)
        pts2 = list(zip(px2.tolist(), py2.tolist()))
        if len(pts2) > 1:
            pygame.draw.lines(screen, CH2_COLOR, False, pts2, 1)

        # ── FPS ───────────────────────────────────────────────────────────────
        fps  = fps_clock.get_fps()
        screen.blit(font.render(f"FPS {fps:.0f}", True, (60, 60, 60)), (8, 8))

        pygame.display.flip()
        fps_clock.tick(0)

    stop_event.set()
    proc.join(timeout=2)
    shm.close()
    shm.unlink()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    mp.set_start_method("fork")
    main()
