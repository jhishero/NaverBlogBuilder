import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
// 글꼴은 npm 으로 깐 @fontsource 파일을 쓴다 — 구글에서 조각 수백 개를 받다 글꼴마다 60초 제한에 걸려
// Windows 에서 렌더가 멈췄음 (2026-12-09). 설치 폴더(~/.cache/naverblog-reels) 안에 있어 인터넷 없이 빠르다.
import '@fontsource/noto-sans-kr/500.css';
import '@fontsource/noto-sans-kr/700.css';
import '@fontsource/noto-sans-kr/900.css';
import '@fontsource/nanum-gothic/400.css';
import '@fontsource/noto-sans-kr/400.css';
import '@fontsource/nanum-gothic/700.css';
import '@fontsource/nanum-gothic/800.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/gowun-batang/700.css';
import '@fontsource/nanum-myeongjo/700.css';
import '@fontsource/nanum-myeongjo/800.css';

const noto = 'Noto Sans KR';
const nanum = 'Nanum Gothic';
const poppins = 'Poppins';
const APPLE = 'Apple SD Gothic Neo';

// 그 장면 글자가 실제로 쓰는 조각만 받아질 때까지 렌더를 기다린다
const useFonts = (list) => {
  const key = JSON.stringify(list);
  React.useLayoutEffect(() => {
    if (typeof document === 'undefined') return;
    const h = delayRender('글꼴 ' + key.slice(0, 60));
    Promise.all(list.filter(([, , t]) => t).map(([fam, w, t]) => document.fonts.load(`${w} 40px "${fam}"`, String(t))))
      .then(() => document.fonts.ready).then(() => continueRender(h)).catch(() => continueRender(h));
  }, [key]);
};

// 서울한강체 (서울서체, 서울시) — 캡컷에서 쓰는 글꼴 (인스타 「퇴사 이야기」 릴스 자막). 재배포가 제한된 글꼴이라 프로젝트에 넣지 않고
// 렌더 작업 폴더(public/fonts/SeoulHangangM.woff)에 build.py 가 눈누 CDN 에서 받아 둔다. 없으면 기본 글꼴로 바뀜.
if (typeof document !== 'undefined' && !window.__hangang) {
  window.__hangang = true;
  const h = delayRender('SeoulHangang');
  const ff = new FontFace('SeoulHangang', `url(${staticFile('fonts/SeoulHangangM.woff')}) format('woff')`, { weight: '100 900' });
  ff.load().then(f => document.fonts.add(f)).then(() => continueRender(h)).catch(() => continueRender(h));
}

// 마루부리 (네이버 나눔글꼴, OFL) — 프로젝트 remotion/public/fonts 에 넣은 것. 작성자 블로그 본문 글꼴과 같게 (2026-12-08)
const maru = 'MaruBuri';
if (typeof document !== 'undefined' && !window.__maru) {
  window.__maru = true;
  const h = delayRender('MaruBuri');
  Promise.all([['Regular', 400], ['SemiBold', 600], ['Bold', 700]].map(([n, w]) => {
    const ff = new FontFace(maru, `url(${staticFile(`fonts/MaruBuri-${n}.woff2`)}) format('woff2')`, { weight: String(w) });
    return ff.load().then(f => document.fonts.add(f));
  })).then(() => continueRender(h)).catch(() => continueRender(h));
}
// 명조 고르기 (12-08 「마루부리랑 비슷한 명조체」): maruburi(블로그 본문과 같음) · gowun(고운바탕) · myeongjo(나눔명조)
const FONTS = { hangang: 'SeoulHangang', noto, maruburi: maru, nanum, gowun: 'Gowun Batang', myeongjo: 'Nanum Myeongjo' };

