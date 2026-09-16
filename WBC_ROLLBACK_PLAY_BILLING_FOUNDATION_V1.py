from pathlib import Path
import shutil
ROOT=Path("/workspaces/Wood-block-chills-v2")
BACKUP=Path('/workspaces/Wood-block-chills-v2/WBC_PLAY_BILLING_FOUNDATION_V1_BACKUP_20260915_122335')
FILES=[ROOT/"android/app/build.gradle",ROOT/"android/app/src/main/java/com/yojolyla/woodblockchills/MainActivity.java"]
CREATED=[ROOT/"android/app/src/main/java/com/yojolyla/woodblockchills/BillingPlugin.java",ROOT/"src/lib/googlePlayBilling.ts"]
for f in FILES:
    b=BACKUP/f.relative_to(ROOT)
    if not b.exists(): raise SystemExit("ROLLBACK STOP - missing backup: "+str(b))
    shutil.copy2(b,f)
for f in CREATED:
    if f.exists(): f.unlink()
print("OK - Google Play Billing foundation rolled back")
