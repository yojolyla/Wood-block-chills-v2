from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"
OPTION05 = ROOT / "src/assets/story/storyoption_05.png"
CH7 = ROOT / "src/assets/story/pipastory_07.png"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (DATA, OPTION05, CH7):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

text = DATA.read_text(encoding="utf-8")

required = [
    'import pipaChapter6Image from "../../assets/story/pipastory_06.png";',
    'import pipaChapter6ChoiceImage from "../../assets/story/storyoption_04.png";',
    'title: "CHAPTER VI · A STRANGE LONGING"',
    'choiceImage: pipaChapter6ChoiceImage',
    'export const FIRST_POST_CLEAR_CHAPTER = 2;',
]
for token in required:
    if token not in text:
        stop("storyData.ts is not in the confirmed Chapter VI state: " + token)

if "id: 7," in text or "pipaChapter7Image" in text or "storyoption_05" in text:
    stop("Chapter VII / option05 already appears to be installed")

import_anchor = 'import pipaChapter6ChoiceImage from "../../assets/story/storyoption_04.png";'
if text.count(import_anchor) != 1:
    stop("Chapter VI import anchor was not found exactly once")

new_text = text.replace(
    import_anchor,
    import_anchor + '\nimport pipaChapter7Image from "../../assets/story/pipastory_07.png";\nimport pipaChapter7ChoiceImage from "../../assets/story/storyoption_05.png";',
    1,
)

closing_anchor = "\n};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;"
if new_text.count(closing_anchor) != 1:
    stop("STORY_CHAPTERS closing anchor was not found exactly once")

chapter7 = '  7: {\n    id: 7,\n    image: pipaChapter7Image,\n    title: "CHAPTER VII · THE TWO CHILDREN",\n    lines: [\n      "Many seasons passed through the palace.",\n      "",\n      "The young king grew into a king,",\n      "",\n      "and the child of the market became a beautiful musician.",\n      "",\n      "Then, one day,",\n      "",\n      "he began to seek her out even on the days when there was no pipa between them.",\n    ],\n    choiceImage: pipaChapter7ChoiceImage,\n    choices: [\n      { id: "quiet-smile", label: "A Quiet Smile", nextChapter: 7 },\n      { id: "same-question", label: "The Same Question", nextChapter: 7 },\n      { id: "only-while-playing", label: "Only While Playing", nextChapter: 7 },\n    ],\n    choiceZones: [\n      { left: "2.8%", top: "42.9%", width: "94.4%", height: "16.1%" },\n      { left: "2.8%", top: "59.7%", width: "94.4%", height: "17.0%" },\n      { left: "2.8%", top: "77.4%", width: "94.4%", height: "18.0%" },\n    ],\n  },\n'
new_text = new_text.replace(
    closing_anchor,
    "\n" + chapter7 + "};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;",
    1,
)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_OPTION05_CH7_BACKUP_{stamp}" / "src/components/story/storyData.ts"
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    check = DATA.read_text(encoding="utf-8")

    verify = [
        'import pipaChapter7Image from "../../assets/story/pipastory_07.png";',
        'import pipaChapter7ChoiceImage from "../../assets/story/storyoption_05.png";',
        'id: 7,',
        'title: "CHAPTER VII · THE TWO CHILDREN"',
        '"Many seasons passed through the palace."',
        '"he began to seek her out even on the days when there was no pipa between them."',
        'choiceImage: pipaChapter7ChoiceImage',
        '{ id: "quiet-smile", label: "A Quiet Smile", nextChapter: 7 }',
        '{ id: "same-question", label: "The Same Question", nextChapter: 7 }',
        '{ id: "only-while-playing", label: "Only While Playing", nextChapter: 7 }',
    ]
    for token in verify:
        if token not in check:
            raise RuntimeError("verification failed: " + token)

except Exception as e:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - original storyData.ts restored: " + str(e))

print("OK - option05 + Chapter VII connected")
print("FLOW: Chapter VI -> game -> next all-clear -> option05 -> Chapter VII -> Continue -> game")
print("All three option05 choices lead to Chapter VII")
print("Chapter VII uses the approved English story with blank breathing lines")
print("Thumbnail/replay system will automatically use Chapter VII after Continue")
print("Only storyData.ts changed")
print("ROLLBACK:", backup.parent.parent.parent)
