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

# Verify this exact text belongs to Chapter V before changing anything.
chapter5_anchor = 'title: "CHAPTER V · WHISPERS ON THE WIND"'
if text.count(chapter5_anchor) != 1:
    stop("Could not verify Chapter V title exactly once")

old_lines = '    lines: [\n      "People in the market began to stop and listen.",\n      "",\n      "Travelers passing through stopped as well.",\n      "",\n      "“There is a pipa player in the market whose music stirs the heart in a strange and powerful way.”",\n      "",\n      "At last, the rumor traveled beyond the palace walls.",\n      "",\n      "And one day, a royal messenger came to find her.",\n    ],'
new_lines = '    lines: [\n      "One by one,",\n      "",\n      "people in the market began to stop and listen.",\n      "",\n      "Even passing travelers found themselves lingering.",\n      "",\n      "“There is a pipa player in the market",\n      "",\n      "whose music touches something strangely deep within the heart.”",\n      "",\n      "Before long,",\n      "",\n      "the whisper had traveled beyond the palace walls.",\n      "",\n      "And one day,",\n      "a royal messenger came looking for her.",\n    ],'

if text.count(old_lines) != 1:
    stop("Could not find the exact current Chapter V lines block once")

# Extra guard: ensure the target lines block occurs after Chapter V title.
chapter_pos = text.index(chapter5_anchor)
lines_pos = text.index(old_lines)
if lines_pos < chapter_pos:
    stop("Chapter V lines verification failed")

new_text = text.replace(old_lines, new_lines, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH5_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"One by one,"',
        '"people in the market began to stop and listen."',
        '"Even passing travelers found themselves lingering."',
        '"whose music touches something strangely deep within the heart.”"',
        '"the whisper had traveled beyond the palace walls."',
        '"a royal messenger came looking for her."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter V English text updated")
print("Only the Chapter V lines block was changed")
print("All choice/image/zone data was left untouched")
print("ROLLBACK:", backup.parent.parent)