# Oscilloscope

A real-time split-screen oscilloscope that reads from a stereo audio input.

- **Left panel** — X-Y Lissajous plot (CH1 vs CH2)
- **Right panel** — Time-domain waveform with both channels overlaid

## Screenshots

![Music/speech Lissajous](screenshots/lissajous_music.png)
*X-Y Lissajous of a music/speech signal with time-domain view. ~87 FPS.*

![Butterfly Lissajous](screenshots/lissajous_butterfly.png)
*Butterfly-shaped Lissajous from a stereo tone with time-domain view. ~75 FPS.*

## Requirements

Python 3.8+. Install dependencies with:

```
pip install -r requirements.txt
```

PortAudio is also required (used by sounddevice):

| OS      | Command                             |
|---------|-------------------------------------|
| Linux   | `sudo apt install libportaudio2`    |
| macOS   | `brew install portaudio`            |
| Windows | included with the sounddevice wheel |

## Usage

```
python oscilloscope.py
```

## Controls

| Key / Action   | Effect |
|----------------|--------|
| `ESC` or close | Quit   |

## Notes

- Requires a stereo (2-channel) audio input device.
- Sample rate: 16000 Hz, block size: 1024 samples.
- Display resolution: 1920×1080 (full HD).
