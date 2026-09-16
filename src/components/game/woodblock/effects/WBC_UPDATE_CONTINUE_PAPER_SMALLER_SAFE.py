from pathlib import Path
import base64, hashlib, shutil, re
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
INTRO = ROOT / "src/components/StoryIntro.tsx"
CSS = ROOT / "src/App.css"
ASSET = ROOT / "src/assets/ui/story_continue_paper.png"

ASSET_B64 = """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"""
ASSET_SHA = "a26091b44f1282e97e4d5935f2e8da808efcf823be2e77a2e175a4dd837bdeaa"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

def sha(b):
    return hashlib.sha256(b).hexdigest()

for p in (INTRO, CSS):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

intro = INTRO.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")
asset_bytes = base64.b64decode(ASSET_B64)
if sha(asset_bytes) != ASSET_SHA:
    stop("embedded paper asset verification failed")

# Ensure StoryIntro uses the paper asset. If already installed, keep structure and just refresh.
if 'import storyContinuePaper from "../assets/ui/story_continue_paper.png";' not in intro:
    import_anchor = 'import { useEffect, useRef, useState } from "react";'
    if import_anchor not in intro:
        stop("StoryIntro.tsx import anchor missing")
    intro = intro.replace(import_anchor, import_anchor + '\nimport storyContinuePaper from "../assets/ui/story_continue_paper.png";', 1)

button_old = '          <button className="story-intro-continue" onClick={onContinue}>\n            Continue ›\n          </button>'
button_new = '          <button\n            className="story-intro-continue"\n            onClick={onContinue}\n            style={{ backgroundImage: `url(${storyContinuePaper})` }}\n          >\n            Continue ›\n          </button>'
if "style={{ backgroundImage: `url(${storyContinuePaper})` }}" not in intro:
    if button_old not in intro:
        stop("Continue button block no longer matches expected StoryIntro.tsx state")
    intro = intro.replace(button_old, button_new, 1)

marker_start = "/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON ===== */"
marker_end = "/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON END ===== */"
new_block = """/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON ===== */
/* Exact supplied paper artwork; only transparent outer area is cropped. */
.story-intro-continue {
  width: 108px !important;
  height: 122px !important;
  right: 6.0% !important;
  bottom: 3.0% !important;
  padding: 0 !important;
  border: 0 !important;
  background-color: transparent !important;
  background-repeat: no-repeat !important;
  background-position: center !important;
  background-size: 100% 100% !important;
  color: #111 !important;
  text-shadow: none !important;
  font-family: Georgia, "Times New Roman", serif !important;
  font-size: 14px !important;
  font-weight: 700 !important;
  letter-spacing: 0 !important;
  line-height: 1 !important;
  display: grid !important;
  place-items: center !important;
  cursor: pointer !important;
}
/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON END ===== */"""

if marker_start in css and marker_end in css:
    css = re.sub(re.escape(marker_start) + r".*?" + re.escape(marker_end), new_block, css, flags=re.S)
else:
    css = css.rstrip() + "\n\n" + new_block + "\n"

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_CONTINUE_PAPER_V2_BACKUP_{stamp}"
targets = [INTRO, CSS, ASSET]
existing = [p for p in targets if p.exists()]
for p in existing:
    dst = backup_root / p.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dst)

try:
    ASSET.parent.mkdir(parents=True, exist_ok=True)
    ASSET.write_bytes(asset_bytes)
    INTRO.write_text(intro, encoding="utf-8")
    CSS.write_text(css, encoding="utf-8")
    if sha(ASSET.read_bytes()) != ASSET_SHA:
        raise RuntimeError("paper asset verification failed after write")
    intro_check = INTRO.read_text(encoding="utf-8")
    css_check = CSS.read_text(encoding="utf-8")
    for token in [
        'import storyContinuePaper from "../assets/ui/story_continue_paper.png";',
        'style={{ backgroundImage: `url(${storyContinuePaper})` }}',
    ]:
        if token not in intro_check:
            raise RuntimeError("StoryIntro verification failed: " + token)
    for token in [
        marker_start,
        "width: 108px !important;",
        "height: 122px !important;",
        "font-size: 14px !important;",
        "color: #111 !important;",
    ]:
        if token not in css_check:
            raise RuntimeError("App.css verification failed: " + token)
except Exception as e:
    for p in targets:
        if p.exists() and p not in existing:
            p.unlink()
    for p in existing:
        src = backup_root / p.relative_to(ROOT)
        if src.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, p)
    raise SystemExit("FAILED - previous state restored: " + str(e))

print("OK - Continue button updated with the new original paper image")
print("Created/updated asset: src/assets/ui/story_continue_paper.png")
print("Button size reduced to 108x122 to avoid pixelation.")
print("Continue text remains black.")
print("ROLLBACK:", backup_root)
