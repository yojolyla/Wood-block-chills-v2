from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_STORY_LIBRARY_WALLET_COUNT_V1_BACKUP_20260915_102511')
STORY=ROOT/"src/components/StoryLibrary.tsx"
CSS=ROOT/"src/App.css"
SB=BACKUP/STORY.relative_to(ROOT)
CB=BACKUP/CSS.relative_to(ROOT)
if not SB.exists() or not CB.exists(): raise SystemExit("ROLLBACK STOP - missing backup")
shutil.copy2(SB,STORY)
shutil.copy2(CB,CSS)
print("OK - Story Library wallet count rolled back")
