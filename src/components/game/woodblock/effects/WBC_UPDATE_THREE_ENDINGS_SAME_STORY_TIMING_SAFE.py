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

replacements = [
    (13, 'pipaEnding1Image', '    lines: [\n      "She did not ask him to forgive her.",\n      "",\n      "Nor did she ask him to understand.",\n      "",\n      "“If you truly love me,",\n      "then love the vengeance that lives within me as well.”",\n      "",\n      "Her love for him had been real.",\n      "",\n      "So was the blood she could not forget.",\n      "",\n      "And when her vengeance was complete,",\n      "there was nowhere left for her to return.",\n      "",\n      "By dawn,",\n      "the palace had lost both its king and its queen.",\n      "",\n      "Only the pipa remained,",\n      "silent beside them.",\n    ],'),
    (14, 'pipaEnding2Image', '    lines: [\n      "She chose not to pass the hatred on.",\n      "",\n      "The dead would remain with her,",\n      "but they would ask for no more blood.",\n      "",\n      "Beneath the falling snow,",\n      "she laid flowers where the past had been buried.",\n      "",\n      "The king stood beside her in silence.",\n      "",\n      "And when she finally touched the pipa again,",\n      "it no longer sounded like grief.",\n    ],'),
    (15, 'pipaEnding3Image', '    lines: [\n      "She chose neither vengeance nor forgiveness.",\n      "",\n      "At dawn,",\n      "she laid down her crown.",\n      "",\n      "Taking only the pipa with her,",\n      "she walked beyond the palace gates.",\n      "",\n      "She never looked back.",\n      "",\n      "Behind her was a kingdom.",\n      "",\n      "Before her—",\n      "a name, a life, and a future that belonged only to herself.",\n    ],'),
]

new_text = text
for chapter_id, image_name, new_lines in replacements:
    pattern = re.compile(
        rf'(  {chapter_id}:\s*\{{\s*\n'
        rf'\s*id:\s*{chapter_id},\s*\n'
        rf'\s*image:\s*{re.escape(image_name)},\s*\n'
        rf'\s*title:\s*"",\s*\n)'
        rf'\s*lines:\s*\[(?:.|\n)*?\],',
        re.MULTILINE,
    )
    matches = list(pattern.finditer(new_text))
    if len(matches) != 1:
        stop(f"Could not isolate Ending {chapter_id} lines exactly once (found {len(matches)})")
    m = matches[0]
    new_text = new_text[:m.start()] + m.group(1) + new_lines + new_text[m.end():]

# Verify existing final-choice structure remains present before any write.
required_structure = [
    "choiceImage: pipaFinalChoiceImage,",
    '{ id: "ending-vengeance", label: "Love Cannot Erase Vengeance", nextChapter: 13 }',
    '{ id: "ending-bury-past", label: "Bury the Past", nextChapter: 14 }',
    '{ id: "ending-leave-palace", label: "Leave the Palace", nextChapter: 15 }',
]
for token in required_structure:
    if token not in new_text:
        stop("Required final-choice structure missing: " + token)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_FINAL_ENDINGS_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"She did not ask him to forgive her."',
        '"then love the vengeance that lives within me as well.”"',
        '"the palace had lost both its king and its queen."',
        '"Only the pipa remained,"',
        '"She chose not to pass the hatred on."',
        '"The king stood beside her in silence."',
        '"it no longer sounded like grief."',
        '"She chose neither vengeance nor forgiveness."',
        '"She never looked back."',
        '"a name, a life, and a future that belonged only to herself."',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - all three ending stories updated")
print("Story appearance timing remains exactly the same as previous chapters")
print("No animation timing/code, images, choices, zones, or ending flags were changed")
print("ROLLBACK:", backup.parent.parent)