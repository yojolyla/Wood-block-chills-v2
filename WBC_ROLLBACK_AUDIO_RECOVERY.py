from pathlib import Path
import shutil

ROOT = Path("/workspaces/Wood-block-chills-v2")
BACKUP = Path('/workspaces/Wood-block-chills-v2/WBC_AUDIO_RECOVERY_BACKUP_20260915_051715')
FILES = [
    ROOT / "src/App.tsx",
    ROOT / "src/components/game/woodblock/WoodBlockGame.tsx",
]

for target in FILES:
    source = BACKUP / target.relative_to(ROOT)
    if not source.exists():
        raise SystemExit("ROLLBACK STOP - missing " + str(source))
for target in FILES:
    shutil.copy2(BACKUP / target.relative_to(ROOT), target)
print("OK - audio recovery patch rolled back")