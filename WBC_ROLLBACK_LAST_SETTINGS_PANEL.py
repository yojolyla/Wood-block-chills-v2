from pathlib import Path
import shutil

ROOT = Path('/workspaces/Wood-block-chills-v2')
BACKUP = Path('/workspaces/Wood-block-chills-v2/WBC_SETTINGS_PANEL_BACKUP_20260915_050030')

FILES = [
    ROOT / "src/App.tsx",
    ROOT / "src/components/game/GameScreen.tsx",
    ROOT / "src/components/game/woodblock/WoodBlockGame.tsx",
    ROOT / "src/components/game/woodblock/WoodBlockGame.css",
]

def fail(msg):
    raise SystemExit("ROLLBACK STOP - " + msg)

if not BACKUP.exists():
    fail("Backup folder not found: " + str(BACKUP))

for target in FILES:
    source = BACKUP / target.relative_to(ROOT)
    if not source.exists():
        fail("Missing backup file: " + str(source))

for target in FILES:
    source = BACKUP / target.relative_to(ROOT)
    shutil.copy2(source, target)

print("OK - Settings patch rolled back completely")
print("Restored:")
for target in FILES:
    print(" -", target.relative_to(ROOT))
