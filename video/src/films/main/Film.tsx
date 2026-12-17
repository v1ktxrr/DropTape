import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BlockBurst, Cues, DiveInto, Music, PixelStair, WindowOpen, db, type Cue } from '../../kit';
import { sfx } from '../../sfx';
import { ensureBrandFontsLoaded } from './brandFonts';
import { ActDesktop } from './scenes/ActDesktop';
import { ActIphone } from './scenes/ActIphone';
import { ActPayoffLockup } from './scenes/ActPayoffLockup';
import { ActProblem } from './scenes/ActProblem';
import { ActTurnHero } from './scenes/ActTurnHero';
import { BG, CYAN, ERROR, ORANGE, PINK, SHADOW, SURFACE_HI } from './tokens';

// Master timeline (30 fps, 152 BPM: 1 beat = 11.84 f, 1 bar = 47.37 f)
export const T = {
  problem: 0,
  turn: 237,          // Beat 1 of bar 5 — Memory Reboot drop (+3 dB)
  desktop: 332,       // WindowOpen into Arcade Deck extension
  desktopClick: 434,  // Click on "Baixar vídeo"
  desktopDone: 516,   // Conversion VP9 -> H.264 + AAC complete
  iphone: 568,        // BlockBurst into iPhone Share Sheet front
  iphoneShare: 616,   // Share sheet opens
  iphoneMenu: 662,    // DropTape menu opens
  iphoneDl: 682,      // Silent download triggered
  iphonePhotos: 742,  // Saved directly in Apple Photos
  payoff: 805,        // DiveInto saved thumbnail -> Multiplatform wall
  payoffPlayer: 900,  // Clean 4K H.264 QuickTime Ready player
  lockup: 995,        // PixelIris -> Official DropTape Lockup (2.33s)
} as const;

export const LOCKUP = T.lockup;
export const duration = 1065; // 35.5s at 30 fps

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
  // Zero SFX from T.lockup (995) onward — music only.
];

export const Film: React.FC = () => {
  ensureBrandFontsLoaded();

  const problemScene = <ActProblem turnAt={T.turn} />;
  const turnScene = <ActTurnHero start={T.turn} />;
  const desktopScene = (
    <ActDesktop
      start={T.desktop}
      clickAt={T.desktopClick}
      doneAt={T.desktopDone}
    />
  );
  const iphoneScene = (
    <ActIphone
      start={T.iphone}
      shareAt={T.iphoneShare}
      menuAt={T.iphoneMenu}
      downloadAt={T.iphoneDl}
      photosAt={T.iphonePhotos}
    />
  );
  const payoffScene = (
    <ActPayoffLockup
      start={T.payoff}
      payoffAt={T.payoffPlayer}
      lockupAt={T.lockup}
    />
  );

  // Join 1: Problem -> DropTape Turn (PixelStair skyline in problem/brand hues)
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

  // Join 2: DropTape Turn -> Desktop Extension Popup (WindowOpen framing cassette + wordmark)
  const throughDesktop = (
    <WindowOpen
      from={throughTurn}
      to={desktopScene}
      at={T.desktop}
      dur={14}
      box={{ x: 960, y: 460, w: 620, h: 390, r: 8 }}
      surface={SURFACE_HI}
      shadow={`10px 10px 0 ${SHADOW}`}
      carry={1.65}
    />
  );

  // Join 3: Desktop Done -> iPhone Front (BlockBurst in DropTape cyan)
  const throughIphone = (
    <BlockBurst
      from={throughDesktop}
      to={iphoneScene}
      at={T.iphone}
      origin={{ x: 700, y: 540 }}
      cell={64}
      reach={14}
      color={CYAN}
      seed={12}
    />
  );

  // Join 4: iPhone Photos Thumbnail (phone on left, tile center x=636, y=480) -> Multiplatform Climax
  const fullChain = (
    <DiveInto
      from={throughIphone}
      to={payoffScene}
      at={T.payoff}
      dur={20}
      box={{ x: 636, y: 480, w: 369, h: 389, r: 14 }}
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
