import type {TimeOfDay, Track} from '../types';

// Seeded random numbers so every render of a shot is identical.
export const rng = (seed: number) => {
  let s = seed * 9301 + 49297;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};

// Per-track look: how geometry is built and shaded.
export type TrackStyle = {
  name: string;
  flat: boolean; // flat (faceted) shading
  segments: number; // curve resolution for round shapes
  physical: boolean; // physically based materials with clearcoat
  shadowSize: number;
  fog: number; // exp2 fog density (haze)
  saturation: number; // multiplies palette saturation
  skin: string[];
  shirts: string[];
  legs: string[];
};

export const TRACKS: Record<Track, TrackStyle> = {
  // A: blocky avatars, bright plastic colours, crisp sun (original design, not any platform's assets).
  A: {
    name: 'Blocky avatar 3D', flat: false, segments: 8, physical: false, shadowSize: 1024, fog: 0.006, saturation: 1.15,
    skin: ['#f5c99b', '#e0a878', '#c68642', '#8d5524', '#ffd7b0', '#a86b3c'],
    shirts: ['#ff5a5f', '#3fa7ff', '#ffc93c', '#5ad17a', '#b46cff', '#ff8a3d', '#ffffff', '#2d3142'],
    legs: ['#2b59c3', '#2d3142', '#3a7d44', '#6b4f3a', '#1f1f1f'],
  },
  // B: low-poly, faceted, pastel.
  B: {
    name: 'Low-poly 3D', flat: true, segments: 6, physical: false, shadowSize: 1024, fog: 0.012, saturation: 0.9,
    skin: ['#f2c9a5', '#d9a47c', '#b97a50', '#8a5a3b', '#f7dcc4'],
    shirts: ['#ef8a7a', '#7fb8e6', '#f4d06f', '#8fd19e', '#c3a6e8', '#f6b17a'],
    legs: ['#5b6c8f', '#6d5a4b', '#4f7a63', '#7a6f9b'],
  },
  // C: higher-res: smooth shapes, soft shadows, physical materials, haze.
  C: {
    name: 'Higher-res 3D', flat: false, segments: 32, physical: true, shadowSize: 2048, fog: 0.018, saturation: 1.0,
    skin: ['#f1c7a4', '#d6a07a', '#b5784f', '#8b5a3c', '#f6d8c2', '#6e4630'],
    shirts: ['#e4572e', '#29335c', '#f3a712', '#669bbc', '#a8c686', '#ede7d9', '#c97b84'],
    legs: ['#2b2d42', '#3d405b', '#5f4b3a', '#264653'],
  },
};

// Sky and light per time of day (golden hour is the anchor look).
export const LIGHT: Record<TimeOfDay, {skyTop: string; skyBottom: string; sun: string; sunIntensity: number; sunPos: [number, number, number]; ambient: number; hemiGround: string; water: string}> = {
  golden: {skyTop: '#5f9cff', skyBottom: '#ffc98a', sun: '#ffd9a0', sunIntensity: 4.2, sunPos: [-14, 14, 6], ambient: 1.25, hemiGround: '#8a6a3a', water: '#3b9bd8'},
  day: {skyTop: '#4fa3ff', skyBottom: '#d6f0ff', sun: '#fff6e5', sunIntensity: 4.0, sunPos: [10, 22, 12], ambient: 1.3, hemiGround: '#6b8f4a', water: '#2f8fd6'},
  dawn: {skyTop: '#7f8fd6', skyBottom: '#ffb8a1', sun: '#ffc1a6', sunIntensity: 3.2, sunPos: [16, 8, 6], ambient: 1.1, hemiGround: '#6a5a6a', water: '#5f86c9'},
  dusk: {skyTop: '#3a3f8f', skyBottom: '#ff9d7a', sun: '#ffab7b', sunIntensity: 3.0, sunPos: [-16, 7, 6], ambient: 1.0, hemiGround: '#4a3a4f', water: '#3d5fa8'},
  night: {skyTop: '#0c1233', skyBottom: '#2b2f66', sun: '#b8c6ff', sunIntensity: 1.6, sunPos: [8, 14, 6], ambient: 0.8, hemiGround: '#1c1f3a', water: '#1c2f5e'},
};
