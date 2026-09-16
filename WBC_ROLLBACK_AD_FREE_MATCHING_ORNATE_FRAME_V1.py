from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_AD_FREE_MATCHING_ORNATE_FRAME_V1_BACKUP_20260915_120203')
CSS=ROOT/"src/App.css"
ASSET=ROOT/"src/assets/ui/WBC_Ad_Free_Ornate_Sakura.png"
BCSS=BACKUP/"src/App.css"
if not BCSS.exists(): raise SystemExit("ROLLBACK STOP - missing CSS backup")
shutil.copy2(BCSS,CSS)
BA=BACKUP/"src/assets/ui/WBC_Ad_Free_Ornate_Sakura.png"
if BA.exists():
    ASSET.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(BA,ASSET)
elif ASSET.exists(): ASSET.unlink()
print("OK - matching AD-FREE ornate frame rolled back")
