import type { StoryChoice } from "./storyData";

export type StoryChoiceZone = {
  left: string;
  top: string;
  width: string;
  height: string;
};

type Props = {
  image: string;
  choices: StoryChoice[];
  zones?: StoryChoiceZone[];
  onChoose: (choice: StoryChoice) => void;
};

const HIT_ZONES = [
  { left: "13.4%", top: "25.1%", width: "73.3%", height: "16.9%" },
  { left: "13.4%", top: "43.1%", width: "73.3%", height: "16.2%" },
  { left: "13.4%", top: "60.3%", width: "73.3%", height: "16.9%" },
];

export default function StoryChoiceScreen({ image, choices, zones = HIT_ZONES, onChoose }: Props) {
  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 10002,
        background: "#000",
        display: "grid",
        placeItems: "center",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "relative",
          width: "min(100vw, 66.6667vh)",
          height: "min(150vw, 100vh)",
          aspectRatio: "2 / 3",
        }}
      >
        <img
          src={image}
          alt="Choose Your Path"
          draggable={false}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "contain",
            userSelect: "none",
          }}
        />

        {choices.slice(0, 3).map((choice, index) => zones[index] && (
          <button
            key={choice.id}
            type="button"
            aria-label={choice.label}
            onClick={() => onChoose(choice)}
            style={{
              position: "absolute",
              ...zones[index],
              border: "1px solid transparent",
              borderRadius: "24px",
              background: "transparent",
              cursor: "pointer",
              transition:
                "transform 140ms ease, background 140ms ease, box-shadow 140ms ease, border-color 140ms ease",
            }}
            onPointerDown={(e) => {
              e.currentTarget.style.transform = "scale(.985)";
              e.currentTarget.style.background = "rgba(255,222,170,.16)";
              e.currentTarget.style.boxShadow = "0 0 28px rgba(255,210,145,.24)";
              e.currentTarget.style.borderColor = "rgba(255,222,180,.30)";
            }}
            onPointerUp={(e) => {
              e.currentTarget.style.transform = "scale(1)";
              e.currentTarget.style.background = "transparent";
              e.currentTarget.style.boxShadow = "none";
              e.currentTarget.style.borderColor = "transparent";
            }}
            onPointerLeave={(e) => {
              e.currentTarget.style.transform = "scale(1)";
              e.currentTarget.style.background = "transparent";
              e.currentTarget.style.boxShadow = "none";
              e.currentTarget.style.borderColor = "transparent";
            }}
          />
        ))}
      </div>
    </div>
  );
}
