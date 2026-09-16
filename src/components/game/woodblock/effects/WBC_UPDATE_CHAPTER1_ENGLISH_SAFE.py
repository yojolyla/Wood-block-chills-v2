from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
APP = ROOT / "src/App.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not APP.exists():
    stop("missing src/App.tsx")

text = APP.read_text(encoding="utf-8")
old_block = '      <StoryIntro\n        image={pipaStory01}\n        title="CHAPTER I · CHILD OF THE MARKET"\n        lines={[\n          "The war was over,",\n          "but the child had no home to return to.",\n          "",\n          "The people shared what little they had,",\n          "and she grew up a child of the market.",\n          "",\n          "One day,",\n          "a blind old man was being pushed around.",\n          "",\n          "Even as he fell,",\n          "he would not let go of his old pipa.",\n          "",\n          "As though it were dearer than life itself.",\n        ]}'
new_block = '      <StoryIntro\n        image={pipaStory01}\n        title="CHAPTER I · CHILD OF THE MARKET"\n        lines={[\n          "The war was over,",\n          "but no one knew where the child had come from.",\n          "",\n          "Strangely, she was simply too lovable to turn away.",\n          "",\n          "The people shared what little they had,",\n          "and before long, she became a child of the market.",\n          "",\n          "One day,",\n          "a blind old man was being pushed around.",\n          "",\n          "Even as he fell,",\n          "he would not let go of his old pipa.",\n          "",\n          "As though it were dearer than life itself.",\n        ]}'

if text.count(old_block) != 1:
    stop("Could not find the confirmed Chapter I text block exactly once")

if "bipa" in text.lower():
    stop("Found 'bipa' somewhere in App.tsx; refusing to change unrelated text automatically")

new_text = text.replace(old_block, new_block, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_CH1_TEXT_BACKUP_{stamp}" / APP.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(APP, backup)

try:
    APP.write_text(new_text, encoding="utf-8")
    written = APP.read_text(encoding="utf-8")
    verify = [
        '"but no one knew where the child had come from."',
        '"Strangely, she was simply too lovable to turn away."',
        '"and before long, she became a child of the market."',
        '"he would not let go of his old pipa."',
    ]
    for token in verify:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, APP)
    raise SystemExit("FAILED - previous App.tsx restored: " + str(exc))

print("OK - Chapter I English text updated")
print("Title unchanged: CHAPTER I · CHILD OF THE MARKET")
print("Pipa spelling preserved")
print("ROLLBACK:", backup.parent.parent)