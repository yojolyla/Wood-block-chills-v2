from pathlib import Path
import base64, hashlib, shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
INTRO = ROOT / "src/components/StoryIntro.tsx"
CSS = ROOT / "src/App.css"
ASSET = ROOT / "src/assets/ui/story_continue_paper.png"

ASSET_B64 = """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"""
ASSET_SHA = "a7a445930ff0e47cfd20547dae424cba318d4b12199efcd94a7cad5f98de08b7"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

def sha(b):
    return hashlib.sha256(b).hexdigest()

for p in (INTRO, CSS):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

intro = INTRO.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

required_intro = [
    'import { useEffect, useRef, useState } from "react";',
    '<button className="story-intro-continue" onClick={onContinue}>',
    'Continue ›',
]
for token in required_intro:
    if token not in intro:
        stop("StoryIntro.tsx changed from confirmed state: " + token)

if "story_continue_paper.png" in intro or "STORY CONTINUE ORIGINAL PAPER BUTTON" in css:
    stop("Continue paper button patch already appears installed")

asset_bytes = base64.b64decode(ASSET_B64)
if sha(asset_bytes) != ASSET_SHA:
    stop("embedded original paper asset verification failed")

new_intro = intro.replace(
    'import { useEffect, useRef, useState } from "react";',
    'import { useEffect, useRef, useState } from "react";\nimport storyContinuePaper from "../assets/ui/story_continue_paper.png";',
    1,
)

button_old = '          <button className="story-intro-continue" onClick={onContinue}>\n            Continue ›\n          </button>'
button_new = '          <button\n            className="story-intro-continue"\n            onClick={onContinue}\n            style={{ backgroundImage: `url(${storyContinuePaper})` }}\n          >\n            Continue ›\n          </button>'
if button_old not in new_intro:
    stop("Continue button block no longer matches confirmed StoryIntro.tsx")
new_intro = new_intro.replace(button_old, button_new, 1)

css_patch = '/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON ===== */\n/* Exact supplied Setting_button.png artwork; only transparent outer area was cropped. */\n.story-intro-continue {\n  width: 160px !important;\n  height: 132px !important;\n  right: 5.5% !important;\n  bottom: 3.2% !important;\n  padding: 0 !important;\n  border: 0 !important;\n  background-color: transparent !important;\n  background-repeat: no-repeat !important;\n  background-position: center !important;\n  background-size: 100% 100% !important;\n  color: #111 !important;\n  text-shadow: none !important;\n  font-family: Georgia, "Times New Roman", serif !important;\n  font-size: 18px !important;\n  font-weight: 700 !important;\n  letter-spacing: .03em !important;\n  display: grid !important;\n  place-items: center !important;\n  cursor: pointer !important;\n}\n/* ===== STORY CONTINUE ORIGINAL PAPER BUTTON END ===== */'
new_css = css.rstrip() + "\n\n" + css_patch + "\n"

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_CONTINUE_PAPER_BACKUP_{stamp}"
targets = [INTRO, CSS, ASSET]
existing = [p for p in targets if p.exists()]
for p in existing:
    dst = backup_root / p.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dst)

try:
    ASSET.parent.mkdir(parents=True, exist_ok=True)
    ASSET.write_bytes(asset_bytes)
    INTRO.write_text(new_intro, encoding="utf-8")
    CSS.write_text(new_css, encoding="utf-8")

    if sha(ASSET.read_bytes()) != ASSET_SHA:
        raise RuntimeError("paper asset verification failed")
    if 'storyContinuePaper' not in INTRO.read_text(encoding="utf-8"):
        raise RuntimeError("StoryIntro verification failed")
    if "STORY CONTINUE ORIGINAL PAPER BUTTON" not in CSS.read_text(encoding="utf-8"):
        raise RuntimeError("App.css verification failed")
except Exception as e:
    for p in targets:
        if p.exists():
            p.unlink()
    for p in existing:
        src = backup_root / p.relative_to(ROOT)
        if src.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, p)
    raise SystemExit("FAILED - previous state restored: " + str(e))

print("OK - original setting paper applied to Story Continue")
print("Created: src/assets/ui/story_continue_paper.png")
print("Artwork was not redrawn; only transparent outer area was cropped.")
print("Continue text is black.")
print("ROLLBACK:", backup_root)
