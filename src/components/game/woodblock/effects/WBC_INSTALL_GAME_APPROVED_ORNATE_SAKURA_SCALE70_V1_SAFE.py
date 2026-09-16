from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path('/workspaces/Wood-block-chills-v2')
CSS = ROOT / 'src/App.css'

def stop(msg: str):
    raise SystemExit('STOP - ' + msg + '\nNo file was changed.')

if not CSS.exists():
    stop('src/App.css is missing')

css = CSS.read_text(encoding='utf-8')

for token in [
    'WBC_GAME_APPROVED_ORNATE_SAKURA_ASSETS_V1',
    'WBC_No_Ads_Ornate_Sakura.png',
    'WBC_Key_Shop_Ornate_Sakura.png',
]:
    if token not in css:
        stop('Approved ornate sakura asset patch is not present: ' + token)

if 'WBC_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1' in css:
    stop('70% scale patch already appears installed')

stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup = ROOT / f'WBC_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1_BACKUP_{stamp}'
dst = backup / CSS.relative_to(ROOT)
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(CSS, dst)

css_add = r'''
/* ===== WBC_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1 =====
   Exact 70% visual size of approved ornate sakura buttons.
*/
.wbc-game-remove-ads,
.wbc-game-key-shop {
  width: 123px !important;
  height: 29px !important;
  min-height: 29px !important;
}

.wbc-game-remove-ads {
  left: calc(50% - 66px) !important;
}

.wbc-game-key-shop {
  left: calc(50% + 64px) !important;
}

.wbc-game-ad-free-badge {
  width: 123px !important;
  height: 24px !important;
  min-height: 24px !important;
  left: calc(50% - 66px) !important;
  line-height: 22px !important;
  font-size: 9px !important;
}

@media (max-width: 430px) {
  .wbc-game-remove-ads,
  .wbc-game-key-shop {
    width: 108px !important;
    height: 26px !important;
    min-height: 26px !important;
  }

  .wbc-game-remove-ads {
    left: calc(50% - 58px) !important;
  }

  .wbc-game-key-shop {
    left: calc(50% + 56px) !important;
  }

  .wbc-game-ad-free-badge {
    width: 108px !important;
    left: calc(50% - 58px) !important;
  }
}
'''

try:
    CSS.write_text(css + css_add, encoding='utf-8')
    check = CSS.read_text(encoding='utf-8')
    for token in [
        'WBC_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1',
        'width: 123px !important;',
        'height: 29px !important;',
    ]:
        if token not in check:
            raise RuntimeError('Post-write verification failed: ' + token)
except Exception as exc:
    shutil.copy2(dst, CSS)
    raise SystemExit('FAILED - App.css restored: ' + str(exc))

rollback = ROOT / 'WBC_ROLLBACK_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1.py'
rollback.write_text(
    'from pathlib import Path\n'
    'import shutil\n'
    "ROOT=Path('/workspaces/Wood-block-chills-v2')\n"
    + 'BACKUP=Path(' + repr(str(backup)) + ')\n'
    + "TARGET=ROOT/'src/App.css'\n"
    + "SOURCE=BACKUP/'src/App.css'\n"
    + "if not SOURCE.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(SOURCE))\n"
    + 'shutil.copy2(SOURCE,TARGET)\n'
    + "print('OK - 70% ornate sakura button scaling rolled back')\n",
    encoding='utf-8',
)

print('OK - approved ornate sakura buttons scaled to 70%')
print('OK - buttons remain centered side-by-side')
print('Backup:', backup)
print('ROLLBACK COMMAND: python WBC_ROLLBACK_GAME_APPROVED_ORNATE_SAKURA_SCALE70_V1.py')
