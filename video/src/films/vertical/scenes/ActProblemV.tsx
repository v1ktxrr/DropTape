import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Camera, CornerMarks, DotLattice, Icon, Pointer, RiseLine } from '../../../kit';
import { accel, approach, at, ease, live, mix } from '../../../kit/motion';
import { brandFonts } from '../../main/brandFonts';
import {
  BG,
  BG_DECK,
  BORDER,
  BORDER_HI,
  ERROR,
  MUTED,
  SHADOW,
  SURFACE,
  TEXT,
  WARNING,
} from '../../main/tokens';

export const ActProblemV: React.FC<{ turnAt: number }> = ({ turnAt }) => {
  const frame = useCurrentFrame();

  const camKeys = [
    { f: 0, x: 0, y: -24, zoom: 1.07, rx: 1.5 },
    { f: 47, x: 0, y: 0, zoom: 1.01, rx: 0, curve: ease.out },
    { f: 136, x: 0, y: 12, zoom: 0.99, rx: 0, curve: ease.inOut },
  ];

  const pop1 = frame >= 47 ? approach(frame, 47, 5) : 0;
  const pop2 = frame >= 84 ? approach(frame, 84, 5) : 0;
  const errModal = frame >= 108 ? approach(frame, 108, 5) : 0;

  const chaosExit = accel(frame, 136, 16);
  const statementCam = [
    { f: 138, x: 0, y: 36, zoom: 0.90 },
    { f: turnAt, x: 0, y: -18, zoom: 1.08, curve: ease.glide },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <DotLattice
        ground={BG}
        color={MUTED}
        shape="square"
        base={0.07}
        lit={0.28}
        pools={2}
      />

      {frame < 148 && (
        <Camera keys={camKeys} perspective={2200}>
          <AbsoluteFill
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transform: `translateY(${chaosExit * 1500}px)`,
            }}
          >
            {/* Shady Generic Downloader Browser tailored for 1080x1920 */}
            <div
              style={{
                width: 820,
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
                  padding: '14px 18px',
                  backgroundColor: '#140B29',
                  borderBottom: `2px solid ${BORDER}`,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                }}
              >
                <div style={{ display: 'flex', gap: 7 }}>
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
                    padding: '8px 12px',
                    fontFamily: brandFonts.mono,
                    fontSize: 17,
                    color: MUTED,
                    whiteSpace: 'nowrap',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                  }}
                >
                  baixar-video-gratis-hd.xyz/watch?v=tape4k
                </div>
              </div>

              {/* Browser Body */}
              <div
                style={{
                  padding: '32px 34px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 18,
                  minHeight: 620,
                  position: 'relative',
                }}
              >
                <div style={{ fontSize: 28, fontWeight: 700, color: TEXT }}>
                  Cole o link para baixar em HD
                </div>

                <div
                  style={{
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
                    padding: '17px 26px',
                    fontSize: 24,
                    fontWeight: 700,
                    color: TEXT,
                    textAlign: 'center',
                    transform: `scale(${1 - (at(frame, 36, 3, ease.out) - at(frame, 39, 6, ease.out)) * 0.04})`,
                  }}
                >
                  Download HD
                </div>

                {/* Fake Ad Pop-up 1 */}
                {frame >= 47 && (
                  <div
                    style={{
                      position: 'absolute',
                      left: 44,
                      top: 235,
                      width: 630,
                      backgroundColor: '#2A1024',
                      border: `3px solid ${ERROR}`,
                      borderRadius: 4,
                      padding: '20px 24px',
                      boxShadow: `6px 6px 0 ${SHADOW}`,
                      transform: `translateY(${mix(pop1, 160, 0)}px) scale(${mix(pop1, 0.9, 1)})`,
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        marginBottom: 8,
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
                      right: 44,
                      top: 330,
                      width: 560,
                      backgroundColor: '#2A1E0E',
                      border: `3px solid ${WARNING}`,
                      borderRadius: 4,
                      padding: '20px 24px',
                      boxShadow: `6px 6px 0 ${SHADOW}`,
                      transform: `translateY(${mix(pop2, 130, 0)}px) scale(${mix(pop2, 0.92, 1)})`,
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
                      left: 55,
                      top: 445,
                      width: 710,
                      backgroundColor: '#0A0614',
                      border: `3px solid ${ERROR}`,
                      borderRadius: 4,
                      padding: '22px 24px',
                      boxShadow: `8px 8px 0 ${SHADOW}`,
                      transform: `translateY(${mix(errModal, 120, 0)}px) scale(${mix(errModal, 0.92, 1)})`,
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
                          QuickTime · Erro de codec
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

            {/* Desktop Pointer clicking shady Download HD button */}
            <Pointer
              start={6}
              exitAt={48}
              size={56}
              color="#111216"
              outline={TEXT}
              ring={ERROR}
              keys={[
                { f: 6, x: 350, y: 1120 },
                { f: 38, x: 590, y: 890 },
              ]}
              clicks={[38]}
            />
          </AbsoluteFill>
        </Camera>
      )}

      {/* Clean Editorial Statement before the Drop with steady camera push */}
      <Camera keys={statementCam} perspective={2200}>
        <AbsoluteFill
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            pointerEvents: 'none',
          }}
        >
          <div style={{ position: 'relative', width: 880, height: 220 }}>
            <CornerMarks
              w={860}
              h={200}
              inset={10}
              size={14}
              color={ERROR}
              shape="bracket"
              appear={150}
              x={440}
              y={110}
            />
            <RiseLine
              text="Baixar um vídeo não devia ser assim"
              at={138}
              gap={4}
              dur={14}
              maxWidth={820}
              size={58}
              weight={600}
              font={brandFonts.ui}
              color={TEXT}
              born={ERROR}
              x={440}
              y={110}
            />
          </div>
        </AbsoluteFill>
      </Camera>
    </AbsoluteFill>
  );
};
