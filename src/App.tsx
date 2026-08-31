import { useState } from "react";
import loginClip from "./assets/Loggin_clip.MOV";
import pipaStory01 from "./assets/pipastory_01.png";
import StoryLibrary from "./components/StoryLibrary";
import "./App.css";

type StoryId = "pipa" | "samurai" | "dream";
type Screen = "opening" | "library" | "story";

export default function App() {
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
        onPick={(story) => {
          setSelectedStory(story);
          setScreen("story");
        }}
      />
    );
  }

  if (selectedStory === "pipa") {
    return (
      <div
        style={{
          position: "fixed",
          inset: 0,
          background: "#000",
          display: "grid",
          placeItems: "center",
          overflow: "hidden",
        }}
      >
        <img
          src={pipaStory01}
          alt="The Girl with the Pipa"
          style={{
            width: "100%",
            height: "100%",
            objectFit: "contain",
            display: "block",
          }}
        />
      </div>
    );
  }

  return (
    <main className="story-placeholder">
      <h1>{selectedStory}</h1>
      <p>Story intro will go here.</p>
    </main>
  );
}
