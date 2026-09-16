from pathlib import Path
import shutil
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

# Confirm the exact pre-patch state.
required = {
    FLOW: [
        'export default function StoryGameFlow({ children }: Props) {',
        'const finishStory = () => {',
        'if (chapter.isEnding) {',
        'onContinue={finishStory}',
    ],
    ILL: [
        'export default function StoryIllustrationScreen({ chapter, onContinue }: Props) {',
        'textLayout={chapter.textLayout ?? "default"}',
        'onContinue={() => {',
    ],
    INTRO: [
        'onContinue: () => void;',
        'Continue ›',
    ],
    GAME: [
        'export default function GameScreen() {',
        '<StoryGameFlow>',
    ],
    APP: [
        'if (screen === "game") {',
        'return <GameScreen />;',
    ],
}
for p, tokens in required.items():
    text = p.read_text(encoding="utf-8")
    for token in tokens:
        if token not in text:
            stop(f"{p.name} differs from the confirmed state: {token}")

if "onEndingExplore" in flow or "buttonLabel?: string;" in intro or "onReturnToLibrary" in game:
    stop("Ending EXPLORE flow already appears to be installed")

# StoryIntro: configurable button label.
old = '  onContinue: () => void;\n  textLayout?: "default" | "top-right" | "old-man-quote";'
new = '  onContinue: () => void;\n  buttonLabel?: string;\n  textLayout?: "default" | "top-right" | "old-man-quote";'
if intro.count(old) != 1:
    stop("Could not find StoryIntro Props insertion point exactly once")
intro = intro.replace(old, new, 1)

old = 'export default function StoryIntro({ image, title, lines, onContinue, textLayout = "default" }: Props) {'
new = 'export default function StoryIntro({ image, title, lines, onContinue, buttonLabel = "Continue ›", textLayout = "default" }: Props) {'
if intro.count(old) != 1:
    stop("Could not find StoryIntro function signature exactly once")
intro = intro.replace(old, new, 1)

if intro.count('            Continue ›') != 1:
    stop("Could not find Continue button label exactly once")
intro = intro.replace('            Continue ›', '            {buttonLabel}', 1)

# StoryIllustrationScreen: add ending-only EXPLORE label directly after textLayout line.
marker = '        textLayout={chapter.textLayout ?? "default"}'
if ill.count(marker) != 1:
    stop("Could not find StoryIllustrationScreen textLayout line exactly once")
ill = ill.replace(marker, marker + '\n        buttonLabel={chapter.isEnding ? "EXPLORE" : "Continue ›"}', 1)

# StoryGameFlow: add ending callback prop.
old = 'type Props = {\n  children: (controls: {'
new = 'type Props = {\n  onEndingExplore: () => void;\n  children: (controls: {'
if flow.count(old) != 1:
    stop("Could not find StoryGameFlow Props block exactly once")
flow = flow.replace(old, new, 1)

old = 'export default function StoryGameFlow({ children }: Props) {'
new = 'export default function StoryGameFlow({ children, onEndingExplore }: Props) {'
if flow.count(old) != 1:
    stop("Could not find StoryGameFlow function signature exactly once")
flow = flow.replace(old, new, 1)

old_finish = '  const finishStory = () => {\n    saveReplayChapterId(chapter.id);\n    setStoryThumbnailChapterId(chapter.id);\n\n    const next = chapter.id + 1;\n\n    if (chapter.isEnding) {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    } else if (STORY_CHAPTERS[next]) {\n      localStorage.setItem(STORAGE_KEY, String(next));\n    } else {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    }\n\n    setStoryVisible(false);\n\n    window.setTimeout(() => {\n      setStoryOpen(false);\n      setStage("hidden");\n      requestAnimationFrame(() => {\n        requestAnimationFrame(() => setGameVisible(true));\n      });\n    }, 260);\n  };'
new_finish = '  const finishStory = () => {\n    saveReplayChapterId(chapter.id);\n    setStoryThumbnailChapterId(chapter.id);\n\n    const next = chapter.id + 1;\n\n    if (chapter.isEnding) {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n      setStoryVisible(false);\n\n      window.setTimeout(() => {\n        setStoryOpen(false);\n        setStage("hidden");\n        onEndingExplore();\n      }, 260);\n      return;\n    }\n\n    if (STORY_CHAPTERS[next]) {\n      localStorage.setItem(STORAGE_KEY, String(next));\n    } else {\n      localStorage.setItem(STORAGE_KEY, String(FIRST_POST_CLEAR_CHAPTER));\n    }\n\n    setStoryVisible(false);\n\n    window.setTimeout(() => {\n      setStoryOpen(false);\n      setStage("hidden");\n      requestAnimationFrame(() => {\n        requestAnimationFrame(() => setGameVisible(true));\n      });\n    }, 260);\n  };'
if flow.count(old_finish) != 1:
    stop("Could not find finishStory block exactly once")
flow = flow.replace(old_finish, new_finish, 1)

# GameScreen: thread callback upward.
game_old = 'export default function GameScreen() {\n  return (\n    <StoryGameFlow>'
game_new = 'type Props = {\n  onReturnToLibrary: () => void;\n};\n\nexport default function GameScreen({ onReturnToLibrary }: Props) {\n  return (\n    <StoryGameFlow onEndingExplore={onReturnToLibrary}>'
if game.count(game_old) != 1:
    stop("Could not find GameScreen start exactly once")
game = game.replace(game_old, game_new, 1)

# App: return to library and stop BGM.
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