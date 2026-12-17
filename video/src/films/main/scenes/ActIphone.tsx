import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Brand, Camera, IsoFloor, Phone, Pointer, WeightLine } from '../../../kit';
import { approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import { IphoneShortcutUI } from '../components/IphoneShortcutUI';
import { BG, BORDER, CYAN, MUTED, PINK, SHADOW, SUCCESS, SURFACE, TEXT } from '../tokens';

export const ActIphone: React.FC<{
  start: number;
  shareAt: number;
  menuAt: number;
  downloadAt: number;
  photosAt: number;
}> = ({ start, shareAt, menuAt, downloadAt, photosAt }) => {
  const frame = useCurrentFrame();

  const phoneIn = approach(frame, start + 2, 5);
  const idle = live(frame, { drift: 3, push: 0.005, start: start + 18, seed: 23 });
  const badgeP = frame >= photosAt ? approach(frame, photosAt + 4, 5) : 0;

  // Phone sits on the LEFT (left: 340, center x: 540), keeping the right zone clean
  // so BlockBurst from ActDesktop never overprints text on top of the phone.
  const camKeys = [
    { f: start, x: 0, y: 0, zoom: 1.0, rx: 0 },
    { f: photosAt - 4, x: 0, y: 0, zoom: 1.0, rx: 0, curve: ease.glide },
    { f: photosAt + 22, x: -120, y: -35, zoom: 1.08, rx: 0, curve: ease.inOut },
  ];

  const copyDrift = live(frame, { drift: 3, push: 0.004, start: start + 22, seed: 29 });

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <IsoFloor
        at={start}
        dur={18}
        field={BG}
        line="#24144D"
        cell={1 / 6}
        pan={[-0.25, 0.14]}
        tilt={62}
        turn={16}
        tiles={[
          { x: -2, y: 1, w: 1, h: 1, color: '#1B1038', lift: 0.08 },
          { x: -1, y: -1, w: 1, h: 1, color: '#221349', lift: 0.1 },
          { x: 2, y: 1, w: 1, h: 1, color: '#2C185C', lift: 0.12 },
        ]}
      />

      {/* Left-side Phone inside Camera for smooth DiveInto approach */}
      <Camera keys={camKeys} perspective={2200}>
        <AbsoluteFill>
          <div
            style={{
              position: 'absolute',
              left: 340,
              top: 120,
              transform: `translateY(${mix(phoneIn, 100, 0)}px) ${idle.transform}`,
            }}
          >
            <Phone w={400} frame="#180E32" screen="#0D081C" ground={BG}>
              <IphoneShortcutUI
                shareAt={shareAt}
                menuAt={menuAt}
                downloadAt={downloadAt}
                photosAt={photosAt}
              />
            </Phone>
          </div>
        </AbsoluteFill>
      </Camera>

      {/* Right-side narrative copy & iOS proof (arrives after BlockBurst completes at start+19) */}
      {frame >= start + 19 && (
        <div
          style={{
            position: 'absolute',
            left: 920,
            top: 320,
            width: 680,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
            fontFamily: brandFonts.ui,
            gap: 28,
            transform: copyDrift.transform,
          }}
        >
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 12,
              padding: '10px 18px',
              backgroundColor: SURFACE,
              border: `2px solid ${BORDER}`,
              borderRadius: 4,
              boxShadow: `4px 4px 0 ${SHADOW}`,
              opacity: at(frame, start + 19, 8, ease.out),
            }}
          >
            <Brand name="apple" on="dark" size={26} />
            <span
              style={{
                fontFamily: brandFonts.display,
                fontWeight: 600,
                fontSize: 22,
                color: TEXT,
              }}
            >
              Atalho nativo no iPhone
            </span>
          </div>

          <div style={{ position: 'relative', width: 640, height: 100 }}>
            <WeightLine
              text="Direto pro Fotos"
              at={start + 22}
              gap={6}
              size={64}
              weight={600}
              font={brandFonts.ui}
              color={TEXT}
              born={PINK}
              x={320}
              y={50}
            />
          </div>

          <div
            style={{
              fontFamily: brandFonts.ui,
              fontSize: 26,
              color: MUTED,
              lineHeight: 1.4,
              opacity: at(frame, start + 34, 12, ease.out),
            }}
          >
            Vídeos, Reels e carrosséis sem abrir site nenhum
          </div>

          {frame >= photosAt && (
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 12,
                padding: '12px 20px',
                backgroundColor: 'rgba(0, 229, 160, 0.14)',
                border: `2px solid ${SUCCESS}`,
                borderRadius: 4,
                boxShadow: `4px 4px 0 ${SHADOW}`,
                fontFamily: brandFonts.mono,
                fontSize: 20,
                color: SUCCESS,
                transform: `translateY(${mix(badgeP, 20, 0)}px)`,
                opacity: at(frame, photosAt + 4, 8, ease.out),
              }}
            >
              <span>Salvo em Fotos · Sem marca d&apos;água</span>
            </div>
          )}
        </div>
      )}

      {/* Touch dot aligned to Phone at left=340 (screen left=351, center x=540) */}
      <Pointer
        touch
        start={shareAt - 18}
        exitAt={downloadAt + 16}
        size={56}
        color={CYAN}
        outline={TEXT}
        ring={PINK}
        keys={[
          { f: shareAt - 18, x: 610, y: 760 },
          { f: shareAt - 2, x: 462, y: 632 },
          { f: menuAt - 16, x: 462, y: 632 },
          { f: menuAt - 2, x: 540, y: 892 },
          { f: downloadAt - 14, x: 540, y: 892 },
          { f: downloadAt, x: 540, y: 682 },
        ]}
        clicks={[shareAt - 2, menuAt - 2, downloadAt]}
      />
    </AbsoluteFill>
  );
};
