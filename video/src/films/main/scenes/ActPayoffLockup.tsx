import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { Brand, ChromaHit, DotLattice, Icon, PixelIris, RiseLine, ScaleJump } from '../../../kit';
import { approach, at, ease, live, mix, stagger } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import {
  BG,
  BG_DECK,
  BORDER,
  BORDER_HI,
  CAPTURE_STRIP,
  CYAN,
  MUTED,
  PINK,
  SHADOW,
  SUCCESS,
  SURFACE,
  SURFACE_HI,
  TEXT,
} from '../tokens';

const PLATFORMS: Array<{ name: string; label: string; sub: string; onDark?: boolean }> = [
  { name: 'youtube', label: 'YouTube', sub: 'Até 4K HDR' },
  { name: 'instagram', label: 'Instagram', sub: 'Reels & Carrosséis' },
  { name: 'tiktok', label: 'TikTok', sub: "Sem marca d'água" },
  { name: 'x', label: 'X / Twitter', sub: 'Silencioso no iOS', onDark: true },
  { name: 'facebook', label: 'Facebook', sub: 'Reels & Fotos' },
  { name: 'reddit', label: 'Reddit', sub: 'Áudio + Vídeo' },
];

export const ActPayoffLockup: React.FC<{
  start: number;
  payoffAt: number;
  lockupAt: number;
}> = ({ start, payoffAt, lockupAt }) => {
  const frame = useCurrentFrame();

  const wallIdle = live(frame, { drift: 4, push: 0.006, start: start + 14, seed: 41 });
  const playerIdle = live(frame, { drift: 3, push: 0.005, start: payoffAt + 14, seed: 53 });
  const playerIn = frame >= payoffAt ? approach(frame, payoffAt + 6, 5) : 0;

  // Smooth gradient bridge during the first 10 frames of DiveInto so the pink/orange
  // saved tile in iPhone Photos transitions seamlessly without a 1-frame color snap.
  const diveColorBridge = 1 - at(frame, start, 12, ease.out);

  // Multiplatform & Payoff body (before PixelIris opens the Lockup)
  const mainBody = (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <DotLattice
        ground={BG}
        color={BORDER}
        shape="square"
        base={0.11}
        lit={0.28}
        pools={2}
      />

      {diveColorBridge > 0.01 && (
        <AbsoluteFill
          style={{
            background: 'linear-gradient(135deg, #2C185C 0%, #FF2480 56%, #FF6600 100%)',
            opacity: diveColorBridge * 0.72,
            pointerEvents: 'none',
          }}
        />
      )}

      {/* Beat 12: Multiplatform wall */}
      {frame < payoffAt && (
        <AbsoluteFill
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 34,
            transform: wallIdle.transform,
          }}
        >
          <div style={{ position: 'relative', width: 920, height: 80 }}>
            <RiseLine
              text="Um link, qualquer rede"
              at={start + 20}
              gap={4}
              dur={12}
              size={60}
              weight={600}
              font={brandFonts.ui}
              color={TEXT}
              born={CYAN}
              x={460}
              y={40}
            />
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 330px)',
              gap: 20,
            }}
          >
            {PLATFORMS.map((p, i) => {
              const fIn = start + 14 + Math.round(stagger(i, 4));
              const ap = frame >= fIn ? approach(frame, fIn, 5) : 0;
              return (
                <div
                  key={p.name}
                  style={{
                    backgroundColor: SURFACE,
                    border: `2px solid ${BORDER_HI}`,
                    borderRadius: 4,
                    padding: '20px 22px',
                    boxShadow: `6px 6px 0 ${SHADOW}`,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 18,
                    opacity: frame >= start ? mix(at(frame, start + 4, 12, ease.out), 0.35, 1) : 0,
                    transform: `translateY(${mix(ap, 14, 0)}px) scale(${mix(ap, 0.95, 1)})`,
                  }}
                >
                  <Brand name={p.name} on={p.onDark ? 'dark' : undefined} size={44} />
                  <div>
                    <div
                      style={{
                        fontFamily: brandFonts.display,
                        fontWeight: 700,
                        fontSize: 25,
                        color: TEXT,
                      }}
                    >
                      {p.label}
                    </div>
                    <div style={{ fontSize: 17, color: MUTED, marginTop: 2 }}>{p.sub}</div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* +1.000 sites pill */}
          <div
            style={{
              padding: '12px 26px',
              backgroundColor: SURFACE_HI,
              border: `2px solid ${CYAN}`,
              borderRadius: 4,
              boxShadow: `5px 5px 0 ${SHADOW}`,
              fontFamily: brandFonts.hud,
              fontSize: 22,
              color: CYAN,
              opacity: at(frame, start + 38, 10, ease.out),
              transform: `translateY(${mix(approach(frame, start + 38, 5), 24, 0)}px)`,
            }}
          >
            +1.000 SITES · MP4 · MP3 · M4A
          </div>
        </AbsoluteFill>
      )}

      {/* Beat 13: Clean 4K QuickTime / Editor Payoff answering Beat 3's broken VP9 player */}
      {frame >= payoffAt && (
        <AbsoluteFill
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <div style={{ position: 'relative', width: 1400, height: 110, marginBottom: 24 }}>
            <ScaleJump
              text="4K limpo e 100% local"
              at={payoffAt}
              big={2.8}
              mid={1.4}
              hold={6}
              midFor={2}
              times={[payoffAt + 10, payoffAt + 16, payoffAt + 22, payoffAt + 28]}
              size={68}
              weight={700}
              font={brandFonts.ui}
              color={TEXT}
              x={700}
              y={55}
            />
          </div>

          <div
            style={{
              width: 960,
              backgroundColor: BG_DECK,
              border: `3px solid ${SUCCESS}`,
              borderRadius: 6,
              overflow: 'hidden',
              boxShadow: `10px 10px 0 ${SHADOW}`,
              transform: `translateY(${mix(playerIn, 48, 0)}px) scale(${mix(playerIn, 0.96, 1)}) ${playerIdle.transform}`,
            }}
          >
            <div
              style={{
                padding: '14px 22px',
                backgroundColor: SURFACE,
                borderBottom: `2px solid ${BORDER}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <Icon name="CheckCircle2" size={24} color={SUCCESS} />
                <span style={{ fontFamily: brandFonts.mono, fontSize: 20, color: TEXT }}>
                  Synthwave_Studio_Session_4K.mp4
                </span>
              </div>
              <span
                style={{
                  fontFamily: brandFonts.hud,
                  fontSize: 16,
                  padding: '5px 12px',
                  borderRadius: 2,
                  backgroundColor: 'rgba(0, 229, 160, 0.16)',
                  border: `2px solid ${SUCCESS}`,
                  color: SUCCESS,
                }}
              >
                H.264 + AAC · QUICKTIME READY
              </span>
            </div>

            <div
              style={{
                height: 330,
                background: 'linear-gradient(135deg, #180E32 0%, #2C185C 42%, #FF2480 82%, #FF6600 100%)',
                padding: '28px 36px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span
                  style={{
                    fontFamily: brandFonts.mono,
                    fontSize: 19,
                    padding: '6px 12px',
                    backgroundColor: 'rgba(16, 9, 34, 0.85)',
                    border: `2px solid ${CYAN}`,
                    borderRadius: 3,
                    color: CYAN,
                  }}
                >
                  2160p · 60fps · Sem marca d&apos;água
                </span>
                <span style={{ fontFamily: brandFonts.mono, fontSize: 20, color: TEXT }}>
                  04:18
                </span>
              </div>

              {/* Animated pixel waveform bars proving live smooth playback */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'flex-end',
                  gap: 10,
                  height: 110,
                }}
              >
                {Array.from({ length: 24 }, (_, idx) => {
                  const h =
                    28 +
                    Math.abs(Math.sin((frame - payoffAt) * 0.22 + idx * 0.55)) * 76;
                  return (
                    <div
                      key={idx}
                      style={{
                        flex: 1,
                        height: Math.round(h),
                        backgroundColor: idx % 3 === 0 ? CYAN : idx % 3 === 1 ? PINK : TEXT,
                        borderRadius: 2,
                      }}
                    />
                  );
                })}
              </div>

              {/* Moving playhead bar */}
              <div
                style={{
                  height: 8,
                  backgroundColor: 'rgba(16, 9, 34, 0.72)',
                  borderRadius: 2,
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    height: '100%',
                    width: `${mix(at(frame, payoffAt, 95, ease.linear), 18, 86)}%`,
                    background: CAPTURE_STRIP,
                  }}
                />
              </div>
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );

  // Beat 14: Official DropTape Lockup (settles by lockupAt + 24, holds cleanly stationary)
  const lockupLogoP = frame >= lockupAt ? approach(frame, lockupAt + 2, 5) : 0;
  const lockupScene = (
    <AbsoluteFill
      style={{
        backgroundColor: BG,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          width: 210,
          height: 210,
          borderRadius: 8,
          backgroundColor: SURFACE_HI,
          border: `4px solid ${BORDER_HI}`,
          boxShadow: `10px 10px 0 ${SHADOW}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: `scale(${mix(lockupLogoP, 1.14, 1)})`,
        }}
      >
        <ChromaHit at={lockupAt + 2} px={10} frames={2}>
          <div
            style={{
              width: '100%',
              height: '100%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Img
              src={staticFile('brand/logo-512.png')}
              alt="DropTape"
              style={{ width: 172, height: 172, imageRendering: 'pixelated', display: 'block' }}
            />
          </div>
        </ChromaHit>
      </div>

      <div
        style={{
          marginTop: 28,
          fontFamily: brandFonts.display,
          fontWeight: 700,
          fontSize: 102,
          lineHeight: 1,
          letterSpacing: '-0.02em',
        }}
      >
        <span style={{ color: TEXT }}>Drop</span>
        <span style={{ color: PINK }}>Tape</span>
      </div>

      <div
        style={{
          marginTop: 20,
          width: 500,
          height: 8,
          background: CAPTURE_STRIP,
          borderRadius: 2,
        }}
      />

      <div
        style={{
          marginTop: 28,
          fontFamily: brandFonts.ui,
          fontWeight: 500,
          fontSize: 34,
          color: TEXT,
        }}
      >
        iPhone · Mac · Windows · Linux
      </div>

      <div
        style={{
          marginTop: 14,
          fontFamily: brandFonts.mono,
          fontSize: 24,
          color: MUTED,
        }}
      >
        github.com/v1ktxrr/DropTape
      </div>
    </AbsoluteFill>
  );

  return (
    <PixelIris
      from={mainBody}
      to={lockupScene}
      at={lockupAt}
      colors={[SURFACE_HI, PINK, CYAN, BG_DECK]}
      pixel={0.03}
      seed={9}
    />
  );
};
