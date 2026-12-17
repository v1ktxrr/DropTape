import React from 'react';
import { Img, staticFile, useCurrentFrame } from 'remotion';
import { Icon } from '../../../kit';
import { at, clamp, ease, mix } from '../../../kit/motion';
import { brandFonts } from '../brandFonts';
import {
  AMBER,
  BG_DECK,
  BORDER,
  BORDER_HI,
  CAPTURE_STRIP,
  CYAN,
  MUTED,
  ORANGE,
  PINK,
  PIXEL_SHADOW_COLOR,
  RADIUS_MD,
  RADIUS_SM,
  SHADOW,
  SUCCESS,
  SURFACE,
  SURFACE_HI,
  TEXT,
} from './popupStyles';

export type ArcadeDeckProps = {
  /** Frame when user hovers/selects Máxima preset (highlighted in cyan). */
  selectMaxAt?: number;
  /** Frame when "Baixar vídeo" button is pressed (dips 3px). */
  clickDownloadAt?: number;
  /** Frame when progress reaches 100% and H.264+AAC QuickTime Ready badge turns mint. */
  doneAt?: number;
  /** Width of the popup container in px (default 700 so every UI label is crisp & legible). */
  w?: number;
};

export const ArcadeDeckPopup: React.FC<ArcadeDeckProps> = ({
  selectMaxAt = 378,
  clickDownloadAt = 434,
  doneAt = 516,
  w = 700,
}) => {
  const frame = useCurrentFrame();

  const downloading = frame >= clickDownloadAt + 4 && frame < doneAt;
  const done = frame >= doneAt;
  const progress = done
    ? 1
    : frame >= clickDownloadAt + 4
      ? at(frame, clickDownloadAt + 4, Math.max(1, doneAt - (clickDownloadAt + 4)), ease.out)
      : 0;

  const pressDown =
    at(frame, clickDownloadAt - 2, 3, ease.out) -
    at(frame, clickDownloadAt + 2, 8, ease.out);
  const maxSelected = frame >= selectMaxAt;

  const barPct = downloading ? Math.round(progress * 100) : done ? 100 : 12;

  return (
    <div
      style={{
        width: w,
        backgroundColor: BG_DECK,
        border: `3px solid ${BORDER_HI}`,
        borderRadius: RADIUS_MD,
        boxShadow: `8px 8px 0 ${PIXEL_SHADOW_COLOR}`,
        overflow: 'hidden',
        fontFamily: brandFonts.ui,
        color: TEXT,
        position: 'relative',
      }}
    >
      {/* Capture Strip Header */}
      <div
        style={{
          padding: '18px 24px 16px',
          backgroundColor: BG_DECK,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <Img
            src={staticFile('brand/logo-128.png')}
            alt="DropTape"
            style={{ width: 40, height: 40, imageRendering: 'pixelated', display: 'block' }}
          />
          <div
            style={{
              fontFamily: brandFonts.display,
              fontWeight: 700,
              fontSize: 32,
              lineHeight: 1,
              letterSpacing: '-0.01em',
            }}
          >
            <span style={{ color: TEXT }}>Drop</span>
            <span style={{ color: PINK }}>Tape</span>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div
            style={{
              fontFamily: brandFonts.hud,
              fontSize: 16,
              padding: '7px 12px',
              borderRadius: RADIUS_SM,
              border: `2px solid ${BORDER}`,
              backgroundColor: SURFACE,
              color: CYAN,
              letterSpacing: '0.03em',
            }}
          >
            2 STREAMS
          </div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              fontFamily: brandFonts.mono,
              fontSize: 16,
              padding: '7px 12px',
              borderRadius: RADIUS_SM,
              border: `2px solid ${BORDER}`,
              backgroundColor: SURFACE,
              color: TEXT,
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 1,
                backgroundColor: done ? SUCCESS : CYAN,
                display: 'inline-block',
              }}
            />
            yt-dlp 2026.11
          </div>
        </div>
      </div>

      {/* Signature Capture Strip */}
      <div
        style={{
          height: 6,
          width: '100%',
          backgroundColor: SHADOW,
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${barPct}%`,
            background: done ? SUCCESS : CAPTURE_STRIP,
          }}
        />
      </div>

      {/* Tabs */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr 1fr',
          backgroundColor: BG_DECK,
          borderBottom: `2px solid ${BORDER}`,
        }}
      >
        {[
          { label: 'Capturar', icon: 'Download' as const, active: true },
          { label: 'Fila', icon: 'List' as const, badge: downloading ? '1' : undefined },
          { label: 'Ajustes', icon: 'Settings' as const },
        ].map((tab) => (
          <div
            key={tab.label}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 10,
              padding: '13px 12px',
              fontFamily: brandFonts.display,
              fontWeight: 600,
              fontSize: 21,
              color: tab.active ? CYAN : MUTED,
              borderBottom: tab.active ? `3px solid ${CYAN}` : '3px solid transparent',
              backgroundColor: tab.active ? 'rgba(0, 240, 255, 0.06)' : 'transparent',
            }}
          >
            <Icon name={tab.icon} size={20} color={tab.active ? CYAN : MUTED} />
            <span>{tab.label}</span>
            {tab.badge && (
              <span
                style={{
                  fontFamily: brandFonts.hud,
                  fontSize: 14,
                  padding: '2px 7px',
                  borderRadius: 2,
                  backgroundColor: PINK,
                  color: TEXT,
                }}
              >
                {tab.badge}
              </span>
            )}
          </div>
        ))}
      </div>

      {/* Main Content */}
      <div style={{ padding: '20px 24px 24px', display: 'flex', flexDirection: 'column', gap: 16 }}>
        {/* URL row */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: 18, color: MUTED, fontWeight: 500 }}>
              Endereço do vídeo ou página
            </span>
            <span
              style={{
                fontFamily: brandFonts.hud,
                fontSize: 14,
                padding: '3px 9px',
                borderRadius: 2,
                border: `2px solid ${BORDER}`,
                backgroundColor: SURFACE,
                color: PINK,
              }}
            >
              YOUTUBE
            </span>
          </div>
          <div style={{ display: 'flex', gap: 10 }}>
            <div
              style={{
                flex: 1,
                backgroundColor: SURFACE,
                border: `2px solid ${BORDER}`,
                borderRadius: RADIUS_SM,
                padding: '11px 14px',
                fontFamily: brandFonts.mono,
                fontSize: 18,
                color: TEXT,
                whiteSpace: 'nowrap',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
              }}
            >
              https://youtube.com/watch?v=tape4k
            </div>
            <div
              style={{
                backgroundColor: SURFACE_HI,
                border: `2px solid ${BORDER_HI}`,
                borderRadius: RADIUS_SM,
                padding: '11px 18px',
                fontFamily: brandFonts.display,
                fontWeight: 600,
                fontSize: 20,
                color: TEXT,
                boxShadow: `3px 3px 0 ${SHADOW}`,
              }}
            >
              Analisar
            </div>
          </div>
        </div>

        {/* Probe Card */}
        <div
          style={{
            backgroundColor: SURFACE,
            border: `2px solid ${BORDER}`,
            borderRadius: RADIUS_SM,
            padding: 14,
            display: 'flex',
            gap: 16,
            alignItems: 'center',
            boxShadow: `3px 3px 0 ${SHADOW}`,
          }}
        >
          <div
            style={{
              width: 132,
              height: 82,
              borderRadius: RADIUS_SM,
              background: 'linear-gradient(135deg, #2C185C 0%, #FF2480 58%, #FF6600 100%)',
              border: `2px solid ${BORDER_HI}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: brandFonts.hud,
              fontSize: 17,
              color: TEXT,
              flexShrink: 0,
            }}
          >
            4K HDR
          </div>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div
              style={{
                fontWeight: 600,
                fontSize: 21,
                color: TEXT,
                whiteSpace: 'nowrap',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
              }}
            >
              Synthwave Studio Session
            </div>
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                fontSize: 17,
                color: MUTED,
                marginTop: 4,
              }}
            >
              <span>Arcade Visuals</span>
              <span style={{ fontFamily: brandFonts.mono }}>04:18</span>
            </div>
            <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
              {['2160p', '1080p', 'H.264', 'AAC'].map((chip, idx) => (
                <span
                  key={chip}
                  style={{
                    fontFamily: brandFonts.mono,
                    fontSize: 15,
                    padding: '3px 8px',
                    borderRadius: 2,
                    border: `2px solid ${idx === 0 ? CYAN : BORDER}`,
                    backgroundColor: BG_DECK,
                    color: idx === 0 ? CYAN : TEXT,
                  }}
                >
                  {chip}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Presets */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
          {[
            { id: 'max', title: 'Máxima', desc: '4K vídeo + áudio', active: maxSelected },
            { id: 'edit', title: '1080p Edit', desc: 'H.264 + AAC p/ editor', active: false },
            { id: '720', title: '720p Leve', desc: 'Arquivo compacto', active: false },
            { id: 'audio', title: 'Só áudio', desc: 'MP3 alta qualidade', active: false },
          ].map((preset) => (
            <div
              key={preset.id}
              style={{
                backgroundColor: preset.active ? SURFACE_HI : SURFACE,
                border: `2px solid ${preset.active ? CYAN : BORDER}`,
                borderRadius: RADIUS_SM,
                padding: '11px 14px',
                boxShadow: preset.active
                  ? `0 0 0 1px ${CYAN}, 3px 3px 0 ${SHADOW}`
                  : `3px 3px 0 ${SHADOW}`,
              }}
            >
              <div
                style={{
                  fontFamily: brandFonts.display,
                  fontWeight: 700,
                  fontSize: 22,
                  color: preset.active ? CYAN : TEXT,
                }}
              >
                {preset.title}
              </div>
              <div style={{ fontSize: 16, color: MUTED, marginTop: 2 }}>{preset.desc}</div>
            </div>
          ))}
        </div>

        {/* Session Toggle */}
        <div
          style={{
            backgroundColor: SURFACE,
            border: `2px solid ${BORDER}`,
            borderRadius: RADIUS_SM,
            padding: '11px 16px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ fontWeight: 600, fontSize: 19, color: TEXT }}>
              Usar sessão do navegador
            </div>
            <div style={{ fontSize: 16, color: MUTED }}>
              Cookies temporários 100% locais
            </div>
          </div>
          <div
            style={{
              width: 54,
              height: 28,
              borderRadius: 2,
              backgroundColor: 'rgba(0, 240, 255, 0.2)',
              border: `2px solid ${CYAN}`,
              position: 'relative',
              flexShrink: 0,
            }}
          >
            <div
              style={{
                width: 20,
                height: 20,
                borderRadius: 2,
                backgroundColor: CYAN,
                position: 'absolute',
                right: 3,
                top: 2,
              }}
            />
          </div>
        </div>

        {/* Primary CTA / Active Progress / Done */}
        {!downloading && !done && (
          <div
            style={{
              backgroundColor: ORANGE,
              borderTop: `3px solid ${AMBER}`,
              borderBottom: `4px solid #9E124D`,
              borderRadius: RADIUS_SM,
              padding: '15px 20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 12,
              fontFamily: brandFonts.display,
              fontWeight: 700,
              fontSize: 26,
              color: TEXT,
              boxShadow: `4px 4px 0 ${SHADOW}`,
              transform: `translateY(${clamp(pressDown, 0, 1) * 3}px) scale(${1 - clamp(pressDown, 0, 1) * 0.02})`,
            }}
          >
            <Icon name="Download" size={24} color={TEXT} />
            <span>Baixar vídeo</span>
          </div>
        )}

        {downloading && (
          <div
            style={{
              backgroundColor: SURFACE_HI,
              border: `2px solid ${CYAN}`,
              borderRadius: RADIUS_SM,
              padding: '13px 16px',
              display: 'flex',
              flexDirection: 'column',
              gap: 8,
            }}
          >
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                fontFamily: brandFonts.mono,
                fontSize: 18,
              }}
            >
              <span style={{ color: TEXT }}>
                {progress < 0.72 ? 'Baixando stream 4K...' : 'Convertendo H.264 + AAC...'}
              </span>
              <span style={{ color: CYAN, fontWeight: 500 }}>
                {Math.round(progress * 100)}% · {mix(progress, 34.8, 48.2).toFixed(1)} MB/s
              </span>
            </div>
            <div
              style={{
                height: 10,
                backgroundColor: BG_DECK,
                borderRadius: 2,
                overflow: 'hidden',
                border: `1px solid ${BORDER}`,
              }}
            >
              <div
                style={{
                  width: `${Math.round(progress * 100)}%`,
                  height: '100%',
                  background: CAPTURE_STRIP,
                }}
              />
            </div>
          </div>
        )}

        {done && (
          <div
            style={{
              backgroundColor: 'rgba(0, 229, 160, 0.14)',
              border: `2px solid ${SUCCESS}`,
              borderRadius: RADIUS_SM,
              padding: '14px 18px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              boxShadow: `4px 4px 0 ${SHADOW}`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <Icon name="CheckCircle2" size={24} color={SUCCESS} />
              <div>
                <div
                  style={{
                    fontFamily: brandFonts.display,
                    fontWeight: 700,
                    fontSize: 22,
                    color: SUCCESS,
                  }}
                >
                  Salvo em MP4 · QuickTime Ready
                </div>
                <div style={{ fontFamily: brandFonts.mono, fontSize: 16, color: TEXT }}>
                  H.264 + AAC · 2160p · Sem marca d&apos;água
                </div>
              </div>
            </div>
            <span
              style={{
                fontFamily: brandFonts.hud,
                fontSize: 15,
                padding: '5px 10px',
                borderRadius: 2,
                backgroundColor: SUCCESS,
                color: SHADOW,
              }}
            >
              100%
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
