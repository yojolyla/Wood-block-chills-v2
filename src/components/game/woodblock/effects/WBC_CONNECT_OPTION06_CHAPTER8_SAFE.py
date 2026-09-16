from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"
OPTION06 = ROOT / "src/assets/story/storyoption_06.png"
CH8 = ROOT / "src/assets/story/pipastory_08.png"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (DATA, OPTION06, CH8):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

text = DATA.read_text(encoding="utf-8")

required = [
    'import pipaChapter7Image from "../../assets/story/pipastory_07.png";',
    'import pipaChapter7ChoiceImage from "../../assets/story/storyoption_05.png";',
    'title: "CHAPTER VII · THE TWO CHILDREN"',
    'choiceImage: pipaChapter7ChoiceImage',
    'export const FIRST_POST_CLEAR_CHAPTER = 2;',
]
for token in required:
    if token not in text:
        stop("storyData.ts is not in the confirmed Chapter VII state: " + token)

if "id: 8," in text or "pipaChapter8Image" in text or "storyoption_06" in text:
    stop("Chapter VIII / option06 already appears to be installed")

import_anchor = 'import pipaChapter7ChoiceImage from "../../assets/story/storyoption_05.png";'
if text.count(import_anchor) != 1:
    stop("Chapter VII import anchor was not found exactly once")

new_text = text.replace(
    import_anchor,
    import_anchor + '\nimport pipaChapter8Image from "../../assets/story/pipastory_08.png";\nimport pipaChapter8ChoiceImage from "../../assets/story/storyoption_06.png";',
    1,
)

closing_anchor = "\n};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;"
if new_text.count(closing_anchor) != 1:
    stop("STORY_CHAPTERS closing anchor was not found exactly once")

chapter8 = '  8: {\n    id: 8,\n    image: pipaChapter8Image,\n    title: "CHAPTER VIII · THE QUEEN",\n    lines: [\n      "“Now, more than your music,",\n      "",\n      "I wish for you to remain by my side.”",\n      "",\n      "The orphan of the market became the queen.",\n      "",\n      "People called it",\n      "",\n      "the most beautiful love in all the world.",\n    ],\n    choiceImage: pipaChapter8ChoiceImage,\n    choices: [\n      { id: "stay-by-his-side", label: "Stay by His Side", nextChapter: 8 },\n      { id: "hide-her-heart", label: "Hide Her Heart", nextChapter: 8 },\n      { id: "ask-his-heart", label: "Ask His Heart", nextChapter: 8 },\n    ],\n    choiceZones: [\n      { left: "3.0%", top: "42.6%", width: "94.0%", height: "15.8%" },\n      { left: "3.0%", top: "59.3%", width: "94.0%", height: "16.4%" },\n      { left: "3.0%", top: "76.3%", width: "94.0%", height: "18.0%" },\n    ],\n  },\n'
new_text = new_text.replace(
    closing_anchor,
    "\n" + chapter8 + "};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;",
    1,
)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_OPTION06_CH8_BACKUP_{stamp}" / "src/components/story/storyData.ts"
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    check = DATA.read_text(encoding="utf-8")

    verify = [
        'import pipaChapter8Image from "../../assets/story/pipastory_08.png";',
        'import pipaChapter8ChoiceImage from "../../assets/story/storyoption_06.png";',
        'id: 8,',
        'title: "CHAPTER VIII · THE QUEEN"',
        '"“Now, more than your music,"',
        '"I wish for you to remain by my side.”"',
        '"The orphan of the market became the queen."',
        '"People called it"',
        '"the most beautiful love in all the world."',
        'choiceImage: pipaChapter8ChoiceImage',
        '{ id: "stay-by-his-side", label: "Stay by His Side", nextChapter: 8 }',
        '{ id: "hide-her-heart", label: "Hide Her Heart", nextChapter: 8 }',
        '{ id: "ask-his-heart", label: "Ask His Heart", nextChapter: 8 }',
    ]
    for token in verify:
        if token not in check:
            raise RuntimeError("verification failed: " + token)

except Exception as e:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - original storyData.ts restored: " + str(e))

print("OK - option06 + Chapter VIII connected")
print("FLOW: Chapter VII -> game -> next all-clear -> option06 -> Chapter VIII -> Continue -> game")
print("All three option06 choices lead to Chapter VIII")
print("Chapter VIII story is installed in English with blank breathing lines")
print("Thumbnail/replay system will automatically use Chapter VIII after Continue")
print("Only storyData.ts changed")
print("ROLLBACK:", backup.parent.parent.parent)
