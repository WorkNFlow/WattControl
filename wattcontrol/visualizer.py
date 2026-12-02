"""Генератор автономного интерактивного веб-дашборда «ВаттКонтроль».

Создает автономный HTML-файл с двумя экранами:
1. Экран 1: Сводная таблица по всем каналам (статусы 🟢 / 🔴, текущие кВт/А/В, визуальная шкала нагрузки, описание аномалии).
   Поддерживает переключение срезов времени: Ночной инцидент (03:30) / Дневной перегруз (12:30) / Итоги суток (23:59).
2. Экран 2: Интерактивный векторный график (SVG) с коридором нормы (медиана ± std), перекрестьем мыши,
   фильтрами диапазонов и анимированными маркерами сбоев.
Работает полностью офлайн без внешних CDN и зависимостей на базе чистого SVG и современного JS/CSS.
"""

from __future__ import annotations

import json
from typing import Any, Dict


class HTMLDashboardGenerator:
    """Генератор автономного HTML-дашборда."""

    @staticmethod
    def generate_html(dashboard_data: Dict[str, Any], output_path: str) -> None:
        """Формирует и сохраняет автономный HTML-файл дашборда."""
        data_json = json.dumps(dashboard_data, ensure_ascii=False)

        html_template = """<!DOCTYPE html>
<html lang="ru" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="dark light">
  <title>ВаттКонтроль — Система энергомониторинга и детекции аномалий</title>
  <style>
    :root, :root[data-theme="dark"] {
      color-scheme: dark;
      --bg: #0C0D0E;
      --surface: #141518;
      --surface-subtle: #1B1D21;
      --surface-hover: #181A1E;
      --border: rgba(255, 255, 255, 0.09);
      --border-strong: rgba(255, 255, 255, 0.17);
      --ink: #F2F2F0;
      --ink-secondary: #B4B6BC;
      --ink-muted: #7C7F87;
      --brand-navy: #F2F2F0;
      --brand-teal: #14B8A6;
      --brand-blue: #3898FF;
      --brand-amber: #F59E0B;
      --primary: #3898FF;
      --success: #34D399;
      --success-bg: rgba(16, 185, 129, 0.10);
      --success-border: rgba(52, 211, 153, 0.25);
      --danger: #F87171;
      --danger-bg: rgba(239, 68, 68, 0.10);
      --danger-border: rgba(248, 113, 113, 0.28);
      --warning: #FBBF24;
      --warning-bg: rgba(245, 158, 11, 0.10);
      --warning-border: rgba(251, 191, 36, 0.28);
      --corridor-fill: rgba(56, 152, 255, 0.10);
      --corridor-stroke: rgba(56, 152, 255, 0.35);
      --logo-w: #EAECEF;
      --banner-alert-text: #FECACA;
      --banner-normal-text: #BBF7D0;
      --tab-active-text: #0C0D0E;
      --hud-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
      --chart-grid: rgba(255, 255, 255, 0.07);
      --chart-tick: rgba(255, 255, 255, 0.16);
      --chart-text: #7C7F87;
      --chart-line: #3898FF;
      --chart-marker: #F87171;
      --chart-marker-bg: rgba(248, 113, 113, 0.16);
      --chart-marker-ring: rgba(248, 113, 113, 0.45);
      --chart-marker-stroke: #141518;
      --font-sans: "SF Pro Display", "Avenir Next", "Segoe UI", system-ui, -apple-system, sans-serif;
      --font-serif: "New York", "Iowan Old Style", "Georgia", serif;
      --font-mono: "SF Mono", "JetBrains Mono", "Cascadia Code", ui-monospace, Menlo, monospace;
      --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 12px;
    }

    :root[data-theme="light"] {
      color-scheme: light;
      --bg: #F6F5F0;
      --surface: #FFFFFF;
      --surface-subtle: #F1EFE9;
      --surface-hover: #FAF9F6;
      --border: #E4E1D8;
      --border-strong: #CCC8BC;
      --ink: #111214;
      --ink-secondary: #4A4D52;
      --ink-muted: #767570;
      --brand-navy: #0B2042;
      --brand-teal: #008773;
      --brand-blue: #0B6BD6;
      --brand-amber: #C26A00;
      --primary: #0B6BD6;
      --success: #166534;
      --success-bg: #EDF7F0;
      --success-border: #BBE2C6;
      --danger: #B91C1C;
      --danger-bg: #FDF0F0;
      --danger-border: #F5C2C2;
      --warning: #9A3412;
      --warning-bg: #FFF5EB;
      --warning-border: #F5CFA8;
      --corridor-fill: rgba(11, 107, 214, 0.08);
      --corridor-stroke: rgba(11, 107, 214, 0.35);
      --logo-w: #0B2042;
      --banner-alert-text: #7F1D1D;
      --banner-normal-text: #14532D;
      --tab-active-text: #FFFFFF;
      --hud-shadow: 0 4px 16px rgba(17, 18, 20, 0.08);
      --chart-grid: #E4E1D8;
      --chart-tick: #CCC8BC;
      --chart-text: #767570;
      --chart-line: #0B6BD6;
      --chart-marker: #B91C1C;
      --chart-marker-bg: rgba(185, 28, 28, 0.14);
      --chart-marker-ring: rgba(185, 28, 28, 0.45);
      --chart-marker-stroke: #FFFFFF;
    }

    *, *::before, *::after {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      overflow-x: clip;
    }

    body {
      font-family: var(--font-sans);
      background-color: var(--bg);
      color: var(--ink);
      line-height: 1.55;
      padding: 36px 24px 64px;
      min-height: 100dvh;
      accent-color: var(--primary);
      -webkit-font-smoothing: antialiased;
    }

    :focus-visible {
      outline: 2px solid var(--primary);
      outline-offset: 2px;
    }

    .container {
      max-width: 1200px;
      margin: 0 auto;
    }

    /* Входная анимация */
    @keyframes fadeSlideUp {
      from {
        opacity: 0;
        transform: translateY(8px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    .reveal {
      animation: fadeSlideUp 480ms var(--ease-out) both;
      animation-delay: calc(var(--stagger, 0) * 60ms);
    }

    /* Верхняя шапка */
    header {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      margin-bottom: 32px;
      padding-bottom: 24px;
      border-bottom: 1px solid var(--border);
      flex-wrap: wrap;
      gap: 20px;
    }

    .brand-wrap {
      display: flex;
      align-items: center;
      gap: 16px;
      min-width: 0;
    }

    .brand-logo-icon {
      width: 52px;
      height: 40px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .brand-logo-icon svg {
      width: 100%;
      height: 100%;
      display: block;
    }

    .brand-text {
      min-width: 0;
    }

    .brand-text h1 {
      font-family: var(--font-sans);
      font-size: 22px;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: var(--brand-navy);
      line-height: 1.15;
    }

    .brand-text p {
      color: var(--ink-muted);
      font-size: 13px;
      margin-top: 4px;
      max-width: 580px;
    }

    .header-meta {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }

    .meta-tag {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-secondary);
    }

    .meta-tag strong {
      color: var(--ink);
      font-weight: 600;
    }

    .meta-tag svg {
      color: var(--brand-teal);
      flex-shrink: 0;
    }

    .theme-toggle {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 6px 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      font-size: 12px;
      font-weight: 500;
      font-family: inherit;
      color: var(--ink-secondary);
      cursor: pointer;
      transition: border-color 160ms var(--ease-out), background-color 160ms var(--ease-out), color 160ms var(--ease-out), transform 120ms var(--ease-out);
    }

    .theme-toggle:hover {
      border-color: var(--border-strong);
      background: var(--surface-subtle);
      color: var(--ink);
    }

    .theme-toggle:active {
      transform: scale(0.98);
    }

    .theme-toggle svg {
      flex-shrink: 0;
      color: var(--ink-secondary);
    }

    .live-indicator {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--brand-teal);
      flex-shrink: 0;
    }

    /* Асимметричная сетка KPI */
    .kpi-grid {
      display: grid;
      grid-template-columns: 1.35fr 1.15fr 1fr 1fr;
      gap: 16px;
      margin-bottom: 28px;
    }

    @media (max-width: 960px) {
      .kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }

    @media (max-width: 560px) {
      .kpi-grid {
        grid-template-columns: 1fr;
      }
    }

    .kpi-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 22px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: border-color 180ms var(--ease-out);
    }

    .kpi-card:hover {
      border-color: var(--border-strong);
    }

    .kpi-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      gap: 8px;
    }

    .kpi-title {
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-muted);
    }

    .kpi-icon {
      width: 28px;
      height: 28px;
      border-radius: var(--radius-sm);
      background: var(--surface-subtle);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-secondary);
      flex-shrink: 0;
    }

    .kpi-value {
      font-size: 26px;
      font-weight: 700;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.02em;
      color: var(--ink);
      line-height: 1.15;
    }

    .kpi-subtext {
      font-size: 12px;
      color: var(--ink-muted);
      margin-top: 8px;
    }

    .progress-bar-wrap {
      width: 100%;
      height: 4px;
      background: var(--surface-subtle);
      border-radius: 2px;
      margin-top: 12px;
      overflow: hidden;
    }

    .progress-bar-fill {
      width: 100%;
      height: 100%;
      border-radius: 2px;
      background: var(--primary);
      transform-origin: left center;
      transform: scaleX(0.1);
      transition: transform 320ms var(--ease-out), background-color 240ms var(--ease-out);
    }

    /* Основные секции */
    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 28px;
      margin-bottom: 28px;
    }

    @media (max-width: 640px) {
      body {
        padding: 20px 16px 48px;
      }
      .panel {
        padding: 18px;
      }
    }

    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 22px;
      flex-wrap: wrap;
      gap: 12px;
    }

    .panel-header h2 {
      font-size: 17px;
      font-weight: 600;
      letter-spacing: -0.015em;
      color: var(--ink);
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .panel-header h2 svg {
      color: var(--brand-navy);
      flex-shrink: 0;
    }

    .panel-note {
      font-size: 12px;
      font-family: var(--font-mono);
      color: var(--ink-muted);
      background: var(--surface-subtle);
      padding: 4px 10px;
      border-radius: var(--radius-sm);
    }

    /* Переключатель срезов времени */
    .timeline-controller {
      margin-bottom: 20px;
    }

    .timeline-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      font-size: 12px;
      flex-wrap: wrap;
      gap: 8px;
    }

    .timeline-title {
      font-weight: 600;
      color: var(--ink-secondary);
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .timeline-hint {
      color: var(--ink-muted);
    }

    .timeline-segmented {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }

    @media (max-width: 768px) {
      .timeline-segmented {
        grid-template-columns: 1fr;
      }
    }

    .snapshot-btn {
      background: var(--surface-hover);
      border: 1px solid var(--border);
      color: var(--ink-secondary);
      padding: 12px 14px;
      border-radius: var(--radius-md);
      cursor: pointer;
      text-align: left;
      transition: border-color 180ms var(--ease-out), background-color 180ms var(--ease-out), transform 120ms var(--ease-out);
      display: flex;
      flex-direction: column;
      gap: 6px;
      font-family: inherit;
    }

    .snapshot-btn:hover:not(.active) {
      background: var(--surface-subtle);
      border-color: var(--border-strong);
      color: var(--ink);
    }

    .snapshot-btn:active {
      transform: scale(0.99);
    }

    .snapshot-btn.active {
      background: var(--danger-bg);
      border-color: var(--danger-border);
      color: var(--ink);
    }

    .snapshot-btn.active.normal-mode {
      background: var(--success-bg);
      border-color: var(--success-border);
    }

    .snap-btn-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-weight: 600;
      font-size: 13px;
      color: var(--ink);
    }

    .snap-time {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }

    .snap-btn-desc {
      font-size: 12px;
      color: var(--ink-muted);
      line-height: 1.4;
    }

    .snapshot-btn.active .snap-btn-desc {
      color: var(--ink-secondary);
    }

    .scenario-banner {
      margin-top: 12px;
      padding: 12px 16px;
      border-radius: var(--radius-md);
      font-size: 13px;
      line-height: 1.5;
      display: flex;
      align-items: flex-start;
      gap: 10px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--ink-secondary);
    }

    .scenario-banner svg {
      flex-shrink: 0;
      margin-top: 2px;
    }

    .scenario-banner.alert {
      background: var(--danger-bg);
      border-color: var(--danger-border);
      color: var(--banner-alert-text);
    }

    .scenario-banner.normal {
      background: var(--success-bg);
      border-color: var(--success-border);
      color: var(--banner-normal-text);
    }

    /* Таблица сводного мониторинга */
    .table-container {
      width: 100%;
      overflow-x: auto;
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
      background: var(--surface);
    }

    table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
      font-size: 13px;
    }

    th {
      color: var(--ink-muted);
      font-weight: 600;
      font-size: 12px;
      padding: 12px 16px;
      background: var(--surface-subtle);
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }

    td {
      padding: 16px;
      border-bottom: 1px solid var(--border);
      vertical-align: middle;
      transition: background-color 150ms var(--ease-out);
    }

    tr:last-child td {
      border-bottom: none;
    }

    tbody tr:hover td {
      background: var(--surface-hover);
    }

    .channel-cell {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .channel-icon-wrap {
      width: 36px;
      height: 36px;
      border-radius: var(--radius-sm);
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      color: var(--brand-navy);
      flex-shrink: 0;
    }

    .channel-info h4 {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 2px;
    }

    .channel-info span {
      font-size: 11px;
      font-family: var(--font-mono);
      color: var(--ink-muted);
    }

    .type-pill {
      display: inline-flex;
      align-items: center;
      padding: 4px 10px;
      border-radius: var(--radius-sm);
      font-size: 12px;
      font-weight: 500;
      background: var(--surface-subtle);
      color: var(--ink-secondary);
      white-space: nowrap;
    }

    .power-metric {
      display: flex;
      flex-direction: column;
      gap: 3px;
      min-width: 145px;
    }

    .power-main {
      font-family: var(--font-mono);
      font-size: 14.5px;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      color: var(--ink);
    }

    .power-sub {
      font-size: 11.5px;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      color: var(--ink-muted);
    }

    .load-gauge {
      width: 100%;
      height: 4px;
      background: var(--surface-subtle);
      border-radius: 2px;
      overflow: hidden;
      margin-top: 4px;
    }

    .load-gauge-bar {
      width: 100%;
      height: 100%;
      border-radius: 2px;
      background: var(--primary);
      transform-origin: left center;
      transition: transform 280ms var(--ease-out);
    }

    .load-gauge-bar.danger {
      background: var(--danger);
    }

    .norm-box {
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-secondary);
      white-space: nowrap;
    }

    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 11.5px;
      font-weight: 600;
      white-space: nowrap;
    }

    .status-normal {
      background: var(--success-bg);
      color: var(--success);
      border: 1px solid var(--success-border);
    }

    .status-anomaly {
      background: var(--danger-bg);
      color: var(--danger);
      border: 1px solid var(--danger-border);
    }

    .status-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: currentColor;
      flex-shrink: 0;
    }

    .incident-diag {
      font-size: 12.5px;
      line-height: 1.45;
      color: var(--ink-secondary);
      max-width: 340px;
    }

    .incident-diag.alert {
      color: var(--danger);
      font-weight: 500;
    }

    /* Вкладки каналов графика */
    .tabs-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border);
      padding-bottom: 14px;
      margin-bottom: 18px;
      flex-wrap: wrap;
      gap: 12px;
    }

    .tabs-group {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    .tab-btn {
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--ink-secondary);
      padding: 8px 14px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      font-size: 13px;
      font-weight: 500;
      font-family: inherit;
      transition: border-color 160ms var(--ease-out), background-color 160ms var(--ease-out), color 160ms var(--ease-out);
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    .tab-btn:hover:not(.active) {
      background: var(--surface-subtle);
      color: var(--ink);
    }

    .tab-btn.active {
      background: var(--ink);
      border-color: var(--ink);
      color: var(--tab-active-text);
      font-weight: 600;
    }

    .tab-status-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: #22C55E;
      flex-shrink: 0;
    }

    .tab-status-dot.danger {
      background: #EF4444;
    }

    /* Фильтры диапазона времени */
    .range-group {
      display: inline-flex;
      gap: 2px;
      background: var(--surface-subtle);
      padding: 3px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
    }

    .range-btn {
      background: transparent;
      border: none;
      color: var(--ink-muted);
      font-size: 12px;
      font-weight: 500;
      font-family: inherit;
      padding: 5px 10px;
      border-radius: 4px;
      cursor: pointer;
      transition: background-color 150ms var(--ease-out), color 150ms var(--ease-out);
    }

    .range-btn:hover:not(.active) {
      color: var(--ink);
    }

    .range-btn.active {
      background: var(--surface);
      color: var(--ink);
      font-weight: 600;
      box-shadow: 0 1px 2px rgba(17, 18, 20, 0.06);
    }

    /* Область графика */
    .chart-wrapper {
      position: relative;
      width: 100%;
      height: 360px;
      background: var(--surface-hover);
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
      padding: 12px;
      user-select: none;
    }

    svg.chart-svg {
      width: 100%;
      height: 100%;
      overflow: visible;
      display: block;
    }

    /* Тултип графика */
    .chart-hud-tooltip {
      position: absolute;
      background: var(--surface);
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-md);
      padding: 12px 14px;
      font-size: 12px;
      pointer-events: none;
      opacity: 0;
      transition: opacity 120ms var(--ease-out);
      box-shadow: var(--hud-shadow);
      z-index: 20;
      min-width: 210px;
      transform: translate(-50%, -112%);
    }

    .hud-time {
      font-weight: 600;
      font-size: 12.5px;
      color: var(--ink);
      border-bottom: 1px solid var(--border);
      padding-bottom: 6px;
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }

    .hud-row {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 4px;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
    }

    .hud-label {
      color: var(--ink-muted);
    }

    .hud-val {
      font-weight: 600;
      color: var(--ink);
    }

    .hud-val.actual {
      color: var(--primary);
    }

    .hud-val.alert {
      color: var(--danger);
    }

    /* Легенда */
    .legend-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 16px;
      flex-wrap: wrap;
      gap: 16px;
      font-size: 12px;
      color: var(--ink-secondary);
      padding: 10px 14px;
      background: var(--surface-subtle);
      border-radius: var(--radius-sm);
    }

    .legend-items {
      display: flex;
      gap: 20px;
      flex-wrap: wrap;
    }

    .legend-item {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .leg-swatch-line {
      width: 18px;
      height: 2.5px;
      border-radius: 2px;
      background: var(--primary);
    }

    .leg-swatch-corridor {
      width: 18px;
      height: 10px;
      border-radius: 2px;
      background: var(--corridor-fill);
      border: 1px dashed var(--primary);
    }

    .leg-swatch-dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--danger);
    }

    /* Профиль калибровки канала */
    .profile-drawer {
      margin-top: 16px;
      padding: 16px 18px;
      background: var(--surface);
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      font-size: 12px;
    }

    .profile-item-title {
      color: var(--ink-muted);
      font-weight: 500;
      font-size: 11.5px;
      margin-bottom: 3px;
    }

    .profile-item-value {
      color: var(--ink);
      font-family: var(--font-mono);
      font-weight: 600;
      font-size: 12.5px;
    }

    /* Хроника инцидентов */
    .alerts-feed {
      margin-top: 24px;
      border-top: 1px solid var(--border);
      padding-top: 20px;
    }

    .alerts-feed-title {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .alert-cards-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 12px;
    }

    .alert-card-item {
      background: var(--surface-hover);
      border: 1px solid var(--border);
      border-left: 3px solid var(--danger);
      border-radius: var(--radius-sm);
      padding: 14px 16px;
      font-size: 12.5px;
      line-height: 1.45;
    }

    .alert-card-item.resolved {
      border-left-color: var(--brand-teal);
    }

    .alert-card-item-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
      font-weight: 600;
    }

    .alert-card-time {
      font-family: var(--font-mono);
      color: var(--brand-navy);
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }

    .alert-card-status {
      font-size: 11.5px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .alert-card-title {
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 4px;
    }

    .alert-card-desc {
      color: var(--ink-secondary);
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <!-- ВЕРХНЯЯ ШАПКА -->
    <header class="reveal" style="--stagger: 0;">
      <div class="brand-wrap">
        <div class="brand-logo-icon" aria-hidden="true">
          <!-- WattControl exact vector logo emblem -->
          <svg viewBox="0 0 437 330" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M 255.5 5.0 L 257.0 4.5 L 269.0 4.5 L 272.0 5.5 L 281.0 5.5 L 284.0 6.5 L 289.0 6.5 L 291.0 7.3 L 301.0 8.7 L 313.0 12.3 L 316.0 12.7 L 327.0 16.7 L 334.0 20.3 L 338.0 21.7 L 340.0 23.3 L 352.0 29.7 L 361.0 35.7 L 378.0 49.5 L 389.5 61.0 L 398.3 72.0 L 408.3 88.0 L 416.3 104.0 L 419.7 115.0 L 421.3 118.0 L 424.3 127.0 L 424.7 130.0 L 428.3 142.0 L 429.5 153.0 L 430.5 156.0 L 430.5 168.0 L 431.5 171.0 L 431.5 179.0 L 430.5 183.0 L 430.5 195.0 L 429.5 198.0 L 429.3 203.0 L 428.7 204.0 L 426.3 218.0 L 423.3 227.0 L 421.7 230.0 L 416.3 245.0 L 411.3 255.0 L 409.7 257.0 L 407.3 262.0 L 395.0 280.4 L 389.5 287.0 L 375.4 301.0 L 361.0 312.3 L 356.0 314.7 L 354.0 316.3 L 351.0 316.2 L 350.5 315.0 L 350.7 298.0 L 352.0 295.6 L 355.6 292.0 L 361.4 288.0 L 367.6 282.0 L 370.2 281.0 L 370.8 279.0 L 372.3 278.0 L 382.3 266.0 L 396.3 244.0 L 397.7 240.0 L 399.2 239.0 L 399.7 236.0 L 403.3 228.0 L 405.8 219.0 L 407.2 218.0 L 407.7 213.0 L 408.3 212.0 L 408.7 208.0 L 410.5 201.0 L 410.7 197.0 L 411.5 195.0 L 411.5 189.0 L 412.5 186.0 L 412.5 167.0 L 411.5 164.0 L 410.3 152.0 L 407.7 143.0 L 406.3 135.0 L 404.3 129.0 L 400.7 122.0 L 399.3 118.0 L 395.7 112.0 L 395.7 109.0 L 397.5 103.0 L 397.5 98.0 L 396.3 93.0 L 392.3 84.0 L 386.4 77.0 L 383.0 74.7 L 376.0 71.7 L 369.0 71.3 L 357.4 59.0 L 347.0 50.7 L 338.0 44.7 L 323.0 36.7 L 308.0 30.7 L 292.0 26.7 L 288.0 26.5 L 285.0 25.5 L 280.0 25.5 L 277.0 24.5 L 249.0 24.5 L 246.0 25.5 L 242.0 25.5 L 239.0 26.5 L 235.0 26.7 L 231.0 28.3 L 227.0 28.7 L 209.0 34.7 L 190.0 43.7 L 180.0 49.7 L 166.0 60.5 L 150.5 76.0 L 145.0 82.6 L 137.7 92.0 L 131.7 101.0 L 122.0 121.2 L 119.0 121.5 L 113.0 120.3 L 106.8 118.0 L 106.7 113.0 L 108.7 108.0 L 118.7 88.0 L 126.7 76.0 L 130.0 72.4 L 137.0 62.6 L 143.5 56.0 L 145.0 53.6 L 148.0 51.5 L 156.6 43.0 L 162.4 39.0 L 165.6 36.0 L 178.0 27.7 L 200.0 16.7 L 210.0 12.7 L 226.0 8.5 L 229.0 8.5 L 244.0 5.5 L 254.0 5.5 Z M 261.6 27.0 L 263.0 26.5 L 266.0 26.8 L 267.5 30.0 L 267.5 51.0 L 266.5 53.0 L 264.0 54.5 L 262.0 54.3 L 260.5 52.0 L 260.5 36.0 L 259.5 32.0 L 260.7 28.0 Z M 140.6 102.0 L 145.0 101.7 L 150.0 103.7 L 152.0 106.2 L 154.0 106.8 L 157.0 109.6 L 157.2 113.0 L 154.0 113.3 L 145.0 109.2 L 143.4 107.0 L 141.0 106.3 L 139.7 105.0 L 139.7 103.0 Z M 193.5 158.0 L 197.0 157.7 L 204.0 163.6 L 204.5 168.0 L 203.4 170.0 L 198.0 170.3 L 195.0 167.7 L 194.0 167.5 L 192.6 168.0 L 191.0 170.2 L 188.0 170.5 L 182.8 168.0 L 182.8 166.0 L 185.4 165.0 L 187.0 161.8 L 190.0 161.3 L 192.0 158.8 Z M 174.6 175.0 L 176.0 174.6 L 177.2 175.0 L 177.1 178.0 L 178.2 179.0 L 178.2 181.0 L 176.8 182.0 L 176.2 184.0 L 174.0 186.2 L 171.6 187.0 L 170.0 189.2 L 168.0 189.2 L 166.7 186.0 L 166.8 184.0 L 169.2 183.0 L 170.7 179.0 Z M 98.6 204.0 L 103.0 203.7 L 108.0 207.3 L 116.4 212.0 L 117.8 215.0 L 121.2 217.0 L 122.0 219.5 L 123.0 218.7 L 125.2 219.0 L 125.3 222.0 L 124.2 224.0 L 121.0 224.3 L 119.7 223.0 L 119.0 220.8 L 107.0 218.2 L 106.0 216.8 L 102.0 214.5 L 96.0 214.8 L 93.8 217.0 L 93.0 219.2 L 91.0 219.2 L 89.7 216.0 L 89.7 213.0 Z M 143.6 215.0 L 145.0 214.6 L 146.2 215.0 L 146.3 218.0 L 145.3 220.0 L 142.0 221.5 L 139.0 220.2 L 138.6 219.0 L 139.0 217.6 Z M 214.8 271.0 L 216.0 270.6 L 217.4 271.0 L 218.3 272.0 L 218.3 274.0 L 216.0 276.3 L 213.7 277.0 L 213.0 281.2 L 209.0 281.3 L 208.5 280.0 L 208.8 277.0 L 211.9 276.0 L 211.8 273.0 L 214.0 272.2 Z" fill="#009e87" fill-rule="evenodd" />
            <path d="M 358.5 80.0 L 360.0 79.5 L 364.0 79.6 L 367.0 81.4 L 369.0 81.6 L 371.0 82.6 L 373.4 85.0 L 376.4 91.0 L 376.4 98.0 L 373.4 103.0 L 369.0 107.4 L 364.0 109.4 L 361.0 109.5 L 359.0 108.6 L 356.0 108.4 L 352.5 106.0 L 348.6 101.0 L 347.6 99.0 L 347.4 96.0 L 346.6 95.0 L 346.6 92.0 L 349.6 86.0 L 352.5 83.0 L 354.0 82.3 L 355.0 80.7 Z" fill="#e88800" fill-rule="evenodd" />
            <path d="M 5.8 86.0 L 8.0 85.5 L 71.0 85.5 L 73.2 86.0 L 83.3 108.0 L 86.7 118.0 L 95.3 137.0 L 96.7 142.0 L 101.3 152.0 L 101.7 154.0 L 105.3 161.0 L 106.7 166.0 L 111.3 175.0 L 112.7 180.0 L 116.3 188.0 L 118.7 196.0 L 128.3 216.0 L 128.0 218.2 L 126.0 218.3 L 120.0 213.7 L 109.0 207.3 L 104.0 203.7 L 102.0 202.7 L 100.0 202.7 L 86.0 215.5 L 84.3 218.0 L 67.5 235.0 L 66.0 237.2 L 63.8 237.0 L 59.3 224.0 L 53.3 209.0 L 50.7 204.0 L 45.3 188.0 L 35.7 165.0 L 31.3 152.0 L 17.7 120.0 L 15.3 112.0 L 10.7 102.0 L 9.3 97.0 L 6.7 92.0 L 5.5 88.0 Z M 190.6 86.0 L 193.0 85.5 L 241.0 85.5 L 242.2 86.0 L 242.3 89.0 L 233.7 107.0 L 230.3 116.0 L 225.7 125.0 L 223.3 132.0 L 208.2 164.0 L 206.0 164.3 L 195.0 155.5 L 194.0 155.0 L 193.0 155.5 L 167.5 182.0 L 165.5 185.0 L 151.0 200.6 L 149.5 203.0 L 145.0 207.3 L 143.0 207.2 L 142.7 205.0 L 144.3 203.0 L 144.7 201.0 L 147.3 196.0 L 148.7 191.0 L 160.3 163.0 L 160.7 160.0 L 168.3 142.0 L 169.7 137.0 L 172.3 132.0 L 174.7 124.0 L 177.3 119.0 L 183.3 104.0 L 184.7 99.0 L 187.3 94.0 L 188.7 89.0 Z M 340.6 125.0 L 343.0 124.5 L 390.0 124.5 L 391.2 125.0 L 391.5 127.0 L 389.3 134.0 L 386.7 139.0 L 386.3 142.0 L 378.7 161.0 L 376.3 169.0 L 374.7 172.0 L 372.3 180.0 L 367.7 191.0 L 365.3 199.0 L 359.7 212.0 L 354.3 228.0 L 352.7 231.0 L 342.3 260.0 L 340.7 263.0 L 340.3 266.0 L 335.7 277.0 L 335.3 280.0 L 329.7 293.0 L 319.3 324.0 L 317.0 325.5 L 271.0 325.2 L 267.7 316.0 L 264.3 303.0 L 262.7 300.0 L 262.3 297.0 L 258.7 287.0 L 254.3 270.0 L 248.7 253.0 L 248.7 251.0 L 277.0 218.4 L 279.7 214.0 L 282.5 212.0 L 286.0 207.7 L 288.2 208.0 L 288.7 212.0 L 296.6 238.0 L 297.0 238.8 L 298.3 238.0 L 302.7 225.0 L 308.3 212.0 L 308.7 209.0 L 310.3 206.0 L 312.7 198.0 L 316.3 190.0 L 320.7 176.0 L 332.3 147.0 L 338.7 128.0 Z M 192.8 169.0 L 195.0 168.7 L 198.0 170.7 L 202.0 174.6 L 202.5 176.0 L 202.3 178.0 L 194.7 195.0 L 190.7 206.0 L 191.0 207.2 L 196.0 207.8 L 196.3 210.0 L 180.7 248.0 L 177.3 259.0 L 170.7 275.0 L 165.3 291.0 L 163.7 294.0 L 162.3 300.0 L 160.7 303.0 L 153.2 325.0 L 151.0 325.5 L 98.0 325.2 L 96.7 323.0 L 93.3 312.0 L 90.7 307.0 L 82.7 287.0 L 81.3 282.0 L 79.7 279.0 L 77.3 271.0 L 73.3 261.0 L 69.7 254.0 L 69.2 252.0 L 65.8 250.0 L 65.8 248.0 L 71.0 245.5 L 93.5 223.0 L 95.5 220.0 L 100.0 215.7 L 103.0 215.7 L 105.0 216.7 L 123.0 229.3 L 133.0 235.0 L 134.0 234.5 L 153.5 214.0 L 163.5 202.0 L 181.5 183.0 Z" fill="var(--logo-w)" fill-rule="evenodd" />
            <path d="M 251.6 87.0 L 254.0 86.5 L 304.0 86.5 L 306.2 87.0 L 306.3 91.0 L 304.3 96.0 L 301.7 98.0 L 297.7 104.0 L 296.3 107.0 L 286.7 121.0 L 280.7 131.0 L 280.2 133.0 L 278.0 134.6 L 274.7 139.0 L 270.7 146.0 L 269.3 150.0 L 266.7 152.0 L 265.7 155.0 L 265.8 156.0 L 267.0 156.5 L 310.0 156.5 L 312.3 158.0 L 312.3 162.0 L 306.0 167.6 L 305.2 170.0 L 303.0 171.6 L 297.0 180.4 L 290.0 187.6 L 286.0 193.4 L 276.0 204.6 L 269.3 214.0 L 267.7 215.0 L 266.0 218.4 L 262.7 222.0 L 262.2 224.0 L 255.0 230.6 L 249.7 238.0 L 249.0 240.4 L 243.7 245.0 L 241.7 248.0 L 241.2 250.0 L 238.5 252.0 L 237.3 255.0 L 234.7 257.0 L 232.0 261.4 L 228.7 264.0 L 223.0 270.6 L 222.3 273.0 L 218.3 278.0 L 212.7 283.0 L 208.7 288.0 L 207.0 291.2 L 204.0 293.3 L 202.0 293.2 L 201.7 290.0 L 207.3 277.0 L 208.8 272.0 L 210.2 271.0 L 210.8 267.0 L 212.2 266.0 L 214.3 261.0 L 214.7 258.0 L 218.3 251.0 L 218.7 248.0 L 222.3 242.0 L 227.7 227.0 L 236.3 208.0 L 236.5 206.0 L 236.0 204.8 L 233.0 203.5 L 230.0 204.5 L 204.0 204.5 L 200.8 203.0 L 200.7 200.0 L 207.3 185.0 L 208.7 180.0 L 210.3 178.0 L 213.3 172.0 L 216.7 163.0 L 222.3 152.0 L 226.7 140.0 L 228.3 138.0 L 230.7 131.0 L 232.3 129.0 L 236.7 118.0 L 238.3 116.0 L 238.7 114.0 L 241.3 109.0 L 242.7 104.0 L 244.3 102.0 L 247.3 96.0 L 248.7 91.0 Z M 192.6 156.0 L 195.0 155.7 L 203.4 162.0 L 206.3 165.0 L 206.3 167.0 L 203.2 172.0 L 200.0 172.3 L 195.0 168.7 L 193.0 168.8 L 181.5 183.0 L 163.5 202.0 L 153.5 214.0 L 134.0 234.3 L 132.0 234.3 L 128.0 232.3 L 111.0 221.3 L 102.0 214.7 L 101.0 214.7 L 95.5 220.0 L 93.5 223.0 L 71.0 245.5 L 69.0 246.5 L 65.8 246.0 L 64.7 244.0 L 64.5 240.0 L 67.0 235.6 L 91.5 210.0 L 100.0 202.7 L 102.0 202.7 L 104.0 203.7 L 109.0 207.3 L 120.0 213.7 L 129.0 221.3 L 132.0 222.3 L 134.6 219.0 L 136.4 218.0 L 140.0 214.4 L 144.0 208.6 L 150.0 202.4 L 158.5 192.0 L 166.0 184.4 L 167.5 182.0 Z" fill="#0b6bd6" fill-rule="evenodd" />
          </svg>
        </div>
        <div class="brand-text">
          <h1>ВаттКонтроль</h1>
          <p>Статистический энергомониторинг без нейросетей: 7 дней автокалибровки нормы и потоковый контроль</p>
        </div>
      </div>
      <div class="header-meta">
        <div class="meta-tag">
          <span class="live-indicator" aria-hidden="true"></span>
          <span>Система онлайн • Опрос <strong>1 раз/мин</strong></span>
        </div>
        <div class="meta-tag">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M18 8h1a4 4 0 0 1 0 8h-1"></path>
            <path d="M2 8h16v9a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V8z"></path>
            <line x1="6" y1="1" x2="6" y2="4"></line>
            <line x1="10" y1="1" x2="10" y2="4"></line>
            <line x1="14" y1="1" x2="14" y2="4"></line>
          </svg>
          <span><strong>«Эспрессо Бар»</strong> • Wi-Fi 3-Ch Tuya</span>
        </div>
        <button type="button" class="theme-toggle" id="themeToggleBtn" onclick="toggleTheme()" aria-label="Переключить тему оформления" aria-pressed="true">
          <span id="themeToggleIcon" style="display:inline-flex;align-items:center;" aria-hidden="true"></span>
          <span id="themeToggleLabel">Тёмная</span>
        </button>
      </div>
    </header>

    <!-- KPI КАРТОЧКИ ОБЗОРА -->
    <div class="kpi-grid">
      <div class="kpi-card reveal" style="--stagger: 1;">
        <div class="kpi-header">
          <span class="kpi-title">Суммарная нагрузка</span>
          <div class="kpi-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path>
            </svg>
          </div>
        </div>
        <div class="kpi-value" id="kpiTotalPower">0.00 кВт</div>
        <div class="kpi-subtext" id="kpiPowerLimit">Из 15.0 кВт лимита ввода</div>
        <div class="progress-bar-wrap">
          <div class="progress-bar-fill" id="kpiPowerBar"></div>
        </div>
      </div>

      <div class="kpi-card reveal" id="kpiStatusCard" style="--stagger: 2;">
        <div class="kpi-header">
          <span class="kpi-title">Статус оборудования</span>
          <div class="kpi-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="8" x2="12" y2="12"></line>
              <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
          </div>
        </div>
        <div class="kpi-value" id="kpiActiveAlerts" style="color: var(--danger);">2 инцидента</div>
        <div class="kpi-subtext" id="kpiStatusSubtext">Требуется вмешательство персонала</div>
      </div>

      <div class="kpi-card reveal" style="--stagger: 3;">
        <div class="kpi-header">
          <span class="kpi-title">Дежурная база</span>
          <div class="kpi-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <rect x="2" y="2" width="20" height="8" rx="2" ry="2"></rect>
              <rect x="2" y="14" width="20" height="8" rx="2" ry="2"></rect>
              <line x1="6" y1="6" x2="6.01" y2="6"></line>
              <line x1="6" y1="18" x2="6.01" y2="18"></line>
            </svg>
          </div>
        </div>
        <div class="kpi-value">0.120 кВт</div>
        <div class="kpi-subtext">Норма ночного фона (касса, Wi-Fi)</div>
      </div>

      <div class="kpi-card reveal" style="--stagger: 4;">
        <div class="kpi-header">
          <span class="kpi-title">Калибровка профиля</span>
          <div class="kpi-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
              <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
          </div>
        </div>
        <div class="kpi-value">10 080 точек</div>
        <div class="kpi-subtext">7 дней калибровки • Медиана ± 1σ</div>
      </div>
    </div>

    <!-- ЭКРАН 1: СВОДНАЯ ТАБЛИЦА С ВЫБОРОМ СРЕЗА -->
    <section class="panel reveal" style="--stagger: 5;">
      <div class="panel-header">
        <h2>
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
            <line x1="3" y1="9" x2="21" y2="9"></line>
            <line x1="9" y1="21" x2="9" y2="9"></line>
          </svg>
          Экран 1: Сводный мониторинг каналов
        </h2>
        <span class="panel-note">кВт · А · В (без тарифов)</span>
      </div>

      <!-- Переключатель демонстрационных срезов времени -->
      <div class="timeline-controller">
        <div class="timeline-header">
          <span class="timeline-title">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="12" cy="12" r="10"></circle>
              <polyline points="12 6 12 12 16 14"></polyline>
            </svg>
            Срезы мониторинга 8-го дня
          </span>
          <span class="timeline-hint">Выберите момент для инспекции статусов</span>
        </div>

        <div class="timeline-segmented">
          <button type="button" class="snapshot-btn active" id="btnSnapNight" onclick="setSnapshot('night_incident')">
            <div class="snap-btn-top">
              <span class="snap-time">03:30 Ночной инцидент</span>
              <span class="status-badge status-anomaly"><span class="status-dot"></span>2 аварии</span>
            </div>
            <div class="snap-btn-desc">Непрерывная работа холодильника + забытый прибор на дежурной сети</div>
          </button>

          <button type="button" class="snapshot-btn" id="btnSnapDay" onclick="setSnapshot('day_incident')">
            <div class="snap-btn-top">
              <span class="snap-time">12:30 Дневной инцидент</span>
              <span class="status-badge status-anomaly"><span class="status-dot"></span>1 авария</span>
            </div>
            <div class="snap-btn-desc">Аномальный перегруз линии кофемашины и гриля (&gt; 4.4 кВт)</div>
          </button>

          <button type="button" class="snapshot-btn normal-mode" id="btnSnapEnd" onclick="setSnapshot('end_of_day')">
            <div class="snap-btn-top">
              <span class="snap-time">23:59 Итоги суток</span>
              <span class="status-badge status-normal"><span class="status-dot"></span>Норма</span>
            </div>
            <div class="snap-btn-desc">Нормализация всех каналов, завершение всех активных инцидентов</div>
          </button>
        </div>

        <!-- Контекстный баннер описания ситуации -->
        <div class="scenario-banner alert" id="scenarioBanner">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="8" x2="12" y2="12"></line>
            <line x1="12" y1="16" x2="12.01" y2="16"></line>
          </svg>
          <div id="scenarioText">
            <strong>Срез 03:30 (Ночь):</strong> Зафиксировано 2 одновременных сбоя: компрессор холодильной витрины работает 1.4 ч без остановки (норма отключения: каждые 24 мин), а на дежурной линии роутера обнаружено превышение нормы на 294% (вероятно, оставлен включенным конвектор или подсветка).
          </div>
        </div>
      </div>

      <!-- Таблица -->
      <div class="table-container">
        <table id="summaryTable">
          <thead>
            <tr>
              <th>Канал оборудования</th>
              <th>Тип нагрузки</th>
              <th>Текущая мощность и фаза</th>
              <th>Индивидуальная норма</th>
              <th>Статус</th>
              <th>Диагностика и инцидент</th>
            </tr>
          </thead>
          <tbody id="summaryTableBody">
          </tbody>
        </table>
      </div>
    </section>

    <!-- ЭКРАН 2: ИНТЕРАКТИВНЫЙ ГРАФИК -->
    <section class="panel reveal" style="--stagger: 6;">
      <div class="panel-header">
        <h2>
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
          </svg>
          Экран 2: График расхода с коридором нормы (Медиана ± 1σ)
        </h2>
        <span class="panel-note">1 440 точек · SVG</span>
      </div>

      <!-- Вкладки каналов и временные диапазоны -->
      <div class="tabs-bar">
        <div class="tabs-group" id="channelTabs"></div>
        <div class="range-group">
          <button type="button" class="range-btn active" onclick="setChartRange('all', this)">24 часа</button>
          <button type="button" class="range-btn" onclick="setChartRange('night', this)">Ночь (00–06)</button>
          <button type="button" class="range-btn" onclick="setChartRange('day', this)">День (06–18)</button>
          <button type="button" class="range-btn" onclick="setChartRange('evening', this)">Вечер (18–24)</button>
        </div>
      </div>

      <!-- Холст SVG Графика -->
      <div class="chart-wrapper" id="chartWrapper">
        <svg class="chart-svg" id="chartSvg"></svg>
        <div class="chart-hud-tooltip" id="chartHud"></div>
      </div>

      <!-- Легенда -->
      <div class="legend-row">
        <div class="legend-items">
          <div class="legend-item">
            <div class="leg-swatch-line"></div>
            <span>Факт мощности (кВт)</span>
          </div>
          <div class="legend-item">
            <div class="leg-swatch-corridor"></div>
            <span>Коридор нормы (Медиана ± 1σ)</span>
          </div>
          <div class="legend-item">
            <div style="width: 18px; height: 1px; border-top: 2px dotted var(--ink-muted);"></div>
            <span>Медиана нормы</span>
          </div>
          <div class="legend-item">
            <div class="leg-swatch-dot"></div>
            <span>Точка срабатывания аномалии</span>
          </div>
        </div>
        <div style="font-size: 11.5px; color: var(--ink-muted);">
          Наведите курсор на график для инспекции поминутных значений
        </div>
      </div>

      <!-- Блок калиброванного профиля канала -->
      <div class="profile-drawer" id="channelProfileDrawer">
      </div>

      <!-- Хроника всех сработавших алертов дня -->
      <div class="alerts-feed">
        <div class="alerts-feed-title">
          <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="8" x2="12" y2="12"></line>
            <line x1="12" y1="16" x2="12.01" y2="16"></line>
          </svg>
          Хроника зафиксированных инцидентов 8-го дня (3 сценария)
        </div>
        <div class="alert-cards-grid" id="alertsHistoryGrid"></div>
      </div>
    </section>
  </div>

  <script>
    const rawData = __DATA_JSON__;
    let activeChannelId = Object.keys(rawData.charts)[0];
    let currentSnapshotKey = "night_incident";
    let currentRangePreset = "all";

    const channelIcons = {
      "ch_fridge": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="2" x2="12" y2="22"></line><path d="M17 5l-5 5-5-5"></path><path d="M17 19l-5-5-5 5"></path><line x1="2" y1="12" x2="22" y2="12"></line><path d="M5 7l5 5-5 5"></path><path d="M19 7l-5 5 5 5"></path></svg>',
      "ch_coffee": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 8h1a4 4 0 0 1 0 8h-1"></path><path d="M2 8h16v9a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V8z"></path><line x1="6" y1="1" x2="6" y2="4"></line><line x1="10" y1="1" x2="10" y2="4"></line><line x1="14" y1="1" x2="14" y2="4"></line></svg>',
      "ch_base": '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22v-5"></path><path d="M9 8V2"></path><path d="M15 8V2"></path><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"></path></svg>'
    };
    const defaultChannelIcon = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path></svg>';

    const scenarioDescriptions = {
      "night_incident": {
        type: "alert",
        html: "<strong>Срез 03:30 (Ночной инцидент):</strong> Активно 2 сбоя! Канал <em>Холодильная витрина</em> работает непрерывно уже 1.4 ч (превышен предел в 53 мин, подозрение на утечку хладагента). На линии <em>Дежурная сеть 24/7</em> ночной фон вырос на +294% (0.47 кВт вместо нормы 0.12 кВт — оставлен включенным прибор)."
      },
      "day_incident": {
        type: "alert",
        html: "<strong>Срез 12:30 (Дневной инцидент):</strong> Пиковая перегрузка на линии <em>Кофемашина и гриль</em>! Мощность достигла 4.48 кВт (+1064% выше нормы 0.38 кВт). Ночной инцидент холодильника благополучно завершился после разморозки в 04:36."
      },
      "end_of_day": {
        type: "normal",
        html: "<strong>Срез 23:59 (Итоги суток):</strong> Все каналы вернулись в калиброванный коридор нормы. Инциденты устранены персоналом, дежурная сеть вернулась к эталонному фону 0.11 кВт, компрессор витрины снова отключается каждые 20 минут."
      }
    };

    // Переключение демонстрационного среза
    function setSnapshot(key) {
      currentSnapshotKey = key;
      document.querySelectorAll(".snapshot-btn").forEach(btn => btn.classList.remove("active"));
      if (key === "night_incident") document.getElementById("btnSnapNight").classList.add("active");
      if (key === "day_incident") document.getElementById("btnSnapDay").classList.add("active");
      if (key === "end_of_day") document.getElementById("btnSnapEnd").classList.add("active");

      // Обновление баннера описания
      const scInfo = scenarioDescriptions[key] || scenarioDescriptions["night_incident"];
      const banner = document.getElementById("scenarioBanner");
      banner.className = `scenario-banner ${scInfo.type}`;
      document.getElementById("scenarioText").innerHTML = scInfo.html;

      renderKPI();
      renderTable();
      renderTabs();
    }

    // Рендер верхних KPI
    function renderKPI() {
      const rows = (rawData.snapshots && rawData.snapshots[currentSnapshotKey])
                    ? rawData.snapshots[currentSnapshotKey]
                    : rawData.summary_table;

      let totalPower = 0;
      let anomalyCount = 0;

      rows.forEach(r => {
        totalPower += (r.current_power_kw || 0);
        if (r.status_code === "ANOMALY") anomalyCount++;
      });

      document.getElementById("kpiTotalPower").textContent = totalPower.toFixed(2) + " кВт";
      const pct = Math.min(100, Math.round((totalPower / 15.0) * 100));
      const pBar = document.getElementById("kpiPowerBar");
      pBar.style.transform = `scaleX(${Math.max(0.02, pct / 100)})`;
      pBar.style.backgroundColor = pct > 70 ? "var(--danger)" : pct > 40 ? "var(--brand-amber)" : "var(--primary)";
      document.getElementById("kpiPowerLimit").textContent = `${pct}% от лимита ввода 15 кВт`;

      const kpiActiveAlerts = document.getElementById("kpiActiveAlerts");
      const kpiStatusSubtext = document.getElementById("kpiStatusSubtext");

      if (anomalyCount > 0) {
        kpiActiveAlerts.textContent = `${anomalyCount} ${anomalyCount === 1 ? 'инцидент' : 'инцидента'}`;
        kpiActiveAlerts.style.color = "var(--danger)";
        kpiStatusSubtext.textContent = "Требуется вмешательство оператора";
      } else {
        kpiActiveAlerts.textContent = "В норме";
        kpiActiveAlerts.style.color = "var(--success)";
        kpiStatusSubtext.textContent = "Все 3 канала в пределах коридора";
      }
    }

    // Отрисовка таблицы сводного мониторинга
    function renderTable() {
      const tbody = document.getElementById("summaryTableBody");
      tbody.innerHTML = "";

      const rows = (rawData.snapshots && rawData.snapshots[currentSnapshotKey])
                    ? rawData.snapshots[currentSnapshotKey]
                    : rawData.summary_table;

      rows.forEach(row => {
        const tr = document.createElement("tr");
        const isAnomaly = row.status_code === "ANOMALY";
        const badgeClass = isAnomaly ? "status-anomaly" : "status-normal";
        const icon = channelIcons[row.channel_id] || defaultChannelIcon;

        // Расчет заполнения шкалы
        const pVal = row.current_power_kw || 0;
        let gaugePct = 30;
        if (row.channel_id === "ch_coffee") gaugePct = Math.min(100, (pVal / 4.5) * 100);
        else if (row.channel_id === "ch_fridge") gaugePct = Math.min(100, (pVal / 1.0) * 100);
        else gaugePct = Math.min(100, (pVal / 0.5) * 100);

        tr.innerHTML = `
          <td>
            <div class="channel-cell">
              <div class="channel-icon-wrap">${icon}</div>
              <div class="channel-info">
                <h4>${row.channel_name}</h4>
                <span>${row.channel_id}</span>
              </div>
            </div>
          </td>
          <td>
            <span class="type-pill">${row.channel_type_label}</span>
          </td>
          <td>
            <div class="power-metric">
              <div class="power-main">${row.current_power_kw.toFixed(3)} кВт</div>
              <div class="power-sub">${row.current_current_a.toFixed(2)} А · ${row.current_voltage_v} В</div>
              <div class="load-gauge">
                <div class="load-gauge-bar ${isAnomaly ? 'danger' : ''}" style="transform: scaleX(${Math.max(0.02, gaugePct / 100)});"></div>
              </div>
            </div>
          </td>
          <td>
            <div class="norm-box">
              ${row.norm_range_str}
            </div>
          </td>
          <td>
            <span class="status-badge ${badgeClass}">
              <span class="status-dot" aria-hidden="true"></span>
              ${isAnomaly ? 'Отклонение' : 'В норме'}
            </span>
          </td>
          <td>
            <div class="incident-diag ${isAnomaly ? 'alert' : ''}">
              ${row.last_anomaly_description}
            </div>
          </td>
        `;
        tbody.appendChild(tr);
      });
    }

    // Вкладки переключения каналов графика
    function renderTabs() {
      const container = document.getElementById("channelTabs");
      container.innerHTML = "";

      const currentRows = (rawData.snapshots && rawData.snapshots[currentSnapshotKey])
                           ? rawData.snapshots[currentSnapshotKey]
                           : rawData.summary_table;

      const channelStatusMap = {};
      currentRows.forEach(r => {
        channelStatusMap[r.channel_id] = r.status_code === "ANOMALY";
      });

      Object.keys(rawData.charts).forEach(cid => {
        const ch = rawData.charts[cid];
        const isAlert = channelStatusMap[cid];
        const icon = channelIcons[cid] || defaultChannelIcon;

        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `tab-btn ${cid === activeChannelId ? 'active' : ''}`;
        btn.innerHTML = `
          <span style="display:inline-flex;align-items:center;">${icon}</span>
          <span>${ch.channel_name}</span>
          <span class="tab-status-dot ${isAlert ? 'danger' : ''}" aria-hidden="true"></span>
        `;
        btn.onclick = () => {
          activeChannelId = cid;
          renderTabs();
          renderChart();
          renderProfileDrawer();
        };
        container.appendChild(btn);
      });
    }

    // Фильтр диапазона времени графика
    function setChartRange(preset, btnEl) {
      currentRangePreset = preset;
      document.querySelectorAll(".range-btn").forEach(btn => btn.classList.remove("active"));
      if (btnEl) btnEl.classList.add("active");
      renderChart();
    }

    // Отрисовка профиля калибровки
    function renderProfileDrawer() {
      const ch = rawData.charts[activeChannelId];
      const drawer = document.getElementById("channelProfileDrawer");
      if (!ch) return;

      let cycleText = "Не циклический (линейный мониторинг)";
      let limitText = "Порог медианы + 1σ";
      if (ch.channel_id === "ch_fridge") {
        cycleText = "24 мин ВКЛ / 20 мин ВЫКЛ (медиана)";
        limitText = "53 мин непрерывной работы макс.";
      } else if (ch.channel_id === "ch_base") {
        cycleText = "Постоянный базовый фон 24/7";
        limitText = "0.168 кВт (+40% к фону 0.12 кВт)";
      } else if (ch.channel_id === "ch_coffee") {
        cycleText = "Импульсный режим в рабочие часы";
        limitText = "3.10 кВт (макс. норма 1 фазы)";
      }

      drawer.innerHTML = `
        <div>
          <div class="profile-item-title">Тип оборудования</div>
          <div class="profile-item-value">${ch.channel_type_label}</div>
        </div>
        <div>
          <div class="profile-item-title">Режим работы</div>
          <div class="profile-item-value">${cycleText}</div>
        </div>
        <div>
          <div class="profile-item-title">Порог срабатывания алертов</div>
          <div class="profile-item-value">${limitText}</div>
        </div>
        <div>
          <div class="profile-item-title">Калибровка алгоритма</div>
          <div class="profile-item-value">Медиана ± 1σ (IQR фильтрация шума)</div>
        </div>
      `;
    }

    // Рендер хроники алертов
    function renderAlertsFeed() {
      const grid = document.getElementById("alertsHistoryGrid");
      grid.innerHTML = "";

      const history = [
        {
          time: "01:14",
          channel: "Дежурная сеть 24/7",
          type: "Завышенная ночная база (+287%)",
          desc: "Потребление 0.464 кВт превысило порог 0.168 кВт. Дебаунсинг 15 мин подтвердил забытый включенным прибор.",
          resolved: true
        },
        {
          time: "02:58",
          channel: "Холодильная витрина",
          type: "Нарушение цикличности компрессора",
          desc: "Компрессор непрерывно работал 53 минуты без отключения. Предотвращена порча молочной продукции.",
          resolved: true
        },
        {
          time: "12:09",
          channel: "Кофемашина и гриль",
          type: "Перегрузка в рабочие часы (> 4.3 кВт)",
          desc: "Пиковое потребление 4.475 кВт в течение 31 мин. Своевременное оповещение персонала о риске отключения автомата ввода.",
          resolved: true
        }
      ];

      const clockIcon = '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>';
      const checkIcon = '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg>';

      history.forEach(item => {
        const div = document.createElement("div");
        div.className = `alert-card-item ${item.resolved ? 'resolved' : ''}`;
        div.innerHTML = `
          <div class="alert-card-item-top">
            <span class="alert-card-time">${clockIcon} ${item.time}</span>
            <span class="alert-card-status" style="color: ${item.resolved ? 'var(--brand-teal)' : 'var(--danger)'};">
              ${item.resolved ? `${checkIcon} Завершен` : 'Активен'}
            </span>
          </div>
          <div class="alert-card-title">${item.channel} — ${item.type}</div>
          <div class="alert-card-desc">${item.desc}</div>
        `;
        grid.appendChild(div);
      });
    }

    // Отрисовка интерактивного графика (SVG)
    function renderChart() {
      const ch = rawData.charts[activeChannelId];
      if (!ch) return;

      const wrapper = document.getElementById("chartWrapper");
      const svg = document.getElementById("chartSvg");
      const hud = document.getElementById("chartHud");

      const rect = svg.getBoundingClientRect();
      const width = rect.width || 1120;
      const height = rect.height || 336;
      const padding = { top: 20, right: 28, bottom: 38, left: 68 };

      const plotW = width - padding.left - padding.right;
      const plotH = height - padding.top - padding.bottom;

      // Определение среза индексов (Range Preset)
      let startIdx = 0;
      let endIdx = ch.timestamps.length - 1;
      if (currentRangePreset === "night") {
        startIdx = 0;
        endIdx = Math.min(ch.timestamps.length - 1, 6 * 60);
      } else if (currentRangePreset === "day") {
        startIdx = Math.min(ch.timestamps.length - 1, 6 * 60);
        endIdx = Math.min(ch.timestamps.length - 1, 18 * 60);
      } else if (currentRangePreset === "evening") {
        startIdx = Math.min(ch.timestamps.length - 1, 18 * 60);
        endIdx = ch.timestamps.length - 1;
      }

      const totalSlice = endIdx - startIdx + 1;

      // Масштабирование
      const sliceActual = ch.actual_kw.slice(startIdx, endIdx + 1);
      const sliceUpper = ch.corridor_upper.slice(startIdx, endIdx + 1);
      const maxVal = Math.max(...sliceActual, ...sliceUpper) * 1.15 || 1.0;

      const getX = (sliceI) => padding.left + (sliceI / (totalSlice - 1)) * plotW;
      const getY = (val) => padding.top + plotH - (val / maxVal) * plotH;

      // Построение полигона коридора нормы
      let corridorPath = `M ${getX(0)} ${getY(ch.corridor_upper[startIdx])} `;
      for (let i = 1; i < totalSlice; i++) {
        corridorPath += `L ${getX(i)} ${getY(ch.corridor_upper[startIdx + i])} `;
      }
      for (let i = totalSlice - 1; i >= 0; i--) {
        corridorPath += `L ${getX(i)} ${getY(ch.corridor_lower[startIdx + i])} `;
      }
      corridorPath += "Z";

      // Медиана
      let medianPath = `M ${getX(0)} ${getY(ch.median_line[startIdx])} `;
      for (let i = 1; i < totalSlice; i++) {
        medianPath += `L ${getX(i)} ${getY(ch.median_line[startIdx + i])} `;
      }

      // Линия факта
      let factPath = `M ${getX(0)} ${getY(ch.actual_kw[startIdx])} `;
      for (let i = 1; i < totalSlice; i++) {
        factPath += `L ${getX(i)} ${getY(ch.actual_kw[startIdx + i])} `;
      }

      // Площадь под линией факта
      let factArea = `M ${getX(0)} ${getY(ch.actual_kw[startIdx])} `;
      for (let i = 1; i < totalSlice; i++) {
        factArea += `L ${getX(i)} ${getY(ch.actual_kw[startIdx + i])} `;
      }
      factArea += `L ${getX(totalSlice - 1)} ${padding.top + plotH} L ${getX(0)} ${padding.top + plotH} Z`;

      // Сетка и оси Y
      let gridSvg = "";
      const yTicks = 5;
      for (let t = 0; t <= yTicks; t++) {
        const v = (maxVal / yTicks) * t;
        const yPos = getY(v);
        gridSvg += `
          <line x1="${padding.left}" y1="${yPos}" x2="${width - padding.right}" y2="${yPos}" stroke="var(--chart-grid)" stroke-dasharray="${t === 0 ? 'none' : '3,3'}" />
          <text x="${padding.left - 10}" y="${yPos + 4}" fill="var(--chart-text)" font-size="11" font-family="var(--font-mono)" text-anchor="end">${v.toFixed(2)} кВт</text>
        `;
      }

      // Метки времени по оси X
      let xTicksSvg = "";
      const stepSlice = Math.max(1, Math.floor(totalSlice / 8));
      for (let i = 0; i < totalSlice; i += stepSlice) {
        const fullIdx = startIdx + i;
        const xPos = getX(i);
        const timeLabel = ch.timestamps[fullIdx].split(" ")[1] || ch.timestamps[fullIdx];
        xTicksSvg += `
          <line x1="${xPos}" y1="${padding.top + plotH}" x2="${xPos}" y2="${padding.top + plotH + 5}" stroke="var(--chart-tick)" />
          <text x="${xPos}" y="${padding.top + plotH + 20}" fill="var(--chart-text)" font-size="11" font-family="var(--font-mono)" text-anchor="middle">${timeLabel}</text>
        `;
      }

      // Маркеры аномалий
      let markersSvg = "";
      ch.anomaly_markers.forEach(anom => {
        const fullIdx = ch.timestamps.findIndex(t => t === anom.start_time || t.startsWith(anom.start_time));
        if (fullIdx >= startIdx && fullIdx <= endIdx) {
          const sliceI = fullIdx - startIdx;
          const cx = getX(sliceI);
          const cy = getY(anom.power_kw);

          markersSvg += `
            <g class="marker-group">
              <circle cx="${cx}" cy="${cy}" r="10" fill="var(--chart-marker-bg)" stroke="var(--chart-marker-ring)" stroke-width="1" />
              <circle cx="${cx}" cy="${cy}" r="4.5" fill="var(--chart-marker)" stroke="var(--chart-marker-stroke)" stroke-width="1.5" />
            </g>
          `;
        }
      });

      svg.innerHTML = `
        <defs>
          <linearGradient id="factAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="var(--chart-line)" stop-opacity="0.20"/>
            <stop offset="100%" stop-color="var(--chart-line)" stop-opacity="0.01"/>
          </linearGradient>
        </defs>

        ${gridSvg}
        ${xTicksSvg}

        <!-- Коридор нормы -->
        <path d="${corridorPath}" fill="var(--corridor-fill)" stroke="var(--corridor-stroke)" stroke-width="1" stroke-dasharray="4,4" />

        <!-- Медиана -->
        <path d="${medianPath}" fill="none" stroke="var(--chart-text)" stroke-width="1.2" stroke-dasharray="2,3" />

        <!-- Площадь факта -->
        <path d="${factArea}" fill="url(#factAreaGrad)" />

        <!-- Линия факта -->
        <path d="${factPath}" fill="none" stroke="var(--chart-line)" stroke-width="1.8" stroke-linejoin="round" />

        <!-- Вертикальная линия перекрестья мыши -->
        <line id="crosshairLine" x1="0" y1="${padding.top}" x2="0" y2="${padding.top + plotH}" stroke="var(--ink-muted)" stroke-dasharray="3,3" opacity="0" pointer-events="none"/>
        <circle id="crosshairDot" cx="0" cy="0" r="4.5" fill="var(--chart-line)" stroke="var(--chart-marker-stroke)" stroke-width="1.75" opacity="0" pointer-events="none"/>

        ${markersSvg}
      `;

      // Интерактивное наведение мыши на график (Crosshair HUD)
      const crossLine = document.getElementById("crosshairLine");
      const crossDot = document.getElementById("crosshairDot");

      wrapper.onmousemove = (e) => {
        const svgBox = svg.getBoundingClientRect();
        const mouseX = e.clientX - svgBox.left;
        const mouseY = e.clientY - svgBox.top;

        if (mouseX < padding.left || mouseX > width - padding.right || mouseY < padding.top || mouseY > padding.top + plotH) {
          hud.style.opacity = "0";
          crossLine.style.opacity = "0";
          crossDot.style.opacity = "0";
          return;
        }

        const relativeX = (mouseX - padding.left) / plotW;
        const sliceI = Math.min(totalSlice - 1, Math.max(0, Math.round(relativeX * (totalSlice - 1))));
        const fullIdx = startIdx + sliceI;

        const timeStr = ch.timestamps[fullIdx];
        const valKw = ch.actual_kw[fullIdx];
        const medKw = ch.median_line[fullIdx];
        const upKw = ch.corridor_upper[fullIdx];
        const lowKw = ch.corridor_lower[fullIdx];

        const cx = getX(sliceI);
        const cy = getY(valKw);

        crossLine.setAttribute("x1", cx);
        crossLine.setAttribute("x2", cx);
        crossLine.style.opacity = "1";

        crossDot.setAttribute("cx", cx);
        crossDot.setAttribute("cy", cy);
        crossDot.style.opacity = "1";

        const isExceed = valKw > upKw;
        const deltaPct = Math.round(((valKw - medKw) / (medKw || 0.001)) * 100);

        hud.innerHTML = `
          <div class="hud-time">
            <span>${timeStr.split(" ")[1] || timeStr}</span>
            <span style="font-size:11px; color:${isExceed ? 'var(--danger)' : 'var(--success)'}; font-weight:600;">
              ${isExceed ? 'Превышение нормы' : 'В коридоре'}
            </span>
          </div>
          <div class="hud-row">
            <span class="hud-label">Факт мощности:</span>
            <span class="hud-val ${isExceed ? 'alert' : 'actual'}">${valKw.toFixed(3)} кВт</span>
          </div>
          <div class="hud-row">
            <span class="hud-label">Медиана нормы:</span>
            <span class="hud-val">${medKw.toFixed(3)} кВт</span>
          </div>
          <div class="hud-row">
            <span class="hud-label">Коридор (±1σ):</span>
            <span class="hud-val">${lowKw.toFixed(2)} – ${upKw.toFixed(2)} кВт</span>
          </div>
          <div class="hud-row" style="border-top: 1px solid var(--border); padding-top: 5px; margin-top: 5px;">
            <span class="hud-label">Отклонение:</span>
            <span class="hud-val" style="color: ${deltaPct > 0 ? 'var(--danger)' : 'var(--ink-secondary)'};">${deltaPct > 0 ? '+' : ''}${deltaPct}% к норме</span>
          </div>
        `;

        const clampedX = Math.max(120, Math.min(width - 120, cx));
        hud.style.opacity = "1";
        hud.style.left = `${clampedX}px`;
        hud.style.top = `${Math.max(padding.top + 36, cy - 12)}px`;
      };

      wrapper.onmouseleave = () => {
        hud.style.opacity = "0";
        crossLine.style.opacity = "0";
        crossDot.style.opacity = "0";
      };
    }

    // Переключение темы (по умолчанию тёмная)
    const moonSvg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>';
    const sunSvg = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>';

    function applyTheme(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      const btn = document.getElementById("themeToggleBtn");
      const iconEl = document.getElementById("themeToggleIcon");
      const labelEl = document.getElementById("themeToggleLabel");
      if (btn && iconEl && labelEl) {
        const isDark = theme === "dark";
        btn.setAttribute("aria-pressed", String(isDark));
        iconEl.innerHTML = isDark ? moonSvg : sunSvg;
        labelEl.textContent = isDark ? "Тёмная" : "Светлая";
      }
    }

    function toggleTheme() {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      const next = current === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem("wattcontrol_theme", next);
      } catch (e) {}
    }

    function initTheme() {
      let saved = "dark";
      try {
        const stored = localStorage.getItem("wattcontrol_theme");
        if (stored === "light" || stored === "dark") saved = stored;
      } catch (e) {}
      applyTheme(saved);
    }

    window.addEventListener("resize", renderChart);

    // Первоначальная загрузка
    initTheme();
    setSnapshot("night_incident");
    renderProfileDrawer();
    renderAlertsFeed();
    setTimeout(renderChart, 60);
  </script>
</body>
</html>
"""
        final_html = html_template.replace("__DATA_JSON__", data_json)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(final_html)
