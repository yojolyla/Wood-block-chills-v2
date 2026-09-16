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
old_block = '  11: {\n    id: 11,\n    image: pipaChapter11Image,\n    title: "CHAPTER XI · MY NAME",\n    lines: [\n      "In the final dream,",\n      "",\n      "the woman finally gave birth.",\n      "",\n      "Before she died,",\n      "",\n      "she looked upon her child’s face just once.",\n      "",\n      "That face was—",\n      "",\n      "me.",\n      "",\n      "",\n      "",\n      "The king I loved",\n      "",\n      "was the son of the man who killed my parents.",\n    ],\n    choiceImage: pipaChapter11ChoiceImage,\n    choices: [\n      { id: "oldest-court-lady", label: "The Oldest Court Lady", nextChapter: 11 },\n      { id: "deeper-into-music", label: "Deeper Into the Music", nextChapter: 11 },\n      { id: "turn-away-truth", label: "Turn Away from the Truth", nextChapter: 11 },\n    ],\n    choiceZones: [\n      { left: "2.9%", top: "42.1%", width: "94.3%", height: "15.6%" },\n      { left: "2.9%", top: "58.0%", width: "94.3%", height: "16.6%" },\n      { left: "2.9%", top: "75.7%", width: "94.3%", height: "17.6%" },\n    ],\n  },'
new_block = '  11: {\n    id: 11,\n    image: pipaChapter11Image,\n    title: "CHAPTER XI · MY NAME",\n    lines: [\n      "In the final dream,",\n      "",\n      "the woman gave birth at last.",\n      "",\n      "Before her final breath,",\n      "",\n      "she looked upon her child’s face just once.",\n      "",\n      "That face was—",\n      "",\n      "me.....",\n    ],\n    choiceImage: pipaChapter11ChoiceImage,\n    choices: [\n      { id: "oldest-court-lady", label: "The Oldest Court Lady", nextChapter: 11 },\n      { id: "deeper-into-music", label: "Deeper Into the Music", nextChapter: 11 },\n      { id: "turn-away-truth", label: "Turn Away from the Truth", nextChapter: 11 },\n    ],\n    choiceZones: [\n      { left: "2.9%", top: "42.1%", width: "94.3%", height: "15.6%" },\n      { left: "2.9%", top: "58.0%", width: "94.3%", height: "16.6%" },\n      { left: "2.9%", top: "75.7%", width: "94.3%", height: "17.6%" },\n    ],\n    postlude: {\n      lines: [\n        "The king I loved",\n        "",\n        "was the son of the man who had killed my parents.",\n      ],\n      textLayout: "old-man-quote",\n    },\n  },'

if text.count(old_block) != 1:
    stop("Could not find the exact current Chapter XI block once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH11_POSTLUDE_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    required = [
        '"the woman gave birth at last."',
        '"Before her final breath,"',
        '"me....."',
        '"The king I loved"',
        '"was the son of the man who had killed my parents."',
        'textLayout: "old-man-quote"',
        'choiceImage: pipaChapter11ChoiceImage,',
    ]
    for token in required:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter XI text updated")
print("Main page now ends with: me.....")
print("King reveal moved to a large-font postlude using old-man-quote layout")
print("Choice image / choices / zones preserved exactly")
print("ROLLBACK:", backup.parent.parent)