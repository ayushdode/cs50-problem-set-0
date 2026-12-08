# Food price compare (personal, local-only)

Passively records the JSON that Swiggy/Zomato already load while you browse, stores it in SQLite on your machine, and compares prices. Nothing leaves localhost; no telemetry.

## Run the backend
```bash
cd app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8000     # binds to 127.0.0.1 only
```
Tests: `cd app && python -m pytest -q`

## Load the extension
1. Chrome → `chrome://extensions` → enable **Developer mode**.
2. **Load unpacked** → select the `extension/` folder.
3. Open swiggy.com / zomato.com and browse normally while logged in.

## Phase 2: collect samples (debug mode)
Until we know the real endpoints, `PATTERNS` in `extension/background.js` is empty, so normal mode sends nothing.
1. Click the extension icon → tick **Debug mode**. (Every JSON response on those sites is logged locally; nothing is sent.)
2. Browse: restaurant list, 2–3 restaurant menus, add items to cart and open the bill screen — on both sites.
3. Icon → **Download debug log**, then share `debug-log.json` (or the URLs plus a few bodies) so the parsers can be written against real shapes. Check it for personal data (address, phone) first and redact.
4. **Clear log** when done; untick Debug mode.

The extension only reads responses your page already received. It makes no requests to Swiggy/Zomato.
