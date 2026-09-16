from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
APP = ROOT / "src/App.tsx"
WOOD = ROOT / "src/components/game/woodblock/WoodBlockGame.tsx"
FILES = [APP, WOOD]

def stop(msg: str):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for f in FILES:
    if not f.exists():
        stop(f"missing {f.relative_to(ROOT)}")

app = APP.read_text(encoding="utf-8")
wood = WOOD.read_text(encoding="utf-8")

for marker in ["wbc-bgm-enabled","wbc-bgm-volume","wbc-sfx-enabled","wbc-sfx-volume","wbc-audio-settings-changed"]:
    if marker not in app + wood:
        stop("Current Settings audio code was not found: " + marker)

if "WBC_AUDIO_DEFAULTS_V2" in app:
    stop("Audio recovery patch appears to be already installed")

helper_anchor = 'function readBgmVolume() {\n  const raw = Number(localStorage.getItem(WBC_BGM_VOLUME_KEY));\n  return Number.isFinite(raw) && raw >= 0 && raw <= 100 ? raw : 45;\n}\n'
helper_new = 'function readBgmVolume() {\n  const raw = Number(localStorage.getItem(WBC_BGM_VOLUME_KEY));\n  return Number.isFinite(raw) && raw >= 0 && raw <= 100 ? raw : 45;\n}\n\n// ===== WBC_AUDIO_DEFAULTS_V2 =====\n// One-time recovery after Settings was introduced.\n// BGM and SFX start ON again. After this migration, the user\'s\n// own Settings choices are preserved normally.\nfunction ensureAudioDefaultsV2() {\n  if (localStorage.getItem("wbc-audio-defaults-v2") === "1") return;\n\n  localStorage.setItem("wbc-bgm-enabled", "1");\n  localStorage.setItem("wbc-sfx-enabled", "1");\n\n  const bgmVolume = Number(localStorage.getItem("wbc-bgm-volume"));\n  if (!Number.isFinite(bgmVolume) || bgmVolume <= 0 || bgmVolume > 100) {\n    localStorage.setItem("wbc-bgm-volume", "45");\n  }\n\n  const sfxVolume = Number(localStorage.getItem("wbc-sfx-volume"));\n  if (!Number.isFinite(sfxVolume) || sfxVolume <= 0 || sfxVolume > 100) {\n    localStorage.setItem("wbc-sfx-volume", "53");\n  }\n\n  localStorage.setItem("wbc-audio-defaults-v2", "1");\n}\n'
component_anchor = 'export default function App() {\n  const bgmRef = useRef<HTMLAudioElement | null>(null);\n'
component_new = 'export default function App() {\n  ensureAudioDefaultsV2();\n\n  const bgmRef = useRef<HTMLAudioElement | null>(null);\n'

if app.count(helper_anchor) != 1:
    stop("Could not find App.tsx audio helper anchor exactly once")
app_new = app.replace(helper_anchor, helper_new, 1)

if app_new.count(component_anchor) != 1:
    stop("Could not find App.tsx component anchor exactly once")
app_new = app_new.replace(component_anchor, component_new, 1)

sfx_anchor = 'const [sfxEnabled, setSfxEnabled] = useState(() => localStorage.getItem("wbc-sfx-enabled") !== "0");'
bgm_anchor = 'const [bgmEnabled, setBgmEnabled] = useState(() => localStorage.getItem("wbc-bgm-enabled") !== "0");'
if wood.count(sfx_anchor) != 1:
    stop("Could not verify SFX Settings state exactly once")
if wood.count(bgm_anchor) != 1:
    stop("Could not verify BGM Settings state exactly once")
wood_new = wood

if 'localStorage.removeItem("wood-best")' in app_new + wood_new:
    stop('Safety violation: patch would remove "wood-best"')

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_AUDIO_RECOVERY_BACKUP_{stamp}"
backups = {}
for f in FILES:
    b = backup_root / f.relative_to(ROOT)
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, b)
    backups[f] = b

try:
    APP.write_text(app_new, encoding="utf-8")
    WOOD.write_text(wood_new, encoding="utf-8")
    written = APP.read_text(encoding="utf-8") + WOOD.read_text(encoding="utf-8")
    required = [
        "WBC_AUDIO_DEFAULTS_V2",
        'localStorage.setItem("wbc-bgm-enabled", "1")',
        'localStorage.setItem("wbc-sfx-enabled", "1")',
        'localStorage.setItem("wbc-bgm-volume", "45")',
        'localStorage.setItem("wbc-sfx-volume", "53")',
        'localStorage.setItem("wbc-audio-defaults-v2", "1")',
    ]
    for token in required:
        if token not in written:
            raise RuntimeError("post-write verification failed: " + token)
    if 'localStorage.removeItem("wood-best")' in written:
        raise RuntimeError('BEST score safety violation')
except Exception as exc:
    for f, b in backups.items():
        shutil.copy2(b, f)
    raise SystemExit("FAILED - both files restored: " + str(exc))

rollback = ROOT / "WBC_ROLLBACK_AUDIO_RECOVERY.py"
rollback_code = [
    "from pathlib import Path",
    "import shutil",
    "",
    'ROOT = Path("/workspaces/Wood-block-chills-v2")',
    "BACKUP = Path(" + repr(str(backup_root)) + ")",
    "FILES = [",
    '    ROOT / "src/App.tsx",',
    '    ROOT / "src/components/game/woodblock/WoodBlockGame.tsx",',
    "]",
    "",
    "for target in FILES:",
    "    source = BACKUP / target.relative_to(ROOT)",
    "    if not source.exists():",
    '        raise SystemExit("ROLLBACK STOP - missing " + str(source))',
    "for target in FILES:",
    "    shutil.copy2(BACKUP / target.relative_to(ROOT), target)",
    'print("OK - audio recovery patch rolled back")',
]
rollback.write_text("\n".join(rollback_code), encoding="utf-8")

print("OK - BGM + SFX startup defaults restored")
print("BGM default: ON / 45%")
print("SFX default: ON / 53%")
print("Future ON/OFF and volume choices remain persistent in Settings")
print('SAFE - BEST score key "wood-best" untouched')
print("ROLLBACK COMMAND: python WBC_ROLLBACK_AUDIO_RECOVERY.py")