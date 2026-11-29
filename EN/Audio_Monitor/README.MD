# Live System Audio Volume Monitor (Python)

A real-time desktop audio volume monitor (VU meter) built in Python for Windows. It captures system playback audio in the background, filters out sub-audible low-frequency rumble using **SciPy**, calculates Root Mean Square (RMS) loudness in **dBFS** using **NumPy**, and renders a live color-coded meter with a peak-hold indicator in **Tkinter**.

## Features

- **System Loopback Capture:** Monitors audio currently playing through your default output device (including virtual audio enhancers such as FxSound) without freezing the UI.
- **Digital Signal Processing:** Uses a 4th-order Butterworth high-pass filter (`scipy.signal.butter` + `sosfilt`) above 20 Hz and computes RMS loudness converted to decibels relative to full scale (`dBFS`).
- **Color-Coded Thresholds & Scale:**
  - **Green (`< -18.0 dBFS`):** Normal / safe level (`NORMAL`)
  - **Yellow (`-18.0 dBFS` to `-6.0 dBFS`):** Elevated / caution level (`LOUD`)
  - **Red (`>= -6.0 dBFS`):** High level / near clipping (`TOO LOUD!`)
- **Peak-Hold Indicator:** Displays a decaying white peak line so brief loud spikes remain visible.
- **Background Threading:** Runs audio recording in a daemon `threading.Thread` and communicates with the GUI thread via a thread-safe `queue.Queue`.

## Requirements

- Python 3.x (with built-in `tkinter`)
- `numpy`
- `scipy`
- `soundcard`

Install the dependencies:

```bash
pip install numpy scipy soundcard
```
![Dashboard Preview](program.png)