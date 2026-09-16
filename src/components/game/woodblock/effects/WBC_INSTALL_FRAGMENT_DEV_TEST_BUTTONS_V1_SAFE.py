from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
FLOW = ROOT / "src/components/story/StoryGameFlow.tsx"

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

if not FLOW.exists():
    stop("missing src/components/story/StoryGameFlow.tsx")

text = FLOW.read_text(encoding="utf-8")

required = [
    'WBC_FRAGMENT_REWARD_SINGLE_V1',
    'const FRAGMENT_KEY = "wbc-wallet-fragments";',
    'const [fragmentRewardCount, setFragmentRewardCount] = useState<number | null>(null);',
    'const [fragmentRewardAfter, setFragmentRewardAfter] = useState<(() => void) | null>(null);',
    '<FragmentRewardOverlay count={fragmentRewardCount} onDone={finishFragmentReward} />',
]
for token in required:
    if token not in text:
        stop("Fragment reward V1 is not in the expected state: " + token)

if "WBC_FRAGMENT_DEV_TEST_V1" in text:
    stop("Fragment DEV test controls already appear installed")

anchor = '''  const finishFragmentReward = () => {
    const after = fragmentRewardAfter;
    setFragmentRewardCount(null);
    setFragmentRewardAfter(null);
    window.setTimeout(() => after?.(), 80);
  };
'''
if anchor not in text:
    stop("Could not locate finishFragmentReward block")

helper = anchor + '''
  // ===== WBC_FRAGMENT_DEV_TEST_V1 =====
  // DEV-only preview. Does not mark real story reward milestones as claimed.
  const previewFragmentReward = (targetCount: number) => {
    if (!import.meta.env.DEV || fragmentRewardCount !== null) return;

    const safeCount = Math.max(1, Math.min(5, Math.floor(targetCount)));
    localStorage.setItem(FRAGMENT_KEY, String(safeCount));
    setFragmentRewardCount(safeCount);
    setFragmentRewardAfter(() => () => {});
  };

  const previewFragmentPlusOne = () => {
    const current = readFragments();
    previewFragmentReward(Math.min(5, current + 1));
  };

  const previewFragmentFiveOfFive = () => {
    localStorage.setItem(FRAGMENT_KEY, "4");
    previewFragmentReward(5);
  };
'''
new_text = text.replace(anchor, helper, 1)

render_anchor = '''      {fragmentRewardCount !== null && (
        <FragmentRewardOverlay count={fragmentRewardCount} onDone={finishFragmentReward} />
      )}
'''
if render_anchor not in new_text:
    stop("Could not locate FragmentRewardOverlay render block")

controls = '''      {import.meta.env.DEV && (
        <div
          data-wbc-fragment-dev-test="true"
          style={{
            position: "fixed",
            left: 12,
            bottom: 12,
            zIndex: 13000,
            display: "flex",
            gap: 8,
            pointerEvents: "auto",
          }}
        >
          <button
            type="button"
            onClick={previewFragmentPlusOne}
            style={{
              border: "1px solid rgba(239, 183, 220, .75)",
              borderRadius: 999,
              padding: "8px 12px",
              background: "rgba(45, 20, 39, .9)",
              color: "#ffe5f4",
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            TEST FRAGMENT +1
          </button>

          <button
            type="button"
            onClick={previewFragmentFiveOfFive}
            style={{
              border: "1px solid rgba(239, 183, 220, .75)",
              borderRadius: 999,
              padding: "8px 12px",
              background: "rgba(45, 20, 39, .9)",
              color: "#ffe5f4",
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            TEST FRAGMENT 5/5
          </button>
        </div>
      )}

''' + render_anchor

new_text = new_text.replace(render_anchor, controls, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f"WBC_FRAGMENT_DEV_TEST_V1_BACKUP_{stamp}.tsx"
shutil.copy2(FLOW, backup)

try:
    FLOW.write_text(new_text, encoding="utf-8")
    check = FLOW.read_text(encoding="utf-8")
    for token in [
        "WBC_FRAGMENT_DEV_TEST_V1",
        "TEST FRAGMENT +1",
        "TEST FRAGMENT 5/5",
        "previewFragmentPlusOne",
        "previewFragmentFiveOfFive",
        "import.meta.env.DEV",
    ]:
        if token not in check:
            raise RuntimeError("post-write verification failed: " + token)
except Exception as exc:
    shutil.copy2(backup, FLOW)
    raise SystemExit("FAILED - original StoryGameFlow.tsx restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_FRAGMENT_DEV_TEST_V1.py"
rollback.write_text(
    "from pathlib import Path\n"
    "import shutil\n"
    'ROOT=Path("/workspaces/Wood-block-chills-v2")\n'
    + "BACKUP=Path(" + repr(str(backup)) + ")\n"
    + 'FLOW=ROOT/"src/components/story/StoryGameFlow.tsx"\n'
    + 'if not BACKUP.exists(): raise SystemExit("ROLLBACK STOP - missing backup")\n'
    + 'shutil.copy2(BACKUP,FLOW)\n'
    + 'print("OK - Fragment DEV test controls rolled back")\n',
    encoding="utf-8",
)

print("OK - DEV-only Fragment test buttons installed")
print("DEV: TEST FRAGMENT +1")
print("DEV: TEST FRAGMENT 5/5")
print("Production build: buttons are hidden")
print("Real reward milestone claim data is not touched by the test buttons")
print("Backup:", backup)
print("ROLLBACK COMMAND: python WBC_ROLLBACK_FRAGMENT_DEV_TEST_V1.py")
