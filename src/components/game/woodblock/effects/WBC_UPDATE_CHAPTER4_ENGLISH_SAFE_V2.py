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
old_block = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter, the old man closed his eyes for the last time.",\n      "",\n      "The girl was left alone,\\nplaying the song he had taught her.",\n      "",\n      "Strangely, that day,\\nit felt as though the pipa began to weep before she did.",\n    ],\n    choiceImage: pipaChapter4ChoiceImage,\n    choices: [\n      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },\n      { id: "alone-again", label: "Alone Again", nextChapter: 4 },\n      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },\n    ],\n    choiceZones: [\n      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },\n      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },\n      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },\n    ],\n  },'
new_block = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter,",\n      "the old man closed his eyes for the last time.",\n      "",\n      "The girl was alone again,",\n      "with only the song he had taught her.",\n      "",\n      "And strangely, that day,",\n      "it seemed the pipa began to weep",\n      "before she did.",\n    ],\n    choiceImage: pipaChapter4ChoiceImage,\n    choices: [\n      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },\n      { id: "alone-again", label: "Alone Again", nextChapter: 4 },\n      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },\n    ],\n    choiceZones: [\n      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },\n      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },\n      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },\n    ],\n  },'

if text.count(old_block) != 1:
    stop("Could not find the exact current Chapter IV block once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH4_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"The girl was alone again,"',
        '"with only the song he had taught her."',
        '"it seemed the pipa began to weep"',
        '{ id: "alone-again", label: "Alone Again", nextChapter: 4 }',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter IV English text updated")
print("Choice image / choices / zones preserved exactly")
print("ROLLBACK:", backup.parent.parent)