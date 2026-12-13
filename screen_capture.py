import io, pyautogui
from PIL import Image, ImageGrab

class ScreenCapture:
    def __init__(self, width=800):
        self.width = width  # smaller = faster upload

    def grab(self) -> tuple[bytes, Image.Image]:
        img = None
        try:
            img = ImageGrab.grab(all_screens=False)
        except Exception:
            pass
        if img is None:
            w, h = pyautogui.size()
            img = Image.new("RGB", (w, h), (20, 20, 20))

        iw, ih = img.size
        ratio = self.width / iw
        resized = img.resize((self.width, int(ih * ratio)), Image.Resampling.LANCZOS)

        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=65, optimize=True)
        return buf.getvalue(), resized
