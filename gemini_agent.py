import threading, time, pyautogui
from typing import Callable, Optional
from gemini_client import GeminiClient
from screen_capture import ScreenCapture
from desktop_actions import Executor

class Agent:
    def __init__(self, api_key: str, model: str = "gemini-flash-lite-latest"):
        self.client = GeminiClient(api_key, model)
        self.capture = ScreenCapture(width=800)
        self.executor = Executor()
        self.running = False

    def update(self, api_key: str, model: str):
        self.client.api_key = api_key.strip()
        self.client.model = model.strip()

    def stop(self):
        self.running = False

    def run(
        self,
        goal: str,
        mode: str = "vision",
        max_steps: int = 20,
        on_log: Optional[Callable] = None,
        on_thumb: Optional[Callable] = None,
        on_done: Optional[Callable] = None,
    ):
        if self.running:
            if on_log: on_log("⚠ Agent already running.")
            return

        self.running = True

        def _loop():
            history = []
            log = on_log or (lambda m: None)
            log(f"🎯 Goal: {goal}")

            try:
                for step in range(1, max_steps + 1):
                    if not self.running:
                        break

                    img_bytes, thumb = self.capture.grab()
                    if on_thumb: on_thumb(thumb)

                    action = self.client.act(
                        goal=goal,
                        history=history,
                        image_bytes=img_bytes if mode == "vision" else None,
                    )

                    thought = action.get("thought", "")
                    act_name = action.get("action", "wait")

                    if thought:
                        log(f"[{step}] 💭 {thought}")

                    if not self.running:
                        break

                    result = self.executor.run(action)
                    log(f"[{step}] ⚡ {result}")
                    history.append({"action": act_name, "detail": result})

                    if act_name == "done" or action.get("is_done"):
                        log(f"✅ {action.get('summary', 'Task complete!')}")
                        if on_done: on_done(True, action.get("summary", "Done"))
                        return

                log("⏱ Max steps reached.")
                if on_done: on_done(False, "Max steps reached.")

            except pyautogui.FailSafeException:
                log("🚨 Fail-safe! Mouse hit screen corner. Stopped.")
                if on_done: on_done(False, "Fail-safe triggered.")
            except Exception as e:
                log(f"❌ Error: {e}")
                if on_done: on_done(False, str(e))
            finally:
                self.running = False

        threading.Thread(target=_loop, daemon=True).start()
