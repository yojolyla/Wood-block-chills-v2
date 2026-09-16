from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
FILE = ROOT / "src/components/StoryIntro.tsx"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not FILE.exists():
    stop("missing src/components/StoryIntro.tsx")

text = FILE.read_text(encoding="utf-8")

required = [
    'import { useEffect, useState } from "react";',
    'const [imageLoaded, setImageLoaded] = useState(false);',
    'onLoad={() => setImageLoaded(true)}',
]
for token in required:
    if token not in text:
        stop("StoryIntro.tsx changed from the confirmed state: " + token)

if "const imageRef = useRef<HTMLImageElement | null>(null);" in text:
    print("OK - cached-image replay fix is already installed")
    raise SystemExit(0)

new_text = text.replace(
    'import { useEffect, useState } from "react";',
    'import { useEffect, useRef, useState } from "react";',
    1,
)

state_anchor = '  const [showContinue, setShowContinue] = useState(false);\n'
state_repl = state_anchor + '  const imageRef = useRef<HTMLImageElement | null>(null);\n'
if state_anchor not in new_text:
    stop("StoryIntro state anchor missing")
new_text = new_text.replace(state_anchor, state_repl, 1)

old_effect = '  useEffect(() => {\n    setImageLoaded(false);\n    setShowTitle(false);\n    setVisibleLines(0);\n    setShowContinue(false);\n  }, [image]);'
new_effect = '  useEffect(() => {\n    setImageLoaded(false);\n    setShowTitle(false);\n    setVisibleLines(0);\n    setShowContinue(false);\n\n    const img = imageRef.current;\n    if (img?.complete && img.naturalWidth > 0) {\n      setImageLoaded(true);\n    }\n  }, [image]);'
if old_effect not in new_text:
    stop("StoryIntro image reset effect no longer matches")
new_text = new_text.replace(old_effect, new_effect, 1)

img_anchor = '        <img\n          src={image}\n          alt=""'
img_repl = '        <img\n          ref={imageRef}\n          src={image}\n          alt=""'
if img_anchor not in new_text:
    stop("StoryIntro image element anchor missing")
new_text = new_text.replace(img_anchor, img_repl, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_REPLAY_BLACK_SCREEN_BACKUP_{stamp}" / "src/components/StoryIntro.tsx"
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(FILE, backup)

try:
    FILE.write_text(new_text, encoding="utf-8")
    check = FILE.read_text(encoding="utf-8")
    verify = [
        "useEffect, useRef, useState",
        "const imageRef = useRef<HTMLImageElement | null>(null);",
        "if (img?.complete && img.naturalWidth > 0)",
        "ref={imageRef}",
        "onLoad={() => setImageLoaded(true)}",
    ]
    for token in verify:
        if token not in check:
            raise RuntimeError("verification failed: " + token)
except Exception as e:
    shutil.copy2(backup, FILE)
    raise SystemExit("FAILED - original StoryIntro.tsx restored: " + str(e))

print("OK - replay black-screen fix installed")
print("Cause: cached replay image could finish loading before the reset effect, leaving imageLoaded=false.")
print("Fix: StoryIntro now detects an already-loaded cached image via img.complete/naturalWidth.")
print("Only src/components/StoryIntro.tsx changed")
print("Story flow, thumbnail system, chapter progress, and CSS were not changed")
print("ROLLBACK:", backup.parent.parent)
