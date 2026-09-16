import { useEffect, useRef, useState } from "react";
import loginClip from "./assets/Loggin_clip.MOV";
import pipaStory01 from "./assets/pipastory_01.png";
import pipaBgm from "./assets/Pipa_bgm.m4a";
import StoryLibrary from "./components/StoryLibrary";
import KeyShop from "./components/KeyShop";
import StoryIntro from "./components/StoryIntro";
import GameScreen from "./components/game/GameScreen";
import "./App.css";

type StoryId = "pipa" | "samurai" | "dream";
type Screen = "opening" | "library" | "shop" | "story" | "game"; // WBC_KEY_SHOP_V1

const WBC_BGM_ENABLED_KEY = "wbc-bgm-enabled";
const WBC_BGM_VOLUME_KEY = "wbc-bgm-volume";

function readBgmEnabled() { return localStorage.getItem(WBC_BGM_ENABLED_KEY) !== "0"; }
function readBgmVolume() {
  const raw = Number(localStorage.getItem(WBC_BGM_VOLUME_KEY));
  return Number.isFinite(raw) && raw >= 0 && raw <= 100 ? raw : 45;
}

// ===== WBC_AUDIO_DEFAULTS_V2 =====
// One-time recovery after Settings was introduced.
// BGM and SFX start ON again. After this migration, the user's
// own Settings choices are preserved normally.
function ensureAudioDefaultsV2() {
  if (localStorage.getItem("wbc-audio-defaults-v2") === "1") return;

  localStorage.setItem("wbc-bgm-enabled", "1");
  localStorage.setItem("wbc-sfx-enabled", "1");

  const bgmVolume = Number(localStorage.getItem("wbc-bgm-volume"));
  if (!Number.isFinite(bgmVolume) || bgmVolume <= 0 || bgmVolume > 100) {
    localStorage.setItem("wbc-bgm-volume", "45");
  }

  const sfxVolume = Number(localStorage.getItem("wbc-sfx-volume"));
  if (!Number.isFinite(sfxVolume) || sfxVolume <= 0 || sfxVolume > 100) {
    localStorage.setItem("wbc-sfx-volume", "53");
  }

  localStorage.setItem("wbc-audio-defaults-v2", "1");
}


export default function App() {
  ensureAudioDefaultsV2();

  const bgmRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    const applyAudioSettings = () => {
      const audio = bgmRef.current;
      if (!audio) return;
      audio.volume = readBgmVolume() / 100;
      if (readBgmEnabled()) {
        audio.play().catch((error) => console.warn("BGM play failed:", error));
      } else {
        audio.pause();
      }
    };
    window.addEventListener("wbc-audio-settings-changed", applyAudioSettings);
    return () => window.removeEventListener("wbc-audio-settings-changed", applyAudioSettings);
  }, []);

  const startPipaBgm = () => {
    if (!bgmRef.current) {
      bgmRef.current = new Audio(pipaBgm);
      bgmRef.current.loop = true;
    }

    bgmRef.current.volume = readBgmVolume() / 100;
    if (!readBgmEnabled()) {
      bgmRef.current.pause();
      return;
    }

    bgmRef.current.play().catch((error) => {
      console.warn("BGM play failed:", error);
    });
  };

  const [screen, setScreen] = useState<Screen>("opening");
  const [selectedStory, setSelectedStory] = useState<StoryId | null>(null);

  if (screen === "opening") {
    return (
      <div className="login-screen">
        <video
          className="login-video"
          src={loginClip}
          autoPlay
          muted
          playsInline
          onEnded={() => setScreen("library")}
        />
      </div>
    );
  }

  if (screen === "library") {
    return (
      <StoryLibrary
        onOpenShop={() => setScreen("shop")}
        onPick={(story) => {
          // WBC_KEY_ECONOMY_V2: unlocked future stories may now enter the story route.
          if (story === "pipa") {
            startPipaBgm();
          }
          setSelectedStory(story);
          setScreen("story");
        }}
      />
    );
  }

  if (screen === "shop") {
    return <KeyShop onBack={() => setScreen("library")} />;
  }

  if (screen === "game") {
    return (
      <GameScreen
        onReturnToLibrary={() => {
          if (bgmRef.current) {
            bgmRef.current.pause();
            bgmRef.current.currentTime = 0;
          }
          setSelectedStory(null);
          setScreen("library");
        }}
      />
    );
  }

  if (selectedStory === "pipa") {
    return (
      <StoryIntro
        image={pipaStory01}
        title="CHAPTER I · CHILD OF THE MARKET"
        lines={[
          "The war was over,",
          "but no one knew where the child had come from.",
          "",
          "Strangely, she was simply too lovable to turn away.",
          "",
          "The people shared what little they had,",
          "and before long, she became a child of the market.",
          "",
          "One day,",
          "a blind old man was being pushed around.",
          "",
          "Even as he fell,",
          "he would not let go of his old pipa.",
          "",
          "As though it were dearer than life itself.",
        ]}
        onContinue={() => {
          localStorage.setItem("wbc-story-last-viewed-chapter", "1");
          localStorage.setItem("wbc-story-next-chapter", "2");
          setScreen("game");
        }}
      />
    );
  }

  return (
    <main className="story-placeholder">
      <h1>{selectedStory}</h1>
      <p>Story intro will go here.</p>
    </main>
  );
}
