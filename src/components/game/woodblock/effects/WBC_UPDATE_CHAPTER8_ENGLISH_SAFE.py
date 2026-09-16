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
chapter8_anchor = 'title: "CHAPTER VIII · THE QUEEN"'

if text.count(chapter8_anchor) != 1:
    stop("Could not verify Chapter VIII title exactly once")

old_lines = '    lines: [\n      "“Now, more than your music,",\n      "",\n      "I wish for you to remain by my side.”",\n      "",\n      "The orphan of the market became the queen.",\n      "",\n      "People called it",\n      "",\n      "the most beautiful love in all the world.",\n    ],'
new_lines = '    lines: [\n      "“Now, more than your music,",\n      "I wish for you to remain by my side.”",\n      "",\n      "And so,",\n      "the child of the market became the queen.",\n      "",\n      "People would come to call it",\n      "the most beautiful love in all the world.",\n    ],'

if text.count(old_lines) != 1:
    stop("Could not find the exact current Chapter VIII lines block once")

chapter_pos = text.index(chapter8_anchor)
lines_pos = text.index(old_lines)
if lines_pos < chapter_pos:
    stop("Chapter VIII lines verification failed")

new_text = text.replace(old_lines, new_lines, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH8_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"And so,"',
        '"the child of the market became the queen."',
        '"People would come to call it"',
        '"the most beautiful love in all the world."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter VIII English text updated")
print("Only the Chapter VIII lines block was changed")
print("All choice/image/zone data was left untouched")
print("ROLLBACK:", backup.parent.parent)