// 릴스 화면에서 가려지는 곳(위 ~10%, 아래 ~20%, 오른쪽 단추 줄)을 피해 글자를 둔다
// upper = 노하우드 릴스·스토리 자리 (화면 위 1/4 쯤, 2026-12-08 know_howood 최근 릴스 3개에서 잼)
const POS = { top: { top: 260 }, upper: { top: 430 }, center: { top: 820 }, bottom: { top: 1240 }, under: { top: 1010 }, low: { top: 1330 }, title: { top: 300 } };
// low = 아래 자막 자리 (릴스 샘플 4번 「내 아이폰 화면 나만 보는 법」 — 화면 70% 높이, 2026-12-14)

// [ ] 안 낱말은 노란색 (pop·title)
const YEL = '#ffe500';
const hiY = (t, color = YEL) => String(t || '').split(/(\[[^\]]+\])/).map((p, i) => p.startsWith('[') ? <span key={i} style={{ color }}>{p.slice(1, -1)}</span> : p);

// 자막 모양 (brand.caption 또는 장면마다 style)
//  box     = 흰 둥근 판 + 검정 글자 (인스타 글자 도구 「배경」 모양, 노하우드 10-27·10-28 릴스·스토리)
//  outline = 흰 글자 + 검정 테두리, 판 없음 (노하우드 11-12 릴스, 캡컷 기본 자막 모양)
//  plate   = 반투명 검정 판 + 흰 굵은 글자 + 밑줄 색 (처음 만든 모양)
const look = (style, size, accent, font) => {
  if (style === 'box') return {
    box: { background: 'rgba(255,255,255,0.97)', borderRadius: 22, padding: '16px 30px' },
    text: { fontFamily: noto, fontWeight: 500, fontSize: size || 50, lineHeight: 1.32, color: '#111' } };
  if (style === 'outline') return {
    box: {},
    text: { fontFamily: nanum, fontWeight: 700, fontSize: size || 54, lineHeight: 1.3, color: 'white',
      WebkitTextStroke: '2.5px rgba(0,0,0,0.85)', paintOrder: 'stroke fill', textShadow: '0 2px 6px rgba(0,0,0,0.45)' } };
  if (style === 'thin') return {   // 흰 글자 + 검정 테두리, Apple SD Gothic Neo (아이폰 기본 한글 글꼴) — 인스타 「퇴사 이야기」 릴스 자막과 글자꼴이 같음 (2026-12-15 작성자 「글씨체를 그거랑 똑같게 · 흰색글씨에 검정색 테두리」, 나눔고딕·노토산스는 「아예 다르다」). Mac 시스템 글꼴 — Windows 에는 없어 기본 글꼴로 바뀜
    box: {},
    text: { fontFamily: FONTS[font] || APPLE, fontWeight: font === 'hangang' ? 500 : (font ? 700 : 400), fontSize: size || 60, lineHeight: 1.3, color: 'white',
      WebkitTextStroke: '12px black', paintOrder: 'stroke fill', textShadow: 'none' } };
  if (style === 'ink') return {   // 검정 글자 + 흰 테두리, 판 없음 (2026-12-08 작성자 「뒷배경 없애고, 검은글씨에 흰테두리로」)
    box: {},
    text: { fontFamily: FONTS[font] || noto, fontWeight: 700, fontSize: size || 66, lineHeight: 1.32, color: '#111',
      WebkitTextStroke: '6px white', paintOrder: 'stroke fill', textShadow: '0 1px 6px rgba(0,0,0,0.2)' } };   // 테두리 6px = 보이는 두께 약 3px (12-08 「좀 더 얇게」)
  if (style === 'pop') return {   // 굵은 흰 글자 + 두꺼운 검정 테두리, [ ] 는 노랑 (릴스 샘플 4번, 2026-12-14 작성자 「릴스 샘플 4번처럼」)
    box: {},
    text: { fontFamily: noto, fontWeight: 900, fontSize: size || 62, lineHeight: 1.25, color: 'white',
      WebkitTextStroke: '12px black', paintOrder: 'stroke fill', textShadow: '0 3px 8px rgba(0,0,0,0.35)' } };
  return {
    box: { background: 'rgba(0,0,0,0.55)', padding: '22px 34px', borderRadius: 18, boxShadow: accent ? `inset 0 -10px 0 ${accent}` : undefined },
    text: { fontFamily: noto, fontWeight: 900, fontSize: size || 76, lineHeight: 1.3, color: 'white' } };
};

