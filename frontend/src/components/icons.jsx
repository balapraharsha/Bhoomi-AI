/**
 * BhoomiAI — Custom Icon Set
 * --------------------------------
 * Hand-drawn-feeling, single-weight stroke icons grounded in the subject:
 * leaves, grain, mandi scales, rain, sun — not generic dashboard glyphs.
 * Each is a functional component so stroke color/size can be controlled
 * via props, while the silhouette stays consistent with the brand.
 */

const baseProps = (size, color) => ({
  width: size,
  height: size,
  viewBox: '0 0 32 32',
  fill: 'none',
  stroke: color,
  strokeWidth: 1.6,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
});

export function LeafHealthyIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M6 26C6 14 14 6 26 6C26 18 18 26 6 26Z" />
      <path d="M8 24C12 18 16 14 24 8" />
    </svg>
  );
}

export function LeafWarningIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M6 26C6 14 14 6 26 6C26 18 18 26 6 26Z" />
      <path d="M8 24C12 18 16 14 24 8" strokeDasharray="2 3" />
      <circle cx="20" cy="13" r="1.4" fill={color} stroke="none" />
      <circle cx="14" cy="19" r="1" fill={color} stroke="none" />
    </svg>
  );
}

export function MicIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <rect x="11" y="4" width="10" height="16" rx="5" />
      <path d="M6 15C6 20.5 10.5 25 16 25C21.5 25 26 20.5 26 15" />
      <path d="M16 25V29" />
      <path d="M11 29H21" />
    </svg>
  );
}

export function SunIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <circle cx="16" cy="16" r="6.5" />
      <path d="M16 3V7M16 25V29M3 16H7M25 16H29M6.5 6.5L9.3 9.3M22.7 22.7L25.5 25.5M25.5 6.5L22.7 9.3M9.3 22.7L6.5 25.5" />
    </svg>
  );
}

export function RainCloudIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M9 19C5.7 19 3 16.5 3 13.3C3 10.3 5.3 7.9 8.3 7.7C9.6 5 12.3 3.2 15.4 3.2C19.4 3.2 22.7 6.2 23.2 10.1C26 10.6 28 13 28 15.8C28 19 25.3 21.6 22 21.6H9V19Z" />
      <path d="M10 25L8 29M16 25L14 29M22 25L20 29" />
    </svg>
  );
}

export function RupeeUpIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M9 6H21M9 11H21M9 6C14 6 14 11 9 11M9 11H21L9 26" />
      <path d="M21 11L26 6M26 6H21M26 6V11" />
    </svg>
  );
}

export function RupeeDownIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M9 6H21M9 11H21M9 6C14 6 14 11 9 11M9 11H21L9 26" />
      <path d="M21 21L26 26M26 26H21M26 26V21" />
    </svg>
  );
}

export function SeedIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <ellipse cx="16" cy="18" rx="7" ry="10" transform="rotate(15 16 18)" />
      <path d="M16 8C16 5 18 3 21 3" />
      <path d="M11 16C13 16 15 17 16 19" />
    </svg>
  );
}

export function BookIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M16 8C13 5.5 8 5 5 5.5V25C8 24.5 13 25 16 27.5C19 25 24 24.5 27 25V5.5C24 5 19 5.5 16 8Z" />
      <path d="M16 8V27.5" />
    </svg>
  );
}

export function WaveformIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M4 16H8L11 8L15 24L19 11L22 19L25 16H28" />
    </svg>
  );
}

export function FieldPersonIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <circle cx="16" cy="9" r="4" />
      <path d="M6 27C6 21 10.5 18 16 18C21.5 18 26 21 26 27" />
      <path d="M9 18C9 14 12 12 16 12C20 12 23 14 23 18" strokeDasharray="0" opacity="0.5" />
    </svg>
  );
}

export function ScaleIcon({ size = 24, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M16 5V27" />
      <path d="M8 27H24" />
      <path d="M16 9L6 13M16 9L26 13" />
      <path d="M2 13H10L6 20Z" />
      <path d="M22 13H30L26 20Z" />
      <circle cx="6" cy="20" r="2.2" />
      <circle cx="26" cy="20" r="2.2" />
    </svg>
  );
}

export function ArrowRightIcon({ size = 20, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M6 16H26M19 9L26 16L19 23" />
    </svg>
  );
}

export function CheckIcon({ size = 20, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M6 17L12 23L26 8" />
    </svg>
  );
}

export function AlertIcon({ size = 20, color = 'currentColor' }) {
  return (
    <svg {...baseProps(size, color)}>
      <path d="M16 4L29 26H3L16 4Z" />
      <path d="M16 13V19" />
      <circle cx="16" cy="23" r="0.9" fill={color} stroke="none" />
    </svg>
  );
}
