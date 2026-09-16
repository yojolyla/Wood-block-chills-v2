from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not DATA.exists():
    stop("missing src/components/story/storyData.ts")

text = DATA.read_text(encoding="utf-8")
title = 'title: "CHAPTER IX · THE DREAM",'

if text.count(title) != 1:
    stop("Could not verify Chapter IX title exactly once")

new_lines = 'lines: [\n      "One night, the queen dreamed.",\n      "",\n      "A palace burning in the dark.",\n      "",\n      "A skirt heavy with blood.",\n      "",\n      "A woman running, clutching her belly.",\n      "",\n      "And somewhere beyond the flames—",\n      "",\n      "the sound of a pipa,",\n      "faint… but painfully familiar.",\n    ],'

pattern = re.compile(
    r'(title:\s*"CHAPTER IX · THE DREAM",\s*\n\s*)'
    r'lines:\s*\[(?:.|\n)*?\],',
    re.MULTILINE,
)

matches = list(pattern.finditer(text))
if len(matches) != 1:
    stop(f"Could not isolate Chapter IX lines block exactly once (found {len(matches)})")

m = matches[0]
replacement = m.group(1) + new_lines
new_text = text[:m.start()] + replacement + text[m.end():]

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH9_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    required = [
        '"One night, the queen dreamed."',
        '"A palace burning in the dark."',
        '"A skirt heavy with blood."',
        '"A woman running, clutching her belly."',
        '"And somewhere beyond the flames—"',
        '"the sound of a pipa,"',
        '"faint… but painfully familiar."',
    ]
    for token in required:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter IX English text updated")
print("Only Chapter IX lines were replaced")
print("ROLLBACK:", backup.parent.parent)