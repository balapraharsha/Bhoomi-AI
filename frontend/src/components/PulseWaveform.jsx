import { useEffect, useRef, useState } from 'react';

// This is the "pulse line" - main visual signature of the app
// It looks like a soil horizon line when idle, and turns into a
// reacting waveform when the farmer is talking or AI is speaking.
// state can be: "idle" | "listening" | "thinking" | "speaking"
export default function PulseWaveform({ state = 'idle' }) {
  const [bars, setBars] = useState(Array(28).fill(6));
  const intervalRef = useRef(null);

  useEffect(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }

    if (state === 'listening') {
      intervalRef.current = setInterval(() => {
        setBars((prev) =>
          prev.map(() => 6 + Math.random() * 38)
        );
      }, 110);
    } else if (state === 'speaking') {
      // slightly smoother / more rhythmic than listening, feels like a voice
      let tick = 0;
      intervalRef.current = setInterval(() => {
        tick += 1;
        setBars((prev) =>
          prev.map((_, i) => {
            const wave = Math.sin(tick / 2 + i / 1.6) * 16;
            return 18 + Math.abs(wave) + Math.random() * 6;
          })
        );
      }, 90);
    } else if (state === 'thinking') {
      // gentle pulse, low amplitude, like breathing
      let tick = 0;
      intervalRef.current = setInterval(() => {
        tick += 1;
        setBars((prev) =>
          prev.map((_, i) => {
            const wave = Math.sin(tick / 6 + i / 4) * 6;
            return 10 + Math.abs(wave);
          })
        );
      }, 120);
    } else {
      // idle - flat soil horizon line, barely moving
      setBars(Array(28).fill(6));
    }

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [state]);

  const barColor =
    state === 'listening'
      ? 'var(--turmeric-500)'
      : state === 'speaking'
      ? 'var(--mustard-400)'
      : state === 'thinking'
      ? 'var(--clay-400)'
      : 'var(--clay-200)';

  return (
    <div className="pulse-waveform" aria-hidden="true">
      {bars.map((h, i) => (
        <span
          key={i}
          className="pulse-bar"
          style={{
            height: `${h}px`,
            background: barColor,
          }}
        />
      ))}
    </div>
  );
}
