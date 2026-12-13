# Gemini Desktop Copilot: questions and common problems

## Basic questions

**Is it free?**
The app is free. Gemini API keys from Google AI Studio have a free tier with daily limits, which is usually plenty for personal use.

**Does it work on Mac or Linux?**
It's built and tested for Windows. Most of the code is cross-platform, but the commands it runs (`start notepad` and so on) are Windows commands.

**Is my screen sent anywhere?**
Only in **vision** mode: a small screenshot goes to Google's Gemini API at each step. In **no-vision** mode, no screenshots are sent. Your key is stored only in `config.json` on your PC.

**What's the difference between the models?**
They're all Gemini models. The default "flash-lite" model is the fastest and has the most free quota. If one model is busy, the app tries the next one by itself.

**How do I stop it?**
Press **F12**, click **Stop**, or flick the mouse into any corner of the screen.

## Common problems

**"Windows protected your PC" when opening the .exe**
That's normal for apps without a paid signing certificate. Click **More info**, then **Run anyway**. All the source code is in this repository, so you can check what it does.

**"Smart App Control blocked an app"**
On PCs with Smart App Control turned on, unsigned apps can't run at all. Use the Python install from the README (`install.bat` and `Launch.bat`) instead.

**My antivirus flagged the .exe**
Some antivirus tools wrongly flag apps packed with PyInstaller, especially ones that control the mouse and keyboard. Use the Python install, or build the .exe yourself from the source.

**The .exe forgot my API key**
It saves `config.json` next to the .exe. Keep the .exe in a folder where you're allowed to save files, such as Documents, not inside a zip file.

**"python is not recognised" when running install.bat**
Python isn't installed, or wasn't added to PATH. Reinstall it from python.org and tick **"Add python.exe to PATH"**.

**Launch.bat does nothing**
Run `install.bat` first. If it still doesn't start, open a terminal in the folder and run `python app_gui.py` to see the error message.

**"❌ Cannot reach Gemini API"**
- Check your internet connection.
- Check that you pasted the whole key, with no spaces.
- Create a new key in Google AI Studio if this one was deleted.

**It says "All models busy" or seems stuck**
You may have reached the free quota for now (error 429). Wait a minute, or try again later.

**It clicks in the wrong place**
- Use **vision** mode, so it can see the screen.
- Keep Windows display scaling at the recommended value.
- Keep the target window open and large, not hidden behind the copilot window. You can turn off **On Top**.

**It typed into the wrong window**
Click into the right app before you start, or make the task more specific: "In Notepad, type …".

**It stops after 25 steps**
That's the safety limit. Split the job into smaller tasks.

**The F12 hotkey doesn't work in some apps**
Some apps that run as administrator block hotkeys from normal apps. Use the mouse-in-the-corner stop instead.

## Still stuck?

Open an issue with your Windows version, Python version and the lines from the Activity Feed. **Never paste your API key.**
