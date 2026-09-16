from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_STORY_LIBRARY_EXACT_V2_BACKUP_20260915_054747')
CSS=ROOT/"src/App.css"
ASSET=ROOT/"src/assets/Story_library.PNG"
src=BACKUP/CSS.relative_to(ROOT)
if not src.exists(): raise SystemExit("ROLLBACK STOP - missing "+str(src))
shutil.copy2(src,CSS)
asset_src=BACKUP/ASSET.relative_to(ROOT)
if not asset_src.exists(): raise SystemExit("ROLLBACK STOP - missing "+str(asset_src))
shutil.copy2(asset_src,ASSET)
print("OK - exact Story Library V2 patch rolled back")