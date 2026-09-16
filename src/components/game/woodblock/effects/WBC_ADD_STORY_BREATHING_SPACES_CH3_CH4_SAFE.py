from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not DATA.exists():
    stop("missing src/components/story/storyData.ts")

text = DATA.read_text(encoding="utf-8")

old_ch3 = '''    lines: [
      "One day, the old man handed the girl an ancient pipa.",
      "“I truly hope……\\nthat you are the one this pipa belongs to.”",
    ],'''
new_ch3 = '''    lines: [
      "One day, the old man handed the girl an ancient pipa.",
      "",
      "“I truly hope……\\nthat you are the one this pipa belongs to.”",
    ],'''

old_ch4 = '''    lines: [
      "That winter, the old man closed his eyes for the last time.",
      "The girl was left alone,\\nplaying the song he had taught her.",
      "Strangely, that day,\\nit felt as though the pipa began to weep before she did.",
    ],'''
new_ch4 = '''    lines: [
      "That winter, the old man closed his eyes for the last time.",
      "",
      "The girl was left alone,\\nplaying the song he had taught her.",
      "",
      "Strangely, that day,\\nit felt as though the pipa began to weep before she did.",
    ],'''

if old_ch3 not in text:
    stop("Chapter III lines block does not match the expected current state")
if old_ch4 not in text:
    stop("Chapter IV lines block does not match the expected current state")

new_text = text.replace(old_ch3, new_ch3, 1).replace(old_ch4, new_ch4, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_STORY_SPACING_BACKUP_{stamp}" / "src/components/story/storyData.ts"
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, backup)

try:
    DATA.write_text(new_text, encoding="utf-8")
    check = DATA.read_text(encoding="utf-8")
    if '"One day, the old man handed the girl an ancient pipa.",\n      "",\n      "“I truly hope……\\nthat you are the one this pipa belongs to.”"' not in check:
        raise RuntimeError("Chapter III spacing verification failed")
    if '"That winter, the old man closed his eyes for the last time.",\n      "",\n      "The girl was left alone,\\nplaying the song he had taught her.",\n      "",\n      "Strangely, that day,\\nit felt as though the pipa began to weep before she did."' not in check:
        raise RuntimeError("Chapter IV spacing verification failed")
except Exception as e:
    shutil.copy2(backup, DATA)
    raise SystemExit("FAILED - original storyData.ts restored: " + str(e))

print("OK - Chapter III and IV breathing spaces added")
print("Only storyData.ts changed")
print("No images / chapter flow / fonts / fade / Continue / game logic changed")
print("ROLLBACK:", backup.parent.parent.parent)
