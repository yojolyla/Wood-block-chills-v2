from pathlib import Path
import shutil
import re
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
FLOW = ROOT / "src/components/story/StoryGameFlow.tsx"
ILL = ROOT / "src/components/story/StoryIllustrationScreen.tsx"
INTRO = ROOT / "src/components/StoryIntro.tsx"
GAME = ROOT / "src/components/game/GameScreen.tsx"
APP = ROOT / "src/App.tsx"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (FLOW, ILL, INTRO, GAME, APP):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

flow = FLOW.read_text(encoding="utf-8")
ill = ILL.read_text(encoding="utf-8")
intro = INTRO.read_text(encoding="utf-8")
game = GAME.read_text(encoding="utf-8")
app = APP.read_text(encoding="utf-8")

if "onEndingExplore" in flow or "buttonLabel?: string;" in intro or "onReturnToLibrary" in game:
    stop("Ending EXPLORE flow already appears to be installed")

# Semantic validation only.
for token, text, name in [
    ('const finishStory = () => {', flow, "StoryGameFlow.tsx"),
    ('if (chapter.isEnding) {', flow, "StoryGameFlow.tsx"),
    ('textLayout={chapter.textLayout ?? "default"}', ill, "StoryIllustrationScreen.tsx"),
    ('Continue ›', intro, "StoryIntro.tsx"),
    ('export default function GameScreen()', game, "GameScreen.tsx"),
    ('return <GameScreen />;', app, "App.tsx"),
]:
    if token not in text:
        stop(f"{name} missing expected token: {token}")

# StoryIntro: configurable button label.
pat = re.compile(r'(\s*onContinue:\s*\(\)\s*=>\s*void;\s*\n)(\s*textLayout\?:\s*"default"\s*\|\s*"top-right"\s*\|\s*"old-man-quote";)')
intro, n = pat.subn(r'\1  buttonLabel?: string;\n\2', intro, count=1)
if n != 1:
    stop("Could not add buttonLabel prop in StoryIntro.tsx")

old_sig = 'export default function StoryIntro({ image, title, lines, onContinue, textLayout = "default" }: Props) {'
new_sig = 'export default function StoryIntro({ image, title, lines, onContinue, buttonLabel = "Continue ›", textLayout = "default" }: Props) {'
if intro.count(old_sig) != 1:
    stop("Could not find StoryIntro function signature exactly once")
intro = intro.replace(old_sig, new_sig, 1)

intro, n = re.subn(r'(?m)^(\s*)Continue ›\s*$', r'\1{buttonLabel}', intro, count=1)
if n != 1:
    stop("Could not replace Continue button text in StoryIntro.tsx")

# StoryIllustrationScreen: robust whitespace-insensitive insertion.
pattern = re.compile(r'(?m)^(\s*)textLayout=\{chapter\.textLayout\s*\?\?\s*"default"\}\s*$')
matches = list(pattern.finditer(ill))
if len(matches) != 1:
    stop(f"Expected exactly one chapter textLayout prop; found {len(matches)}")
m = matches[0]
indent = m.group(1)
insert_line = m.group(0) + "\n" + indent + 'buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}'
ill = ill[:m.start()] + insert_line + ill[m.end():]

# StoryGameFlow props.
flow, n = re.subn(r'type Props = \{\s*\n', 'type Props = {\n  onEndingExplore: () => void;\n', flow, count=1)
if n != 1:
    stop("Could not add onEndingExplore prop to StoryGameFlow.tsx")

old = 'export default function StoryGameFlow({ children }: Props) {'
new = 'export default function StoryGameFlow({ children, onEndingExplore }: Props) {'
if flow.count(old) != 1:
    stop("Could not find StoryGameFlow signature exactly once")
flow = flow.replace(old, new, 1)

old_ending = '    if (chapter.isEnding) {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    } else if (STORY_CHAPTERS[next]) {\n      localStorage.setItem(STORAGE_KEY, String(next));\n    } else {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    }\n\n    setStoryVisible(false);\n\n    window.setTimeout(() => {\n      setStoryOpen(false);\n      setStage("hidden");\n      requestAnimationFrame(() => {\n        requestAnimationFrame(() => setGameVisible(true));\n      });\n    }, 260);'
new_ending = '    if (chapter.isEnding) {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n      setStoryVisible(false);\n\n      window.setTimeout(() => {\n        setStoryOpen(false);\n        setStage("hidden");\n        onEndingExplore();\n      }, 260);\n      return;\n    }\n\n    if (STORY_CHAPTERS[next]) {\n      localStorage.setItem(STORAGE_KEY, String(next));\n    } else {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    }\n\n    setStoryVisible(false);\n\n    window.setTimeout(() => {\n      setStoryOpen(false);\n      setStage("hidden");\n      requestAnimationFrame(() => {\n        requestAnimationFrame(() => setGameVisible(true));\n      });\n    }, 260);'
if flow.count(old_ending) != 1:
    stop("Could not find the confirmed ending branch inside finishStory")
flow = flow.replace(old_ending, new_ending, 1)

# GameScreen callback plumbing.
game_old = 'export default function GameScreen() {\n  return (\n    <StoryGameFlow>'
game_new = 'type Props = {\n  onReturnToLibrary: () => void;\n};\n\nexport default function GameScreen({ onReturnToLibrary }: Props) {\n  return (\n    <StoryGameFlow onEndingExplore={onReturnToLibrary}>'
if game.count(game_old) != 1:
    stop("Could not find GameScreen component start exactly once")
game = game.replace(game_old, game_new, 1)

# App return-to-library callback.
app_old = '  if (screen === "game") {\n    return <GameScreen />;\n  }'
app_new = '  if (screen === "game") {\n    return (\n      <GameScreen\n        onReturnToLibrary={() => {\n          if (bgmRef.current) {\n            bgmRef.current.pause();\n            bgmRef.current.currentTime = 0;\n          }\n          setSelectedStory(null);\n          setScreen("library");\n        }}\n      />\n    );\n  }'
if app.count(app_old) != 1:
    stop("Could not find App game-screen block exactly once")
app = app.replace(app_old, app_new, 1)

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_ENDING_EXPLORE_LIBRARY_BACKUP_{stamp}"
targets = {FLOW: flow, ILL: ill, INTRO: intro, GAME: game, APP: app}

for p in targets:
    bp = backup_root / p.relative_to(ROOT)
    bp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, bp)

try:
    for p, content in targets.items():
        p.write_text(content, encoding="utf-8")

    verify = {
        FLOW: ['onEndingExplore: () => void;', 'onEndingExplore();'],
        ILL: ['buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}'],
        INTRO: ['buttonLabel?: string;', '{buttonLabel}'],
        GAME: ['onReturnToLibrary: () => void;', '<StoryGameFlow onEndingExplore={onReturnToLibrary}>'],
        APP: ['onReturnToLibrary={() => {', 'setScreen("library");', 'bgmRef.current.pause();'],
    }
    for p, tokens in verify.items():
        written = p.read_text(encoding="utf-8")
        for token in tokens:
            if token not in written:
                raise RuntimeError(f"verification failed in {p.name}: {token}")
except Exception as exc:
    for p in targets:
        bp = backup_root / p.relative_to(ROOT)
        if bp.exists():
            shutil.copy2(bp, p)
    raise SystemExit("FAILED - previous files restored: " + str(exc))

print("OK - final ending EXPLORE flow installed")
print("Normal chapters: Continue")
print("Ending I / II / III: EXPLORE")
print("EXPLORE -> Story Library")
print("Pipa BGM stops and rewinds on library return")
print("ROLLBACK:", backup_root)