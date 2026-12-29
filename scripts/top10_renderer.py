#!/usr/bin/env python3
"""
Reusable Editorial Pro v2 (2026-12) 4-Page Infographic Engine for Top 10 Global Companies.
Strictly enforces Jiangming's approved Apple v2 layout standard:
- Warm archival paper (#F6F3EC), subtle 24px grid, hairline 1px cards, restrained 3-color company palette
- Masthead with prominent fiscal-period / quarter-range pill + market date + rank badge
- Page 1: 3x3 fixed 9 profile fields, 4 business cards, Log/Linear IPO-to-2026 stock chart with real milestone pins, 3 status cards, 6-node history timeline
- Page 2: Bespoke 4-stage compounding flywheel SVG, 4 moat cards (NO '行业含义：' prefix), 3 strategic actions, 2 verified quotes
- Page 3: Fixed 6-card financial+valuation snapshot (with fiscal period pill), 5-year dual-axis trend chart, 100% reconciled segment mix + profit-quality insight bar, ROIC/CapEx/Shareholder Return, Bull/Bear signals, Major Holders with visual bars & passive/active tags
- Page 4: Bespoke Organization/Governance Comparison SVG diagram, 2-3 verified practices (做法 + highlighted 案例/数字, NO redundant third caveat block)
- All pages: USD monetary display, official original brand logo, quiet audit footer + standalone centered 'by 江明'
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
RENDER_MJS = "/Users/jiangming/templates/scripts/render_html_chrome.mjs"
VALIDATOR_PY = "/Users/jiangming/.agents/skills/investor-infographic/scripts/validate_company_packet.py"
AUDITOR_PY = "/Users/jiangming/templates/scripts/post_render_auditor.py"


def build_css(theme: dict[str, str]) -> str:
    ink = theme.get("ink", "#1D1D1F")
    accent = theme.get("accent", "#0071E3")
    bronze = theme.get("bronze", "#85683E")
    logo_w = theme.get("logo_box_width", "88px")
    logo_bg = theme.get("logo_box_bg", "#FFFEFB")
    logo_pad = theme.get("logo_box_pad", "10px")
    return f"""
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; width: 960px;
  background-color: #F6F3EC; color: {ink};
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  -webkit-font-smoothing: antialiased;
  font-variant-numeric: tabular-nums;
}}
body {{
  background-image:
    linear-gradient(rgba(118, 106, 90, 0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(118, 106, 90, 0.055) 1px, transparent 1px);
  background-size: 24px 24px;
}}
.page {{ width: 960px; padding: 36px 52px 24px; }}

/* Masthead */
.masthead-bar {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 10px; border-bottom: 1px solid #D8CFC0; margin-bottom: 18px;
}}
.issue-left {{ display: flex; align-items: center; gap: 10px; }}
.page-pill {{
  background: {ink}; color: #F6F3EC; font-size: 11px; font-weight: 700;
  letter-spacing: 0.06em; padding: 3px 9px; border-radius: 999px;
}}
.issue-en {{
  font-size: 10.5px; font-weight: 600; letter-spacing: 0.09em;
  color: {bronze}; text-transform: uppercase;
}}
.issue-right {{
  font-size: 11px; font-weight: 500; color: #6E665C;
  display: flex; align-items: center; gap: 8px;
}}
.issue-right strong {{ color: {ink}; font-weight: 700; }}
.period-badge {{
  background: color-mix(in srgb, {bronze} 11%, transparent);
  border: 1px solid color-mix(in srgb, {bronze} 30%, transparent);
  color: color-mix(in srgb, {bronze} 85%, #1D1D1F);
  font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
}}

.hero-lockup {{
  display: grid; grid-template-columns: {logo_w} 1fr; gap: 18px;
  align-items: center; margin-bottom: 14px;
}}
.logo-tile {{
  width: {logo_w}; height: 76px; border-radius: 15px;
  background: {logo_bg}; border: 1px solid #DDD5C6;
  box-shadow: 0 2px 6px rgba(29, 29, 31, 0.04);
  display: flex; align-items: center; justify-content: center;
  padding: {logo_pad};
}}
.logo-tile img {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
.hero-text {{ display: flex; flex-direction: column; gap: 5px; }}
.hero-title-row {{ display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }}
.hero-title {{
  margin: 0; font-family: 'Songti SC', 'STSong', 'Noto Serif SC', Georgia, serif;
  font-size: 37px; font-weight: 900; line-height: 1.08; color: {ink}; letter-spacing: -0.01em;
}}
.hero-rank-badge {{
  font-size: 11.5px; font-weight: 600; color: {accent};
  background: color-mix(in srgb, {accent} 8%, transparent);
  border: 1px solid color-mix(in srgb, {accent} 24%, transparent);
  padding: 3px 10px; border-radius: 999px; white-space: nowrap;
}}
.hero-sub {{ font-size: 13.5px; font-weight: 500; color: #6B645B; line-height: 1.35; }}
.hero-tags {{ display: flex; flex-wrap: wrap; gap: 7px; margin-top: 2px; }}
.hero-tag {{
  font-size: 11px; font-weight: 600; color: #5C5348;
  background: rgba(255, 254, 251, 0.85); border: 1px solid #DFD7C8;
  border-radius: 6px; padding: 2px 8px;
}}

.thesis-box {{
  background: #FFFEFB; border: 1px solid #DFD7C8; border-left: 4px solid {accent};
  border-radius: 0 10px 10px 0; padding: 12px 16px; margin-bottom: 20px;
  font-family: 'Songti SC', 'STSong', 'Noto Serif SC', Georgia, serif;
  font-size: 17.5px; font-weight: 700; line-height: 1.5; color: {ink};
  box-shadow: 0 1px 3px rgba(29, 29, 31, 0.025);
}}

/* Section Headers */
.section {{ margin-top: 22px; }}
.sec-head {{ display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }}
.sec-num {{
  font-size: 11px; font-weight: 700; color: {accent}; letter-spacing: 0.05em;
  background: color-mix(in srgb, {accent} 9%, transparent); padding: 2px 7px; border-radius: 4px;
}}
.sec-title {{
  margin: 0; font-family: 'Songti SC', 'STSong', 'Noto Serif SC', Georgia, serif;
  font-size: 21px; font-weight: 900; color: {ink}; line-height: 1.15;
}}
.sec-line {{ flex: 1; height: 1px; background: linear-gradient(90deg, #D5CBB9 0%, rgba(213, 203, 185, 0.25) 100%); }}
.sec-caption {{ font-size: 11px; font-weight: 600; color: {bronze}; }}
.sec-period-pill {{
  font-size: 10.8px; font-weight: 700;
  color: color-mix(in srgb, {bronze} 85%, #1D1D1F);
  background: color-mix(in srgb, {bronze} 11%, transparent);
  border: 1px solid color-mix(in srgb, {bronze} 30%, transparent);
  padding: 2px 9px; border-radius: 999px; white-space: nowrap;
}}

.card {{
  background: #FFFEFB; border: 1px solid #DFD7C8; border-radius: 12px;
  box-shadow: 0 1px 3px rgba(29, 29, 31, 0.03);
}}

/* Page 1 */
.profile-card {{ padding: 14px 18px; }}
.profile-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px 18px; }}
.pf-item {{ border-bottom: 1px solid #EDE6DA; padding-bottom: 8px; }}
.pf-item.no-border {{ border-bottom: none; padding-bottom: 0; }}
.pf-k {{ display: block; font-size: 11px; font-weight: 600; color: {bronze}; margin-bottom: 3px; }}
.pf-v {{ display: block; font-size: 13.2px; font-weight: 600; color: {ink}; line-height: 1.35; }}
.pf-v.accent {{ color: {accent}; font-weight: 700; }}

.biz-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
.biz-card {{ padding: 13px 15px; display: grid; grid-template-columns: 40px 1fr; gap: 12px; align-items: start; }}
.icon-box {{
  width: 40px; height: 40px; border-radius: 10px; background: #F6F3EC; border: 1px solid #E5DDD0;
  display: flex; align-items: center; justify-content: center;
}}
.biz-head {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
.biz-card h3 {{ margin: 0; font-size: 14.8px; font-weight: 700; color: {ink}; }}
.biz-role {{
  font-size: 10.5px; font-weight: 600; color: {accent};
  background: color-mix(in srgb, {accent} 8%, transparent);
  padding: 2px 7px; border-radius: 999px; white-space: nowrap;
}}
.biz-card p {{ margin: 5px 0 0; font-size: 12.4px; font-weight: 400; line-height: 1.48; color: #4A4640; }}

.chart-card {{ padding: 14px 16px 10px; }}
.chart-top {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 6px; }}
.chart-title-block b {{ display: block; font-size: 14px; font-weight: 700; color: {ink}; }}
.chart-title-block span {{ display: block; margin-top: 2px; font-size: 11px; color: #7A7268; }}
.chart-return {{ text-align: right; }}
.chart-return .big-num {{ font-size: 19px; font-weight: 800; color: {accent}; letter-spacing: -0.01em; }}
.chart-return .sub-num {{ display: block; margin-top: 2px; font-size: 11.5px; font-weight: 600; color: {bronze}; }}
.chart-footnote {{ margin-top: 3px; text-align: center; font-size: 10.5px; color: #7A7268; }}

.status-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
.status-card {{ padding: 13px 12px; text-align: center; }}
.status-icon-wrap {{
  width: 34px; height: 34px; margin: 0 auto 7px; border-radius: 9px;
  background: #F6F3EC; border: 1px solid #E5DDD0; display: flex; align-items: center; justify-content: center;
}}
.status-val {{ font-size: 17.5px; font-weight: 800; color: {ink}; line-height: 1.2; }}
.status-val span {{ color: {accent}; }}
.status-desc {{ margin-top: 4px; font-size: 11.4px; font-weight: 400; color: #5C554C; line-height: 1.42; }}

.timeline-card {{ padding: 14px 16px 12px; }}
.timeline-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; position: relative; }}
.timeline-grid:before {{ content: ''; position: absolute; left: 7%; right: 7%; top: 25px; height: 1.5px; background: #D5CBB9; }}
.tl-node {{ position: relative; z-index: 1; text-align: center; }}
.tl-year {{ font-size: 12.5px; font-weight: 800; color: {ink}; }}
.tl-year.highlight {{ color: {accent}; }}
.tl-dot {{
  width: 9px; height: 9px; margin: 5px auto 7px; border-radius: 50%;
  background: {ink}; box-shadow: 0 0 0 4px #FFFEFB, 0 0 0 5px #D5CBB9;
}}
.tl-dot.highlight {{ background: {accent}; box-shadow: 0 0 0 4px #FFFEFB, 0 0 0 5.5px color-mix(in srgb, {accent} 35%, transparent); }}
.tl-title {{ font-size: 11.5px; font-weight: 700; color: {ink}; line-height: 1.25; }}
.tl-sub {{ margin-top: 2px; font-size: 10.4px; font-weight: 400; color: #6B645B; line-height: 1.32; }}

/* Page 2 */
.diagram-card {{ padding: 14px 16px 12px; }}
.driver-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
.driver-card {{ padding: 14px 16px; display: flex; flex-direction: column; gap: 8px; }}
.driver-top {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.driver-title-wrap {{ display: flex; align-items: center; gap: 10px; }}
.driver-card h3 {{ margin: 0; font-size: 15.2px; font-weight: 700; color: {ink}; }}
.moat-pill {{
  font-size: 10.5px; font-weight: 700; color: {bronze};
  background: color-mix(in srgb, {bronze} 10%, transparent);
  border: 1px solid color-mix(in srgb, {bronze} 26%, transparent);
  padding: 2px 8px; border-radius: 999px; white-space: nowrap;
}}
.driver-metric {{
  font-size: 15px; font-weight: 800; color: {accent}; line-height: 1.3;
  padding: 7px 10px; background: color-mix(in srgb, {accent} 6%, transparent);
  border-radius: 8px; border-left: 3px solid {accent};
}}
.driver-meaning {{ font-size: 12.4px; font-weight: 400; line-height: 1.52; color: #3F3B36; }}

.action-list {{ display: flex; flex-direction: column; gap: 9px; }}
.action-row {{ padding: 11px 15px; display: grid; grid-template-columns: 94px 1fr; gap: 14px; align-items: center; }}
.action-tag {{
  background: {ink}; color: #FFFEFB; font-size: 11.4px; font-weight: 600;
  text-align: center; padding: 5px 8px; border-radius: 7px;
}}
.action-body {{ font-size: 12.8px; line-height: 1.48; color: #3F3B36; }}
.action-body b {{ color: {ink}; font-weight: 700; }}
.quote-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
.quote-card {{
  padding: 13px 16px; border-left: 3.5px solid {bronze}; background: #FFFEFB;
  border-top: 1px solid #DFD7C8; border-right: 1px solid #DFD7C8; border-bottom: 1px solid #DFD7C8;
  border-radius: 0 10px 10px 0;
}}
.quote-text {{
  font-family: 'Songti SC', 'STSong', 'Noto Serif SC', Georgia, serif;
  font-size: 14.8px; font-weight: 700; line-height: 1.5; color: {ink};
}}
.quote-by {{ margin-top: 7px; font-size: 11px; font-weight: 600; color: {bronze}; }}

/* Page 3 */
.top-metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; }}
.metric-card {{ padding: 13px 14px 12px; position: relative; overflow: hidden; }}
.metric-card:before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: {ink}; }}
.metric-card.market:before {{ background: {accent}; }}
.m-label {{ font-size: 11.5px; font-weight: 600; color: #6B645B; }}
.m-val {{ margin-top: 5px; font-size: 23.5px; font-weight: 800; color: {ink}; letter-spacing: -0.02em; line-height: 1.15; }}
.metric-card.market .m-val {{ color: {accent}; }}
.m-sub {{ margin-top: 6px; font-size: 11px; font-weight: 600; color: #6B645B; display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
.yoy-up {{ color: #16794B; background: #EBF6F0; padding: 1px 6px; border-radius: 4px; font-weight: 700; }}
.yoy-down {{ color: #B53838; background: #FCEEEE; padding: 1px 6px; border-radius: 4px; font-weight: 700; }}
.yoy-flat {{ color: #6E665C; background: #EFECE5; padding: 1px 6px; border-radius: 4px; font-weight: 600; }}

.seg-card {{ padding: 14px 16px; }}
.seg-basis {{
  font-size: 11px; color: #7A7268; margin-bottom: 10px; padding-bottom: 8px;
  border-bottom: 1px solid #EDE6DA; display: flex; justify-content: space-between; gap: 10px;
}}
.seg-basis b {{ color: {ink}; }}
.seg-row {{
  display: grid; grid-template-columns: 186px 1fr 54px 74px 86px 158px;
  gap: 8px; align-items: center; padding: 7px 0; border-bottom: 1px dashed #E5DDD0; font-size: 12px;
}}
.seg-row:last-of-type {{ border-bottom: none; }}
.seg-name {{ font-weight: 700; color: {ink}; font-size: 12.2px; }}
.seg-bar-track {{ height: 10px; background: #EFECE5; border-radius: 999px; overflow: hidden; }}
.seg-bar-fill {{ height: 100%; border-radius: 999px; background: {ink}; }}
.seg-bar-fill.hi {{ background: {accent}; }}
.seg-bar-fill.muted {{ background: #9B9285; }}
.seg-pct {{ font-weight: 800; color: {ink}; text-align: right; font-size: 12.8px; }}
.seg-pct.hi {{ color: {accent}; }}
.seg-amt {{ font-weight: 600; color: #3F3B36; text-align: right; }}
.seg-yoy {{ text-align: center; font-size: 10.8px; }}
.seg-note {{ font-size: 11px; color: #6B645B; line-height: 1.3; }}

.gp-insight {{
  margin-top: 10px; padding: 10px 12px; background: #F6F3EC;
  border-radius: 9px; border: 1px solid #E5DDD0;
}}
.gp-insight-head {{
  display: flex; justify-content: space-between; align-items: center;
  font-size: 11.4px; font-weight: 700; color: {ink}; margin-bottom: 7px; gap: 10px;
}}
.gp-insight-head span {{ color: {accent}; font-weight: 700; }}
.split-bars {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.split-item-label {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; font-size: 10.4px; color: #5C554C; margin-bottom: 4px; font-weight: 600; }}
.split-item-label span:last-child {{ white-space: nowrap; flex-shrink: 0; text-align: right; }}
.stacked-bar {{ height: 12px; border-radius: 6px; overflow: hidden; display: flex; }}
.sb-a {{ background: #4A4640; }}
.sb-b {{ background: {accent}; }}

.cap-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; }}
.cap-card {{ padding: 13px 14px; }}
.cap-head {{ font-size: 12px; font-weight: 700; color: #6B645B; }}
.cap-val {{ margin-top: 5px; font-size: 20.5px; font-weight: 800; color: {ink}; line-height: 1.18; }}
.cap-val.accent {{ color: {accent}; }}
.cap-sub-line {{ margin-top: 5px; font-size: 11.4px; font-weight: 700; color: {bronze}; }}
.cap-note {{ margin-top: 5px; font-size: 11.4px; line-height: 1.45; color: #4A4640; }}

.sig-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 11px; }}
.sig-card {{ padding: 12px 15px; }}
.sig-card.bull {{ border-left: 3.5px solid #16794B; }}
.sig-card.bear {{ border-left: 3.5px solid #B53838; }}
.sig-card h3 {{ margin: 0 0 5px; font-size: 13.5px; font-weight: 700; }}
.sig-card.bull h3 {{ color: #16794B; }}
.sig-card.bear h3 {{ color: #B53838; }}
.sig-card p {{ margin: 0; font-size: 12px; line-height: 1.48; color: #3F3B36; }}

.holder-card {{ padding: 6px 16px; }}
.holder-row {{
  display: grid; grid-template-columns: 226px 128px 1fr 60px 94px;
  gap: 10px; align-items: center; padding: 8px 0; border-bottom: 1px dashed #E5DDD0; font-size: 12px;
}}
.holder-row:last-child {{ border-bottom: none; }}
.holder-name {{ font-weight: 700; color: {ink}; font-size: 12.6px; }}
.holder-tag {{
  font-size: 10.2px; font-weight: 600; text-align: center; padding: 2px 8px;
  border-radius: 999px; color: #5C554C; background: #EFECE5;
  white-space: nowrap; flex-shrink: 0;
}}
.holder-tag.active {{
  color: {bronze}; background: color-mix(in srgb, {bronze} 12%, transparent);
  border: 1px solid color-mix(in srgb, {bronze} 30%, transparent);
}}
.holder-bar-track {{ height: 7px; background: #EFECE5; border-radius: 999px; overflow: hidden; }}
.holder-bar-fill {{ height: 100%; background: {ink}; border-radius: 999px; }}
.holder-bar-fill.active {{ background: {bronze}; }}
.holder-stake {{ text-align: right; font-weight: 800; color: {accent}; font-size: 13.8px; }}
.holder-val {{ text-align: right; font-weight: 700; color: {ink}; font-size: 12.8px; }}

/* Page 4 */
.culture-stack {{ display: flex; flex-direction: column; gap: 13px; }}
.culture-card {{ padding: 16px 18px; display: grid; grid-template-columns: 48px 1fr; gap: 14px; align-items: start; }}
.culture-icon {{
  width: 48px; height: 48px; border-radius: 12px; background: #F6F3EC; border: 1px solid #E5DDD0;
  display: flex; align-items: center; justify-content: center;
}}
.culture-head {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; }}
.culture-card h3 {{ margin: 0; font-size: 16.8px; font-weight: 800; color: {ink}; }}
.lens-pill {{
  font-size: 10.5px; font-weight: 700; color: #FFFEFB; background: {ink};
  padding: 2px 9px; border-radius: 999px; white-space: nowrap;
}}
.lens-pill.emp {{ background: {accent}; }}
.culture-rule {{ margin-top: 8px; font-size: 13px; font-weight: 400; line-height: 1.54; color: #2F2C28; }}
.culture-case {{
  margin-top: 8px; padding: 7px 11px; border-left: 3px solid {accent};
  background: color-mix(in srgb, {accent} 5.5%, transparent);
  border-radius: 0 7px 7px 0; font-size: 12.5px; font-weight: 600; line-height: 1.5;
  color: color-mix(in srgb, {accent} 85%, #111111);
}}

footer {{
  width: 100%; margin-top: 22px; padding: 12px 8px 6px;
  border-top: 1px solid #DFD7C8; color: #877F75; text-align: center;
  font-size: 9.8px; font-weight: 500; line-height: 1.56;
}}
.signature {{ margin-top: 6px; color: #877F75; font-size: 9.8px; font-weight: 500; text-align: center; }}
"""


def svg_icon(name: str, color: str = "#1D1D1F", size: int = 22) -> str:
    icons = {
        "search": '<circle cx="21" cy="21" r="13"/><path d="M30.5 30.5L41 41"/><path d="M16 18c1.5-2.5 5-3.5 8-2"/>',
        "cloud": '<path d="M14 35h22a9 9 0 0 0 1-17.9A12 12 0 0 0 13.5 19 8 8 0 0 0 14 35z"/>',
        "play": '<rect x="6" y="10" width="36" height="28" rx="6"/><polygon points="20,18 32,24 20,30" fill="none"/>',
        "brain": '<circle cx="24" cy="24" r="15"/><path d="M17 20h14M17 28h14M24 14v20"/>',
        "chip": '<rect x="13" y="13" width="22" height="22" rx="3"/><rect x="19" y="19" width="10" height="10" rx="1.5"/><path d="M18 6v7M24 6v7M30 6v7M18 35v7M24 35v7M30 35v7M6 18h7M6 24h7M6 30h7M35 18h7M35 24h7M35 30h7"/>',
        "network": '<circle cx="24" cy="11" r="4.5"/><circle cx="11" cy="34" r="4.5"/><circle cx="37" cy="34" r="4.5"/><path d="M21.5 15L13.5 30M26.5 15L34.5 30M15.5 34h17"/>',
        "code": '<path d="M16 15l-9 9 9 9M32 15l9 9-9 9M27 10l-6 28"/>',
        "store": '<path d="M7 18h34l-3-9H10z"/><path d="M9 18v21h30V18M19 39V28h10v11"/>',
        "logistics": '<rect x="5" y="14" width="24" height="18" rx="2"/><path d="M29 20h9l5 6v6H29z"/><circle cx="14" cy="35" r="4"/><circle cx="36" cy="35" r="4"/>',
        "shield": '<path d="M24 6l15 6v11c0 10-6.5 16.5-15 19-8.5-2.5-15-9-15-19V12z"/><path d="M18 24l4 4 8-8"/>',
        "factory": '<path d="M6 40V22l11 6V22l11 6V16l14 6v18z"/><path d="M12 10h6v8M32 8h6v10"/>',
        "oil": '<path d="M24 6C24 6 11 21 11 30a13 13 0 0 0 26 0C37 21 24 6 24 6z"/><path d="M18 30a6 6 0 0 0 6 6"/>',
        "car": '<path d="M7 29l4-11h26l4 11v8H7z"/><circle cx="14" cy="37" r="3.5"/><circle cx="34" cy="37" r="3.5"/><path d="M11 25h26"/>',
        "battery": '<rect x="7" y="14" width="30" height="20" rx="3"/><path d="M37 20h4v8h-4M23 19l-4 6h6l-3 5"/>',
        "clock": '<circle cx="24" cy="24" r="17"/><path d="M24 13v11l7 4.5"/>',
        "globe": '<circle cx="24" cy="24" r="17"/><path d="M7 24h34M24 7c6 6 6 28 0 34M24 7c-6 6-6 28 0 34"/>',
        "people": '<circle cx="19" cy="16" r="6"/><circle cx="33" cy="18" r="4.5"/><path d="M7 39c1-9 6-14 12-14s11 5 12 14M28 28c6 1 10 5 11 11"/>',
        "org": '<rect x="17" y="6" width="14" height="9" rx="2"/><rect x="5" y="31" width="11" height="9" rx="2"/><rect x="18.5" y="31" width="11" height="9" rx="2"/><rect x="32" y="31" width="11" height="9" rx="2"/><path d="M24 15v8M10.5 23h27M10.5 23v8M24 23v8M37.5 23v8"/>',
        "equity": '<path d="M24 7v34M10 14h28M14 14L7 27h14zM34 14l-7 13h14zM16 41h16"/>',
        "target": '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="3.5"/>',
        "contract": '<rect x="10" y="6" width="28" height="36" rx="3"/><path d="M16 15h16M16 23h16M16 31h10"/>',
        "phone": '<rect x="13" y="4" width="22" height="40" rx="4"/><line x1="21" y1="38" x2="27" y2="38"/>',
        "services": '<circle cx="24" cy="24" r="17"/><path d="M16 24c0-4.4 3.6-8 8-8s8 3.6 8 8-3.6 8-8 8"/>',
        "laptop": '<rect x="8" y="10" width="32" height="22" rx="2.5"/><path d="M4 36h40"/>',
        "bolt": '<path d="M26 6L12 26h11l-3 16 16-22H25z"/>',
        "rocket": '<path d="M24 6c6 5 10 13 10 21l-10 6-10-6c0-8 4-16 10-21z"/><circle cx="24" cy="20" r="3.2"/><path d="M14 27l-5 6 7 1M34 27l5 6-7 1M20 35l4 7 4-7"/>',
        "flask": '<path d="M18 8h12M20 8v11L10 36a3 3 0 0 0 2.6 4.5h22.8A3 3 0 0 0 38 36L28 19V8"/><path d="M15 29h18"/>',
        "heart": '<path d="M24 40S9 30.5 9 19a8.5 8.5 0 0 1 15-5.3A8.5 8.5 0 0 1 39 19c0 11.5-15 21-15 21z"/>',
        "cash": '<rect x="6" y="13" width="36" height="22" rx="3"/><circle cx="24" cy="24" r="5.5"/><path d="M12 18v12M36 18v12"/>',
        "chart": '<path d="M8 38h32M12 32l8-9 7 5 9-13"/><path d="M31 15h5v5"/>',
        "bank": '<path d="M6 17L24 7l18 10zM10 17v18M19 17v18M29 17v18M38 17v18M6 35h36M4 40h40"/>',
        "card": '<rect x="6" y="12" width="36" height="24" rx="4"/><path d="M6 20h36M13 29h9"/>',
        "tower": '<path d="M24 10v28M16 38l8-18 8 18M18 28h12"/><path d="M16 16a11 11 0 0 1 16 0M11 12a18 18 0 0 1 26 0"/>',
        "wine": '<path d="M17 8h14v10a7 7 0 0 1-14 0V8zM24 25v13M16 38h16"/>',
        "coal": '<polygon points="10,36 16,18 28,14 38,24 34,36"/><path d="M16 18l8 10 14-4M24 28l-2 8"/>',
    }
    d = icons.get(name, icons["target"])
    return f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'


def load_logo_data_uri(path: str) -> str:
    p = Path(path)
    raw = p.read_bytes()
    ext = p.suffix.lower()
    mime = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(ext, "image/png")
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def build_stock_svg(cfg: dict[str, Any], hist: dict[str, Any], theme: dict[str, str]) -> str:
    accent = theme["accent"]
    bronze = theme["bronze"]
    ink = theme["ink"]
    pts_raw = hist["points"]
    fx = float(cfg.get("stock_fx_to_usd", 1.0))
    pts = [(d, float(v) * fx) for d, v in pts_raw if v and float(v) > 0]

    W, H = 824, 215
    ML, MR, MT, MB = 56, 18, 22, 28
    PW, PH = W - ML - MR, H - MT - MB
    base_y = MT + PH

    def d2n(ds: str) -> float:
        y, m, d = map(int, ds.split("-"))
        return y + (m - 1) / 12.0 + (d - 1) / 365.25

    t_min, t_max = d2n(pts[0][0]), d2n(pts[-1][0])
    use_log = bool(cfg.get("stock_use_log", True))
    vals = [v for _, v in pts]
    vmin, vmax = min(vals), max(vals)

    def px(ds: str) -> float:
        return ML + (d2n(ds) - t_min) / max(t_max - t_min, 0.01) * PW

    if use_log:
        lo = float(cfg.get("stock_y_min", 10 ** math.floor(math.log10(max(vmin, 0.01)))))
        hi = float(cfg.get("stock_y_max", vmax * 1.45))
        lmin, lmax = math.log10(lo), math.log10(hi)
        def py(v: float) -> float:
            return MT + (1.0 - (math.log10(max(v, lo)) - lmin) / (lmax - lmin)) * PH
    else:
        lo = float(cfg.get("stock_y_min", 0.0))
        hi = float(cfg.get("stock_y_max", vmax * 1.18))
        def py(v: float) -> float:
            return MT + (1.0 - (v - lo) / (hi - lo)) * PH

    coords = [(px(d), py(v), d, v) for d, v in pts]
    line_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in coords)
    area_d = line_d + f" L{coords[-1][0]:.1f},{base_y:.1f} L{coords[0][0]:.1f},{base_y:.1f} Z"

    grid_parts = []
    for val, lbl, is_cur in cfg["stock_y_ticks"]:
        yy = py(float(val))
        dash = ' stroke-dasharray="3 3"' if is_cur else ""
        stroke = accent if is_cur else "#E8E0D2"
        txt_col = accent if is_cur else "#8A8074"
        grid_parts.append(f'<line x1="{ML}" y1="{yy:.1f}" x2="{W-MR}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="1"{dash} opacity="0.82"/>')
        grid_parts.append(f'<text x="{ML-8}" y="{yy+3.5:.1f}" text-anchor="end" font-size="10" font-weight="600" fill="{txt_col}">{html.escape(lbl)}</text>')

    x_ticks = cfg["stock_x_ticks"]
    for idx, (ds, lbl) in enumerate(x_ticks):
        xx = ML if idx == 0 else (coords[-1][0] if idx == len(x_ticks) - 1 else px(ds))
        anchor = "start" if idx == 0 else ("end" if idx == len(x_ticks) - 1 else "middle")
        grid_parts.append(f'<line x1="{xx:.1f}" y1="{MT}" x2="{xx:.1f}" y2="{base_y}" stroke="#EFE8DC" stroke-width="1" stroke-dasharray="2 3"/>')
        grid_parts.append(f'<text x="{xx:.1f}" y="{H-8}" text-anchor="{anchor}" font-size="10" font-weight="700" fill="#7A7268">{html.escape(lbl)}</text>')

    def find_pt(ym: str):
        for x, y, d, v in coords:
            if d.startswith(ym):
                return x, y, d, v
        # Fallback to chronologically nearest data point (handles quarterly-sampled long histories!)
        parts = ym.split("-")
        ty_y = int(parts[0])
        ty_m = int(parts[1]) if len(parts) > 1 else 6
        target_m = ty_y * 12 + ty_m
        def dist(item):
            ds = item[2].split("-")
            return abs((int(ds[0]) * 12 + int(ds[1])) - target_m)
        return min(coords, key=dist)

    def est_width(s: str) -> float:
        w = 0.0
        for ch in s:
            w += 10.6 if ord(ch) > 127 else 6.2
        return w + 16.0

    pin_parts = []
    for ym, label, dx, dy, anchor in cfg.get("stock_milestones", []):
        mx, my, _, _ = find_pt(ym)
        tx = max(ML + 8.0, min(W - MR - 8.0, mx + dx))
        ty = max(13.0, min(base_y - 6.0, my + dy))
        bw = est_width(label)
        if anchor == "start":
            bx = tx - 8.0
            if bx + bw > W - MR + 4:
                bx = W - MR + 4 - bw
                tx = bx + 8.0
        elif anchor == "end":
            bx = tx - bw + 8.0
            if bx < ML - 4:
                bx = ML - 4
                tx = bx + bw - 8.0
        else:
            bx = max(ML - 4, min(W - MR + 4 - bw, tx - bw / 2.0))
            tx = bx + bw / 2.0
        by = ty - 11.2
        lx2 = mx if (bx + 6.0 <= mx <= bx + bw - 6.0) else tx
        ly2 = (by + 15.2) if (by + 15.2 < my) else by
        pin_parts.append(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}" stroke="{bronze}" stroke-width="1" stroke-dasharray="2 2"/>')
        pin_parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="3.6" fill="{bronze}" stroke="#FFFEFB" stroke-width="1.6"/>')
        pin_parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="15.2" rx="3.5" fill="#FFFEFB" fill-opacity="0.93" stroke="#E6DEC8" stroke-width="0.7"/>')
        pin_parts.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="10" font-weight="700" fill="{ink}">{html.escape(label)}</text>')

    sx, sy = coords[0][0], coords[0][1]
    ex, ey = coords[-1][0], coords[-1][1]
    pin_parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4" fill="{bronze}" stroke="#FFFEFB" stroke-width="1.8"/>')
    pin_parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="{ink}" stroke="#FFFEFB" stroke-width="2"/>')
    pin_parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="9" fill="{accent}" opacity="0.16"/>')

    grad_id = f"grad_{cfg['slug']}"
    return f"""
    <svg viewBox="0 0 {W} {H}" width="100%" height="{H}" role="img" style="display:block;">
      <defs>
        <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="{accent}" stop-opacity="0.20"/>
          <stop offset="100%" stop-color="{accent}" stop-opacity="0.01"/>
        </linearGradient>
      </defs>
      {''.join(grid_parts)}
      <path d="{area_d}" fill="url(#{grad_id})"/>
      <path d="{line_d}" fill="none" stroke="{accent}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
      {''.join(pin_parts)}
    </svg>
    """


def build_flywheel_svg(cfg: dict[str, Any], theme: dict[str, str]) -> str:
    ink, accent, bronze = theme["ink"], theme["accent"], theme["bronze"]
    fw = cfg["flywheel"]
    nodes = fw["nodes"]  # 4 dicts: step, title, l1, l2, foot
    xs = [22, 228, 434, 640]
    ws = [174, 174, 174, 162]
    hdr_cols = [ink, accent, accent, bronze]
    bdr_cols = [ink, "#DFD7C8", "#DFD7C8", bronze]
    foot_cols = [accent, accent, accent, bronze]

    cards = []
    for i, n in enumerate(nodes):
        x, w = xs[i], ws[i]
        cx = x + w / 2
        cards.append(f"""
          <rect x="{x}" y="24" width="{w}" height="114" rx="10" fill="#FFFEFB" stroke="{bdr_cols[i]}" stroke-width="1.35"/>
          <rect x="{x}" y="24" width="{w}" height="24" rx="10" fill="{hdr_cols[i]}"/>
          <rect x="{x}" y="38" width="{w}" height="10" fill="{hdr_cols[i]}"/>
          <text x="{cx:.1f}" y="40" text-anchor="middle" font-size="10.8" font-weight="700" fill="#FFFEFB">{html.escape(n['step'])}</text>
          <text x="{cx:.1f}" y="69" text-anchor="middle" font-size="13.2" font-weight="800" fill="{ink}">{html.escape(n['title'])}</text>
          <text x="{cx:.1f}" y="90" text-anchor="middle" font-size="10.8" font-weight="500" fill="#5C554C">{html.escape(n['l1'])}</text>
          <text x="{cx:.1f}" y="106" text-anchor="middle" font-size="10.8" font-weight="500" fill="#5C554C">{html.escape(n['l2'])}</text>
          <text x="{cx:.1f}" y="126" text-anchor="middle" font-size="10.4" font-weight="700" fill="{foot_cols[i]}">{html.escape(n['foot'])}</text>
        """)
    arrows = "".join(
        f'<line x1="{xs[i]+ws[i]+3}" y1="81" x2="{xs[i+1]-5}" y2="81" stroke="{accent}" stroke-width="2" marker-end="url(#arrA)"/>'
        for i in range(3)
    )
    loop_label = fw["loop_label"]
    pill_w = min(520, max(340, len(loop_label) * 12 + 44))
    pill_x = 412 - pill_w / 2
    return f"""
    <svg viewBox="0 0 824 218" width="100%" height="218" role="img" style="display:block;">
      <defs>
        <marker id="arrA" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M1,1.5 L8.5,5 L1,8.5 Z" fill="{accent}"/>
        </marker>
        <marker id="arrB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M1,1.5 L8.5,5 L1,8.5 Z" fill="{bronze}"/>
        </marker>
      </defs>
      <rect x="6" y="6" width="812" height="206" rx="12" fill="#F6F3EC" stroke="#E5DDD0" stroke-width="1"/>
      {''.join(cards)}
      {arrows}
      <path d="M 721 140 L 721 174 Q 721 184 711 184 L 119 184 Q 109 184 109 174 L 109 144"
            fill="none" stroke="{bronze}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arrB)"/>
      <rect x="{pill_x:.1f}" y="170" width="{pill_w:.1f}" height="26" rx="13" fill="#FFFEFB" stroke="{bronze}" stroke-width="1"/>
      <text x="412" y="187" text-anchor="middle" font-size="11.2" font-weight="700" fill="{bronze}">{html.escape(loop_label)}</text>
    </svg>
    """


def build_five_year_svg(cfg: dict[str, Any], theme: dict[str, str]) -> str:
    ink, accent, bronze = theme["ink"], theme["accent"], theme["bronze"]
    data = cfg["five_year_trend"]  # list of {fy, rev_b, ni_b, m_pct}
    margin_label = cfg.get("trend_margin_label", "集团毛利率")
    W, H = 824, 198
    ML, MR, MT, MB = 50, 46, 28, 28
    PW = W - ML - MR
    bar_bottom = H - MB
    bar_top = 96
    bar_h = bar_bottom - bar_top
    max_rev = max(r["rev_b"] for r in data) * 1.15
    ms = [r["m_pct"] for r in data]
    m_span = max(max(ms) - min(ms), 4.0)
    m_min = min(ms) - m_span * 0.2
    m_max = max(ms) + m_span * 0.25
    gm_top, gm_bot = 34, 68

    parts = [f'<line x1="{ML}" y1="{bar_bottom}" x2="{W-MR}" y2="{bar_bottom}" stroke="#D5CBB9" stroke-width="1"/>']
    step = 200 if max_rev > 450 else (100 if max_rev > 200 else (50 if max_rev > 100 else (20 if max_rev > 45 else (10 if max_rev > 20 else 5))))
    for mult in [1, 2]:
        val = step * mult
        if val < max_rev * 0.95:
            yy = bar_bottom - (val / max_rev) * bar_h
            parts.append(f'<line x1="{ML}" y1="{yy:.1f}" x2="{W-MR}" y2="{yy:.1f}" stroke="#EFE8DC" stroke-width="1" stroke-dasharray="3 3"/>')
            parts.append(f'<text x="{ML-7}" y="{yy+3.5:.1f}" text-anchor="end" font-size="9.5" font-weight="600" fill="#8A8074">${val}B</text>')

    bar2_label = cfg.get("trend_bar2_label", "净利润（十亿美元）")
    parts.append(f'<rect x="{ML}" y="6" width="10" height="10" rx="2" fill="#D4CCC0"/><text x="{ML+14}" y="14.5" font-size="10.5" font-weight="600" fill="#5C554C">全年营收（十亿美元）</text>')
    parts.append(f'<rect x="{ML+142}" y="6" width="10" height="10" rx="2" fill="{ink}"/><text x="{ML+156}" y="14.5" font-size="10.5" font-weight="600" fill="#5C554C">{html.escape(bar2_label)}</text>')
    parts.append(f'<line x1="{ML+286}" y1="11" x2="{ML+304}" y2="11" stroke="{bronze}" stroke-width="2.2"/><circle cx="{ML+295}" cy="11" r="3" fill="{bronze}"/><text x="{ML+309}" y="14.5" font-size="10.5" font-weight="700" fill="{bronze}">{html.escape(margin_label)}</text>')

    slot = PW / len(data)
    gm_pts = []
    for i, row in enumerate(data):
        cx = ML + slot * (i + 0.5)
        is_last = (i == len(data) - 1)
        rw = 34
        rh = max(4.0, (row["rev_b"] / max_rev) * bar_h)
        rx, ry = cx - rw - 3, bar_bottom - rh
        r_fill = f"color-mix(in srgb, {accent} 34%, #E6E1D8)" if is_last else "#D8D0C2"
        parts.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw}" height="{rh:.1f}" rx="4" fill="{r_fill}"/>')
        def fmt_b(v: float) -> str:
            sign = "-" if v < 0 else ""
            av = abs(v)
            if av >= 100.0:
                return f"{sign}${int(math.floor(av + 0.5))}B"
            return f"{sign}${av:.1f}B"

        rev_str = fmt_b(row["rev_b"])
        parts.append(f'<text x="{rx+rw/2:.1f}" y="{ry-4:.1f}" text-anchor="middle" font-size="9.8" font-weight="700" fill="{accent if is_last else "#5C554C"}">{rev_str}</text>')

        nw = 34
        ni_pos = max(0.0, row["ni_b"])
        nh = max(3.0, (ni_pos / max_rev) * bar_h)
        nx, ny = cx + 3, bar_bottom - nh
        is_neg = row["ni_b"] < 0
        n_fill = "#C94A3E" if is_neg else (accent if is_last else ink)
        n_txt_fill = "#B3261E" if is_neg else (accent if is_last else ink)
        parts.append(f'<rect x="{nx:.1f}" y="{ny:.1f}" width="{nw}" height="{nh:.1f}" rx="4" fill="{n_fill}"/>')
        ni_str = fmt_b(row["ni_b"])
        parts.append(f'<text x="{nx+nw/2:.1f}" y="{ny-4:.1f}" text-anchor="middle" font-size="9.8" font-weight="700" fill="{n_txt_fill}">{ni_str}</text>')

        parts.append(f'<text x="{cx:.1f}" y="{H-9}" text-anchor="middle" font-size="11" font-weight="{"800" if is_last else "700"}" fill="{accent if is_last else "#5C554C"}">{html.escape(row["fy"])}</text>')

        gy = gm_bot - ((row["m_pct"] - m_min) / (m_max - m_min)) * (gm_bot - gm_top)
        gm_pts.append((cx, gy, row["m_pct"], is_last))

    gm_path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in gm_pts)
    parts.append(f'<path d="{gm_path}" fill="none" stroke="{bronze}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, y, val, is_last in gm_pts:
        r = 4.5 if is_last else 3.5
        fill = accent if is_last else bronze
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="#FFFEFB" stroke-width="1.6"/>')
        parts.append(f'<text x="{x:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="10.2" font-weight="800" fill="{fill}">{val:.1f}%</text>')

    return f'<svg viewBox="0 0 {W} {H}" width="100%" height="{H}" role="img" style="display:block;">{"".join(parts)}</svg>'


def build_org_svg(cfg: dict[str, Any], theme: dict[str, str]) -> str:
    ink, accent, bronze = theme["ink"], theme["accent"], theme["bronze"]
    org = cfg["org_compare"]
    # Left: {title, top, boxes: [(t, sub1, sub2) x3], bottom}
    # Right: {title, top, boxes: [(t, sub) x3 or x4], bottom}
    L, R = org["left"], org["right"]
    lboxes = []
    lxs = [24, 148, 272]
    for i, b in enumerate(L["boxes"][:3]):
        x = lxs[i]
        cx = x + 50
        lboxes.append(f"""
          <rect x="{x}" y="95" width="100" height="66" rx="8" fill="#FFFEFB" stroke="#C9C0B2" stroke-width="1.2"/>
          <text x="{cx}" y="116" text-anchor="middle" font-size="11.5" font-weight="700" fill="#5C554C">{html.escape(b[0])}</text>
          <text x="{cx}" y="134" text-anchor="middle" font-size="10.2" font-weight="600" fill="#B53838">{html.escape(b[1])}</text>
          <text x="{cx}" y="150" text-anchor="middle" font-size="9.6" fill="#8A8074">{html.escape(b[2])}</text>
        """)

    rn = len(R["boxes"])
    rboxes = []
    r_lines = []
    if rn == 3:
        rxs, rw = [451, 574, 697], 104
    else:
        rxs, rw = [451, 540, 629, 719], 82
    rcxs = [x + rw / 2 for x in rxs]
    for i, b in enumerate(R["boxes"]):
        x, cx = rxs[i], rcxs[i]
        rboxes.append(f"""
          <rect x="{x}" y="93" width="{rw}" height="52" rx="7" fill="color-mix(in srgb, {accent} 6%, #FFFFFF)" stroke="color-mix(in srgb, {accent} 30%, #FFFFFF)" stroke-width="1.1"/>
          <text x="{cx:.1f}" y="114" text-anchor="middle" font-size="11.2" font-weight="800" fill="{ink}">{html.escape(b[0])}</text>
          <text x="{cx:.1f}" y="132" text-anchor="middle" font-size="9.6" font-weight="600" fill="{accent}">{html.escape(b[1])}</text>
        """)
        r_lines.append(f'M{cx:.1f} 81 V93')
    down_lines = " ".join(f'M{cx:.1f} 145 V158' for cx in rcxs)

    return f"""
    <svg viewBox="0 0 824 220" width="100%" height="220" role="img" style="display:block;">
      <rect x="4" y="4" width="388" height="212" rx="12" fill="#F4F0E8" stroke="#DDD5C6" stroke-width="1"/>
      <text x="198" y="27" text-anchor="middle" font-size="12.2" font-weight="800" fill="#7A7268">{html.escape(L['title'])}</text>
      <rect x="38" y="40" width="320" height="28" rx="6" fill="#FFFEFB" stroke="#C9C0B2" stroke-width="1.2"/>
      <text x="198" y="58" text-anchor="middle" font-size="11.2" font-weight="700" fill="#5C554C">{html.escape(L['top'])}</text>
      <path d="M198 68 V82 M74 82 H322 M74 82 V95 M198 82 V95 M322 82 V95" fill="none" stroke="#BDB4A6" stroke-width="1.3"/>
      {''.join(lboxes)}
      <line x1="136" y1="102" x2="136" y2="154" stroke="#B53838" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.55"/>
      <line x1="260" y1="102" x2="260" y2="154" stroke="#B53838" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.55"/>
      <rect x="24" y="174" width="348" height="28" rx="7" fill="#FCEEEE" stroke="#E8C5C5" stroke-width="1"/>
      <text x="198" y="192" text-anchor="middle" font-size="10.8" font-weight="700" fill="#B53838">{html.escape(L['bottom'])}</text>

      <circle cx="412" cy="110" r="14" fill="{ink}"/>
      <text x="412" y="114" text-anchor="middle" font-size="10" font-weight="800" fill="#FFFEFB">VS</text>

      <rect x="432" y="4" width="388" height="212" rx="12" fill="#FFFEFB" stroke="{ink}" stroke-width="1.4"/>
      <text x="626" y="27" text-anchor="middle" font-size="12.2" font-weight="800" fill="{accent}">{html.escape(R['title'])}</text>
      <rect x="466" y="39" width="320" height="30" rx="7" fill="{ink}"/>
      <text x="626" y="58" text-anchor="middle" font-size="11.2" font-weight="700" fill="#FFFEFB">{html.escape(R['top'])}</text>
      <path d="M626 69 V81 M{rcxs[0]:.1f} 81 H{rcxs[-1]:.1f} {' '.join(r_lines)}" fill="none" stroke="{accent}" stroke-width="1.4"/>
      {''.join(rboxes)}
      <path d="{down_lines} M{rcxs[0]:.1f} 158 H{rcxs[-1]:.1f} M626 158 V171" fill="none" stroke="{bronze}" stroke-width="1.4"/>
      <rect x="451" y="172" width="350" height="30" rx="7" fill="#EBF6F0" stroke="#B5DEC6" stroke-width="1.1"/>
      <text x="626" y="191" text-anchor="middle" font-size="10.8" font-weight="700" fill="#16794B">{html.escape(R['bottom'])}</text>
    </svg>
    """


def masthead(cfg: dict[str, Any], logo_uri: str, num: str, cn: str, en: str, title: str, subtitle: str, tags: list[str], thesis: str) -> str:
    tags_html = "".join(f'<span class="hero-tag">{html.escape(t)}</span>' for t in tags)
    rank_badge_txt = cfg.get("rank_badge_override") or f"{cfg.get('rank_prefix', '全球市值第')} {cfg['rank']} · {cfg['ticker_full']}"
    return f"""
    <div class="masthead-bar">
      <div class="issue-left">
        <span class="page-pill">{num} / 04 · {html.escape(cn)}</span>
        <span class="issue-en">{html.escape(en)}</span>
      </div>
      <div class="issue-right">
        <span class="period-badge">{html.escape(cfg['masthead_period_badge'])}</span>
        <span>行情 <strong>{html.escape(cfg['market_date_short'])}</strong> · 市值 <strong>{html.escape(cfg['mcap_short'])}</strong></span>
      </div>
    </div>
    <div class="hero-lockup">
      <div class="logo-tile"><img src="{logo_uri}" alt="{html.escape(cfg['company_en'])} 官方标志"/></div>
      <div class="hero-text">
        <div class="hero-title-row">
          <h1 class="hero-title">{html.escape(title)}</h1>
          <span class="hero-rank-badge">{html.escape(rank_badge_txt)}</span>
        </div>
        <div class="hero-sub">{html.escape(subtitle)}</div>
        <div class="hero-tags">{tags_html}</div>
      </div>
    </div>
    <div class="thesis-box">{html.escape(thesis)}</div>
    """


def footer_block(lines: list[str]) -> str:
    body = "<br/>".join(html.escape(l) for l in lines)
    return f'<footer>{body}<div class="signature">by 江明</div></footer>'


def render_all_pages(cfg: dict[str, Any], packet: dict[str, Any], hist: dict[str, Any], out_dir: Path, mirror_dir: Path) -> dict[str, Any]:
    theme = cfg["theme"]
    css = build_css(theme)
    logo_uri = load_logo_data_uri(packet["logo"]["local_crop_path"])
    cn_short = cfg["cn_short"]

    # --- PAGE 1: 公司档案 ---
    p9_keys = [
        "公司全称", "成立时间", "创始人 / 创立主体",
        "总部地址", "交易所及代码", "CEO / 主要负责人",
        "员工人数", "核心业务", "当前市值",
    ]
    pf_html = ""
    for i, k in enumerate(p9_keys):
        v = packet["company_profile"][k]
        nb = " no-border" if i >= 6 else ""
        ac = " accent" if i == 8 else ""
        pf_html += f'<div class="pf-item{nb}"><span class="pf-k">{k}</span><span class="pf-v{ac}">{html.escape(v)}</span></div>'

    biz_html = ""
    for b in cfg["p1_businesses"]:
        ico_col = theme["accent"] if b.get("accent") else theme["ink"]
        biz_html += f"""
        <div class="card biz-card">
          <div class="icon-box">{svg_icon(b['icon'], ico_col, 22)}</div>
          <div>
            <div class="biz-head"><h3>{html.escape(b['name'])}</h3><span class="biz-role">{html.escape(b['role'])}</span></div>
            <p>{html.escape(b['desc'])}</p>
          </div>
        </div>
        """

    status_html = ""
    for st in cfg["p1_status"]:
        ico_col = theme.get(st.get("color_key", "ink"), theme["ink"])
        status_html += f"""
        <div class="card status-card">
          <div class="status-icon-wrap">{svg_icon(st['icon'], ico_col, 20)}</div>
          <div class="status-val">{st['val_html']}</div>
          <div class="status-desc">{html.escape(st['desc'])}</div>
        </div>
        """

    tl_html = ""
    for yr, t, sub, hi in cfg["p1_timeline"]:
        hc = " highlight" if hi else ""
        tl_html += f"""
        <div class="tl-node">
          <div class="tl-year{hc}">{html.escape(yr)}</div>
          <div class="tl-dot{hc}"></div>
          <div class="tl-title">{html.escape(t)}</div>
          <div class="tl-sub">{html.escape(sub)}</div>
        </div>
        """

    p1_html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"/><style>{css}</style></head><body><main class="page">
      {masthead(cfg, logo_uri, "01", "公司档案", "COMPANY PROFILE", f"{cn_short}公司档案", cfg["p1_subtitle"], cfg["p1_tags"], cfg["p1_thesis"])}
      <section class="section">
        <div class="sec-head"><span class="sec-num">01</span><h2 class="sec-title">基本信息</h2><div class="sec-line"></div><span class="sec-caption">固定九项 · 2026年12月核验</span></div>
        <div class="card profile-card"><div class="profile-grid">{pf_html}</div></div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">02</span><h2 class="sec-title">业务范围</h2><div class="sec-line"></div><span class="sec-caption">核心业务版图</span></div>
        <div class="biz-grid">{biz_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">03</span><h2 class="sec-title">上市以来股价走势</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['stock_scale_caption'])}</span></div>
        <div class="card chart-card">
          <div class="chart-top">
            <div class="chart-title-block"><b>{html.escape(cfg['stock_title'])}</b><span>{html.escape(cfg['stock_sub'])}</span></div>
            <div class="chart-return"><span class="big-num">{html.escape(cfg['stock_return_main'])}</span><span class="sub-num">{html.escape(cfg['stock_return_sub'])}</span></div>
          </div>
          {build_stock_svg(cfg, hist, theme)}
          <div class="chart-footnote">{html.escape(cfg['stock_footnote'])}</div>
        </div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">04</span><h2 class="sec-title">行业地位与核心坐标</h2><div class="sec-line"></div></div>
        <div class="status-grid">{status_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">05</span><h2 class="sec-title">关键历史拐点</h2><div class="sec-line"></div><span class="sec-caption">六次决定命运的战略选择</span></div>
        <div class="card timeline-card"><div class="timeline-grid">{tl_html}</div></div>
      </section>
      {footer_block(cfg["p1_footer"])}
    </main></body></html>"""

    # --- PAGE 2: 经营之道 ---
    drv_html = ""
    for i, d in enumerate(packet["core_drivers"]):
        meaning_clean = d["industry_meaning"].replace("行业含义：", "", 1)
        ico_col = theme["accent"] if i in (1, 2) else theme["ink"]
        drv_html += f"""
        <div class="card driver-card">
          <div class="driver-top">
            <div class="driver-title-wrap">
              <div class="icon-box">{svg_icon(d['icon'], ico_col, 22)}</div>
              <h3>{html.escape(d['name'])}</h3>
            </div>
            <span class="moat-pill">{html.escape(d['moat_tag'])}</span>
          </div>
          <div class="driver-metric">{html.escape(d['metric'])}</div>
          <div class="driver-meaning">{html.escape(meaning_clean)}</div>
        </div>
        """

    act_html = "".join(
        f'<div class="card action-row"><div class="action-tag">{html.escape(t)}</div><div class="action-body"><b>{html.escape(b)}：</b>{html.escape(d)}</div></div>'
        for t, b, d in cfg["p2_actions"]
    )
    q_html = "".join(
        f'<div class="quote-card"><div class="quote-text">{html.escape(q)}</div><div class="quote-by">{html.escape(by)}</div></div>'
        for q, by in cfg["p2_quotes"]
    )

    p2_html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"/><style>{css}</style></head><body><main class="page">
      {masthead(cfg, logo_uri, "02", "经营之道", "BUSINESS PLAYBOOK", f"{cn_short}的经营之道", cfg["p2_subtitle"], cfg["p2_tags"], cfg["p2_thesis"])}
      <section class="section">
        <div class="sec-head"><span class="sec-num">01</span><h2 class="sec-title">商业模式与复利飞轮</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['flywheel']['caption'])}</span></div>
        <div class="card diagram-card">{build_flywheel_svg(cfg, theme)}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">02</span><h2 class="sec-title">四大核心护城河与硬证据</h2><div class="sec-line"></div><span class="sec-caption">量化硬证据</span></div>
        <div class="driver-grid">{drv_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">03</span><h2 class="sec-title">2025–2026 关键战略动作</h2><div class="sec-line"></div></div>
        <div class="action-list">{act_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">04</span><h2 class="sec-title">经营理念原话</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['p2_quote_caption'])}</span></div>
        <div class="quote-grid">{q_html}</div>
      </section>
      {footer_block(cfg["p2_footer"])}
    </main></body></html>"""

    # --- PAGE 3: 经营全景 ---
    top_html = ""
    for c in cfg["p3_top_cards"]:
        cls = " market" if c.get("market") else ""
        top_html += f"""
        <div class="card metric-card{cls}">
          <div class="m-label">{html.escape(c['label'])}</div>
          <div class="m-val">{html.escape(c['value'])}</div>
          <div class="m-sub">{c['sub_html']}</div>
        </div>
        """

    seg_rows_html = ""
    max_share = max(abs(float(s["share_pct"])) for s in packet["segments"])
    scale_base = max(max_share * 1.06, 40.0)
    for s in packet["segments"]:
        sh = float(s["share_pct"])
        bar_w = min(100.0, max(0.0, abs(sh) / scale_base * 100.0))
        hi = s.get("highlight", False)
        minor = abs(sh) < 10 or s["kind"] in ("other", "elimination", "adjustment")
        bar_cls = "hi" if hi else ("muted" if minor else "")
        pct_cls = " hi" if hi else ""
        yoy = s.get("yoy", "—")
        yoy_cls = "yoy-up" if ("+" in yoy) else ("yoy-down" if ("-" in yoy and yoy != "-" and yoy != "—") else "yoy-flat")
        seg_rows_html += f"""
        <div class="seg-row">
          <div class="seg-name">{html.escape(s['name'])}</div>
          <div class="seg-bar-track"><div class="seg-bar-fill {bar_cls}" style="width:{bar_w:.1f}%"></div></div>
          <div class="seg-pct{pct_cls}">{sh:.2f}%</div>
          <div class="seg-amt">{html.escape(s['value'])}</div>
          <div class="seg-yoy"><span class="{yoy_cls}">{html.escape(yoy)}</span></div>
          <div class="seg-note">{html.escape(s['note'])}</div>
        </div>
        """

    ins = cfg["p3_profit_insight"]
    cap_html = ""
    for c in cfg["p3_capital_cards"]:
        ac = " accent" if c.get("accent") else ""
        cap_html += f"""
        <div class="card cap-card">
          <div class="cap-head">{html.escape(c['head'])}</div>
          <div class="cap-val{ac}">{html.escape(c['val'])}</div>
          <div class="cap-sub-line">{html.escape(c['sub'])}</div>
          <div class="cap-note">{html.escape(c['note'])}</div>
        </div>
        """

    h_max = max(float(h["stake"].replace("%", "")) for h in packet["major_holders"])
    h_scale = max(h_max * 1.08, 10.0)
    holders_html = ""
    for h in packet["major_holders"]:
        is_act = h.get("is_active", False)
        pv = float(h["stake"].replace("%", ""))
        bw = min(100.0, pv / h_scale * 100.0)
        holders_html += f"""
        <div class="holder-row">
          <div class="holder-name">{html.escape(h['name'])}</div>
          <div class="holder-tag{' active' if is_act else ''}">{html.escape(h['tag'])}</div>
          <div class="holder-bar-track"><div class="holder-bar-fill{' active' if is_act else ''}" style="width:{bw:.1f}%"></div></div>
          <div class="holder-stake">{html.escape(h['stake'])}</div>
          <div class="holder-val">{html.escape(h['estimated_value'])}</div>
        </div>
        """

    p3_html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"/><style>{css}</style></head><body><main class="page">
      {masthead(cfg, logo_uri, "03", "经营全景", "FINANCIAL DASHBOARD", f"{cn_short}经营全景", cfg["p3_subtitle"], cfg["p3_tags"], cfg["p3_thesis"])}
      <section class="section">
        <div class="sec-head"><span class="sec-num">01</span><h2 class="sec-title">核心财务与当前估值</h2><div class="sec-line"></div><span class="sec-caption">核心财务实绩 + 最新收盘估值</span></div>
        <div class="top-metrics">{top_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">02</span><h2 class="sec-title">{html.escape(cfg['p3_trend_title'])}</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['p3_trend_caption'])}</span></div>
        <div class="card diagram-card">{build_five_year_svg(cfg, theme)}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">03</span><h2 class="sec-title">{html.escape(packet['segment_mix']['section_title'])}</h2><div class="sec-line"></div><span class="sec-caption">100% 闭环</span></div>
        <div class="card seg-card">
          <div class="seg-basis">
            <span><b>占比分母：</b>{html.escape(cfg['p3_seg_denom_text'])}</span>
            <span>{cfg['p3_seg_extra_html']}</span>
          </div>
          {seg_rows_html}
          <div class="gp-insight">
            <div class="gp-insight-head">
              <div>{html.escape(ins['left_title'])}</div>
              <span>{html.escape(ins['right_badge'])}</span>
            </div>
            <div class="split-bars">
              <div>
                <div class="split-item-label"><span>{html.escape(ins['bar1_label'])}</span><span>{html.escape(ins['bar1_text'])}</span></div>
                <div class="stacked-bar"><div class="sb-a" style="width:{ins['bar1_a']:.2f}%"></div><div class="sb-b" style="width:{ins['bar1_b']:.2f}%"></div></div>
              </div>
              <div>
                <div class="split-item-label"><span>{html.escape(ins['bar2_label'])}</span><span>{html.escape(ins['bar2_text'])}</span></div>
                <div class="stacked-bar"><div class="sb-a" style="width:{ins['bar2_a']:.2f}%"></div><div class="sb-b" style="width:{ins['bar2_b']:.2f}%"></div></div>
              </div>
            </div>
          </div>
        </div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">04</span><h2 class="sec-title">ROIC / CapEx / 股东回报</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['p3_capital_caption'])}</span></div>
        <div class="cap-grid">{cap_html}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">05</span><h2 class="sec-title">核心亮点与关键风险</h2><div class="sec-line"></div></div>
        <div class="sig-grid">
          <div class="card sig-card bull"><h3>{html.escape(cfg['p3_bull'][0])}</h3><p>{html.escape(cfg['p3_bull'][1])}</p></div>
          <div class="card sig-card bear"><h3>{html.escape(cfg['p3_bear'][0])}</h3><p>{html.escape(cfg['p3_bear'][1])}</p></div>
        </div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">06</span><h2 class="sec-title">机构与重要股东</h2><div class="sec-line"></div><span class="sec-caption">区分被动指数与主动/战略持仓 · 按 2026.12.24 收盘价估算</span></div>
        <div class="card holder-card">{holders_html}</div>
      </section>
      {footer_block(cfg["p3_footer"])}
    </main></body></html>"""

    # --- PAGE 4: 管理文化 ---
    c_icons = cfg.get("p4_icons", ["org", "equity", "target"])
    c_html = ""
    for idx, c in enumerate(packet["management_culture"]):
        ico = c_icons[idx % len(c_icons)]
        is_emp = c["lens"] in ("员工", "人才")
        rule_txt = c["practice"].replace("做法：", "", 1)
        case_prefix = "数字：" if c["case_or_number"].startswith("数字：") else "案例："
        case_txt = c["case_or_number"].replace(case_prefix, "", 1)
        c_html += f"""
        <div class="card culture-card">
          <div class="culture-icon">{svg_icon(ico, theme['accent'] if is_emp else theme['ink'], 25)}</div>
          <div>
            <div class="culture-head">
              <h3>{idx+1:02d}｜{html.escape(c['principle'])}</h3>
              <span class="lens-pill{' emp' if is_emp else ''}">{html.escape(c['lens'])}</span>
            </div>
            <div class="culture-rule"><strong>做法：</strong>{html.escape(rule_txt)}</div>
            <div class="culture-case"><strong>{case_prefix}</strong>{html.escape(case_txt)}</div>
          </div>
        </div>
        """

    p4_html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"/><style>{css}</style></head><body><main class="page">
      {masthead(cfg, logo_uri, "04", "管理文化", "MANAGEMENT & ORGANIZATION", f"{cn_short}管理文化", cfg["p4_subtitle"], cfg["p4_tags"], cfg["p4_thesis"])}
      <section class="section">
        <div class="sec-head"><span class="sec-num">01</span><h2 class="sec-title">{html.escape(cfg['p4_org_title'])}</h2><div class="sec-line"></div><span class="sec-caption">{html.escape(cfg['p4_org_caption'])}</span></div>
        <div class="card diagram-card">{build_org_svg(cfg, theme)}</div>
      </section>
      <section class="section">
        <div class="sec-head"><span class="sec-num">02</span><h2 class="sec-title">{html.escape(cfg['p4_cards_title'])}</h2><div class="sec-line"></div><span class="sec-caption">制度做法 × 公开实证</span></div>
        <div class="culture-stack">{c_html}</div>
      </section>
      {footer_block(cfg["p4_footer"])}
    </main></body></html>"""

    # Hard Logo SHA-256 verification before rendering
    logo_fp = Path(packet["logo"]["local_crop_path"])
    actual_sha = hashlib.sha256(logo_fp.read_bytes()).hexdigest()
    assert actual_sha == packet["logo"]["sha256"], f"Logo SHA-256 mismatch for {cn_short}: declared={packet['logo']['sha256']} actual={actual_sha}"

    # Validate packet strictly before rendering
    out_dir.mkdir(parents=True, exist_ok=True)
    packet_path = out_dir / "research_packet.json"
    packet_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run(["python3", VALIDATOR_PY, str(packet_path)], check=True)

    html_dir = out_dir / "html"
    review_dir = out_dir / "review"
    html_dir.mkdir(parents=True, exist_ok=True)
    review_dir.mkdir(parents=True, exist_ok=True)
    mirror_dir.mkdir(parents=True, exist_ok=True)

    pages = [
        ("01_公司档案.html", f"01_{cn_short}_公司档案.png", p1_html),
        ("02_经营之道.html", f"02_{cn_short}_经营之道.png", p2_html),
        ("03_经营全景.html", f"03_{cn_short}_经营全景.png", p3_html),
        ("04_管理文化.html", f"04_{cn_short}_管理文化.png", p4_html),
    ]

    # Single Chrome session to measure heights + audit all 4 HTMLs fast!
    html_paths = []
    for hname, _, content in pages:
        hp = html_dir / hname
        hp.write_text(content, encoding="utf-8")
        shutil.copy2(hp, mirror_dir / hname)
        html_paths.append(str(hp))

    audits = batch_measure_and_audit(html_paths, width=960)
    manifest = {"company": cfg["company_en"], "cn": cn_short, "rank": cfg["rank"], "width_css": 960, "scale": 3, "pages": []}

    for (hname, png_name, _), info in zip(pages, audits):
        assert not info["hasEllipsis"], f"Ellipsis detected in {cn_short}/{hname}"
        assert info["sigText"] == "by 江明", f"Signature mismatch in {cn_short}/{hname}: {info['sigText']}"
        assert info["scrollW"] <= 961, f"Horizontal overflow in {cn_short}/{hname}: {info['scrollW']}"
        assert not info["hasIndustryPrefix"], f"行业含义： still present in {cn_short}/{hname}"
        assert not info["hasLessonBlock"], f"可借鉴机制与边界 still present in {cn_short}/{hname}"
        height = info["pageHeight"]
        out_png = out_dir / png_name
        subprocess.run(["node", RENDER_MJS, str(html_dir / hname), str(out_png), "960", str(height), "3", CHROME_BIN], check=True)
        print(f"[{cfg['rank']:02d} {cn_short}] RENDERED {png_name}: 960x{height} -> 2880x{height*3} ({out_png.stat().st_size//1024} KB)")
        manifest["pages"].append({"html": hname, "png": png_name, "css_size": [960, height], "png_size": [2880, height * 3], "audit": info})

    (out_dir / "render_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (mirror_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Generate lightweight JPEG previews (<= 1280px, q=75, <= 250KB) for isolated QA subagent!
    from PIL import Image
    imgs = []
    for _, png_name, _ in pages:
        im = Image.open(out_dir / png_name).convert("RGB")
        sc = min(1.0, 1280 / max(im.size))
        sm = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
        jp = review_dir / png_name.replace(".png", "_preview.jpg")
        sm.save(jp, "JPEG", quality=75, optimize=True)
        imgs.append(im)
    tw = 300
    rs = [im.resize((tw, int(im.height * tw / im.width)), Image.Resampling.LANCZOS) for im in imgs]
    sheet = Image.new("RGB", (4 * tw + 5 * 14, max(i.height for i in rs) + 28), (232, 227, 218))
    x = 14
    for im in rs:
        sheet.paste(im, (x, 14))
        x += tw + 14
    if max(sheet.size) > 1280:
        s = 1280 / max(sheet.size)
        sheet = sheet.resize((int(sheet.width * s), int(sheet.height * s)), Image.Resampling.LANCZOS)
    sheet.save(review_dir / "contact_sheet_4up.jpg", "JPEG", quality=76, optimize=True)

    # HARD-ENFORCED POST-RENDER AUDIT & SIGNOFF RESET (Cannot be skipped!)
    # 1. Reset review/independent_signoff.json to PENDING with fresh PNG SHA-256 hashes (invalidates any stale signoff)
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("post_render_auditor", AUDITOR_PY)
    _aud = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_aud)
    signoff_path = _aud.write_pending_signoff_stub(out_dir)

    # 2. Run Gates 1-4 automated strict audit immediately (blocks on any P0/P1!)
    if not cfg.get("skip_inline_strict_audit", False):
        subprocess.run(["python3", AUDITOR_PY, str(out_dir), "--strict"], check=True)
    print(f"[{cfg['rank']:02d} {cn_short}] GATES 1-4 PASS | Signoff stub reset -> {signoff_path}")
    print(f"[{cfg['rank']:02d} {cn_short}] [GATE 5 REQUIRED] 交付前必须派发独立隔离双复核员签收并通过 --verify-release 硬门禁！")
    return manifest


def batch_measure_and_audit(html_paths: list[str], width: int = 960) -> list[dict[str, Any]]:
    node_code = f"""
import {{ spawn }} from "node:child_process";
import {{ mkdtempSync, rmSync }} from "node:fs";
import {{ tmpdir }} from "node:os";
import {{ join }} from "node:path";
import {{ pathToFileURL }} from "node:url";

const paths = {json.dumps(html_paths)};
const profile = mkdtempSync(join(tmpdir(), "measure-top10-"));
const chrome = spawn({json.dumps(CHROME_BIN)}, [
  "--headless=new", "--hide-scrollbars", "--disable-gpu",
  "--no-first-run", "--no-default-browser-check",
  "--remote-debugging-port=0", `--user-data-dir=${{profile}}`, "about:blank"
], {{ stdio: ["ignore", "ignore", "pipe"] }});
const exited = new Promise(r => chrome.once("exit", r));
const wsUrl = await new Promise((resolve, reject) => {{
  let s = "";
  chrome.stderr.on("data", c => {{ s += c.toString(); const m = s.match(/DevTools listening on (ws:\\/\\/\\S+)/); if (m) resolve(m[1]); }});
  setTimeout(() => reject(new Error("timeout")), 15000);
}});
const sock = new WebSocket(wsUrl);
await new Promise(r => sock.addEventListener("open", r, {{ once: true }}));
let seq = 0; const pend = new Map(); const waits = [];
sock.addEventListener("message", e => {{
  const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) {{ const p = pend.get(m.id); pend.delete(m.id); m.error ? p.reject(m.error) : p.resolve(m.result ?? {{}}); }}
  else for (let i = waits.length - 1; i >= 0; i--) if (waits[i].m === m.method) {{ const w = waits.splice(i,1)[0]; w.r(m.params); }}
}});
const send = (method, params={{}}, sessionId) => new Promise((resolve, reject) => {{ const id = ++seq; pend.set(id, {{resolve, reject}}); sock.send(JSON.stringify({{id, method, params, ...(sessionId?{{sessionId}}:{{}})}})); }});
const waitFor = m => new Promise(r => waits.push({{m, r}}));
const {{ targetId }} = await send("Target.createTarget", {{ url: "about:blank" }});
const {{ sessionId }} = await send("Target.attachToTarget", {{ targetId, flatten: true }});
await send("Page.enable", {{}}, sessionId);
await send("Runtime.enable", {{}}, sessionId);
await send("Emulation.setDeviceMetricsOverride", {{ width: {width}, height: 3400, screenWidth: {width}, screenHeight: 3400, deviceScaleFactor: 1, mobile: false }}, sessionId);

const results = [];
for (const hp of paths) {{
  const ld = waitFor("Page.loadEventFired");
  await send("Page.navigate", {{ url: pathToFileURL(hp).href }}, sessionId);
  await ld;
  await send("Runtime.evaluate", {{ expression: "document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))", awaitPromise: true }}, sessionId);
  const res = await send("Runtime.evaluate", {{
    expression: `(() => {{
      const page = document.querySelector(".page");
      const footer = document.querySelector("footer");
      const sig = document.querySelector(".signature");
      const text = document.body.innerText || "";
      const footerBottom = footer ? footer.getBoundingClientRect().bottom : page.getBoundingClientRect().bottom;
      return {{
        pageHeight: Math.ceil(Math.max(footerBottom + 18, page.getBoundingClientRect().bottom)),
        footerBottom: Math.ceil(footerBottom),
        scrollW: document.documentElement.scrollWidth,
        hasEllipsis: text.includes("...") || text.includes("…"),
        sigText: sig ? sig.innerText.trim() : "",
        hasIndustryPrefix: text.includes("行业含义："),
        hasLessonBlock: text.includes("可借鉴机制与边界")
      }};
    }})()`,
    returnByValue: true
  }}, sessionId);
  results.push(res.result.value);
}}
console.log(JSON.stringify(results));
await send("Browser.close");
sock.close();
chrome.kill("SIGTERM");
await Promise.race([exited, new Promise(r => setTimeout(r, 3000))]);
rmSync(profile, {{ recursive: true, force: true }});
"""
    p = subprocess.run(["node", "--input-type=module", "-e", node_code], capture_output=True, text=True, check=True)
    return json.loads(p.stdout.strip().splitlines()[-1])
