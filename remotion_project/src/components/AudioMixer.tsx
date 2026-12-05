import {useMemo} from 'react';
import {Audio, Sequence, staticFile} from 'remotion';

import type {ProductionBundle} from '../types/production';

interface SpeechInterval {
  start: number;
  end: number;
}

interface AudioMixerProps {
  bundle: ProductionBundle;
}

const buildSpeechIntervals = (
  bundle: ProductionBundle,
): SpeechInterval[] => {
  const raw: SpeechInterval[] = [];
  for (const scene of bundle.scenes) {
    for (const word of scene.words) {
      const start = scene.start_frame + word.start_frame;
      const end = scene.start_frame + Math.max(word.end_frame, word.start_frame + 1);
      raw.push({start, end});
    }
  }
  raw.sort((left, right) => left.start - right.start);

  const merged: SpeechInterval[] = [];
  for (const interval of raw) {
    const previous = merged[merged.length - 1];
    if (previous && interval.start <= previous.end + 8) {
      previous.end = Math.max(previous.end, interval.end);
    } else {
      merged.push({...interval});
    }
  }
  return merged;
};

export const AudioMixer = ({bundle}: AudioMixerProps) => {
  const intervals = useMemo(() => buildSpeechIntervals(bundle), [bundle]);
  const fade = Math.max(1, bundle.audio.duck_fade_frames);

  const bgmVolume = useMemo(
    () => (frame: number): number => {
      const normal = bundle.audio.bgm_volume;
      const ducked = bundle.audio.bgm_ducked_volume;

      for (const interval of intervals) {
        if (frame >= interval.start - fade && frame <= interval.start) {
          return normal + (ducked - normal) * ((frame - interval.start + fade) / fade);
        }
        if (frame >= interval.start && frame <= interval.end) {
          return ducked;
        }
        if (frame > interval.end && frame <= interval.end + fade) {
          return ducked + (normal - ducked) * ((frame - interval.end) / fade);
        }
      }
      return normal;
    },
    [
      bundle.audio.bgm_ducked_volume,
      bundle.audio.bgm_volume,
      fade,
      intervals,
    ],
  );

  return (
    <>
      <Audio
        src={staticFile(bundle.audio.voiceover_src)}
        volume={bundle.audio.voiceover_volume}
      />
      <Audio
        src={staticFile(bundle.audio.bgm_src)}
        loop
        volume={bgmVolume}
      />
      {bundle.scenes.flatMap((scene) =>
        scene.sfx.map((cue, cueIndex) => (
          <Sequence
            key={`${scene.id}-sfx-${cueIndex}`}
            from={Math.max(0, scene.start_frame + cue.frame)}
            durationInFrames={72}
            layout="none"
          >
            <Audio
              src={staticFile(`sfx/${cue.name}.wav`)}
              volume={cue.volume}
            />
          </Sequence>
        )),
      )}
    </>
  );
};
