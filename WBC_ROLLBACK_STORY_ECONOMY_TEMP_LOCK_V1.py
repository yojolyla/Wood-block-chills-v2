from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_STORY_ECONOMY_TEMP_LOCK_V1_BACKUP_20260915_235238')
FILES=[ROOT/'src/components/KeyShop.tsx',ROOT/'src/components/story/StoryGameFlow.tsx']
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(b))
    shutil.copy2(b,f)
print('OK - story economy temporary lock rolled back')
