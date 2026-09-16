from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
TARGET = ROOT / "src/components/story/storyData.ts"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not TARGET.exists():
    stop("missing src/components/story/storyData.ts")

text = TARGET.read_text(encoding="utf-8")

old = '''    choiceZones: [
      { left: "4.0%", top: "38.3%", width: "92.0%", height: "16.4%" },
      { left: "4.0%", top: "55.4%", width: "92.0%", height: "16.3%" },
      { left: "4.0%", top: "72.4%", width: "92.0%", height: "15.8%" },
    ],'''

new = '''    choiceZones: [
      { left: "2.8%", top: "45.8%", width: "94.4%", height: "15.6%" },
      { left: "2.8%", top: "62.2%", width: "94.4%", height: "15.6%" },
      { left: "2.8%", top: "78.6%", width: "94.4%", height: "15.6%" },
    ],'''

count = text.count(old)
if count != 1:
    stop(f"expected exactly one current Chapter 4 choiceZones block, found {count}")

ch4 = text.find('  4: {')
ch5 = text.find('  5: {', ch4 + 1)
block = text.find(old)
if ch4 < 0 or ch5 < 0 or not (ch4 < block < ch5):
    stop("verified choiceZones block is not inside Chapter 4")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH4_CHOICE_ZONES_BACKUP_{stamp}.ts"
shutil.copy2(TARGET, backup)

try:
    TARGET.write_text(text.replace(old, new, 1), encoding="utf-8")
    check = TARGET.read_text(encoding="utf-8")
    if new not in check or old in check:
        raise RuntimeError("post-write verification failed")
except Exception as exc:
    shutil.copy2(backup, TARGET)
    raise SystemExit("FAILED - original storyData.ts restored: " + str(exc))

print("OK - Chapter 4 -> Chapter 5 choice hit zones aligned to storyoption_03")
print('1: top 45.8%, height 15.6%')
print('2: top 62.2%, height 15.6%')
print('3: top 78.6%, height 15.6%')
print("No story text, image, choice labels, or nextChapter values were changed.")
print("Backup:", backup)
