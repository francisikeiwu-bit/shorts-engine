export const PALETTES = {
  evening: {sky: '#2b3a67', wall: '#3d4f7c', floor: '#28304f', accent: '#ffb347', ink: '#141826', paper: '#f6efe4'},
  night: {sky: '#141a33', wall: '#232c4f', floor: '#171c33', accent: '#7ad3ff', ink: '#0b0e1a', paper: '#eef2ff'},
  day: {sky: '#bfe3f2', wall: '#f3dcc0', floor: '#d9b48f', accent: '#ff6f59', ink: '#22223b', paper: '#fffaf2'},
  sepia: {sky: '#e8cfa4', wall: '#d9b98a', floor: '#b89466', accent: '#a0522d', ink: '#4a3521', paper: '#f7ead2'},
  alarm: {sky: '#5c1a1b', wall: '#7a2526', floor: '#3d1011', accent: '#ff4d4d', ink: '#1a0606', paper: '#ffe9e9'},
} as const;
export type PaletteName = keyof typeof PALETTES;
export const FONT = '"Inter", "Helvetica Neue", Arial, sans-serif';
export const HAND = '"Comic Neue", "Marker Felt", "Comic Sans MS", cursive';
