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
old_block = '  3: {\n    id: 3,\n    image: pipaChapter3Image,\n    title: "CHAPTER III · THE PIPA",\n    lines: [\n      "One day, the old man handed the girl an ancient pipa.",\n      "",\n      "“I truly hope……\\nthat you are the one this pipa belongs to.”",\n    ],\n  },'
new_block = '  3: {\n    id: 3,\n    image: pipaChapter3Image,\n    title: "CHAPTER III · THE PIPA",\n    lines: [\n      "One day,",\n      "the old man placed the ancient pipa in the girl’s hands.",\n      "",\n      "“It once belonged to someone I had sworn to protect with my life...",\n      "She wished to teach it to her child as well…",\n      "but sorrow came first......”",\n      "",\n      "The old man fell silent.",\n      "",\n      "Then, very softly—",\n      "",\n      "“I truly, truly hope……",\n      "that you are the one this pipa belongs to.”",\n    ],\n  },'

if text.count(old_block) != 1:
    stop("Could not find the confirmed Chapter III block exactly once")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH3_TEXT_BACKUP_{stamp}" / DATA.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    written = DATA.read_text(encoding="utf-8")
    checks = [
        '"the old man placed the ancient pipa in the girl’s hands."',
        '"“It once belonged to someone I had sworn to protect with my life..."',
        '"She wished to teach it to her child as well…"',
        '"but sorrow came first......”"',
        '"The old man fell silent."',
        '"Then, very softly—"',
        '"“I truly, truly hope……"',
        '"that you are the one this pipa belongs to.”"',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - previous storyData.ts restored: " + str(exc))

print("OK - Chapter III English text updated")
print("I truly, truly hope... version installed")
print("Pipa spelling preserved")
print("ROLLBACK:", backup.parent.parent)