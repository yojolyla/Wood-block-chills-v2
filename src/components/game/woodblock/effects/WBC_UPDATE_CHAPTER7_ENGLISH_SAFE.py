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
chapter7_anchor = 'title: "CHAPTER VII · THE TWO CHILDREN"'

if text.count(chapter7_anchor) != 1:
    stop("Could not verify Chapter VII title exactly once")

old_lines = '    lines: [\n      "Many seasons passed through the palace.",\n      "",\n      "The young king grew into a king,",\n      "",\n      "and the child of the market became a beautiful musician.",\n      "",\n      "Then, one day,",\n      "",\n      "he began to seek her out even on the days when there was no pipa between them.",\n    ],'
new_lines = '    lines: [\n      "Many seasons passed through the palace.",\n      "",\n      "The young king grew into a king,",\n      "and the child of the market into a beautiful musician.",\n      "",\n      "Then, little by little,",\n      "even on the days when no pipa was played,",\n      "he found himself wanting her company.",\n    ],'

if text.count(old_lines) != 1:
    stop("Could not find the exact current Chapter VII lines block once")

chapter_pos = text.index(chapter7_anchor)
lines_pos = text.index(old_lines)
if lines_pos < chapter_pos:
    stop("Chapter VII lines verification failed")

new_text = text.replace(old_lines, new_lines, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH7_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"The young king grew into a king,"',
        '"and the child of the market into a beautiful musician."',
        '"Then, little by little,"',
        '"even on the days when no pipa was played,"',
        '"he found himself wanting her company."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter VII English text updated")
print("Only the Chapter VII lines block was changed")
print("All choice/image/zone data was left untouched")
print("ROLLBACK:", backup.parent.parent)