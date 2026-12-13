import time, subprocess, pyautogui, pyperclip

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.08  # minimal default pause

class Executor:
    def __init__(self):
        w, h = pyautogui.size()
        self.w, self.h = w, h

    def _px(self, nx, ny):
        return int(nx / 1000 * self.w), int(ny / 1000 * self.h)

    def run(self, a: dict) -> str:
        act = a.get("action", "").lower()

        if act == "click":
            x, y = self._px(a.get("x", 500), a.get("y", 500))
            pyautogui.click(x, y)
            return f"Clicked ({x},{y})"

        elif act == "double_click":
            x, y = self._px(a.get("x", 500), a.get("y", 500))
            pyautogui.doubleClick(x, y)
            return f"Double-clicked ({x},{y})"

        elif act == "right_click":
            x, y = self._px(a.get("x", 500), a.get("y", 500))
            pyautogui.rightClick(x, y)
            return f"Right-clicked ({x},{y})"

        elif act == "type":
            if "x" in a and "y" in a:
                x, y = self._px(a["x"], a["y"])
                pyautogui.click(x, y)
                time.sleep(0.15)
            text = a.get("text", "")
            pyperclip.copy(text)
            time.sleep(0.1)
            pyautogui.hotkey("ctrl", "v")
            return f"Typed {len(text)} chars"

        elif act == "press":
            key = a.get("key", "")
            pyautogui.press(key)
            return f"Pressed {key}"

        elif act == "hotkey":
            keys = a.get("keys", [])
            if isinstance(keys, str):
                keys = [k.strip() for k in keys.split("+")]
            pyautogui.hotkey(*keys)
            return f"Hotkey {'+'.join(keys)}"

        elif act == "scroll":
            x, y = self._px(a.get("x", 500), a.get("y", 500))
            pyautogui.scroll(a.get("clicks", -3), x=x, y=y)
            return f"Scrolled {a.get('clicks', -3)}"

        elif act == "run_cmd":
            cmd = a.get("command", "")
            # Auto-quote any unquoted paths that contain spaces
            # e.g. python C:\Users\Some User\game.py -> python "C:\Users\Some User\game.py"
            import re
            def quote_paths(c):
                # Quote paths that have spaces and are not already quoted
                return re.sub(
                    r'(?<!["\'])([A-Za-z]:\\(?:[^\s"\'\\]+\\)*[^\s"\'\\]+)',
                    lambda m: f'"{m.group(1)}"' if ' ' in m.group(1) else m.group(1),
                    c
                )
            safe_cmd = quote_paths(cmd)
            subprocess.Popen(safe_cmd, shell=True)
            time.sleep(0.8)
            return f"Ran: {safe_cmd}"

        elif act == "wait":
            sec = min(float(a.get("seconds", 1)), 5)
            time.sleep(sec)
            return f"Waited {sec}s"

        elif act == "done":
            return f"DONE: {a.get('summary', '')}"

        return f"Unknown action: {act}"
