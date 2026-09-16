from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path("/workspaces/Wood-block-chills-v2")
DATA = ROOT / "src/components/story/storyData.ts"
INTRO = ROOT / "src/components/StoryIntro.tsx"
ILLUSTRATION = ROOT / "src/components/story/StoryIllustrationScreen.tsx"
CSS = ROOT / "src/App.css"
OPTION07 = ROOT / "src/assets/story/storyoption_07.png"
CH10 = ROOT / "src/assets/story/pipastory_10.png"

def stop(msg):
    raise SystemExit("STOP - " + msg + "\nNo file was changed.")

for p in (DATA, INTRO, ILLUSTRATION, CSS, OPTION07, CH10):
    if not p.exists():
        stop("missing required file: " + str(p.relative_to(ROOT)))

data = DATA.read_text(encoding="utf-8")
intro = INTRO.read_text(encoding="utf-8")
illustration = ILLUSTRATION.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")

required_data = [
    'import pipaChapter9Image from "../../assets/story/pipastory_09.png";',
    'title: "CHAPTER IX · THE DREAM"',
    'export const FIRST_POST_CLEAR_CHAPTER = 2;',
]
for token in required_data:
    if token not in data:
        stop("storyData.ts is not in the confirmed Chapter IX state: " + token)

if "pipaChapter10Image" in data or "id: 10," in data:
    stop("Chapter X already appears to be installed")

required_intro = [
    "type Props = {",
    "image: string;",
    "title: string;",
    "lines: string[];",
    "onContinue: () => void;",
    'export default function StoryIntro({ image, title, lines, onContinue }: Props) {',
    '<div className="story-intro-text">',
]
for token in required_intro:
    if token not in intro:
        stop("StoryIntro.tsx differs from the confirmed state: " + token)

required_illustration = [
    'import StoryIntro from "../StoryIntro";',
    'import type { StoryChapter } from "./storyData";',
    'export default function StoryIllustrationScreen({ chapter, onContinue }: Props) {',
]
for token in required_illustration:
    if token not in illustration:
        stop("StoryIllustrationScreen.tsx differs from the confirmed state: " + token)

if "story-intro-text--top-right" in css or "story-intro-text--old-man-quote" in css:
    stop("special Chapter X story layout CSS already appears to be installed")

data_new = data
import_anchor = 'import pipaChapter9Image from "../../assets/story/pipastory_09.png";'
if data_new.count(import_anchor) != 1:
    stop("Chapter IX import anchor was not found exactly once")
data_new = data_new.replace(import_anchor, import_anchor + '\nimport pipaChapter10Image from "../../assets/story/pipastory_10.png";\nimport pipaChapter10ChoiceImage from "../../assets/story/storyoption_07.png";', 1)

type_anchor = '  choiceZones?: {\n    left: string;\n    top: string;\n    width: string;\n    height: string;\n  }[];\n};'
if data_new.count(type_anchor) != 1:
    stop("StoryChapter type anchor was not found exactly once")
type_replacement = '  choiceZones?: {\n    left: string;\n    top: string;\n    width: string;\n    height: string;\n  }[];\n  textLayout?: "default" | "top-right";\n  postlude?: {\n    title?: string;\n    lines: string[];\n    textLayout?: "old-man-quote";\n  };\n};'
data_new = data_new.replace(type_anchor, type_replacement, 1)

closing_anchor = "\n};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;"
if data_new.count(closing_anchor) != 1:
    stop("STORY_CHAPTERS closing anchor was not found exactly once")
