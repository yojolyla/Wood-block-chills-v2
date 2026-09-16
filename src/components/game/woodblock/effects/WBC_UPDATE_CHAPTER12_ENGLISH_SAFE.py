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
old_block = '  12: {\n    id: 12,\n    image: pipaChapter12Image,\n    title: "CHAPTER XII · THE GIRL WITH THE PIPA",\n    lines: [\n      "Until dawn came,",\n      "",\n      "the queen held the pipa in her arms.",\n      "",\n      "Her love had not been a lie.",\n      "",\n      "Nor had the resentment of the dead been a lie.",\n      "",\n      "",\n      "",\n      "Now,",\n      "",\n      "she would have to choose a tragic fate.",\n    ],\n  },'
new_block = '  12: {\n    id: 12,\n    image: pipaChapter12Image,\n    title: "CHAPTER XII · THE GIRL WITH THE PIPA",\n    lines: [\n      "Until dawn,",\n      "",\n      "the queen held the pipa close in her arms.",\n      "",\n      "Her love had not been a lie.",\n      "",\n      "Nor had the sorrow of the dead.",\n      "",\n      "And now,",\n      "",\n      "she had to choose",\n      "which grief she could live with.",\n    ],\n  },'

if text.count(old_block) != 1:
    stop("Could not find the exact current Chapter XII block once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH12_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    required = [
        '"Until dawn,"',
        '"the queen held the pipa close in her arms."',
        '"Her love had not been a lie."',
        '"Nor had the sorrow of the dead."',
        '"And now,"',
        '"she had to choose"',
        '"which grief she could live with."',
    ]
    for token in required:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter XII English text updated")
print("Only the Chapter XII lines block was changed")
print("ROLLBACK:", backup.parent.parent)