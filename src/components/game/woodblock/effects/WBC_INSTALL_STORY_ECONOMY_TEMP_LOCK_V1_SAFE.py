from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path('/workspaces/Wood-block-chills-v2')
KEYSHOP = ROOT / 'src/components/KeyShop.tsx'
FLOW = ROOT / 'src/components/story/StoryGameFlow.tsx'

def stop(msg):
    raise SystemExit('STOP - ' + msg + '\nNo file was changed.')

for p in (KEYSHOP, FLOW):
    if not p.exists():
        stop('Missing required file: ' + str(p))

keyshop = KEYSHOP.read_text(encoding='utf-8')
flow = FLOW.read_text(encoding='utf-8')

for token in [
    'WBC_REAL_PLAY_PURCHASES_V2',
    'const buyProduct = async (',
    'PLAY_PRODUCT_IDS.blossom',
    'PLAY_PRODUCT_IDS.luna',
    'PLAY_PRODUCT_IDS.fragments',
    'className="key-shop-forge-button"',
]:
    if token not in keyshop:
        stop('KeyShop.tsx differs from verified purchase state: ' + token)

for token in [
    'WBC_FRAGMENT_REWARD_SINGLE_V1',
    'const FRAGMENT_REWARD_KEY =',
    'const awardFragmentOnce = (rewardId: FragmentRewardId, after: () => void) => {',
    'awardFragmentOnce("chapter-4"',
    'awardFragmentOnce("chapter-8"',
    'awardFragmentOnce("first-ending"',
]:
    if token not in flow:
        stop('StoryGameFlow.tsx differs from verified fragment-reward state: ' + token)

if 'WBC_STORY_ECONOMY_TEMP_LOCK_V1' in keyshop or 'WBC_STORY_ECONOMY_TEMP_LOCK_V1' in flow:
    stop('Temporary story-economy lock V1 already appears installed')

stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup = ROOT / f'WBC_STORY_ECONOMY_TEMP_LOCK_V1_BACKUP_{stamp}'
for src in (KEYSHOP, FLOW):
    dst = backup / src.relative_to(ROOT)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

buy_anchor = '''  const buyProduct = async (
    productId:
      | typeof PLAY_PRODUCT_IDS.blossom
      | typeof PLAY_PRODUCT_IDS.luna
      | typeof PLAY_PRODUCT_IDS.fragments,
  ) => {
'''
if buy_anchor not in keyshop:
    stop('Could not locate exact buyProduct function anchor')

buy_locked = buy_anchor + '''    // WBC_STORY_ECONOMY_TEMP_LOCK_V1
    setPurchaseMessage("COMING SOON");
    return;

'''
keyshop_new = keyshop.replace(buy_anchor, buy_locked, 1)

old_disabled = '          disabled={fragments < 5}'
if old_disabled not in keyshop_new:
    stop('Could not locate Forge disabled state')
keyshop_new = keyshop_new.replace(
    old_disabled,
    '          disabled={true} // WBC_STORY_ECONOMY_TEMP_LOCK_V1',
    1
)

old_label = '{fragments >= 5 ? "FORGE BLOSSOM KEY" : `${5 - fragments} MORE TO FORGE`}'
if old_label not in keyshop_new:
    stop('Could not locate Forge label')
keyshop_new = keyshop_new.replace(old_label, '{"COMING SOON"}', 1)

reward_anchor = '  const awardFragmentOnce = (rewardId: FragmentRewardId, after: () => void) => {\n'
if reward_anchor not in flow:
    stop('Could not locate awardFragmentOnce function')

reward_locked = reward_anchor + '''    // WBC_STORY_ECONOMY_TEMP_LOCK_V1
    after();
    return;

'''
flow_new = flow.replace(reward_anchor, reward_locked, 1)

try:
    KEYSHOP.write_text(keyshop_new, encoding='utf-8')
    FLOW.write_text(flow_new, encoding='utf-8')

    k = KEYSHOP.read_text(encoding='utf-8')
    f = FLOW.read_text(encoding='utf-8')

    if 'setPurchaseMessage("COMING SOON");' not in k:
        raise RuntimeError('COMING SOON lock missing')
    if 'disabled={true} // WBC_STORY_ECONOMY_TEMP_LOCK_V1' not in k:
        raise RuntimeError('Forge lock missing')

    reward_pos = f.find('const awardFragmentOnce')
    bypass_pos = f.find('after();\n    return;', reward_pos)
    claimed_pos = f.find('const claimed = readFragmentRewards();', reward_pos)
    if reward_pos < 0 or bypass_pos < 0 or claimed_pos < 0 or not (reward_pos < bypass_pos < claimed_pos):
        raise RuntimeError('Fragment reward bypass verification failed')

    game = ROOT / 'src/components/game/GameScreen.tsx'
    if game.exists():
        g = game.read_text(encoding='utf-8')
        if 'launchGooglePlayPurchase(PLAY_PRODUCT_IDS.removeAds)' not in g:
            raise RuntimeError('NO ADS real purchase wiring is missing')

except Exception as exc:
    for src in (KEYSHOP, FLOW):
        b = backup / src.relative_to(ROOT)
        if b.exists():
            shutil.copy2(b, src)
    raise SystemExit('FAILED - previous files restored: ' + str(exc))

rollback = ROOT / 'WBC_ROLLBACK_STORY_ECONOMY_TEMP_LOCK_V1.py'
rollback.write_text(
    'from pathlib import Path\n'
    'import shutil\n'
    "ROOT=Path('/workspaces/Wood-block-chills-v2')\n"
    + 'BACKUP=Path(' + repr(str(backup)) + ')\n'
    + "FILES=[ROOT/'src/components/KeyShop.tsx',ROOT/'src/components/story/StoryGameFlow.tsx']\n"
    + 'for f in FILES:\n'
    + '    b=BACKUP/f.relative_to(ROOT)\n'
    + "    if not b.exists(): raise SystemExit('ROLLBACK STOP - missing backup: '+str(b))\n"
    + '    shutil.copy2(b,f)\n'
    + "print('OK - story economy temporary lock rolled back')\n",
    encoding='utf-8'
)

print('OK - story economy temporary lock installed')
print('OK - Blossom/Luna/Fragment taps now show COMING SOON')
print('OK - those taps do NOT launch Google Play Billing')
print('OK - Forge is temporarily disabled')
print('OK - gameplay fragment rewards are NOT granted or marked claimed')
print('OK - NO ADS real purchase flow remains untouched')
print('Backup:', backup)
print('ROLLBACK COMMAND: python WBC_ROLLBACK_STORY_ECONOMY_TEMP_LOCK_V1.py')
