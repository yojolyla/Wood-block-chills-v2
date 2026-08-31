import { useState } from "react";
import loginClip from "./assets/Loggin_clip.MOV";
import "./App.css";

export default function App() {
  const [finished, setFinished] = useState(false);

  if (!finished) {
    return (
      <div className="login-screen">
        <video
          className="login-video"
          src={loginClip}
          autoPlay
          muted
          playsInline
          onEnded={() => setFinished(true)}
        />
      </div>
    );
  }

  return (
    <main className="story-placeholder">
      <h1>Story Library</h1>
      <p>Choose your story</p>
    </main>
  );
}
