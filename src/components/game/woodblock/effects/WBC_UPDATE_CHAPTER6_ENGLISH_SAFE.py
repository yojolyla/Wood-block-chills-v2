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
old_block = '  6: {\n    id: 6,\n    image: pipaChapter6Image,\n    title: "CHAPTER VI · A STRANGE LONGING",\n    lines: [\n      "When the final string fell silent,",\n      "",\n      "tears were already running down the young king’s cheeks.",\n      "",\n      "“How strange……”",\n      "",\n      "“I have never heard this melody before. Why, then, does it feel so painfully familiar?”",\n      "",\n      "The girl, too, would carry the memory of his tears with her for a long time.",\n      "",\n      "The king commanded that from that day forward, she would play close by his side each day.",\n    ],\n    choiceImage: pipaChapter6ChoiceImage,\n    choices: [\n      { id: "dreamed-future", label: "This is the future she had always dreamed of. She is ready, and sets out for the palace.", nextChapter: 6 },\n      { id: "fear-beyond-market", label: "She has never lived beyond the market, and fear alone makes her hesitate.",nextChapter: 6 },\n      { id: "ask-the-pipa", label: "She asks the pipa. Theinstrument that leaves her with nothing but lingering ache, of course, gives no answer.", nextChapter: 6 },\n    ],\n    choiceZones: [\n      { left: "3.0%", top: "43.2%", width: "94.0%", height: "15.8%" },\n      { left: "3.0%", top: "59.8%", width: "94.0%", height: "15.8%" },\n      { left: "3.0%", top: "76.8%", width: "94.0%", height: "16.0%" },\n    ],\n  },'
new_block = '  6: {\n    id: 6,\n    image: pipaChapter6Image,\n    title: "CHAPTER VI · A STRANGE LONGING",\n    lines: [\n      "Before the king,",\n      "she raised the pipa and began to play.",\n      "",\n      "The hall fell into silence.",\n      "",\n      "When the final string ceased to weep,",\n      "a tear slipped down the young king’s cheek.",\n      "",\n      "“How strange……”",\n      "I have never heard this melody before,",\n      "and yet… why does it feel so dearly missed?”",\n      "",\n      "The girl, too, would never forget his tear.",\n      "",\n      "And so, the king commanded",\n      "that from that day on,",\n      "she would play close by his side.",\n    ],\n    choiceImage: pipaChapter6ChoiceImage,\n    choices: [\n      { id: "dreamed-future", label: "This is the future she had always dreamed of. She is ready, and sets out for the palace.", nextChapter: 6 },\n      { id: "fear-beyond-market", label: "She has never lived beyond the market, and fear alone makes her hesitate.",nextChapter: 6 },\n      { id: "ask-the-pipa", label: "She asks the pipa. Theinstrument that leaves her with nothing but lingering ache, of course, gives no answer.", nextChapter: 6 },\n    ],\n    choiceZones: [\n      { left: "3.0%", top: "43.2%", width: "94.0%", height: "15.8%" },\n      { left: "3.0%", top: "59.8%", width: "94.0%", height: "15.8%" },\n      { left: "3.0%", top: "76.8%", width: "94.0%", height: "16.0%" },\n    ],\n  },'

if text.count(old_block) != 1:
    stop("Could not find the exact current Chapter VI block once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH6_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"Before the king,"',
        '"she raised the pipa and began to play."',
        '"The hall fell into silence."',
        '"When the final string ceased to weep,"',
        '"a tear slipped down the young king’s cheek."',
        '"The girl, too, would never forget his tear."',
        '"she would play close by his side."',
        '{ id: "dreamed-future", label: "This is the future she had always dreamed of. She is ready, and sets out for the palace.", nextChapter: 6 }',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter VI English text updated")
print("Choice image / choices / zones preserved exactly")
print("ROLLBACK:", backup.parent.parent)