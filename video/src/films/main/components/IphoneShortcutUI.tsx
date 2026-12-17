import React from 'react';
import { Img, staticFile, useCurrentFrame } from 'remotion';
import { Brand, Icon } from '../../../kit';
import { approach, at, clamp, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import {
  BG,
  BG_DECK,
  BORDER,
  BORDER_HI,
  CAPTURE_STRIP,
  CYAN,
  MUTED,
  ORANGE,
  PINK,
  SHADOW,
  SUCCESS,
  SURFACE,
  SURFACE_HI,
  TEXT,
} from '../tokens';

export type IphoneShortcutProps = {
  /** Frame when Share Sheet opens. */
  shareAt: number;
  /** Frame when DropTape action menu appears after tapping Share icon. */
  menuAt: number;
  /** Frame when "Baixar Vídeo (Melhor)" is tapped and silent progress runs. */
  downloadAt: number;
  /** Frame when Apple Photos grid appears with saved video + carousel. */
  photosAt: number;
};

export const IphoneShortcutUI: React.FC<IphoneShortcutProps> = ({
  shareAt,
  menuAt,
  downloadAt,
  photosAt,
}) => {
  const frame = useCurrentFrame();

  const shareP = frame >= shareAt ? approach(frame, shareAt, 5) : 0;
  const menuP = frame >= menuAt ? approach(frame, menuAt, 4) : 0;
  const dlActive = frame >= downloadAt && frame < photosAt;
  const dlProg = dlActive
    ? at(frame, downloadAt, Math.max(1, photosAt - downloadAt))
    : frame >= photosAt
      ? 1
      : 0;
  const inPhotos = frame >= photosAt;
  const photosP = inPhotos ? approach(frame, photosAt, 4) : 0;
  const showMenuOverlay = frame >= menuAt && frame < photosAt + 10;

  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        backgroundColor: '#0D081C',
        fontFamily: brandFonts.ui,
        color: TEXT,
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* Top Status Bar (cleared below Dynamic Island) */}
      <div
        style={{
          padding: '48px 22px 10px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontSize: 15,
          fontWeight: 600,
          color: TEXT,
        }}
      >
        <span style={{ fontFamily: brandFonts.mono }}>9:41</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
          <Icon name="Wifi" size={16} color={TEXT} />
          <Icon name="Battery" size={18} color={TEXT} />
        </div>
      </div>

      {/* Layer 1: Social video post + Share button */}
      {!inPhotos && (
        <div style={{ padding: '8px 18px 0' }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginBottom: 12,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Brand name="instagram" size={26} />
              <span style={{ fontWeight: 600, fontSize: 18 }}>arcade.visuals</span>
            </div>
            <span
              style={{
                fontFamily: brandFonts.hud,
                fontSize: 13,
                color: PINK,
              }}
            >
              REELS
            </span>
          </div>

          <div
            style={{
              height: 360,
              borderRadius: 12,
              background: 'linear-gradient(155deg, #2C185C 0%, #FF2480 58%, #FF6600 100%)',
              border: `2px solid ${BORDER_HI}`,
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              padding: 16,
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span
                style={{
                  fontFamily: brandFonts.hud,
                  fontSize: 14,
                  padding: '4px 9px',
                  backgroundColor: 'rgba(16, 9, 34, 0.78)',
                  borderRadius: 4,
                  color: CYAN,
                }}
              >
                4K HDR
              </span>
              <Icon name="Play" size={26} color={TEXT} />
            </div>
            <div>
              <div style={{ fontFamily: brandFonts.display, fontWeight: 700, fontSize: 25 }}>
                Synthwave Studio Session
              </div>
              <div style={{ fontSize: 16, color: 'rgba(247,242,255,0.85)', marginTop: 2 }}>
                04:18 · Carrossel + Vídeo
              </div>
            </div>
          </div>

          {/* Action bar with Share icon highlighted */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginTop: 14,
              padding: '10px 6px',
            }}
          >
            <div style={{ display: 'flex', gap: 18 }}>
              <Icon name="Heart" size={24} color={TEXT} />
              <Icon name="MessageCircle" size={24} color={TEXT} />
              <div
                style={{
                  padding: 6,
                  margin: -6,
                  borderRadius: 8,
                  backgroundColor:
                    frame >= shareAt - 10 && frame < shareAt + 6
                      ? 'rgba(0, 240, 255, 0.25)'
                      : 'transparent',
                }}
              >
                <Icon
                  name="Share"
                  size={24}
                  color={frame >= shareAt - 12 ? CYAN : TEXT}
                />
              </div>
            </div>
            <Icon name="Bookmark" size={24} color={TEXT} />
          </div>
        </div>
      )}

      {/* Layer 2: iOS Share Sheet */}
      {frame >= shareAt && frame < menuAt && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 495,
            backgroundColor: BG_DECK,
            borderTop: `3px solid ${BORDER_HI}`,
            borderTopLeftRadius: 24,
            borderTopRightRadius: 24,
            padding: '14px 18px 24px',
            transform: `translateY(${mix(shareP, 420, 0)}px)`,
            display: 'flex',
            flexDirection: 'column',
            gap: 16,
          }}
        >
          <div
            style={{
              width: 44,
              height: 5,
              borderRadius: 3,
              backgroundColor: BORDER_HI,
              alignSelf: 'center',
            }}
          />
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <Img
              src={staticFile('brand/logo-128.png')}
              alt=""
              style={{ width: 44, height: 44, imageRendering: 'pixelated', borderRadius: 8 }}
            />
            <div>
              <div style={{ fontWeight: 600, fontSize: 18 }}>Synthwave Studio Session</div>
              <div style={{ fontSize: 15, color: MUTED }}>instagram.com/reel/...</div>
            </div>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '1fr 1fr 1fr 1fr',
              gap: 12,
              paddingTop: 6,
            }}
          >
            {[
              { label: 'AirDrop', bg: '#1F2937', icon: 'Radio' as const },
              { label: 'Mensagens', bg: '#15803D', icon: 'MessageSquare' as const },
              { label: 'Copiar', bg: SURFACE, icon: 'Copy' as const },
              { label: 'Arquivos', bg: '#1D4ED8', icon: 'Folder' as const },
            ].map((item) => (
              <div
                key={item.label}
                style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}
              >
                <div
                  style={{
                    width: 58,
                    height: 58,
                    borderRadius: 14,
                    backgroundColor: item.bg,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <Icon name={item.icon} size={24} color={TEXT} />
                </div>
                <span style={{ fontSize: 13, color: MUTED }}>{item.label}</span>
              </div>
            ))}
          </div>

          {/* DropTape Action Row */}
          <div
            style={{
              backgroundColor: SURFACE_HI,
              border: `2px solid ${CYAN}`,
              borderRadius: 12,
              padding: '14px 16px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              boxShadow: `4px 4px 0 ${SHADOW}`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 10,
                  backgroundColor: '#2C185C',
                  border: `2px solid ${PINK}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Img
                  src={staticFile('brand/logo-128.png')}
                  alt="DropTape"
                  style={{ width: 30, height: 30, imageRendering: 'pixelated' }}
                />
              </div>
              <div>
                <div
                  style={{
                    fontFamily: brandFonts.display,
                    fontWeight: 700,
                    fontSize: 22,
                    color: TEXT,
                  }}
                >
                  Drop<span style={{ color: PINK }}>Tape</span>
                </div>
                <div style={{ fontSize: 14, color: CYAN }}>Atalho · Sem anúncios</div>
              </div>
            </div>
            <Icon name="ChevronRight" size={22} color={CYAN} />
          </div>
        </div>
      )}

      {/* Layer 3: DropTape Shortcut v1.1 Compact Menu + Silent Progress */}
      {showMenuOverlay && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundColor: `rgba(10, 5, 22, ${0.88 * at(frame, menuAt, 8)})`,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'flex-end',
            padding: 18,
          }}
        >
          <div
            style={{
              backgroundColor: BG_DECK,
              border: `2px solid ${BORDER_HI}`,
              borderRadius: 18,
              padding: 18,
              transform: `translateY(${mix(menuP, 260, 0)}px)`,
              display: 'flex',
              flexDirection: 'column',
              gap: 10,
              boxShadow: `6px 6px 0 ${SHADOW}`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
              <Img
                src={staticFile('brand/logo-128.png')}
                alt=""
                style={{ width: 32, height: 32, imageRendering: 'pixelated' }}
              />
              <div style={{ fontFamily: brandFonts.display, fontWeight: 700, fontSize: 22 }}>
                Drop<span style={{ color: PINK }}>Tape</span>
              </div>
            </div>

            {[
              { label: 'Baixar Vídeo (Melhor)', icon: 'Film' as const, primary: true },
              { label: 'Vídeo Leve (720p)', icon: 'Smartphone' as const, primary: false },
              { label: 'Só Áudio (MP3)', icon: 'Music' as const, primary: false },
              { label: 'Mais opções...', icon: 'Settings' as const, primary: false },
            ].map((opt) => (
              <div
                key={opt.label}
                style={{
                  backgroundColor: opt.primary
                    ? dlActive
                      ? ORANGE
                      : SURFACE_HI
                    : SURFACE,
                  border: `2px solid ${opt.primary ? CYAN : BORDER}`,
                  borderRadius: 10,
                  padding: '13px 14px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  fontWeight: 600,
                  fontSize: 18,
                  color: TEXT,
                }}
              >
                <Icon
                  name={opt.icon}
                  size={20}
                  color={opt.primary ? (dlActive ? TEXT : CYAN) : MUTED}
                />
                <span>{opt.label}</span>
              </div>
            ))}

            {dlActive && (
              <div style={{ marginTop: 6 }}>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontFamily: brandFonts.mono,
                    fontSize: 15,
                    color: CYAN,
                    marginBottom: 6,
                  }}
                >
                  <span>Salvando em segundo plano...</span>
                  <span>{Math.round(dlProg * 100)}%</span>
                </div>
                <div
                  style={{
                    height: 8,
                    borderRadius: 4,
                    backgroundColor: BG,
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      width: `${Math.round(dlProg * 100)}%`,
                      height: '100%',
                      background: CAPTURE_STRIP,
                    }}
                  />
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Layer 4: Apple Photos — Saved Video + Carousel */}
      {inPhotos && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: 76,
            bottom: 0,
            backgroundColor: '#0D081C',
            padding: '10px 18px 20px',
            display: 'flex',
            flexDirection: 'column',
            gap: 14,
            transform: `translateY(${mix(photosP, 760, 0)}px)`,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontFamily: brandFonts.display, fontWeight: 700, fontSize: 28 }}>
              Fotos
            </div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 6,
                padding: '5px 10px',
                borderRadius: 6,
                backgroundColor: 'rgba(0, 229, 160, 0.16)',
                border: `2px solid ${SUCCESS}`,
                fontFamily: brandFonts.hud,
                fontSize: 13,
                color: SUCCESS,
              }}
            >
              <Icon name="Check" size={14} color={SUCCESS} />
              SALVO
            </div>
          </div>

          {/* Hero Saved Video Tile (dive target!) */}
          <div
            style={{
              height: 360,
              borderRadius: 12,
              background: 'linear-gradient(135deg, #2C185C 0%, #FF2480 56%, #FF6600 100%)',
              border: `3px solid ${SUCCESS}`,
              padding: 16,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              boxShadow: `4px 4px 0 ${SHADOW}`,
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span
                style={{
                  fontFamily: brandFonts.mono,
                  fontSize: 15,
                  padding: '4px 9px',
                  borderRadius: 4,
                  backgroundColor: 'rgba(16, 9, 34, 0.85)',
                  color: SUCCESS,
                }}
              >
                4K · H.264
              </span>
              <span
                style={{
                  fontFamily: brandFonts.mono,
                  fontSize: 15,
                  padding: '4px 9px',
                  borderRadius: 4,
                  backgroundColor: 'rgba(16, 9, 34, 0.85)',
                  color: TEXT,
                }}
              >
                04:18
              </span>
            </div>

            <div>
              <div style={{ fontFamily: brandFonts.display, fontWeight: 700, fontSize: 26 }}>
                Synthwave Studio Session
              </div>
              <div style={{ fontSize: 16, color: 'rgba(247,242,255,0.9)', marginTop: 4 }}>
                Sem marca d&apos;água · Pronto no Fotos
              </div>
            </div>
          </div>

          {/* Carousel photos row */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 10 }}>
            {[
              { tag: 'FOTO 1', grad: 'linear-gradient(135deg, #180E32, #00F0FF)' },
              { tag: 'FOTO 2', grad: 'linear-gradient(135deg, #2C185C, #FF2480)' },
              { tag: 'MP3', grad: 'linear-gradient(135deg, #221349, #FF6600)' },
            ].map((item) => (
              <div
                key={item.tag}
                style={{
                  height: 112,
                  borderRadius: 8,
                  background: item.grad,
                  border: `2px solid ${BORDER_HI}`,
                  padding: 8,
                  display: 'flex',
                  alignItems: 'flex-end',
                }}
              >
                <span
                  style={{
                    fontFamily: brandFonts.hud,
                    fontSize: 12,
                    padding: '2px 6px',
                    borderRadius: 2,
                    backgroundColor: 'rgba(16, 9, 34, 0.82)',
                    color: TEXT,
                  }}
                >
                  {item.tag}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