chapter10 = '  10: {\n    id: 10,\n    image: pipaChapter10Image,\n    title: "CHAPTER X · THE VANISHED",\n    lines: [\n      "In the old records,",\n      "",\n      "several names had been erased.",\n      "",\n      "A king slain in the rebellion.",\n      "",\n      "A heavily pregnant queen,",\n      "",\n      "killed while fleeing for her life.",\n      "",\n      "The loyal retainers",\n      "",\n      "who fought desperately to protect them.",\n      "",\n      "And among them,",\n      "",\n      "a court musician who remained at the king and queen’s side until the very end—",\n      "",\n      "and then vanished.",\n      "",\n      "And then……",\n      "",\n      "the child in the queen’s womb,",\n      "",\n      "whose fate was never known.",\n    ],\n    choiceImage: pipaChapter10ChoiceImage,\n    choices: [\n      { id: "follow-the-woman", label: "Follow the Woman", nextChapter: 10 },\n      { id: "follow-the-pipa", label: "Follow the Pipa", nextChapter: 10 },\n      { id: "wake-in-fear", label: "Wake in Fear", nextChapter: 10 },\n    ],\n    choiceZones: [\n      { left: "2.9%", top: "42.4%", width: "94.5%", height: "15.2%" },\n      { left: "2.9%", top: "58.3%", width: "94.5%", height: "17.6%" },\n      { left: "2.9%", top: "76.6%", width: "94.5%", height: "17.9%" },\n    ],\n    textLayout: "top-right",\n    postlude: {\n      lines: [\n        "“I truly hope",\n        "",\n        "that you are the one this pipa belongs to.”",\n      ],\n      textLayout: "old-man-quote",\n    },\n  },\n'
data_new = data_new.replace(closing_anchor, "\n" + chapter10 + "};\n\nexport const FIRST_POST_CLEAR_CHAPTER = 2;", 1)

intro_new = intro
props_anchor = '  lines: string[];\n  onContinue: () => void;\n};'
if intro_new.count(props_anchor) != 1:
    stop("StoryIntro Props anchor was not found exactly once")
intro_new = intro_new.replace(props_anchor, '  lines: string[];\n  onContinue: () => void;\n  textLayout?: "default" | "top-right" | "old-man-quote";\n};', 1)

fn_anchor = 'export default function StoryIntro({ image, title, lines, onContinue }: Props) {'
if intro_new.count(fn_anchor) != 1:
    stop("StoryIntro function signature anchor was not found exactly once")
intro_new = intro_new.replace(fn_anchor, 'export default function StoryIntro({ image, title, lines, onContinue, textLayout = "default" }: Props) {', 1)

text_anchor = '<div className="story-intro-text">'
if intro_new.count(text_anchor) != 1:
    stop("StoryIntro text wrapper anchor was not found exactly once")
intro_new = intro_new.replace(text_anchor, '<div className={`story-intro-text story-intro-text--${textLayout}`}>', 1)

title_anchor = '          <div className={`story-intro-title${showTitle ? " story-intro-title-visible" : ""}`}>\n            {title}\n          </div>'
if intro_new.count(title_anchor) != 1:
    stop("StoryIntro title block anchor was not found exactly once")
intro_new = intro_new.replace(title_anchor, '          {title && (\n            <div className={`story-intro-title${showTitle ? " story-intro-title-visible" : ""}`}>\n              {title}\n            </div>\n          )}', 1)

