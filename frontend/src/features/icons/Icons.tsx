// Shared stroke icons (24x24 viewBox, lifted from the handoff designs). Decorative: aria-hidden.
import type { ReactNode } from "react";

interface IconProps {
  size?: number;
  strokeWidth?: number;
}

const createIcon = (children: ReactNode, dashed = false) => {
  const Icon = ({ size = 20, strokeWidth = 2 }: IconProps) => (
    <svg
      aria-hidden="true"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeDasharray={dashed ? "3 3" : undefined}
    >
      {children}
    </svg>
  );

  return Icon;
};

export const PenIcon = createIcon(<path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z" />);
export const HighlighterIcon = createIcon(
  <path d="M9 11l-6 6v3h9l3-3M22 12l-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4" />,
);
export const EraserIcon = createIcon(
  <path d="M7 21h10M5.5 13.5l7-7a2 2 0 0 1 2.8 0l3.2 3.2a2 2 0 0 1 0 2.8L12 19H8.5l-3-3a2 2 0 0 1 0-2.5z" />,
);
export const LassoIcon = createIcon(
  <>
    <ellipse cx="12" cy="10" rx="8" ry="6" />
    <path d="M8 15c-1 2 0 5 3 6" />
  </>,
  true,
);
export const UndoIcon = createIcon(<path d="M9 14L4 9l5-5M4 9h11a5 5 0 0 1 0 10h-3" />);
export const RedoIcon = createIcon(<path d="M15 14l5-5-5-5M20 9H9a5 5 0 0 0 0 10h3" />);
export const CheckIcon = createIcon(<path d="M5 12l5 5L20 7" />);
export const ChevronDownIcon = createIcon(<path d="M6 9l6 6 6-6" />);
export const ChevronUpIcon = createIcon(<path d="M6 15l6-6 6 6" />);
export const ChevronLeftIcon = createIcon(<path d="M15 6l-6 6 6 6" />);
export const ChevronRightIcon = createIcon(<path d="M9 6l6 6-6 6" />);
export const PlusIcon = createIcon(<path d="M12 5v14M5 12h14" />);
export const TrashIcon = createIcon(
  <path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" />,
);
export const BulbIcon = createIcon(
  <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z" />,
);
export const MicIcon = createIcon(
  <>
    <rect x="9" y="2" width="6" height="12" rx="3" />
    <path d="M5 11a7 7 0 0 0 14 0M12 18v4" />
  </>,
);
export const ArrowRightIcon = createIcon(<path d="M5 12h14M13 6l6 6-6 6" />);
export const SunIcon = createIcon(
  <>
    <circle cx="12" cy="12" r="4" />
    <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
  </>,
);
export const MoonIcon = createIcon(<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />);
