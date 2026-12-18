import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BlockBurst, Cues, DiveInto, Music, PixelStair, WindowOpen, db, type Cue } from '../../kit';
import { sfx } from '../../sfx';
import { ensureBrandFontsLoaded } from '../main/brandFonts';
import { BG, CYAN, ERROR, ORANGE, PINK, SHADOW, SURFACE_HI } from '../main/tokens';
import { ActDesktopV } from './scenes/ActDesktopV';
import { ActIphoneV } from './scenes/ActIphoneV';
import { ActPayoffLockupV } from './scenes/ActPayoffLockupV';
import { ActProblemV } from './scenes/ActProblemV';
import { ActTurnHeroV } from './scenes/ActTurnHeroV';

export const T = {
  problem: 0,
  turn: 237,
  desktop: 332,
  desktopClick: 434,
  desktopDone: 516,
  iphone: 568,
  iphoneShare: 616,
  iphoneMenu: 662,
  iphoneDl: 682,
  iphonePhotos: 742,
  payoff: 805,
  payoffPlayer: 900,
  lockup: 995,
} as const;

export const LOCKUP = T.lockup;
export const duration = 1065;

export const JOINS = [
  { at: T.turn, len: 24 },
  { at: T.desktop, len: 14 },
  { at: T.iphone, len: 19 },
  { at: T.payoff, len: 20 },
  { at: T.lockup, len: 8 },
];

export const cues: Cue[] = [
  { at: 38, ...sfx['kenney-interface-click_001'], volume: db(-15) },
  { at: 47, ...sfx['mixkit-2384'], volume: db(-16) },
  { at: 84, ...sfx['mixkit-2384'], volume: db(-16) },
  { at: 108, ...sfx['kenney-interface-click_001'], volume: db(-14) },
  { at: T.turn, ...sfx['kenney-interface-bong_001'], volume: db(-12) },
  { at: T.desktop + 46, ...sfx['mixkit-3124'], volume: db(-14) },
  { at: T.desktopClick, ...sfx['kenney-interface-click_001'], volume: db(-13) },
  { at: T.desktopDone, ...sfx['kenney-interface-bong_001'], volume: db(-13) },
  { at: T.iphoneShare - 2, ...sfx['kenney-interface-click_001'], volume: db(-14) },
  { at: T.iphoneMenu - 2, ...sfx['mixkit-3124'], volume: db(-14) },
  { at: T.iphoneDl, ...sfx['kenney-interface-click_001'], volume: db(-14) },
  { at: T.iphonePhotos + 4, ...sfx['kenney-interface-bong_001'], volume: db(-14) },
];

export const VerticalFilm: React.FC = () => {
  ensureBrandFontsLoaded();

  const problemScene = <ActProblemV turnAt={T.turn} />;
  const turnScene = <ActTurnHeroV start={T.turn} />;
  const desktopScene = (
    <ActDesktopV
      start={T.desktop}
      clickAt={T.desktopClick}
      doneAt={T.desktopDone}
    />
  );
  const iphoneScene = (
    <ActIphoneV
      start={T.iphone}
      shareAt={T.iphoneShare}
      menuAt={T.iphoneMenu}
      downloadAt={T.iphoneDl}
      photosAt={T.iphonePhotos}
    />
  );
  const payoffScene = (
    <ActPayoffLockupV
      start={T.payoff}
      payoffAt={T.payoffPlayer}
      lockupAt={T.lockup}
    />
  );

  const throughTurn = (
    <PixelStair
      from={problemScene}
      to={turnScene}
      at={T.turn}
      dur={24}
      front="skyline"
      tints={[ERROR, PINK, ORANGE]}
      seed={5}
    />
  );

  const throughDesktop = (
    <WindowOpen
      from={throughTurn}
      to={desktopScene}
      at={T.desktop}
      dur={14}
      box={{ x: 540, y: 894, w: 600, h: 400, r: 8 }}
      surface={SURFACE_HI}
      shadow={`10px 10px 0 ${SHADOW}`}
      carry={1.65}
    />
  );

  const throughIphone = (
    <BlockBurst
      from={throughDesktop}
      to={iphoneScene}
      at={T.iphone}
      origin={{ x: 540, y: 1170 }}
      cell={64}
      reach={14}
      color={CYAN}
      seed={12}
    />
  );

  const fullChain = (
    <DiveInto
      from={throughIphone}
      to={payoffScene}
      at={T.payoff}
      dur={20}
      box={{ x: 540, y: 874, w: 419, h: 389, r: 14 }}
      plate={1.8}
      carry={0.07}
      settle={22}
      blur={7}
      soften={32}
    />
  );

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <Music
        src="music/memory-reboot.mp3"
        startFrom={3.15}
        volume={0.72}
        fadeIn={6}
        fadeOut={32}
        endAt={1055}
        breaths={[T.turn]}
        breathLen={8}
      />
      <Cues cues={cues} />
      {fullChain}
    </AbsoluteFill>
  );
};
