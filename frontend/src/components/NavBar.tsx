/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 *
 * NavBar persistente — navegación, estado IA y toggle e-ink
 */

import React, { useState } from 'react'
import { useEinkMode } from '../hooks/useEinkMode'
import { logoutUrl, type AuthUser } from '../lib/auth'
import { useTextos } from '../hooks/usePreferencias'
import './NavBar.css'

type View = 'home' | 'lab' | 'vibe' | 'pedagogia'

interface NavBarProps {
  currentView: View
  onNavigate: (view: View) => void
  isAiReady: boolean
  isStreaming: boolean
  user: AuthUser | null
  onAbrirAcceso: () => void
}

const NAV_LINKS: { view: View; clave: string; icon: string }[] = [
  { view: 'home', clave: 'nav.inicio', icon: '🏠' },
  { view: 'lab', clave: 'nav.laboratorio', icon: '🔬' },
  { view: 'vibe', clave: 'nav.vibe', icon: '✨' },
  { view: 'pedagogia', clave: 'nav.pedagogia', icon: '📚' },
]

const NavBar: React.FC<NavBarProps> = ({ currentView, onNavigate, isAiReady, isStreaming, user, onAbrirAcceso }) => {
  const { t } = useTextos()
  const { eink, setEink } = useEinkMode()
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <nav className="edm-navbar" aria-label="Navegación principal">
      <div className="edm-navbar__inner">
        {/* Brand */}
        <button
          className="edm-navbar__brand"
          onClick={() => { onNavigate('home'); setMenuOpen(false) }}
          aria-label="EDUmind Robotics — Inicio"
        >
          <span className="edm-navbar__logo-icon">⚙</span>
          <span className="edm-navbar__logo-text">
            <span className="edm-navbar__logo-edu">EDU</span>
            <span className="edm-navbar__logo-mind">mind</span>
            <span className="edm-navbar__logo-sub">Robotics</span>
          </span>
        </button>

        {/* Links desktop */}
        <ul className={`edm-navbar__links ${menuOpen ? 'edm-navbar__links--open' : ''}`} role="list">
          {NAV_LINKS.map(({ view, clave, icon }) => (
            <li key={view}>
              <button
                className={`edm-navbar__link ${currentView === view ? 'edm-navbar__link--active' : ''}`}
                onClick={() => { onNavigate(view); setMenuOpen(false) }}
                aria-current={currentView === view ? 'page' : undefined}
              >
                <span className="edm-navbar__link-icon">{icon}</span>
                <span>{t(clave)}</span>
              </button>
            </li>
          ))}
        </ul>

        {/* Controles */}
        <div className="edm-navbar__controls">
          {/* Estado IA */}
          <div className="edm-navbar__ai-status" title={isStreaming ? 'IA pensando...' : isAiReady ? 'IA en el servidor de EDUmind' : 'IA no disponible'}>
            <span className={`edm-navbar__ai-dot ${isStreaming ? 'edm-navbar__ai-dot--thinking' : isAiReady ? 'edm-navbar__ai-dot--ok' : 'edm-navbar__ai-dot--off'}`} />
            <span className="edm-navbar__ai-label">
              {isStreaming ? t('nav.iaActiva') : t('nav.iaLocal')}
            </span>
          </div>

          {/* Toggle e-ink */}
          <button
            className="edm-navbar__eink-btn"
            onClick={onAbrirAcceso}
            title="Cómo aprendo mejor: tamaño de letra, colores, movimiento"
          >
            ⚙ {t('nav.ajustes')}
          </button>

          <button
            className={`edm-navbar__eink-btn ${eink ? 'edm-navbar__eink-btn--active' : ''}`}
            onClick={() => setEink(!eink)}
            title={eink ? 'Desactivar modo e-ink' : 'Activar modo e-ink (menos luz azul)'}
            aria-pressed={eink}
          >
            {eink ? '📖 E-Ink' : '🖥️ Normal'}
          </button>

          {/* Sin SSO configurado no hay usuario: el laboratorio es de acceso libre. */}
          {user && (
            <div className="edm-navbar__user" title={user.email ?? user.username}>
              <span>{user.username}</span>
              <a href={logoutUrl()}>{t('nav.salir')}</a>
            </div>
          )}

          {/* Hamburger móvil */}
          <button
            className="edm-navbar__burger"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label={menuOpen ? 'Cerrar menú' : 'Abrir menú'}
            aria-expanded={menuOpen}
          >
            <span /><span /><span />
          </button>
        </div>
      </div>
    </nav>
  )
}

export default NavBar
