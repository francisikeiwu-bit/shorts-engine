// REALITY, REWRITTEN script and render types (mirror of the Python engine's script.json).
export type Line = {speaker: string; text: string; lie?: boolean; think?: boolean};
export type CrowdBehaviour = 'idle' | 'walk' | 'dance' | 'freeze' | 'turn' | 'scatter' | 'cheer' | 'silent' | 'apart';
export type HeroAction = 'idle' | 'walk' | 'talk' | 'point' | 'cover_mouth' | 'shrug' | 'look_camera' | 'sit' | 'read' | 'phone' | 'wave' | 'cheer' | 'arms_crossed' | 'facepalm'
  | 'slump' | 'think' | 'sit_sad' | 'sit_cross' | 'sit_cover' | 'sit_shock' | 'sit_cheer';
export type Face = 'neutral' | 'smile' | 'happy' | 'shock' | 'worried' | 'smug' | 'angry' | 'crying';
export type Env = 'coast' | 'promenade' | 'town' | 'room' | 'stage' | 'classroom' | 'office' | 'dining' | 'void';
export type TimeOfDay = 'golden' | 'day' | 'dawn' | 'dusk' | 'night';
export type CameraMove = 'wide' | 'push_in' | 'pull_out' | 'orbit' | 'low' | 'top_down' | 'close';
export type Fx = 'ping' | 'ping_many' | 'ping_few' | 'memory_glow' | 'sun_rise' | 'confetti';
export type Shot = {
  env: Env;
  time?: TimeOfDay;
  camera?: CameraMove;
  crowd?: {count: number; behaviour?: CrowdBehaviour};
  hero?: {action?: HeroAction; ping?: boolean};
  cast?: string[]; // extra named characters on screen (cast ids)
  focus?: string; // who the camera frames (default: the hero, else the first speaker)
  faces?: Record<string, Face>; // expression per on-screen id, or 'crowd' for the extras (a ping still shocks)
  acts?: Record<string, HeroAction>; // action per named cast member (the hero uses hero.action)
  fx?: Fx[];
  overlay?: {kind: 'stamp' | 'title' | 'diagram' | 'question' | 'logo'; text: string; sub?: string}; // sub: the stamp's small line
  ages?: Record<string, Age>; // how old a named character is in this shot (kid, teen; adult by default)
  seats?: (string | null)[]; // dining: who sits where, seat by seat (default: the family's usual places)
  props?: Prop[]; // set dressing for the shot, e.g. 'xmas' (tree, lights, presents)
  standing?: string[]; // dining: cast ids standing over the table (behind the back-left chair), e.g. the agent
  // a number floating over heads (days left): a fixed number, 'zero' (red), 'drop' (ticks down to 0 over the shot),
  // 'rise' (0 flickers up to a big number), 'random' (each person their own); key 'crowd' = every extra
  counts?: Record<string, number | 'zero' | 'drop' | 'rise' | 'random'>;
  noses?: Record<string, number>; // lie_effect nose: a nose already grown when the shot starts (metres), e.g. after a cut
  notes?: string;
};
export type Age = 'kid' | 'teen' | 'adult';
export type Prop = 'xmas';
export type Beat = {t: [number, number]; section: string; vo: string; shot: Shot; stamp?: string; tier?: string; claims?: string[]; lines: Line[]};
export type Gear = 'agent'; // worn over a cast model: 'agent' = a dark peaked cap and black glasses
export type CastMember = {id: string; voice: string; model?: number; gear?: Gear};
export type Script = {id: string; titles: string[]; cover_text: string; pillar: string; series: string; beats: Beat[]; cast?: CastMember[]; lie_effect?: LieEffect};
export type LieEffect = 'ping' | 'nose'; // what a lie does on screen: rings over the head, or the liar's nose grows

export type Word = {word: string; start: number; end: number; lineId?: string};
export type TimedLine = {speaker: string; text: string; start: number; duration: number; words?: Word[]; lie?: boolean; think?: boolean};
export type TimedBeat = {index: number; start: number; end: number; lines: TimedLine[]};
export type Timeline = {duration: number; beats: TimedBeat[]};

export type Track = 'A' | 'B' | 'C';
// Per-beat events in seconds from the beat start: who pings (engine/pings.py) and who speaks on screen.
export type PingEv = {at: number; who: string};
export type TalkEv = {who: string; start: number; end: number; text: string; lie?: boolean; think?: boolean};
export type BeatEvents = {pings: PingEv[]; talk: TalkEv[]};
export type RealityProps = {script: Script; timeline?: Timeline | null; audioSrc?: string | null; track: Track; events?: BeatEvents[] | null};
