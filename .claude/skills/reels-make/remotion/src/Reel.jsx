import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont } from '@remotion/google-fonts/NotoSansKR';

const { fontFamily } = loadFont('normal', { weights: ['700', '900'] });

// 릴스 화면에서 가려지는 곳(위 ~10%, 아래 ~20%, 오른쪽 단추 줄)을 피해 글자를 둔다
const POS = { top: { top: 260 }, center: { top: 820 }, bottom: { top: 1240 }, under: { top: 1010 } };   // under = center 글 아래 작은 글

const Caption = ({ text, pos = 'bottom', size = 76, accent }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], { extrapolateRight: 'clamp' });
  const y = interpolate(f, [0, 8], [30, 0], { extrapolateRight: 'clamp' });
  if (!text) return null;
  return (
    <div style={{ position: 'absolute', left: 70, right: 130, ...POS[pos], opacity: o, transform: `translateY(${y}px)`, display: 'flex', justifyContent: 'center' }}>
      <div style={{ fontFamily, fontWeight: 900, fontSize: size, lineHeight: 1.3, color: 'white', textAlign: 'center', whiteSpace: 'pre-line',
        background: 'rgba(0,0,0,0.55)', padding: '22px 34px', borderRadius: 18, boxShadow: accent ? `inset 0 -10px 0 ${accent}` : undefined }}>
        {text}
      </div>
    </div>
  );
};

const Media = ({ s }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const fade = interpolate(f, [0, 6], [0, 1], { extrapolateRight: 'clamp' });
  if (s.type === 'image') {
    const z = interpolate(f, [0, durationInFrames], [1.0, 1.08]);   // 천천히 확대
    return <Img src={staticFile(s.file)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, opacity: fade }} />;
  }
  return <OffthreadVideo src={staticFile(s.file)} startFrom={Math.round((s.from || 0) * 30)} muted
    playbackRate={s.speed || 1} style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: fade }} />;
};

export const Reel = ({ scenes = [], fps = 30, brand = {} }) => {
  let at = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: 'black' }}>
      {scenes.map((s, i) => {
        const len = Math.round((s.dur || 3) * fps), from = at; at += len;
        return (
          <Sequence key={i} from={from} durationInFrames={len}>
            <Media s={s} />
            <Caption text={s.text} pos={s.pos} size={s.size} accent={brand.accent} />
            {s.sub ? <Caption text={s.sub} pos={s.pos === 'center' ? 'under' : 'center'} size={48} /> : null}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
