# Pixel Christmas • The Last Wish — Web V2

This is a separate browser edition of Release 1.0, NOT a redesigned game. Keep your original `Pixel-Christmas-Full.zip` unchanged. The approved 400 × 450 renderer (`art.py`), scene controller (`game.py`), story and physics (`story.py`), runtime asset images, fonts, WAV audio, light map and village layout are copied byte-for-byte from the original release. No rejected assets or new artwork are introduced. The web-only `engine/main.py` replaces the desktop window event loop with an async WebAssembly loop, touch handling and per-wish browser progress. Original game menu, gifts, music, Snowflake Run and final letter remain in the original engine.

## Local preview on Windows / VS Code

Extract the ZIP, open the extracted `Pixel-Christmas-Web-V2` folder in VS Code, open a PowerShell terminal:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8000/ in your browser. Click/tap to start when the game is ready (browser audio requires a user gesture). First load downloads the Python/Pygame WebAssembly runtime and game assets. Internet access to the pygame-web GitHub Pages CDN is needed in the recipient's browser. No Python, EXE or app installation is needed by recipients. The original font supports Latin/Hinglish; Devanagari and emoji rendering inside the original game are not guaranteed. The form's three messages correspond to the original memory card, music gift wish and final letter.

## PythonAnywhere deployment

1. Create or sign in to your PythonAnywhere account. Upload this ZIP in the Files tab to your home folder. Open a Bash console.
2. Run the following (use the actual ZIP filename):

```bash
cd ~
unzip Pixel-Christmas-Web-V2.zip
cd Pixel-Christmas-Web-V2
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest -v test_web
```

3. In the **Web** tab, Add a new web app → Manual configuration → Python 3.12 (or select another offered version and create the matching venv). Set the virtualenv to `/home/YOUR_USERNAME/Pixel-Christmas-Web-V2/.venv`.
4. Open the WSGI configuration link and replace its content with the following (replace YOUR_USERNAME):

```python
import sys
path = '/home/YOUR_USERNAME/Pixel-Christmas-Web-V2'
if path not in sys.path:
    sys.path.insert(0, path)
from app import app as application
```

5. Leave static mapping empty unless you specifically want to map `/static/` to `/home/YOUR_USERNAME/Pixel-Christmas-Web-V2/static`. Flask serves the game assets itself under `/game/`; do not put the SQLite database or project root in a public static mapping. Reload the web app. Open `https://YOUR_USERNAME.pythonanywhere.com/` (HTTPS enables clipboard/native share).
6. Create a test wish for B, copy link, open it on a second device, finish the original experience and select Wish someone else to create C's independent link. Verify the game on your actual mobile, tablet and laptop. Check sound and touch/keyboard controls.

The database is initialized automatically in `instance/wishes.sqlite3`. Keep that folder backed up when updating the site. Do not delete the database unless you intend to invalidate existing links. Each random 128-bit wish identifier is immutable. No sign-in required. Anyone with a link can read its wish: don't use sensitive messages. No claim of unlimited infrastructure capacity is made; PythonAnywhere storage and traffic limits apply.

## Changes and tests

- New Flask/SQLite personalization layer, share/copy/WhatsApp and native share fallback, replay and forward-new-wish workflow.
- Only browser shell, hosting configuration and event loop are new; original source files unchanged. Pygbag 0.9.3 provides CPython 3.12 and the available pygame-ce WebAssembly build, which may differ by patch version from the Windows runtime.
- Browser progress saved separately for each wish in local storage; replay resets only that wish's progress on the current device.
- Original desktop 12-test suite and 7 web tests were executed in the development environment. Native physical mobile/tablet testing and live PythonAnywhere account deployment are separate acceptance steps.
