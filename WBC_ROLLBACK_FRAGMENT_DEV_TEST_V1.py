from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_FRAGMENT_DEV_TEST_V1_BACKUP_20260915_090409.tsx')
FLOW=ROOT/"src/components/story/StoryGameFlow.tsx"
if not BACKUP.exists(): raise SystemExit("ROLLBACK STOP - missing backup")
shutil.copy2(BACKUP,FLOW)
print("OK - Fragment DEV test controls rolled back")
