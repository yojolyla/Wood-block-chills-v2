from pathlib import Path
import shutil
ROOT=Path('/workspaces/Wood-block-chills-v2')
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_SETTINGS_IMAGE_PANEL_BACKUP_20260915_052223')
WOOD=ROOT/'src/components/game/woodblock/WoodBlockGame.tsx'
CSS=ROOT/'src/components/game/woodblock/WoodBlockGame.css'
ASSET=ROOT/'src/assets/ui/WBC_Settings_Panel_English.png'
for target in [WOOD,CSS]:
    src=BACKUP/target.relative_to(ROOT)
    if not src.exists(): raise SystemExit('ROLLBACK STOP - missing '+str(src))
for target in [WOOD,CSS]: shutil.copy2(BACKUP/target.relative_to(ROOT),target)
if ASSET.exists(): ASSET.unlink()
print('OK - Settings image panel rolled back')