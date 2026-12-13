# Gemini Desktop Copilot

*Made by **[Ayush](https://github.com/Ayush-5500)** · [@Ayush-5500](https://github.com/Ayush-5500)*

**An AI agent that uses your Windows PC for you.** Type a task in plain English, for example *"Open Notepad and type a Python calculator script"*. It looks at your screen, then moves the mouse, types and runs commands step by step until the task is done. It runs on Google's Gemini models, using a free API key.

![Platform: Windows](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab)
![Free Gemini API](https://img.shields.io/badge/AI-Google%20Gemini%20(free%20key)-8e75ff)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

[![Download for Windows](https://img.shields.io/badge/download-.exe%20for%20Windows-16a34a)](../../releases/latest)

![Gemini Desktop Copilot: API key, model and mode at the top, a task box with Start and Stop, and the activity feed below](docs/screenshots/app.png)

*The screenshot shows an example task.*

## ⚠️ Read this first

This app **really controls your mouse and keyboard, and it can run commands** on your PC.

- Watch it while it works, and don't leave it running alone.
- Press **F12**, or flick the mouse into any corner of the screen, to stop it instantly.
- Don't give it tasks that involve passwords, banking or deleting files.
- In **vision** mode, screenshots of your screen are sent to Google's Gemini API, so close anything private first.

## Features

- **Plain-English tasks.** Describe what you want and the agent plans each step.
- **Vision mode:** it takes a screenshot at every step, so it can see what happened and fix mistakes.
- **No-vision mode:** commands only, faster, and no screenshots are sent.
- **Actions it can do:** click, double-click, right-click, type or paste, key presses, shortcuts (Ctrl+S and others), scroll, and running Windows commands.
- **Activity feed** showing every step it takes, plus a small preview of what the AI sees.
- **Emergency stop** with F12, or by moving the mouse to a corner.
- **Model fallback:** if one Gemini model is busy, it tries the next one.
- **Stays on top** of other windows (can be turned off).

## Download (easiest)

1. Download **[Gemini-Desktop-Copilot.exe](../../releases/latest)** from Releases. No install or Python needed.
2. Put it in its own folder, for example `Documents\Gemini Desktop Copilot`. It saves your settings next to itself.
3. Double-click it. Windows will probably show **"Windows protected your PC"**, because the app isn't signed with a paid certificate. Click **More info**, then **Run anyway**.
4. Get a free Gemini API key (step 4 below), paste it in, then click **Test** and **Save**.

If Windows says **"Smart App Control blocked an app"**, it can't be opened on that PC. Use the Python install below instead, which works everywhere.

## Install with Python, step by step

1. **Install Python 3.10 or newer** from [python.org](https://www.python.org/downloads/). During setup, tick **"Add python.exe to PATH"**.
2. **Download this project:** click the green **Code** button, then **Download ZIP**, and unzip it anywhere.
3. **Double-click `install.bat`.** It installs the few packages the app needs. Do this once.
4. **Get a free Gemini API key:**
   1. Go to [Google AI Studio](https://aistudio.google.com/) and sign in.
   2. Click **Get API key**, then **Create API key**, and copy it.
5. **Double-click `Launch.bat`** to start the app.
6. Paste your key, then click **Test** and then **Save**.
7. Type a task and press **▶ Start**.

The key is saved only in `config.json` on your own PC. `.gitignore` keeps that file out of git, so it is never uploaded.

## Example tasks

- `Open Notepad and type a Python calculator script`
- `Open Calculator and work out 245 times 37`
- `Open Chrome and search for today's weather in Delhi`
- `Create a folder called Projects on the Desktop`

Short, clear tasks work best. Split big jobs into smaller steps.

## How it works

```
app_gui.py          The window: key, model, mode, task box, activity feed, F12 hotkey
gemini_agent.py     The loop: screenshot → ask Gemini → do the action → repeat (up to 25 steps)
gemini_client.py    Talks to the Gemini API; the system prompt lists the allowed actions
desktop_actions.py  Carries out each action with PyAutoGUI (mouse, keyboard, commands)
screen_capture.py   Takes a screenshot and shrinks it before sending
config.example.json Settings template (install.bat copies it to config.json)
assets/icon.ico     The app icon
```

At each step Gemini answers with one action as JSON, for example `{"action":"click","x":500,"y":300}`. Positions are scaled from 0 to 1000, so it works at any screen resolution.

## Build the .exe yourself

```bash
pip install -r requirements.txt pyinstaller
python -m PyInstaller --onefile --windowed --name Gemini-Desktop-Copilot --icon assets/icon.ico --collect-data customtkinter --exclude-module cv2 --exclude-module numpy app_gui.py
```

The .exe appears in `dist/`.

## Questions or problems?

See the [FAQ and troubleshooting guide](FAQ.md).

## Disclaimer

This is an independent hobby project, not affiliated with or endorsed by Google or Microsoft. "Gemini" is a trademark of Google LLC. You are responsible for what you ask the agent to do on your computer.

## License

[MIT](LICENSE) © 2026 [Ayush](https://github.com/Ayush-5500) ([@Ayush-5500](https://github.com/Ayush-5500)).

You are free to use, change and share this app. The licence asks you to keep the copyright line above, so please credit Ayush when you use it. Built with the help of [Claude](https://claude.ai).
