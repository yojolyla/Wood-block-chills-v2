from pathlib import Path
import shutil, struct
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"
OPTION03 = ROOT / "src/assets/story/storyoption_03.png"
CH5 = ROOT / "src/assets/story/pipastory_05.png"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

def png_size(path):
    b = path.read_bytes()[:24]
    if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
        stop(str(path.relative_to(ROOT)) + " is not a valid PNG")
    return struct.unpack(">II", b[16:24])

for p in (DATA, OPTION03, CH5):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

if png_size(OPTION03) != (1024, 1536):
    stop("storyoption_03.png must be 1024x1536")
if png_size(CH5) != (1024, 1536):
    stop("pipastory_05.png must be 1024x1536")

text = DATA.read_text(encoding="utf-8")

required = [
    'import pipaChapter4Image from "../../assets/story/pipastory_04.png";',
    'import pipaChapter4ChoiceImage from "../../assets/story/storyoption_02.png";',
    'id: 4,',
    'title: "CHAPTER IV · THE SOUND LEFT BEHIND"',
    'choiceImage: pipaChapter4ChoiceImage',
    'choiceZones?: {',
]
for token in required:
    if token not in text:
        stop("storyData.ts changed from the confirmed Chapter IV state: " + token)

if "id: 5," in text or "pipastory_05" in text or "storyoption_03" in text:
    stop("Chapter V / option03 already appears to be installed")

import_anchor = 'import pipaChapter4ChoiceImage from "../../assets/story/storyoption_02.png";'
new_imports = import_anchor + '\nimport pipaChapter5Image from "../../assets/story/pipastory_05.png";\nimport pipaChapter5ChoiceImage from "../../assets/story/storyoption_03.png";'
if text.count(import_anchor) != 1:
    stop("Chapter IV import anchor was not found exactly once")
new_text = text.replace(import_anchor, new_imports, 1)

old_tail = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter, the old man closed his eyes for the last time.",\n      "",\n      "The girl was left alone,\\nplaying the song he had taught her.",\n      "",\n      "Strangely, that day,\\nit felt as though the pipa began to weep before she did.",\n    ],\n    choiceImage: pipaChapter4ChoiceImage,\n    choices: [\n      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },\n      { id: "alone-again", label: "Alone Again", nextChapter: 4 },\n      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },\n    ],\n    choiceZones: [\n      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },\n      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },\n      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },\n    ],\n  },\n};'
new_tail = '  4: {\n    id: 4,\n    image: pipaChapter4Image,\n    title: "CHAPTER IV · THE SOUND LEFT BEHIND",\n    lines: [\n      "That winter, the old man closed his eyes for the last time.",\n      "",\n      "The girl was left alone,\\nplaying the song he had taught her.",\n      "",\n      "Strangely, that day,\\nit felt as though the pipa began to weep before she did.",\n    ],\n    choiceImage: pipaChapter4ChoiceImage,\n    choices: [\n      { id: "one-precious-pipa", label: "His One Precious Pipa", nextChapter: 4 },\n      { id: "alone-again", label: "Alone Again", nextChapter: 4 },\n      { id: "painfully-familiar", label: "Strangely, Painfully Familiar", nextChapter: 4 },\n    ],\n    choiceZones: [\n      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },\n      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },\n      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },\n    ],\n  },\n  5: {\n    id: 5,\n    image: pipaChapter5Image,\n    title: "CHAPTER V · WHISPERS ON THE WIND",\n    lines: [\n      "People in the market began to stop and listen.",\n      "",\n      "Travelers passing through stopped as well.",\n      "",\n      "“There is a pipa player in the market whose music stirs the heart in a strange and powerful way.”",\n      "",\n      "At last, the rumor traveled beyond the palace walls.",\n      "",\n      "And one day, a royal messenger came to find her.",\n    ],\n    choiceImage: pipaChapter5ChoiceImage,\n    choices: [\n      { id: "old-mans-song", label: "Play the old man’s song exactly as he taught it.", nextChapter: 5 },\n      { id: "her-own-song", label: "Let her own heart enter the lingering melody and be drawn into a song of her own.", nextChapter: 5 },\n      { id: "cannot-stop", label: "Her sorrow runs too deep to keep playing, yet she cannot bring herself to stop.", nextChapter: 5 },\n    ],\n    choiceZones: [\n      { left: "4.0%", top: "37.0%", width: "92.0%", height: "15.5%" },\n      { left: "4.0%", top: "54.0%", width: "92.0%", height: "15.5%" },\n      { left: "4.0%", top: "71.0%", width: "92.0%", height: "15.5%" },\n    ],\n  },\n};'
if old_tail not in new_text:
    stop("Chapter IV block no longer matches the exact confirmed state")
new_text = new_text.replace(old_tail, new_tail, 1)

# StoryGameFlow imports FIRST_POST_CLEAR_CHAPTER. The latest pasted file omitted it, so restore it if absent.
if "export const FIRST_POST_CLEAR_CHAPTER = 2;" not in new_text:
    new_text = new_text.rstrip() + "\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;\n"

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_OPTION03_CH5_BACKUP_{stamp}" / "src/components/story/storyData.ts"
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    check = DATA.read_text(encoding="utf-8")
    verify = [
        'import pipaChapter5Image from "../../assets/story/pipastory_05.png";',
        'import pipaChapter5ChoiceImage from "../../assets/story/storyoption_03.png";',
        'id: 5,',
        'title: "CHAPTER V · WHISPERS ON THE WIND"',
        'choiceImage: pipaChapter5ChoiceImage',
        'nextChapter: 5',
        'export const FIRST_POST_CLEAR_CHAPTER = 2;',
    ]
    for token in verify:
        if token not in check:
            raise RuntimeError("verification failed: " + token)
except Exception as e:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - original storyData.ts restored: " + str(e))

print("OK - option03 + Chapter V connected")
print("FLOW: Chapter IV -> game -> next all-clear -> option03 -> Chapter V -> Continue -> game")
print("Option03 image: 1024x1536 verified")
print("Chapter V image: 1024x1536 verified")
print("Chapter V story uses the existing StoryIntro presentation and blank breathing line after each sentence")
print("Only storyData.ts changed")
print("ROLLBACK:", backup.parent.parent.parent)
