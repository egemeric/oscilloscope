Oscilloscope
============

A real-time split-screen oscilloscope that reads from a stereo audio input.

  LEFT panel  — X-Y Lissajous plot (CH1 vs CH2)
  RIGHT panel — Time-domain waveform with both channels overlaid

Requirements
------------
Python 3.8+
Install dependencies with:

    pip install -r requirements.txt

You also need PortAudio installed on your system (required by sounddevice):
  Linux:   sudo apt install libportaudio2
  macOS:   brew install portaudio
  Windows: included with the sounddevice wheel

Usage
-----
    python oscilloscope.py

Controls
--------
  ESC or close window — quit

Screenshots
-----------
screenshots/lissajous_music.png
  X-Y Lissajous of a music/speech signal (left) with both channels
  overlaid in the time-domain view (right). ~87 FPS.

screenshots/lissajous_butterfly.png
  Butterfly-shaped Lissajous pattern produced by a stereo tone signal
  (left) with the corresponding time-domain waveforms (right). ~75 FPS.

Notes
-----
- Requires a stereo (2-channel) audio input device.
- Sample rate: 16000 Hz, block size: 1024 samples.
- Display resolution: 1920x1080 (full HD).