const Caption = ({ text, pos = 'upper', size, style = 'box', accent, still, font, dy = 0 }) => {
  const f = useCurrentFrame();
  const o = still ? 1 : interpolate(f, [0, 8], [0, 1], { extrapolateRight: 'clamp' });
  const y = still ? 0 : interpolate(f, [0, 8], [24, 0], { extrapolateRight: 'clamp' });
  const L = look(style, size, accent, font);
  useFonts([[L.text.fontFamily, L.text.fontWeight, String(text || '').replace(/[\[\]]/g, '')]]);
  if (!text) return null;
  return (
    <div style={{ position: 'absolute', left: 100, right: 100, top: (POS[pos] || POS.upper).top + dy, opacity: o, transform: `translateY(${y}px)`, display: 'flex', justifyContent: 'center' }}>
      <div style={{ ...L.box, ...L.text, textAlign: 'center', whiteSpace: 'pre-line', wordBreak: 'keep-all' }}>{style === 'pop' ? hiY(text) : text}</div>
    </div>
  );
};

// 끝 카드 (노하우드 10-28 릴스 끝: 어두운 갈색 사진 위 WELCOME TO / KNOW-HOWOOD / 여기는 "노하우드" 입니다.)
const EndCard = ({ card, still }) => {
  const f = useCurrentFrame();
  const o = still ? 1 : interpolate(f, [0, 10], [0, 1], { extrapolateRight: 'clamp' });
  const gold = card.gold || '#f2c14e';
  useFonts([[poppins, 700, (card.small || 'WELCOME TO') + (card.big || 'KNOW-HOWOOD')], [poppins, 600, card.url],
    [noto, 500, (card.line || '여기는 “노하우드” 입니다.') + (card.sub || '노하우 중심, 목공 교육 공방에서 목공에 도전하세요')]]);
  const hi = (t) => String(t || '').split(/(\[[^\]]+\])/).map((p, i) => p.startsWith('[') ? <span key={i} style={{ color: gold }}>{p.slice(1, -1)}</span> : p);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: o, background: `rgba(70,30,10,${card.shade ?? 0.55})` }}>
      <div style={{ textAlign: 'center', color: 'white', padding: '0 90px' }}>
        <div style={{ fontFamily: poppins, fontWeight: 700, fontSize: 64, letterSpacing: 1 }}>{card.small || 'WELCOME TO'}</div>
        <div style={{ fontFamily: poppins, fontWeight: 700, fontSize: 150, lineHeight: 1.05, marginTop: 20, whiteSpace: 'pre-line' }}>{card.big || 'KNOW -\nHOWOOD'}</div>
        <div style={{ fontFamily: noto, fontWeight: 500, fontSize: 56, marginTop: 70 }}>{hi(card.line || '여기는 [“노하우드”] 입니다.')}</div>
        <div style={{ fontFamily: noto, fontWeight: 500, fontSize: 40, marginTop: 50, lineHeight: 1.5, whiteSpace: 'pre-line' }}>{hi(card.sub || '노하우 중심,\n[목공 교육 공방]에서 목공에 도전하세요')}</div>
        {card.url ? <div style={{ fontFamily: poppins, fontWeight: 600, fontSize: 34, marginTop: 120 }}>{card.url}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Media = ({ s, still, first }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  // 첫 장면은 검정에서 밝아지지 않고 바로 나온다 (2026-12-21 작성자 「첫 장면이 검정색으로 시작하는데, 앞으로는 이거 없애자. 바로 영상 나오게」)
  const fade = still || first ? 1 : interpolate(f, [0, 6], [0, 1], { extrapolateRight: 'clamp' });
  // fit: cover(꽉 채움, 기본) · contain(스크린샷·문서 — 위아래 검정, 노하우드 11-12 릴스 견적서·문자 장면)
  const fit = s.fit === 'contain' ? 'contain' : 'cover';
  if (s.type === 'image') {
    const z = still || fit === 'contain' ? 1 : interpolate(f, [0, durationInFrames], [1.0, 1.08]);   // 천천히 확대
    return <Img src={staticFile(s.file)} style={{ width: '100%', height: '100%', objectFit: fit, transform: `scale(${z})`, opacity: fade }} />;
  }
  return <OffthreadVideo src={staticFile(s.file)} startFrom={Math.round((s.from || 0) * 30)} muted
    playbackRate={s.speed || 1} style={{ width: '100%', height: '100%', objectFit: fit, opacity: fade }} />;
};

// 고정 제목 (릴스 샘플 4번: 위에 두 줄 — 첫 줄 흰색, 둘째 줄 노랑, 두꺼운 검정 테두리, 장면이 바뀌어도 그대로)
// brand.title = {"text": "첫 줄\n[둘째 줄]", "scenes": 9(앞에서 몇 장면까지, 없으면 끝 카드 빼고 전부), "size": 96, "top": 190}
const Title = ({ t }) => {
  const apple = t.font === 'apple';
  const fam = apple ? APPLE : (FONTS[t.font] || noto), wt = t.font === 'hangang' ? 500 : (apple ? 700 : (FONTS[t.font] ? 700 : 900));
  useFonts([[fam, wt, String(t.text || '').replace(/[\[\]]/g, '')]]);
  return (
    <div style={{ position: 'absolute', left: 60, right: 60, top: t.top || 190, display: 'flex', justifyContent: 'center' }}>
      <div style={{ fontFamily: fam, fontWeight: wt, fontSize: t.size || 96, lineHeight: 1.12, color: 'white', textAlign: 'center',
        whiteSpace: 'pre-line', wordBreak: 'keep-all', WebkitTextStroke: (apple || FONTS[t.font]) ? '12px black' : '16px black', paintOrder: 'stroke fill',
        textShadow: '0 4px 10px rgba(0,0,0,0.35)', letterSpacing: -1 }}>{hiY(t.text)}</div>
    </div>
  );
};

export const Reel = ({ scenes = [], fps = 30, brand = {}, still = false }) => {
  let at = 0;
  const base = brand.caption || 'box';
  return (
    <AbsoluteFill style={{ backgroundColor: 'black' }}>
      {scenes.map((s, i) => {
        const len = Math.round((s.dur || 3) * fps), from = at; at += len;
        const st = s.style || base;
        return (
          <Sequence key={i} from={from} durationInFrames={len}>
            {s.file ? <Media s={s} still={still} first={i === 0} /> : null}
            {s.card ? <EndCard card={s.card} still={still} /> : null}
            {/* brand.captionDy: 장면표 하나만 자막 높이를 내림(+)·올림(-) px (2026-12-25 작성자 「영상 글씨 조금만 아래로 내리자」) */}
            <Caption text={s.text} pos={s.pos || (s.fit === 'contain' ? 'bottom' : 'upper')} size={s.size} style={st} accent={brand.accent} still={still} font={s.font || brand.font} dy={brand.captionDy || 0} />
            {s.sub ? <Caption text={s.sub} pos={s.pos === 'center' ? 'under' : 'center'} size={st === 'plate' ? 48 : 40} style={st} still={still} font={s.font || brand.font} /> : null}
          </Sequence>
        );
      })}
      {brand.title ? (() => {
        // brand.title.start: 제목을 몇 번째 장면부터 띄울지(기본 0) — 12-30 첫 장면에 썸네일을 넣고 제목은 그다음 영상에
        const st0 = brand.title.start || 0;
        const n = brand.title.scenes || scenes.filter(s => !s.card).length;
        const fr = (arr) => arr.reduce((a, s) => a + Math.round((s.dur || 3) * fps), 0);
        const from0 = fr(scenes.slice(0, st0)), len = fr(scenes.slice(st0, st0 + n));
        return <Sequence from={from0} durationInFrames={Math.max(1, len)}><Title t={brand.title} /></Sequence>;
      })() : null}
    </AbsoluteFill>
  );
};
