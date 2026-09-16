from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_FRAGMENT_SINGLE_V1_BACKUP_20260915_082220')
FLOW=ROOT/'src/components/story/StoryGameFlow.tsx'
COMP=ROOT/'src/components/story/FragmentRewardOverlay.tsx'
STYLE=ROOT/'src/components/story/FragmentRewardOverlay.css'
ASSET=ROOT/'src/assets/ui/WBC_Key_Fragment_Single.png'
src=BACKUP/FLOW.relative_to(ROOT)
if not src.exists(): raise SystemExit('ROLLBACK STOP - missing backup')
shutil.copy2(src,FLOW)
COMP.unlink(missing_ok=True)
STYLE.unlink(missing_ok=True)
ab=BACKUP/ASSET.relative_to(ROOT)
shutil.copy2(ab,ASSET) if ab.exists() else ASSET.unlink(missing_ok=True)
print('OK - single fragment reward rolled back')
