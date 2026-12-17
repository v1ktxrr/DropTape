import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Camera, DotLattice, Icon, Pointer, RiseLine } from '../../../kit';
import { accel, approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import {
  BG,
  BG_DECK,
  BORDER,
  BORDER_HI,
  ERROR,
  MUTED,
  SHADOW,
  SUCCESS,
  SURFACE,
  TEXT,
  WARNING,
} from '../tokens';

export const ActProblem: React.FC<{ turnAt: number }> = ({ turnAt }) => {
  const frame = useCurrentFrame();

  // Frame 0 is already moving: camera gently pushes into the shady downloader page,
  // then pulls slightly back to frame the stacked pop-ups and the VP9 black-screen error.
  const camKeys = [
    { f: 0, x: 0, y: 18, zoom: 1.08, rx: 2 },
    { f: 47, x: -30, y: 0, zoom: 1.02, rx: 0, curve: ease.out },
    { f: 142, x: 0, y: -24, zoom: 0.98, rx: 0, curve: ease.inOut },
    { f: turnAt, x: 0, y: -12, zoom: 1.01, rx: 0, curve: ease.glide },
  ];

  const pop1 = frame >= 47 ? approach(frame, 47, 5) : 0;
  const pop2 = frame >= 84 ? approach(frame, 84, 5) : 0;
  const errModal = frame >= 108 ? approach(frame, 108, 5) : 0;

  // Exit browser & pop-up chaos cleanly downward before the editorial statement lands
  // so no dimmed UI sits behind the text (taste.md #4/#5).
  const chaosExit = accel(frame, 136, 12);
  const statementIdle = live(frame, { drift: 4, push: 0.006, start: 154, seed: 3 });

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <DotLattice
        ground={BG}
        color={MUTED}
        shape="square"
        base={0.06}
        lit={0.18}
        pools={2}
      />

      {frame < 149 && (
        <Camera keys={camKeys} perspective={2200}>
          <AbsoluteFill
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transform: `translateY(${chaosExit * 1050}px)`,
            }}
          >
          {/* Shady Generic Downloader Browser */}
          <div
            style={{
              width: 1120,
              backgroundColor: BG_DECK,
              border: `3px solid ${BORDER}`,
              borderRadius: 4,
              boxShadow: `8px 8px 0 ${SHADOW}`,
              overflow: 'hidden',
              position: 'relative',
              fontFamily: brandFonts.ui,
            }}
          >
            {/* Browser Top Chrome */}
            <div
              style={{
                padding: '14px 20px',
                backgroundColor: '#140B29',
                borderBottom: `2px solid ${BORDER}`,
                display: 'flex',
                alignItems: 'center',
                gap: 14,
              }}
            >
              <div style={{ display: 'flex', gap: 8 }}>
                <span style={{ width: 12, height: 12, borderRadius: 2, backgroundColor: ERROR }} />
                <span style={{ width: 12, height: 12, borderRadius: 2, backgroundColor: WARNING }} />
                <span style={{ width: 12, height: 12, borderRadius: 2, backgroundColor: MUTED }} />
              </div>
              <div
                style={{
                  flex: 1,
                  backgroundColor: SURFACE,
                  border: `2px solid ${BORDER}`,
                  borderRadius: 2,
                  padding: '8px 14px',
                  fontFamily: brandFonts.mono,
                  fontSize: 18,
                  color: MUTED,
                }}
              >
                baixar-video-gratis-hd.xyz/watch?v=tape4k
              </div>
            </div>

            {/* Browser Body */}
            <div
              style={{
                padding: '38px 44px',
                display: 'flex',
                flexDirection: 'column',
                gap: 22,
                minHeight: 460,
                position: 'relative',
              }}
            >
              <div style={{ fontSize: 28, fontWeight: 700, color: TEXT }}>
                Cole o link para baixar em HD
              </div>

              <div style={{ display: 'flex', gap: 14 }}>
                <div
                  style={{
                    flex: 1,
                    backgroundColor: SURFACE,
                    border: `2px solid ${BORDER_HI}`,
                    borderRadius: 2,
                    padding: '16px 18px',
                    fontFamily: brandFonts.mono,
                    fontSize: 22,
                    color: TEXT,
                  }}
                >
                  https://youtube.com/watch?v=tape4k
                </div>
                <div
                  style={{
                    backgroundColor: '#1E8E5A',
                    borderRadius: 2,
                    padding: '16px 28px',
                    fontSize: 22,
                    fontWeight: 700,
                    color: TEXT,
                    transform: `scale(${1 - (at(frame, 36, 3, ease.out) - at(frame, 39, 6, ease.out)) * 0.05})`,
                  }}
                >
                  Download HD
                </div>
              </div>

              {/* Fake Ad Pop-up 1 */}
              {frame >= 47 && (
                <div
                  style={{
                    position: 'absolute',
                    left: 64,
                    top: 165,
                    width: 470,
                    backgroundColor: '#2A1024',
                    border: `3px solid ${ERROR}`,
                    borderRadius: 4,
                    padding: '20px 24px',
                    boxShadow: `6px 6px 0 ${SHADOW}`,
                    transform: `translateY(${mix(pop1, 140, 0)}px) scale(${mix(pop1, 0.9, 1)})`,
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      marginBottom: 10,
                    }}
                  >
                    <span
                      style={{
                        fontFamily: brandFonts.hud,
                        fontSize: 15,
                        color: WARNING,
                      }}
                    >
                      ANÚNCIO · REDIRECIONANDO
                    </span>
                    <Icon name="X" size={20} color={MUTED} />
                  </div>
                  <div style={{ fontSize: 26, fontWeight: 700, color: TEXT }}>
                    BAIXAR AGORA (480p)
                  </div>
                  <div style={{ fontSize: 18, color: '#F3A6B8', marginTop: 6 }}>
                    Inclui marca d&apos;água · Servidor externo
                  </div>
                </div>
              )}

              {/* Fake Ad Pop-up 2 */}
              {frame >= 84 && (
                <div
                  style={{
                    position: 'absolute',
                    right: 70,
                    top: 120,
                    width: 450,
                    backgroundColor: '#2A1E0E',
                    border: `3px solid ${WARNING}`,
                    borderRadius: 4,
                    padding: '20px 24px',
                    boxShadow: `6px 6px 0 ${SHADOW}`,
                    transform: `translateY(${mix(pop2, 120, 0)}px) scale(${mix(pop2, 0.92, 1)})`,
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <Icon name="AlertTriangle" size={24} color={WARNING} />
                    <span style={{ fontSize: 24, fontWeight: 700, color: TEXT }}>
                      Permitir notificações
                    </span>
                  </div>
                  <div style={{ fontSize: 18, color: '#FDE0A6', marginTop: 8 }}>
                    Clique em Aceitar para liberar o link
                  </div>
                </div>
              )}

              {/* Broken VP9 QuickTime Player Error */}
              {frame >= 108 && (
                <div
                  style={{
                    position: 'absolute',
                    left: 250,
                    top: 235,
                    width: 620,
                    backgroundColor: '#0A0614',
                    border: `3px solid ${ERROR}`,
                    borderRadius: 4,
                    padding: '24px 28px',
                    boxShadow: `8px 8px 0 ${SHADOW}`,
                    transform: `translateY(${mix(errModal, 110, 0)}px) scale(${mix(errModal, 0.92, 1)})`,
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      marginBottom: 14,
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <Icon name="VideoOff" size={24} color={ERROR} />
                      <span
                        style={{
                          fontFamily: brandFonts.mono,
                          fontSize: 20,
                          color: ERROR,
                          fontWeight: 600,
                        }}
                      >
                        QuickTime Player · Erro de codec
                      </span>
                    </div>
                    <span style={{ fontFamily: brandFonts.hud, fontSize: 14, color: ERROR }}>
                      VP9 / OPUS
                    </span>
                  </div>
                  <div
                    style={{
                      height: 92,
                      backgroundColor: '#040208',
                      border: `2px solid ${BORDER}`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: 24,
                      color: MUTED,
                      gap: 10,
                    }}
                  >
                    <Icon name="Ban" size={22} color={ERROR} />
                    <span>Tela preta · Arquivo incompatível</span>
                  </div>
                </div>
              )}
            </div>
          </div>
          {/* Desktop Pointer clicking shady download button early (inside Camera) */}
          <Pointer
            start={6}
            exitAt={48}
            size={54}
            color="#111216"
            outline={TEXT}
            ring={ERROR}
            keys={[
              { f: 6, x: 1020, y: 690 },
              { f: 38, x: 1365, y: 492 },
            ]}
            clicks={[38]}
          />
        </AbsoluteFill>
      </Camera>
      )}

      {/* Clean Editorial Statement before the Drop */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          pointerEvents: 'none',
          transform: frame >= 154 ? statementIdle.transform : undefined,
        }}
      >
        <RiseLine
          text="Baixar um vídeo não devia ser assim"
          at={142}
          gap={4}
          dur={14}
          size={68}
          weight={600}
          font={brandFonts.ui}
          color={TEXT}
          born={ERROR}
          y={540}
        />
      </div>
    </AbsoluteFill>
  );
};
