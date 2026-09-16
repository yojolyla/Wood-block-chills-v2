from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
STORY = ROOT / "src/components/StoryLibrary.tsx"
CSS = ROOT / "src/App.css"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not STORY.exists() or not CSS.exists():
    stop("StoryLibrary.tsx or App.css is missing")

story = STORY.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

required_story = [
    'const BLOSSOM_KEY = "wbc-wallet-blossom-keys";',
    'const LUNA_KEY = "wbc-wallet-luna-keys";',
    'const [blossomKeys, setBlossomKeys] = useState(() => readCount(BLOSSOM_KEY));',
    'const [lunaCredits, setLunaCredits] = useState(() => readCount(LUNA_KEY));',
    '<div className="story-library-image-wrap">',
    'className="story-library-shop-hotspot"',
]
for token in required_story:
    if token not in story:
        stop("StoryLibrary.tsx differs from verified structure: " + token)

required_css = [
    ".story-library-image-wrap{",
    ".story-library-shop-hotspot {",
]
for token in required_css:
    if token not in css:
        stop("App.css differs from verified structure: " + token)

if "WBC_STORY_LIBRARY_WALLET_COUNT_V1" in story or "story-library-wallet-count" in css:
    stop("Story Library wallet count V1 already appears installed")

# Add derived total usable key count.
state_anchor = '  const [unlockedStories, setUnlockedStories] = useState<LockedStoryId[]>(() => readUnlocked());\n'
if state_anchor not in story:
    stop("Could not locate StoryLibrary state anchor")

story_new = story.replace(
    state_anchor,
    state_anchor + '\n  const totalUsableKeys = blossomKeys + lunaCredits; // WBC_STORY_LIBRARY_WALLET_COUNT_V1\n',
    1,
)

# Add dynamic count overlay immediately after library image.
img_anchor = '''        <img
          src={storyLibraryImage}
          alt="Story Library"
          className="story-library-image"
          draggable={false}
        />
'''
if img_anchor not in story_new:
    stop("Could not locate Story Library image block")

story_new = story_new.replace(
    img_anchor,
    img_anchor + '''
        <div
          className="story-library-wallet-count"
          aria-label={`${totalUsableKeys} usable story keys`}
        >
          {totalUsableKeys}
        </div>
''',
    1,
)

# Append exact overlay CSS. It masks the baked-in 0 and draws the live number.
css_add = r'''

/* ===== WBC_STORY_LIBRARY_WALLET_COUNT_V1 ===== */
.story-library-wallet-count {
  position: absolute;
  left: 84.35%;
  top: 2.15%;
  width: 6.35%;
  height: 4.15%;
  z-index: 8;
  display: grid;
  place-items: center;
  border-radius: 999px;
  background:
    radial-gradient(circle at 50% 45%, rgba(47, 28, 18, .98), rgba(21, 13, 9, .98) 72%);
  color: #f4dfba;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(18px, 3vw, 31px);
  line-height: 1;
  text-align: center;
  text-shadow:
    0 1px 3px rgba(0, 0, 0, .95),
    0 0 8px rgba(219, 177, 108, .18);
  pointer-events: none;
}
'''

story_backup = None
css_backup = None
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = ROOT / f"WBC_STORY_LIBRARY_WALLET_COUNT_V1_BACKUP_{stamp}"

try:
    story_backup = backup_dir / STORY.relative_to(ROOT)
    css_backup = backup_dir / CSS.relative_to(ROOT)
    story_backup.parent.mkdir(parents=True, exist_ok=True)
    css_backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(STORY, story_backup)
    shutil.copy2(CSS, css_backup)

    STORY.write_text(story_new, encoding="utf-8")
    CSS.write_text(css + css_add, encoding="utf-8")

    check_story = STORY.read_text(encoding="utf-8")
    check_css = CSS.read_text(encoding="utf-8")
    for token in [
        "WBC_STORY_LIBRARY_WALLET_COUNT_V1",
        "const totalUsableKeys = blossomKeys + lunaCredits;",
        'className="story-library-wallet-count"',
        "{totalUsableKeys}",
    ]:
        if token not in check_story:
            raise RuntimeError("StoryLibrary verification failed: " + token)
    if ".story-library-wallet-count {" not in check_css:
        raise RuntimeError("CSS verification failed")

except Exception as exc:
    if story_backup and story_backup.exists():
        shutil.copy2(story_backup, STORY)
    if css_backup and css_backup.exists():
        shutil.copy2(css_backup, CSS)
    raise SystemExit("FAILED - previous files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_STORY_LIBRARY_WALLET_COUNT_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup_dir)) + ")\n"
    + 'STORY=ROOT/"src/components/StoryLibrary.tsx"\n'
    + 'CSS=ROOT/"src/App.css"\n'
    + 'SB=BACKUP/STORY.relative_to(ROOT)\n'
    + 'CB=BACKUP/CSS.relative_to(ROOT)\n'
    + 'if not SB.exists() or not CB.exists(): raise SystemExit("ROLLBACK STOP - missing backup")\n'
    + 'shutil.copy2(SB,STORY)\n'
    + 'shutil.copy2(CB,CSS)\n'
    + 'print("OK - Story Library wallet count rolled back")\n',
    encoding="utf-8",
)

print("OK - Story Library live key count installed")
print("OK - count = Blossom Keys + Luna unlock credits")
print("OK - baked-in 0 is covered by the live counter")
print("OK - unlocking a story updates the counter immediately")
print("Backup:", backup_dir)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_STORY_LIBRARY_WALLET_COUNT_V1.py")
