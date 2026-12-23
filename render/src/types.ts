export type Line = {speaker: string; text: string};
export type Beat = {
  t: [number, number];
  part: string;
  beat_type: string;
  visual: string;
  lines: Line[];
  caption?: string;
  sfx?: string;
};
export type CastMember = {id: string; name?: string; voice: string; look?: string};
export type Script = {id: string; cast: CastMember[]; beats: Beat[]; signature_hook: {prop: string; stage_text: string; beat: number}};

export type Word = {word: string; start: number; end: number; lineId?: string};
export type TimedLine = {speaker: string; text: string; start: number; duration: number; words?: Word[]};
export type TimedBeat = {index: number; start: number; end: number; lines: TimedLine[]};
export type Timeline = {duration: number; beats: TimedBeat[]};

export type Expression = 'neutral' | 'worried' | 'smug' | 'shocked' | 'happy' | 'deadpan' | 'sad' | 'annoyed';
export type Action = 'idle' | 'freeze' | 'type' | 'sip' | 'slump' | 'nod' | 'look_camera' | 'shrug' | 'vibrate' | 'cringe';

export type ShotCharacter = {
  id: string;
  x: number; // 0..1 across the frame
  scale?: number;
  expression?: Expression;
  action?: Action;
  holding?: 'phone' | 'mug' | 'card' | 'map' | null;
  young?: boolean;
  flip?: boolean;
};
export type ShotText = {text: string; style: 'title' | 'stamp' | 'label' | 'big' | 'small' | 'notify'; app?: string; pos?: 'top' | 'center' | 'bottom' | 'upper' | 'lower'; at?: number; color?: string};
export type Bubble = {from: 'left' | 'right'; name?: string; text: string; at?: number; typing?: boolean; voice?: string; clip?: boolean; react?: string; reactAt?: number};
export type Panel = {title: string; text: string; tone?: 'calm' | 'alarm' | 'warm' | 'cool'; character?: ShotCharacter};
export type ShotProp = {id: string; text?: string; x: number; y: number; scale?: number; variant?: number};
export type Shot = {
  layout?: 'full' | 'split' | 'phone' | 'question';
  question?: {text: string; left?: string; right?: string};
  bg?: 'kitchen' | 'living' | 'office' | 'bedroom' | 'restaurant' | 'memory' | 'plain' | 'mind';
  palette?: 'evening' | 'day' | 'sepia' | 'alarm' | 'night';
  camera?: 'static' | 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'shake' | 'zoom_in_fast';
  characters?: ShotCharacter[];
  bubbles?: Bubble[];
  phoneTitle?: string;
  panels?: Panel[];
  texts?: ShotText[];
  props?: ShotProp[];
  overlay?: 'courtroom' | 'courtroom_point' | 'pasta_splat' | 'clock_spin' | 'rewind' | 'confetti' | 'walls_close' | 'ledger' | 'exit_sign' | null;
};
export type Shots = {beats: Shot[]};

export type Look = {skin: string; hair: string; hairStyle: 'short' | 'curly' | 'long' | 'braids' | 'beanie' | 'bun' | 'bob'; top: string; accent?: string; glasses?: boolean; earrings?: boolean};
export type ShortProps = {script: Script; shots: Shots; timeline?: Timeline | null; looks: Record<string, Look>; audioSrc?: string | null; bgImages?: Record<string, string>};
