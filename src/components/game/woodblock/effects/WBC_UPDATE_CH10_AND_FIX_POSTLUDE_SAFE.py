from pathlib import Path
import re
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"
ILLU = ROOT / "src/components/story/StoryIllustrationScreen.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not DATA.exists(): stop('missing storyData.ts')
if not ILLU.exists(): stop('missing StoryIllustrationScreen.tsx')

data_text = DATA.read_text(encoding="utf-8")
illu_text = ILLU.read_text(encoding="utf-8")

ch10_title = 'title: "CHAPTER X · THE VANISHED",'
ch10_choice = "choiceImage: pipaChapter10ChoiceImage,"
postlude_anchor = 'textLayout: "old-man-quote",'

if data_text.count(ch10_title) != 1:
    stop("Could not verify Chapter X title exactly once")
if data_text.count(ch10_choice) != 1:
    stop("Could not verify Chapter X choiceImage exactly once")
if data_text.count(postlude_anchor) != 1:
    stop("Could not verify Chapter X postlude layout exactly once")

new_ch10_lines = 'lines: [\n      "In the old records,",\n      "",\n      "several names had been erased.",\n      "",\n      "A king slain in rebellion.",\n      "",\n      "A queen, heavy with child,",\n      "killed while fleeing through the night.",\n      "",\n      "The loyal retainers",\n      "who gave their lives to protect them.",\n      "",\n      "And among them,",\n      "a court musician who remained at their side until the very end—",\n      "",\n      "and then vanished.",\n      "",\n      "And then……",\n      "",\n      "the child in the queen’s womb,",\n      "whose fate was never known.",\n    ],'
new_postlude_lines = 'lines: [\n        "“I truly, truly hope……”",\n        "",\n        "that you are the one this pipa belongs to.”",\n      ],'
old_render = '  if (showPostlude && chapter.postlude) {\n    return (\n      <StoryIntro\n        image={chapter.image}\n        title={chapter.postlude.title ?? ""}\n        lines={chapter.postlude.lines}\n        textLayout={chapter.postlude.textLayout ?? "old-man-quote"}\n        onContinue={onContinue}\n      />\n    );\n  }\n\n  return (\n    <StoryIntro\n      image={chapter.image}\n      title={chapter.title}\n      lines={lines}\n      textLayout={chapter.textLayout ?? "default"}\n      buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}'
new_render = '  if (showPostlude && chapter.postlude) {\n    return (\n      <StoryIntro\n        key={`chapter-${chapter.id}-postlude`}\n        image={chapter.image}\n        title={chapter.postlude.title ?? ""}\n        lines={chapter.postlude.lines}\n        textLayout={chapter.postlude.textLayout ?? "old-man-quote"}\n        onContinue={onContinue}\n      />\n    );\n  }\n\n  return (\n    <StoryIntro\n      key={`chapter-${chapter.id}-main`}\n      image={chapter.image}\n      title={chapter.title}\n      lines={lines}\n      textLayout={chapter.textLayout ?? "default"}\n      buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}'

# 1) Isolate and replace only Chapter X main lines.
main_pat = re.compile(
    r'(title:\s*"CHAPTER X · THE VANISHED",\s*\n\s*)'
    r'lines:\s*\[(?:.|\n)*?\],'
    r'(\s*\n\s*choiceImage:\s*pipaChapter10ChoiceImage,)',
    re.MULTILINE,
)
main_matches = list(main_pat.finditer(data_text))
if len(main_matches) != 1:
    stop(f"Could not isolate Chapter X lines exactly once (found {len(main_matches)})")
m = main_matches[0]
data_new = data_text[:m.start()] + m.group(1) + new_ch10_lines + m.group(2) + data_text[m.end():]

# 2) Replace only Chapter X postlude lines, keeping layout/title data intact.
post_pat = re.compile(
    r'(postlude:\s*\{\s*\n\s*)'
    r'lines:\s*\[(?:.|\n)*?\],'
    r'(\s*\n\s*textLayout:\s*"old-man-quote",)',
    re.MULTILINE,
)
post_matches = list(post_pat.finditer(data_new))
if len(post_matches) != 1:
    stop(f"Could not isolate Chapter X postlude lines exactly once (found {len(post_matches)})")
p = post_matches[0]
data_new = data_new[:p.start()] + p.group(1) + new_postlude_lines + p.group(2) + data_new[p.end():]

# 3) Fix StoryIntro remounting between main page and postlude.
if illu_text.count(old_render) != 1:
    stop("Could not find the exact current StoryIllustrationScreen render block once")
illu_new = illu_text.replace(old_render, new_render, 1)

# Back up BOTH files before writing either one.
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_CH10_AND_POSTLUDE_BACKUP_{stamp}"
data_backup = backup_root / DATA.relative_to(ROOT)
illu_backup = backup_root / ILLU.relative_to(ROOT)
data_backup.parent.mkdir(parents=True, exist_ok=True)
illu_backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA, data_backup)
shutil.copy2(ILLU, illu_backup)

try:
    DATA.write_text(data_new, encoding="utf-8")
    ILLU.write_text(illu_new, encoding="utf-8")
    d = DATA.read_text(encoding="utf-8")
    i = ILLU.read_text(encoding="utf-8")
    required_data = [
        '"A king slain in rebellion."',
        '"A queen, heavy with child,"',
        '"who gave their lives to protect them."',
        '"a court musician who remained at their side until the very end—"',
        '"whose fate was never known."',
        '"“I truly, truly hope……”"',
        '"that you are the one this pipa belongs to.”"',
        "choiceImage: pipaChapter10ChoiceImage,",
        'textLayout: "top-right"',
        'textLayout: "old-man-quote"',
    ]
    required_illu = [
        "key={`chapter-${chapter.id}-postlude`}",
        "key={`chapter-${chapter.id}-main`}",
    ]
    for token in required_data:
        if token not in d:
            raise RuntimeError("storyData verification failed: " + token)
    for token in required_illu:
        if token not in i:
            raise RuntimeError("StoryIllustrationScreen verification failed: " + token)
except Exception as exc:
    shutil.copy2(data_backup, DATA)
    shutil.copy2(illu_backup, ILLU)
    raise SystemExit("FAILED - both files restored: " + str(exc))

print("OK - Chapter X text + postlude quote updated")
print("OK - postlude double-appearance bug fixed")
print("Choice/image/layout data preserved")
print("ROLLBACK:", backup_root)