illustration_new = 'import { useEffect, useState } from "react";\nimport StoryIntro from "../StoryIntro";\nimport type { StoryChapter } from "./storyData";\n\ntype Props = {\n  chapter: StoryChapter;\n  onContinue: () => void;\n};\n\nexport default function StoryIllustrationScreen({ chapter, onContinue }: Props) {\n  const [showPostlude, setShowPostlude] = useState(false);\n\n  useEffect(() => {\n    setShowPostlude(false);\n  }, [chapter.id]);\n\n  const lines = chapter.epilogue\n    ? [...chapter.lines, "", chapter.epilogue]\n    : chapter.lines;\n\n  if (showPostlude && chapter.postlude) {\n    return (\n      <StoryIntro\n        image={chapter.image}\n        title={chapter.postlude.title ?? ""}\n        lines={chapter.postlude.lines}\n        textLayout={chapter.postlude.textLayout ?? "old-man-quote"}\n        onContinue={onContinue}\n      />\n    );\n  }\n\n  return (\n    <StoryIntro\n      image={chapter.image}\n      title={chapter.title}\n      lines={lines}\n      textLayout={chapter.textLayout ?? "default"}\n      onContinue={() => {\n        if (chapter.postlude) {\n          setShowPostlude(true);\n          return;\n        }\n        onContinue();\n      }}\n    />\n  );\n}\n'
css_new = css.rstrip() + '\n\n' + '/* ===== CHAPTER X SPECIAL STORY LAYOUT START ===== */\n.story-intro-text--top-right {\n  top: 8% !important;\n  bottom: auto !important;\n  left: 51% !important;\n  right: 5.5% !important;\n  text-align: left !important;\n}\n\n.story-intro-text--top-right .story-intro-title {\n  font-size: 22px !important;\n  line-height: 1.25 !important;\n  margin-bottom: 18px !important;\n}\n\n.story-intro-text--top-right .story-intro-line {\n  font-size: 18px !important;\n  line-height: 1.34 !important;\n  min-height: 1.34em !important;\n  margin: 0 !important;\n}\n\n.story-intro-text--old-man-quote {\n  top: 50% !important;\n  bottom: auto !important;\n  left: 12% !important;\n  right: 12% !important;\n  transform: translateY(-50%) !important;\n  text-align: center !important;\n}\n\n.story-intro-text--old-man-quote .story-intro-line {\n  font-size: 34px !important;\n  line-height: 1.5 !important;\n  min-height: 1.5em !important;\n  margin: 2px 0 !important;\n  letter-spacing: 0.025em !important;\n  text-shadow:\n    0 3px 7px rgba(0,0,0,.98),\n    0 0 14px rgba(0,0,0,.76) !important;\n}\n/* ===== CHAPTER X SPECIAL STORY LAYOUT END ===== */' + '\n'

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_root = ROOT / f"WBC_CH10_SPECIAL_LAYOUT_BACKUP_{stamp}"
targets = {DATA: data_new, INTRO: intro_new, ILLUSTRATION: illustration_new, CSS: css_new}
for p in targets:
    bp = backup_root / p.relative_to(ROOT)
    bp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, bp)

try:
    for p, content in targets.items():
        p.write_text(content, encoding="utf-8")
    checks = {
        DATA: [
            'import pipaChapter10Image from "../../assets/story/pipastory_10.png";',
            'import pipaChapter10ChoiceImage from "../../assets/story/storyoption_07.png";',
            '"CHAPTER X · THE VANISHED"',
            'choiceImage: pipaChapter10ChoiceImage',
            'textLayout: "top-right"',
            'textLayout: "old-man-quote"',
            '"that you are the one this pipa belongs to.”"',
        ],
        INTRO: [
            'textLayout?: "default" | "top-right" | "old-man-quote";',
            'textLayout = "default"',
            'story-intro-text--${textLayout}',
            '{title && (',
        ],
        ILLUSTRATION: [
            'const [showPostlude, setShowPostlude] = useState(false);',
            'if (showPostlude && chapter.postlude)',
            'setShowPostlude(true);',
        ],
        CSS: [
            '.story-intro-text--top-right',
            '.story-intro-text--old-man-quote',
            'font-size: 34px !important;',
        ],
    }
    for p, tokens in checks.items():
        written = p.read_text(encoding="utf-8")
        for token in tokens:
            if token not in written:
                raise RuntimeError(f"verification failed in {p.name}: {token}")
except Exception as e:
    for p in targets:
        bp = backup_root / p.relative_to(ROOT)
        if bp.exists():
            shutil.copy2(bp, p)
    raise SystemExit("FAILED - all modified files restored: " + str(e))

print("OK - Chapter X + option07 + special story layout installed")
print("FLOW: Chapter IX -> game -> option07 -> Chapter X -> old man solo line -> game")
print("Chapter X text: upper-right")
print("Old man solo line: centered, larger font")
print("Older chapters remain unchanged")
print("ROLLBACK:", backup_root)