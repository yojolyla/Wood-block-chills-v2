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
old_block = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter, the old man closed his eyes for the last time.",\n      "",\n      "The girl was left alone,",\n      "playing the song he had taught her.",\n      "",\n      "Strangely, that day,",\n      "it felt as though the pipa began to weep before she did.",\n    ],\n  },'
new_block = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter,",\n      "the old man closed his eyes for the last time.",\n      "",\n      "The girl was alone again,",\n      "with only the song he had taught her.",\n      "",\n      "And strangely, that day,",\n      "it seemed the pipa began to weep",\n      "before she did.",\n    ],\n  },'

if text.count(old_block) != 1:
    stop("Could not find the confirmed Chapter IV block exactly once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH4_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"That winter,"',
        '"the old man closed his eyes for the last time."',
        '"The girl was alone again,"',
        '"with only the song he had taught her."',
        '"And strangely, that day,"',
        '"it seemed the pipa began to weep"',
        '"before she did."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)

except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter IV English text updated")
print("alone again version installed")
print("Pipa spelling preserved")
print("ROLLBACK:", backup.parent.parent)