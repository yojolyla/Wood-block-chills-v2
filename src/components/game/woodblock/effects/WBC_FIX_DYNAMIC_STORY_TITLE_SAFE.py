from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
WBG = ROOT / "src/components/game/woodblock/WoodBlockGame.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not WBG.exists():
    stop("missing WoodBlockGame.tsx")

text = WBG.read_text(encoding="utf-8")

required = [
    'import { playWoodThunk, playWoodCrash } from "../../../lib/sounds";',
    'storyThumbnailChapterId: number;',
    'export default function WoodBlockGame({ onAllClear, storyThumbnailChapterId, onStoryThumbnailClick }: Props) {',
    '<div className="wbc-story-title-text">CHAPTER I · A LITTLE FLOWER IN THE MUD</div>',
]
for token in required:
    if token not in text:
        stop("WoodBlockGame.tsx differs from the confirmed state: " + token)

if 'import { STORY_CHAPTERS } from "../../story/storyData";' in text:
    stop("Dynamic story title import already appears to be installed")

anchor = 'import { playWoodThunk, playWoodCrash } from "../../../lib/sounds";'
text = text.replace(
    anchor,
    anchor + '\nimport { STORY_CHAPTERS } from "../../story/storyData";',
    1,
)

component_anchor = 'export default function WoodBlockGame({ onAllClear, storyThumbnailChapterId, onStoryThumbnailClick }: Props) {\n'
if text.count(component_anchor) != 1:
    stop("Could not find WoodBlockGame component start exactly once")
derived = 'export default function WoodBlockGame({ onAllClear, storyThumbnailChapterId, onStoryThumbnailClick }: Props) {\n  const storyTitle =\n    storyThumbnailChapterId === 1\n      ? "CHAPTER I · CHILD OF THE MARKET"\n      : STORY_CHAPTERS[storyThumbnailChapterId]?.title || "THE GIRL WITH THE PIPA";\n'
text = text.replace(component_anchor, derived, 1)

old_title = '<div className="wbc-story-title-text">CHAPTER I · A LITTLE FLOWER IN THE MUD</div>'
new_title = '<div className="wbc-story-title-text">{storyTitle}</div>'
if text.count(old_title) != 1:
    stop("Hard-coded story title was not found exactly once")
text = text.replace(old_title, new_title, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_DYNAMIC_STORY_TITLE_BACKUP_{stamp}" / WBG.relative_to(ROOT)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(WBG, backup)

try:
    WBG.write_text(text, encoding="utf-8")
    written = WBG.read_text(encoding="utf-8")
    checks = [
        'import { STORY_CHAPTERS } from "../../story/storyData";',
        'storyThumbnailChapterId === 1',
        '"CHAPTER I · CHILD OF THE MARKET"',
        'STORY_CHAPTERS[storyThumbnailChapterId]?.title',
        '<div className="wbc-story-title-text">{storyTitle}</div>',
    ]
    for token in checks:
        if token not in written:
            raise RuntimeError("verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, WBG)
    raise SystemExit("FAILED - previous file restored: " + str(exc))

print("OK - game-board story title is now dynamic")
print("Chapter 1 -> CHAPTER I · CHILD OF THE MARKET")
print("Chapter 2+ -> title from STORY_CHAPTERS using storyThumbnailChapterId")
print("Settings/header layout otherwise unchanged")
print("ROLLBACK:", backup.parent.parent)