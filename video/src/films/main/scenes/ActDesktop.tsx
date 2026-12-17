import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Brand, Camera, DotLattice, InkLine, Pointer } from '../../../kit';
import { approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import { ArcadeDeckPopup } from '../components/ArcadeDeckPopup';
import { BG, BORDER, CYAN, MUTED, ORANGE, SHADOW, SUCCESS, SURFACE, TEXT } from '../tokens';

export const ActDesktop: React.FC<{
  start: number;
  clickAt: number;
  doneAt: number;
}> = ({ start, clickAt, doneAt }) => {
  const frame = useCurrentFrame();

  // Beat 6 (start..clickAt-8): centered clean popup (POSTER FRAME around f430!)
  // Beat 7 (clickAt-8..doneAt-21): push-in onto CTA & live Capture Strip progress
  // Beat 8 (doneAt-21..end): pull back & shift left so "Mac, Windows e Linux" reads cleanly on right
  const camKeys = [
    { f: start, x: 0, y: 0, zoom: 1.0, rx: 0 },
    { f: clickAt - 12, x: 0, y: 24, zoom: 1.04, rx: 0, curve: ease.glide },
    { f: clickAt + 12, x: 0, y: 175, zoom: 1.22, rx: 0, curve: ease.inOut },
    { f: doneAt - 16, x: 0, y: 165, zoom: 1.2, rx: 0, curve: ease.glide },
    { f: doneAt + 12, x: 280, y: 0, zoom: 0.94, rx: 0, curve: ease.inOut },
  ];

  const popupIdle = live(frame, { drift: 4, push: 0.005, start, seed: 11 });
  const badgeP = frame >= doneAt ? approach(frame, doneAt + 4, 6) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <DotLattice
        ground={BG}
        color={BORDER}
        shape="square"
        base={0.1}
        lit={0.28}
        pools={2}
      />

      <Camera keys={camKeys} perspective={2200}>
        <AbsoluteFill
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <div style={{ transform: popupIdle.transform }}>
            <ArcadeDeckPopup
              selectMaxAt={start + 46}
              clickDownloadAt={clickAt}
              doneAt={doneAt}
              w={700}
            />
          </div>

          {/* Desktop Pointer inside Camera so it tracks buttons accurately at any zoom */}
          <Pointer
            start={start + 18}
            exitAt={clickAt + 18}
            size={54}
            color="#111216"
            outline={TEXT}
            ring={CYAN}
            keys={[
              { f: start + 18, x: 640, y: 740 },
              { f: start + 46, x: 805, y: 615 },
              { f: clickAt - 14, x: 805, y: 615 },
              { f: clickAt, x: 1050, y: 858 },
            ]}
            clicks={[start + 46, clickAt]}
          />
        </AbsoluteFill>
      </Camera>

      {/* Right-side platform proof once Desktop conversion succeeds */}
      {frame >= doneAt && (
        <div
          style={{
            position: 'absolute',
            left: 1120,
            top: 300,
            width: 620,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
            fontFamily: brandFonts.ui,
            gap: 28,
          }}
        >
          <div style={{ position: 'relative', width: 580, height: 96 }}>
            <InkLine
              text="Pronto para editar"
              at={doneAt + 2}
              gap={5}
              tint={SUCCESS}
              size={54}
              weight={600}
              font={brandFonts.ui}
              color={TEXT}
              fit={0.3}
              x={290}
              y={48}
            />
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 18,
              transform: `translateY(${mix(badgeP, 28, 0)}px)`,
              opacity: at(frame, doneAt + 6, 10, ease.out),
            }}
          >
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                padding: '12px 18px',
                backgroundColor: SURFACE,
                border: `2px solid ${BORDER}`,
                borderRadius: 4,
                boxShadow: `4px 4px 0 ${SHADOW}`,
              }}
            >
              <Brand name="apple" on="dark" size={30} />
              <span style={{ fontSize: 22, fontWeight: 600, color: TEXT }}>Mac</span>
            </div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                padding: '12px 18px',
                backgroundColor: SURFACE,
                border: `2px solid ${BORDER}`,
                borderRadius: 4,
                boxShadow: `4px 4px 0 ${SHADOW}`,
              }}
            >
              <Brand name="google-chrome" size={30} />
              <span style={{ fontSize: 22, fontWeight: 600, color: TEXT }}>Windows & Linux</span>
            </div>
          </div>

          <div
            style={{
              fontFamily: brandFonts.mono,
              fontSize: 22,
              color: MUTED,
              opacity: at(frame, doneAt + 14, 10, ease.out),
            }}
          >
            Converte VP9 → H.264 + AAC sozinho
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
