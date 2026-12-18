import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Brand, Camera, DotLattice, InkLine, Pointer } from '../../../kit';
import { approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../../main/brandFonts';
import { ArcadeDeckPopup } from '../../main/components/ArcadeDeckPopup';
import { BG, BORDER, CYAN, MUTED, SHADOW, SUCCESS, SURFACE, TEXT } from '../../main/tokens';

export const ActDesktopV: React.FC<{
  start: number;
  clickAt: number;
  doneAt: number;
}> = ({ start, clickAt, doneAt }) => {
  const frame = useCurrentFrame();

  // Beat 6 (start..clickAt-12): centered crisp popup w=820 (POSTER FRAME f430)
  // Beat 7 (clickAt-12..doneAt-16): push into CTA & live Capture Strip progress
  // Beat 8 (doneAt-16..end): shift popup down (y: -250, zoom: 0.88) to open top space for editorial proof
  const camKeys = [
    { f: start, x: 0, y: 0, zoom: 1.0, rx: 0 },
    { f: clickAt - 12, x: 0, y: 14, zoom: 1.02, rx: 0, curve: ease.glide },
    { f: clickAt + 12, x: 0, y: 165, zoom: 1.12, rx: 0, curve: ease.inOut },
    { f: doneAt - 16, x: 0, y: 155, zoom: 1.11, rx: 0, curve: ease.glide },
    { f: doneAt + 12, x: 0, y: -255, zoom: 0.88, rx: 0, curve: ease.inOut },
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
              w={740}
            />
          </div>

          {/* Desktop Pointer inside Camera aligned to w=740 popup centered at (540, 960) */}
          <Pointer
            start={start + 18}
            exitAt={clickAt + 18}
            size={56}
            color="#111216"
            outline={TEXT}
            ring={CYAN}
            keys={[
              { f: start + 18, x: 260, y: 1180 },
              { f: start + 46, x: 375, y: 1025 },
              { f: clickAt - 14, x: 375, y: 1025 },
              { f: clickAt, x: 680, y: 1278 },
            ]}
            clicks={[start + 46, clickAt]}
          />
        </AbsoluteFill>
      </Camera>

      {/* Top narrative proof once Desktop conversion succeeds */}
      {frame >= doneAt && (
        <div
          style={{
            position: 'absolute',
            left: 90,
            top: 255,
            width: 900,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
            fontFamily: brandFonts.ui,
            gap: 24,
          }}
        >
          <div style={{ position: 'relative', width: 900, height: 88 }}>
            <InkLine
              text="Pronto para editar"
              at={doneAt + 2}
              gap={5}
              tint={SUCCESS}
              size={56}
              weight={600}
              font={brandFonts.ui}
              color={TEXT}
              fit={0.82}
              x={450}
              y={44}
            />
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 18,
              transform: `translateY(${mix(badgeP, 26, 0)}px)`,
              opacity: at(frame, doneAt + 6, 10, ease.out),
            }}
          >
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                padding: '12px 20px',
                backgroundColor: SURFACE,
                border: `2px solid ${BORDER}`,
                borderRadius: 4,
                boxShadow: `4px 4px 0 ${SHADOW}`,
              }}
            >
              <Brand name="apple" on="dark" size={30} />
              <span style={{ fontSize: 24, fontWeight: 600, color: TEXT }}>Mac</span>
            </div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                padding: '12px 20px',
                backgroundColor: SURFACE,
                border: `2px solid ${BORDER}`,
                borderRadius: 4,
                boxShadow: `4px 4px 0 ${SHADOW}`,
              }}
            >
              <Brand name="google-chrome" size={30} />
              <span style={{ fontSize: 24, fontWeight: 600, color: TEXT }}>Windows & Linux</span>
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
