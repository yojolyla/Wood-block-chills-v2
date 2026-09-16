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
old = '  2: {\n    id: 2,\n    image: pipaChapter2Image,\n    title: "CHAPTER II · THE STRANGE OLD MAN",\n    lines: [\n      "The old man, of course, could not see.",\n      "And yet, sometimes, the child felt\\nas though he were quietly watching him.",\n      "“Child. Won’t you come closer?”",\n    ],\n    epilogue: "And so, little by little, they came to rely on each other.",\n    choiceImage: pipaChoiceImage,'
new = '  2: {\n    id: 2,\n    image: pipaChapter2Image,\n    title: "CHAPTER II · THE STRANGE OLD MAN",\n    lines: [\n      "The old man, of course, could not see.",\n      "",\n      "And yet, at times, the child felt",\n      "as though he were quietly looking at her.",\n      "",\n      "“Child. Won’t you come closer?”",\n      "",\n      "He would play the pipa for her,",\n      "and beneath its gentle notes,",\n      "she would sometimes drift into a peaceful sleep.",\n      "",\n      "Perhaps it was the memory of a comfort",\n      "she could no longer remember.",\n      "",\n      "And so, little by little,",\n      "the two of them began to lean on one another.",\n    ],\n    choiceImage: pipaChoiceImage,'

if text.count(old) != 1:
    stop("Could not find the confirmed Chapter II block exactly once")

new_text = text.replace(old, new, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH2_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"as though he were quietly looking at her."',
        '"“Child. Won’t you come closer?”"',
        '"He would play the pipa for her,"',
        '"Perhaps it was the memory of a comfort"',
        '"she could no longer remember."',
        '"the two of them began to lean on one another."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)

    if 'watching him' in written:
        raise RuntimeError("old incorrect pronoun still present")

except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter II English text updated")
print("Old epilogue removed; closing sentiment moved into the main lines")
print("Pronoun corrected: her")
print("Pipa spelling preserved")
print("ROLLBACK:", backup.parent.parent)