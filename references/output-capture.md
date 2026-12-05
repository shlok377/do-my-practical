# Output Capture — The 3 Output Surfaces

Select the surface that matches what the practical actually produces. Never fabricate screenshots or skip output verification.

## Surface 1: Pure Page / DOM
**When**: HTML/CSS/JS pages, responsive layouts, DOM updates, SVG/Canvas charts, or form layouts without native OS dialogs.
**How**:
- Use the runtime's headless browser or Playwright/Chromium inside Docker to render the page served from `src/` (avoid `file://` if modules/fetch are used; serve via `python3 -m http.server` inside the same container).
- Wait for fonts, images, and async renders to settle before capturing `outputs/<name>.png`.
- Use desktop viewport width (e.g., `1280x800`) unless mobile responsive proof is requested.

## Surface 2: Browser-Chrome / Window / Xvfb
**When**: Tasks demonstrating `alert()`, `confirm()`, `prompt()`, browser address bar, DevTools console, or desktop GUI windows (Tkinter/Swing).
**How**:
1. Build `do-my-practical-capture:latest` once from `scripts/capture/Dockerfile`:
   ```bash
   docker build -t do-my-practical-capture:latest "<skill_dir>/scripts/capture"
   ```
2. Run Xvfb + Chromium + `scrot` inside `docker run --rm`:
   ```bash
   docker run --rm -v "$PWD:/work" -w /work do-my-practical-capture:latest \
     sh -c 'xvfb-run -s "-screen 0 1280x800x24" sh -c "chromium --no-sandbox --disable-gpu --window-size=1280,800 file:///work/src/index.html & sleep 3 && scrot /work/outputs/browser.png"'
   ```
   (For local HTTP apps or interactive clicks, drive the interaction script inside the same `xvfb-run` block before `scrot`.)

## Surface 3: Terminal / Artifact
**When**: CLI programs (C, C++, Python, Node, PHP, Java), compiler/test runs, SQL queries, or file-processing outputs.
**How**:
1. Redirect real container stdout/stderr to `outputs/stdout.txt`.
2. Render `outputs/stdout.txt` into a clean terminal PNG via `scripts/pdf/render_terminal.py` using the student's `terminal_theme` (`dark` or `light`):
   ```bash
   docker run --rm -v "$PWD:/work" -w /work do-my-practical-pdf:latest \
     python3 /opt/dmp/render_terminal.py \
     --input outputs/stdout.txt \
     --output outputs/term.png \
     --theme dark \
     --title "<P_ID> Execution"
   ```

## Mandatory Vision Sanity Check
Inspect **every** PNG in `outputs/` with a vision/file-read tool before writing `report.json`:
- Confirm the image is non-blank, legible, and unclipped.
- Confirm UI text, dialog boxes, or terminal lines match the actual executed code in `src/`.
- Re-capture immediately if text is cut off, fonts are unreadable, or an error banner leaked into the shot.
