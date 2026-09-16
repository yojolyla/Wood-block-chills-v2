from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not DATA.exists():
    stop("missing src/components/story/storyData.ts")

text = DATA.read_text(encoding="utf-8")
chapter9_anchor = 'title: "CHAPTER IX · THE DREAM"'

if text.count(chapter9_anchor) != 1:
    stop("Could not verify Chapter IX title exactly once")

old_lines = '    lines: [\n      "That night, the queen dreamed.",\n      "",\n      "A palace in flames.",\n      "",\n      "A bloodstained skirt.",\n      "",\n      "A woman running, clutching her belly.",\n      "",\n      "And then—",\n      "",\n      "From somewhere, the sound of a pipa drifted throughthe dream.",\n    ],'
new_lines = '    lines: [\n      "One night, the queen dreamed.",\n      "",\n      "A palace burning in the dark.",\n      "",\n      "A skirt heavy with blood.",\n      "",\n      "A woman running, clutching her belly.",\n      "",\n      "And somewhere beyond the flames—",\n      "",\n      "the sound of a pipa,",\n      "faint… but painfully familiar.",\n    ],'

if text.count(old_lines) != 1:
    stop("Could not find the exact current Chapter IX lines block once")

chapter_pos = text.index(chapter9_anchor)
lines_pos = text.index(old_lines)
if lines_pos < chapter_pos:
    stop("Chapter IX lines verification failed")

new_text = text.replace(old_lines, new_lines, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH9_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"One night, the queen dreamed."',
        '"A palace burning in the dark."',
        '"A skirt heavy with blood."',
        '"A woman running, clutching her belly."',
        '"And somewhere beyond the flames—"',
        '"the sound of a pipa,"',
        '"faint… but painfully familiar."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter IX English text updated")
print("Only the Chapter IX lines block was changed")
print("ROLLBACK:", backup.parent.parent)