// REALITY, REWRITTEN script and render types (mirror of the Python engine's script.json).
export type Line = {speaker: string; text: string};
export type CrowdBehaviour = 'idle' | 'walk' | 'dance' | 'freeze' | 'turn' | 'scatter' | 'cheer' | 'silent' | 'apart';
export type HeroAction = 'idle' | 'walk' | 'talk' | 'point' | 'cover_mouth' | 'shrug' | 'look_camera' | 'sit' | 'read';
export type Env = 'coast' | 'promenade' | 'town' | 'room' | 'stage' | 'classroom' | 'void';
export type TimeOfDay = 'golden' | 'day' | 'dawn' | 'dusk' | 'night';
export type CameraMove = 'wide' | 'push_in' | 'pull_out' | 'orbit' | 'low' | 'top_down' | 'close';
export type Fx = 'ping' | 'ping_many' | 'ping_few' | 'memory_glow' | 'sun_rise';
export type Shot = {
  env: Env;
  time?: TimeOfDay;
  camera?: CameraMove;
  crowd?: {count: number; behaviour?: CrowdBehaviour};
  hero?: {action?: HeroAction; ping?: boolean};
  fx?: Fx[];
  overlay?: {kind: 'stamp' | 'title' | 'diagram' | 'question' | 'logo'; text: string};
  notes?: string;
};
export type Beat = {t: [number, number]; section: string; vo: string; shot: Shot; stamp?: string; tier?: string; claims?: string[]; lines: Line[]};
export type Script = {id: string; titles: string[]; cover_text: string; pillar: string; series: string; beats: Beat[]};

export type Word = {word: string; start: number; end: number; lineId?: string};
export type TimedLine = {speaker: string; text: string; start: number; duration: number; words?: Word[]};
export type TimedBeat = {index: number; start: number; end: number; lines: TimedLine[]};
export type Timeline = {duration: number; beats: TimedBeat[]};

export type Track = 'A' | 'B' | 'C';
export type RealityProps = {script: Script; timeline?: Timeline | null; audioSrc?: string | null; track: Track};
