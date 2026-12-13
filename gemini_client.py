import base64, json, requests
from typing import List, Dict, Any, Optional

FALLBACK_MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
]

SYSTEM_PROMPT = """You are a Windows Desktop AI Agent. Control the user's screen to complete their goal.

COORDINATE SYSTEM: x/y values are 0-1000 (normalized). (0,0)=top-left, (1000,1000)=bottom-right.

ACTIONS (return exactly one per turn as strict JSON):
{"action":"click","x":N,"y":N}
{"action":"double_click","x":N,"y":N}
{"action":"right_click","x":N,"y":N}
{"action":"type","text":"...","x":N,"y":N}   <- x,y clicks to focus first, then pastes text
{"action":"press","key":"enter|tab|esc|backspace|win|up|down|left|right|delete"}
{"action":"hotkey","keys":["ctrl","v"]}
{"action":"scroll","x":N,"y":N,"clicks":-3}
{"action":"run_cmd","command":"start notepad"}
{"action":"done","summary":"..."}

RULES:
- Always click into a text field before typing (use x,y in the type action).
- After opening an app, WAIT one step before interacting with it.
- When typing code, paste ALL of it in ONE type action.
- Verify in each screenshot that your previous action worked. If nothing changed, try a different approach.
- Declare done ONLY when you can see the goal is achieved on screen.
- CRITICAL PATH RULE: Windows paths can contain spaces. ALWAYS wrap file paths in double quotes when using run_cmd. Example: python "C:\\Users\\Some User\\Desktop\\game.py" NOT python C:\\Users\\Some User\\Desktop\\game.py
- When saving files in Notepad use: hotkey ctrl+shift+s or ctrl+s, then type the full quoted path in the Save dialog.
- Return ONLY valid JSON. No markdown. No extra keys."""


class GeminiClient:
    def __init__(self, api_key: str, model: str = "gemini-flash-lite-latest"):
        self.api_key = api_key.strip()
        self.model = model.strip()
        self._base = "https://generativelanguage.googleapis.com/v1beta/models"
        self._sess = requests.Session()
        self._sess.headers.update({"Content-Type": "application/json"})

    def _url(self, model: str) -> str:
        # the key goes in a header, not the URL, so it never shows up in logs or error messages
        self._sess.headers["x-goog-api-key"] = self.api_key
        return f"{self._base}/{model}:generateContent"

    def test(self) -> tuple[bool, str]:
        for m in [self.model] + [x for x in FALLBACK_MODELS if x != self.model]:
            try:
                r = self._sess.post(self._url(m), json={"contents": [{"parts": [{"text": "OK"}]}]}, timeout=8)
                if r.status_code == 200:
                    self.model = m
                    return True, f"✅ Connected via: {m}"
            except Exception:
                continue
        return False, "❌ Cannot reach Gemini API. Check internet or API key."

    def act(self, goal: str, history: List[Dict], image_bytes: Optional[bytes]) -> Dict[str, Any]:
        parts = []
        if image_bytes:
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(image_bytes).decode()}})

        hist_text = ""
        for h in history[-4:]:  # only last 4 steps to keep context tight
            hist_text += f"- {h['action']}: {h['detail']}\n"

        parts.append({"text": f"GOAL: {goal}\nRECENT ACTIONS:\n{hist_text or 'None yet.'}\nNow decide the NEXT single action."})

        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
        }

        models = [self.model] + [x for x in FALLBACK_MODELS if x != self.model]
        for m in models:
            try:
                r = self._sess.post(self._url(m), json=payload, timeout=18)
                if r.status_code == 200:
                    self.model = m
                    text = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    text = text.lstrip("```json").lstrip("```").rstrip("```").strip()
                    return json.loads(text)
                elif r.status_code in (503, 429):
                    continue
            except (requests.Timeout, json.JSONDecodeError):
                continue
            except Exception:
                continue

        return {"action": "wait", "seconds": 1, "thought": "All models busy, retrying.", "is_done": False}
