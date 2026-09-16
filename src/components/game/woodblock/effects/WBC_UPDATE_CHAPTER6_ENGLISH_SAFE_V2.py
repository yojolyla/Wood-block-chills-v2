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
title = 'title: "CHAPTER VI · A STRANGE LONGING",'
choice_anchor = "choiceImage: pipaChapter6ChoiceImage,"

if text.count(title) != 1:
    stop("Could not verify Chapter VI title exactly once")
if text.count(choice_anchor) != 1:
    stop("Could not verify Chapter VI choiceImage exactly once")

new_lines = 'lines: [\n      "Before the king,",\n      "she raised the pipa and began to play.",\n      "",\n      "The hall fell into silence.",\n      "",\n      "When the final string ceased to weep,",\n      "a tear slipped down the young king’s cheek.",\n      "",\n      "“How strange……”",\n      "I have never heard this melody before,",\n      "and yet… why does it feel so dearly missed?”",\n      "",\n      "The girl, too, would never forget his tear.",\n      "",\n      "And so, the king commanded",\n      "that from that day on,",\n      "she would play close by his side.",\n    ],'

pattern = re.compile(
    r'(title:\s*"CHAPTER VI · A STRANGE LONGING",\s*\n\s*)'
    r'lines:\s*\[(?:.|\n)*?\],'
    r'(\s*\n\s*choiceImage:\s*pipaChapter6ChoiceImage,)',
    re.MULTILINE,
)

matches = list(pattern.finditer(text))
if len(matches) != 1:
    stop(f"Could not isolate Chapter VI lines block exactly once (found {len(matches)})")

m = matches[0]
replacement = m.group(1) + new_lines + m.group(2)
new_text = text[:m.start()] + replacement + text[m.end():]

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH6_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    required = [
        '"Before the king,"',
        '"she raised the pipa and began to play."',
        '"The hall fell into silence."',
        '"When the final string ceased to weep,"',
        '"a tear slipped down the young king’s cheek."',
        '"I have never heard this melody before,"',
        '"and yet… why does it feel so dearly missed?”"',
        '"The girl, too, would never forget his tear."',
        '"she would play close by his side."',
        "choiceImage: pipaChapter6ChoiceImage,",
        'id: "dreamed-future"',
        'id: "fear-beyond-market"',
        'id: "ask-the-pipa"',
    ]
    for token in required:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter VI English text updated")
print("Only Chapter VI lines were replaced")
print("choiceImage / choices / choiceZones preserved")
print("ROLLBACK:", backup.parent.parent)