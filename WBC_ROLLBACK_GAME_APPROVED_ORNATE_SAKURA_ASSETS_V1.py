from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_GAME_APPROVED_ORNATE_SAKURA_ASSETS_V1_BACKUP_20260915_115217')
FILES=[ROOT/"src/components/game/GameScreen.tsx",ROOT/"src/components/KeyShop.tsx",ROOT/"src/App.css"]
ASSETS=[ROOT/"src/assets/ui/WBC_No_Ads_Ornate_Sakura.png",ROOT/"src/assets/ui/WBC_Key_Shop_Ornate_Sakura.png"]
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))
    shutil.copy2(b,f)
for a in ASSETS:
    b=BACKUP/a.relative_to(ROOT)
    if b.exists():
        a.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(b,a)
    elif a.exists(): a.unlink()
print("OK - approved ornate sakura button patch rolled back")
