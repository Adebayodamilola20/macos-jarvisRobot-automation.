# 🎙️ JARVIS: MacOS Automation System

> *"Good day Mr. Stephen, how can I help you today?"*

JARVIS is a lightweight MacOS automation agent that transforms your desktop into a high-productivity workspace with a simple double-clap.

## 🚀 Features

- **Clap-to-Trigger**: Uses real-time audio processing (via `sounddevice` and `numpy`) to detect claps and initiate sequences.
- **Iron Man Intro**: Automatically plays the iconic "Iron Man" theme music with elegant fade-outs.
- **Voice Greeting**: Greets the user using MacOS's native `say` command.
- **Auto-Workspace Layout**: Dynamically positions **Cursor** and **Antigravity** windows side-by-side for an instant pair-programming environment.
- **System Monitoring**: Automatically launches `htop` in a newly created terminal within Cursor.

## 🛠️ Setup

### Prerequisites
- MacOS (for `osascript` and `say` commands)
- Python 3.10+
- `pygame`, `sounddevice`, `numpy`

### Installation
```bash
pip install sounddevice numpy pygame
```

### Usage
1. Place `iron_man.mp3` in the project root.
2. Run the system:
   ```bash
   python jarvis_system.py
   ```
3. Double-clap to initiate the sequence.

## 📁 Repository structure
- `jarvis_system.py`: The core engine for clap detection and AppleScript automation.
- `iron_man.mp3`: The intro music (not included in the repo).
- `jarvis.log`: System logs (ignored by git).

---
*Created by [adebayodamilola20](https://github.com/adebayodamilola20)*
