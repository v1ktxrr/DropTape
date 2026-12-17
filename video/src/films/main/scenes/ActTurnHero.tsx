import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { ChromaHit, CornerLine, IsoFloor } from '../../../kit';
import { approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import { BG, BORDER, CAPTURE_STRIP, CYAN, PINK, SHADOW, SURFACE_HI, TEXT } from '../tokens';

export const ActTurnHero: React.FC<{ start: number }> = ({ start }) => {
  const frame = useCurrentFrame();

  const logoP = approach(frame, start + 2, 5);
  const wordP = approach(frame, start + 10, 5);
  const stripP = at(frame, start + 8, 16, ease.out);
  const idle = live(frame, { drift: 5, push: 0.008, start: start + 18, seed: 7 });

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <IsoFloor
        at={start}
        dur={18}
        field={BG}
        line="#271654"
        cell={1 / 6}
        pan={[0.25, 0.12]}
        tilt={60}
        turn={-16}
        tiles={[
          { x: -2, y: -1, w: 1, h: 1, color: '#1B1038', lift: 0.08 },
          { x: 2, y: -1, w: 1, h: 1, color: '#221349', lift: 0.12 },
          { x: -1, y: 1, w: 1, h: 1, color: '#2C185C', lift: 0.1 },
          { x: 1, y: 1, w: 1, h: 1, color: '#180E32', lift: 0.06 },
        ]}
      />

      <AbsoluteFill
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          transform: idle.transform,
        }}
      >
        {/* Pixel-Art Cassette Emblem + Tile anchor for WindowOpen */}
        <div
          style={{
            width: 240,
            height: 240,
            borderRadius: 8,
            backgroundColor: SURFACE_HI,
            border: `4px solid ${BORDER}`,
            boxShadow: `10px 10px 0 ${SHADOW}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `translateY(${mix(logoP, -110, 0)}px) scale(${mix(logoP, 1.24, 1)})`,
            position: 'relative',
          }}
        >
          <ChromaHit at={start + 3} px={12} frames={2}>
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
                style={{ width: 196, height: 196, imageRendering: 'pixelated', display: 'block' }}
              />
            </div>
          </ChromaHit>
        </div>

        {/* Wordmark DropTape */}
        <div
          style={{
            marginTop: 28,
            fontFamily: brandFonts.display,
            fontWeight: 700,
            fontSize: 96,
            lineHeight: 1,
            letterSpacing: '-0.02em',
            transform: `translateY(${mix(wordP, 48, 0)}px)`,
            opacity: at(frame, start + 8, 6, ease.out),
          }}
        >
          <span style={{ color: TEXT }}>Drop</span>
          <span style={{ color: PINK }}>Tape</span>
        </div>

        {/* Signature Capture Strip */}
        <div
          style={{
            marginTop: 22,
            width: 560,
            height: 8,
            backgroundColor: SHADOW,
            borderRadius: 2,
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              width: `${stripP * 100}%`,
              height: '100%',
              background: CAPTURE_STRIP,
            }}
          />
        </div>

        {/* Framed Promise via CornerLine */}
        <div style={{ marginTop: 44, position: 'relative', width: 960, height: 96 }}>
          <CornerLine
            text="100% local · Sem anúncios"
            at={start + 26}
            gap={6}
            size={54}
            weight={500}
            font={brandFonts.ui}
            color={TEXT}
            tint={CYAN}
            mark="square"
            markColor={CYAN}
            flash={PINK}
            x={480}
            y={48}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
