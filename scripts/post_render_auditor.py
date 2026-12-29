#!/usr/bin/env python3
"""
Five-Gate Hard-Enforced Post-Render Integrity & Release Gate Auditor.
Wired directly into the infographic production pipeline for both:
  - Company Operating-Analysis 4-page sets (single company dir OR multi-company batch dir)
  - Investor/Fund Holding Infographics (--mode holding)

Five Mandatory Gates:
  Gate 1: Source-to-Packet mathematical provenance (SEC XBRL raw JSON, Yahoo Finance history/dividends, official logo SHA-256)
  Gate 2: Packet-to-HTML cross-page consistency (segment 100% reconciliation, holder sort & mcap*stake math, top-grid parity, USD policy)
  Gate 3: Copy, punctuation pairing, forbidden strings, and typo scan across all rendered HTML text
  Gate 4: Real Chrome DOM geometry audit (overflow, top-only period badge, orphan 1-2 char lines via Range API, SVG text overlaps, image load)
  Gate 5: Independent Isolated Reviewer Sign-Off Gate (--verify-release):
          Requires review/independent_signoff.json signed by isolated subagent(s) for BOTH:
            (a) text_data_auditor (adversarial data provenance & copy audit)
            (b) visual_qa_auditor (lightweight preview JPG pixel inspection)
          AND binds signoff to the exact current SHA-256 of every rendered PNG (any re-render automatically invalidates stale signoff!).

Usage:
  # Run Gates 1-4 on a single company dir or a batch dir (exit 1 on P0/P1 if --strict):
  python3 /Users/jiangming/templates/scripts/post_render_auditor.py <target_dir> [--strict]

  # Enforce full Five-Gate release check (Gates 1-4 ZERO P0/P1 + Gate 5 valid hash-bound independent signoff):
  python3 /Users/jiangming/templates/scripts/post_render_auditor.py <target_dir> --verify-release

  # Audit standalone holding infographic HTML/PNG directory:
  python3 /Users/jiangming/templates/scripts/post_render_auditor.py <holding_dir> --mode holding [--verify-release]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
VALIDATOR_PY = "/Users/jiangming/.agents/skills/investor-infographic/scripts/validate_company_packet.py"
DEFAULT_SEC_DIR = Path("/Users/jiangming/.gemini/antigravity/brain/0a969c66-ea58-4ecf-a1f3-6960146201f1/scratch/top10_data")


class VisibleTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip = False
        self.chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head"):
            self._skip = True

    def handle_endtag(self, tag):
        if tag in ("style", "script", "head"):
            self._skip = False
        elif tag in ("p", "div", "h1", "h2", "h3", "li", "br", "footer", "section", "text"):
            self.chunks.append("\n")

    def handle_data(self, data):
        if not self._skip:
            t = data.strip()
            if t:
                self.chunks.append(t)

    def text(self) -> str:
        raw = " ".join(self.chunks)
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in raw.split("\n")]
        return "\n".join(ln for ln in lines if ln)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def current_png_hashes(target_dir: Path) -> dict[str, str]:
    return {p.name: sha256_file(p) for p in sorted(target_dir.glob("*.png"))}


def write_pending_signoff_stub(target_dir: Path, text_dump_path: Path | None = None) -> Path:
    """Called automatically by renderer after every render so stale signoffs can NEVER slip through."""
    review_dir = target_dir / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    signoff_path = review_dir / "independent_signoff.json"
    stub = {
        "schema_version": "five-gate-signoff-v1",
        "target_dir": str(target_dir),
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "png_sha256": current_png_hashes(target_dir),
        "text_dump_path": str(text_dump_path) if text_dump_path else str(review_dir / "rendered_text_dump.txt"),
        "reviewers": {
            "text_data_auditor": {
                "status": "PENDING",
                "subagent_conversation_id": "",
                "checked_at": "",
                "p0_count": None,
                "p1_count": None,
                "summary": "待独立隔离「数据与文本对抗复核员」子智能体审阅并签收"
            },
            "visual_qa_auditor": {
                "status": "PENDING",
                "subagent_conversation_id": "",
                "checked_at": "",
                "p0_count": None,
                "p1_count": None,
                "summary": "待独立隔离「视觉像素审片员」子智能体审阅轻量 review/*_preview.jpg 并签收"
            }
        }
    }
    signoff_path.write_text(json.dumps(stub, ensure_ascii=False, indent=2), encoding="utf-8")
    return signoff_path


def verify_independent_signoff(target_dir: Path) -> list[dict[str, Any]]:
    """Gate 5 hard enforcement: requires both isolated reviewers PASS + exact current PNG SHA-256 match."""
    checks: list[dict[str, Any]] = []
    signoff_path = target_dir / "review" / "independent_signoff.json"
    if not signoff_path.exists():
        return [{"severity": "P0", "gate": "Gate5-Signoff", "detail": f"缺少独立复核签收单: {signoff_path}"}]

    try:
        data = json.loads(signoff_path.read_text(encoding="utf-8"))
    except Exception as e:
        return [{"severity": "P0", "gate": "Gate5-Signoff", "detail": f"签收单 JSON 损坏: {e}"}]

    live_hashes = current_png_hashes(target_dir)
    signed_hashes = data.get("png_sha256") or {}
    if not live_hashes:
        checks.append({"severity": "P0", "gate": "Gate5-Hash", "detail": "目录下无任何成片 PNG"})
    elif live_hashes != signed_hashes:
        missing = set(live_hashes) - set(signed_hashes)
        changed = [k for k in live_hashes if k in signed_hashes and live_hashes[k] != signed_hashes[k]]
        checks.append({
            "severity": "P0",
            "gate": "Gate5-Hash",
            "detail": f"成片 PNG 哈希与签收单不一致（图已改动需重新独立复核）: missing={sorted(missing)} changed={sorted(changed)}"
        })
    else:
        checks.append({"severity": "OK", "gate": "Gate5-Hash", "detail": f"全部 {len(live_hashes)} 张成片 PNG SHA-256 与签收单 100% 绑定一致"})

    reviewers = data.get("reviewers") or {}
    for role in ("text_data_auditor", "visual_qa_auditor"):
        r = reviewers.get(role) or {}
        st = r.get("status")
        cid = (r.get("subagent_conversation_id") or "").strip()
        p0 = r.get("p0_count")
        p1 = r.get("p1_count")
        if st != "PASS":
            checks.append({"severity": "P0", "gate": f"Gate5-{role}", "detail": f"独立复核员 {role} 未签收 PASS（当前={st}）"})
        elif not cid or len(cid) < 8:
            checks.append({"severity": "P0", "gate": f"Gate5-{role}", "detail": f"独立复核员 {role} 缺少真实独立子智能体 conversationId 溯源"})
        elif p0 not in (0,) or p1 not in (0,):
            checks.append({"severity": "P0", "gate": f"Gate5-{role}", "detail": f"独立复核员 {role} 残留未清零缺陷: P0={p0}, P1={p1}"})
        else:
            checks.append({"severity": "OK", "gate": f"Gate5-{role}", "detail": f"独立复核员 {role} PASS (subagent={cid[:8]}…, P0=0, P1=0)"})

    return checks


def parse_cn_usd_b(s: str) -> float | None:
    s_clean = s.replace(",", "").replace(" ", "")
    m = re.search(r"(-?\$?\d+(?:\.\d+)?)\s*(万亿|亿)", s_clean)
    if not m:
        return None
    val = float(m.group(1).replace("$", ""))
    unit = m.group(2)
    return val * 1000.0 if unit == "万亿" else val / 10.0


def parse_pct(s: str) -> float | None:
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*%", s)
    return float(m.group(1)) if m else None


def check_punctuation_and_typos(text: str, page_label: str) -> list[dict[str, str]]:
    issues = []
    for op, cl in [("“", "”"), ("‘", "’"), ("（", "）"), ("【", "】"), ("《", "》")]:
        c_op, c_cl = text.count(op), text.count(cl)
        if c_op != c_cl:
            issues.append({
                "severity": "P0",
                "gate": "Gate3-Copy",
                "page": page_label,
                "detail": f"配对标点数量不一致：{op}({c_op}) vs {cl}({c_cl})"
            })

    for bad in ["...", "…", "行业含义：", "可借鉴机制与边界", "TODO", "TBD", "NaN", "undefined", "None"]:
        if bad in text:
            issues.append({
                "severity": "P0",
                "gate": "Gate3-Copy",
                "page": page_label,
                "detail": f"检出禁用/残留字段：{bad}"
            })

    typo_rules = [
        (r"微服(?![务])", "疑似漏字：「微服」应为「微服务」"),
        (r"提拔(?=.*(?:现金|奖金|分红|酬劳|盈余))", "疑似错别字：「提拔」用于资金提取应为「提拨/提取」"),
        (r"美国\s*52\s*州(?!及)", "事实错误：美国只有50州，应写「美国52个州及司法辖区」"),
        (r"([的了在和与])\1", "疑似重复叠字"),
        (r"截止\s*20\d\d", "用词规范建议：「截止+日期」应为「截至」"),
        (r"账面价值浮盈", "疑似语义冗余"),
        (r"\$\d+\.\d{3,}亿", "金额小数位过长（建议保留1位小数）"),
        (r"￥|¥|RMB|人民币(?!.*折算|.*汇率)", "疑似未换算美元的裸人民币口径"),
    ]
    for pat, msg in typo_rules:
        m = re.search(pat, text)
        if m:
            snippet = text[max(0, m.start() - 12):min(len(text), m.end() + 14)].replace("\n", " ")
            issues.append({
                "severity": "P1" if "建议" in msg else "P0",
                "gate": "Gate3-Typo",
                "page": page_label,
                "detail": f"{msg} -> 「{snippet}」"
            })
    return issues


def audit_company_source_xbrl(slug: str, pkt: dict[str, Any], sec_dir: Path, yf_summary: dict[str, Any]) -> list[dict[str, Any]]:
    checks = []
    logo_path = Path(pkt["logo"]["local_crop_path"])
    declared_sha = pkt["logo"]["sha256"]
    if not logo_path.exists():
        checks.append({"severity": "P0", "gate": "Gate1-Logo", "detail": f"Logo文件缺失: {logo_path}"})
    else:
        actual_sha = sha256_file(logo_path)
        if actual_sha != declared_sha:
            checks.append({"severity": "P0", "gate": "Gate1-Logo", "detail": f"Logo SHA-256 不一致: 声明={declared_sha[:12]} 实际={actual_sha[:12]}"})
        else:
            checks.append({"severity": "OK", "gate": "Gate1-Logo", "detail": f"官方Logo SHA-256 100%匹配 ({actual_sha[:12]})"})

    # Match by company name suffix so rank renumbering (e.g. 06_博通 -> 08_博通) never breaks Gate 1!
    slug_name = slug.split("_", 1)[-1] if "_" in slug else slug
    yf_key_map = {
        "谷歌": "02_googl", "微软": "03_msft", "英伟达": "04_nvda",
        "亚马逊": "05_amzn", "博通": "06_avgo", "Meta": "07_meta",
        "台积电": "08_tsm", "沙特阿美": "09_aramco", "特斯拉": "10_tsla",
    }
    sv = pkt.get("source_verification") or {}
    if sv.get("yf_summary_json") and sv.get("yf_key"):
        yfp = Path(sv["yf_summary_json"])
        if yfp.exists():
            yf_summary = json.loads(yfp.read_text(encoding="utf-8"))
            yf_k = sv["yf_key"]
        else:
            yf_k = None
    else:
        yf_k = yf_key_map.get(slug_name)
    if yf_k and yf_k in yf_summary:
        yfr = yf_summary[yf_k]
        decl_div = parse_pct(pkt["capital"]["shareholder_return"]["dividend_yield_average"]["value"])
        raw_div = float(yfr.get("div_avg_pct", yfr.get("avg_yield_2017_2026", 0.0)))
        if decl_div is None or abs(decl_div - raw_div) > 0.08:
            checks.append({"severity": "P0", "gate": "Gate1-YF-Div", "detail": f"股息率均值偏差: 图中={decl_div}% vs Yahoo原始={raw_div:.2f}%"})
        else:
            checks.append({"severity": "OK", "gate": "Gate1-YF-Div", "detail": f"股息率均值吻合: 图中={decl_div:.2f}% vs Yahoo={raw_div:.2f}% ({yfr.get('div_avg_period','2017-2026')})"})

        price = float(yfr.get("price", yfr.get("regularMarketPrice", 0.0)))
        cur_src = pkt["panorama_top_grid"]["当前市值"]["source"]
        cur_src_nc = cur_src.replace(",", "")
        int_match = (abs(price - round(price)) < 1e-6 and f"{int(round(price))}" in cur_src_nc)
        if price > 0 and not int_match and f"{price:.2f}" not in cur_src_nc and f"{price/3.75:.2f}" not in cur_src_nc and f"{price:.1f}" not in cur_src_nc:
            checks.append({"severity": "P1", "gate": "Gate1-YF-Price", "detail": f"当前市值来源未精确含收盘价 {price:.2f}: {cur_src}"})
        else:
            checks.append({"severity": "OK", "gate": "Gate1-YF-Price", "detail": f"收盘价 {price:.2f} {yfr.get('currency','USD')} 与一手行情源一致"})

    sec_file_map = {
        "苹果": ("01_aapl_sec.json", "FY26", "2026-09-26", "2025-09"),
        "谷歌": ("02_googl_sec.json", "TTM", "2026-09-30", ""),
        "微软": ("03_msft_sec.json", "FY26", "2026-06-30", "2025-07"),
        "英伟达": ("04_nvda_sec.json", "TTM_NVDA", "2026-10-25", ""),
        "亚马逊": ("05_amzn_sec.json", "TTM", "2026-09-30", ""),
        "博通": ("06_avgo_sec.json", "FY26", "2026-11-01", "2025-11"),
        "Meta": ("07_meta_sec.json", "TTM", "2026-09-30", ""),
        "特斯拉": ("10_tsla_sec.json", "TTM", "2026-09-30", ""),
    }
    sp = None
    mode = None
    end_dt = ""
    spref = ""
    if sv.get("sec_json") and sv.get("sec_mode"):
        sp = Path(sv["sec_json"])
        mode = sv["sec_mode"]
        end_dt = sv.get("sec_end_date", "")
        spref = sv.get("sec_start_prefix", "")
    elif slug_name in sec_file_map and sec_dir.exists():
        fname, mode, end_dt, spref = sec_file_map[slug_name]
        sp = sec_dir / fname

    if sp and sp.exists():
        raw = json.loads(sp.read_text(encoding="utf-8"))
        us = raw.get("facts", {}).get("us-gaap", {})

        def pick_val(tags: list[str], start_prefix: str, end_exact: str, forms: tuple[str, ...]) -> float | None:
            for t in tags:
                if t not in us or "USD" not in us[t]["units"]:
                    continue
                cands = [
                    x for x in us[t]["units"]["USD"]
                    if x.get("end") == end_exact
                    and x.get("start", "").startswith(start_prefix)
                    and x.get("form") in forms
                ]
                if cands:
                    cands.sort(key=lambda x: x.get("filed", ""))
                    return float(cands[-1]["val"]) / 1e9
            return None

        rev_tags = sv.get("rev_tags") or ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense"]
        op_tags = sv.get("op_tags") or ["OperatingIncomeLoss", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"]
        ni_tags = sv.get("ni_tags") or ["NetIncomeLoss", "ProfitLoss"]
        ocf_tags = sv.get("ocf_tags") or ["NetCashProvidedByUsedInOperatingActivities"]

        computed = {}
        if mode == "FY26":
            computed["rev"] = pick_val(rev_tags, spref, end_dt, ("10-K",))
            computed["op"] = pick_val(op_tags, spref, end_dt, ("10-K",))
            computed["ni"] = pick_val(ni_tags, spref, end_dt, ("10-K",))
            computed["ocf"] = pick_val(ocf_tags, spref, end_dt, ("10-K",))
        elif mode == "TTM":
            fy_end = sv.get("fy_end_date", "2025-12-31")
            fy_start = sv.get("fy_start_prefix", "2025-01")
            m9_prev_end = sv.get("m9_prev_end", "2025-09-30")
            m9_cur_start = sv.get("m9_cur_start_prefix", "2026-01")
            m9_cur_end = end_dt or "2026-09-30"
            for k, tags in [("rev", rev_tags), ("op", op_tags), ("ni", ni_tags), ("ocf", ocf_tags)]:
                fy25 = pick_val(tags, fy_start, fy_end, ("10-K",))
                m9_25 = pick_val(tags, fy_start, m9_prev_end, ("10-Q",))
                m9_26 = pick_val(tags, m9_cur_start, m9_cur_end, ("10-Q",))
                if fy25 is not None and m9_25 is not None and m9_26 is not None:
                    computed[k] = fy25 - m9_25 + m9_26
        elif mode == "TTM_NVDA":
            for k, tags in [("rev", rev_tags), ("op", op_tags), ("ni", ni_tags), ("ocf", ocf_tags)]:
                fy26 = pick_val(tags, "2025-01", "2026-01-25", ("10-K",))
                m9_26 = pick_val(tags, "2025-01", "2025-10-26", ("10-Q",))
                m9_27 = pick_val(tags, "2026-01", "2026-10-25", ("10-Q",))
                if fy26 is not None and m9_26 is not None and m9_27 is not None:
                    computed[k] = fy26 - m9_26 + m9_27

        skip_keys = set(sv.get("skip_sec_keys") or [])
        for ck, gk in [("rev", "FY2026 营收"), ("op", "FY2026 经营利润"), ("ocf", "FY2026 经营现金流"), ("ni", "FY2026 净利润")]:
            if ck in skip_keys or gk not in pkt["panorama_top_grid"]:
                continue
            cv = computed.get(ck)
            pv = parse_cn_usd_b(pkt["panorama_top_grid"][gk]["value"])
            if cv is None:
                checks.append({"severity": "WARN", "gate": f"Gate1-SEC-{ck}", "detail": f"XBRL未自动命中 {gk}（需核对官方原文）"})
            elif pv is None:
                checks.append({"severity": "P0", "gate": f"Gate1-SEC-{ck}", "detail": f"无法解析图中 {gk} 数值: {pkt['panorama_top_grid'][gk]['value']}"})
            else:
                diff_pct = abs(pv - cv) / max(abs(cv), 0.1) * 100.0
                if diff_pct > 0.6:
                    checks.append({"severity": "P0", "gate": f"Gate1-SEC-{ck}", "detail": f"{gk} 与SEC原始XBRL偏差! 图中=${pv:.2f}B vs XBRL=${cv:.2f}B (差{diff_pct:.2f}%)"})
                else:
                    checks.append({"severity": "OK", "gate": f"Gate1-SEC-{ck}", "detail": f"{gk} SEC一手对平: 图中=${pv:.2f}B vs XBRL=${cv:.2f}B (差{diff_pct:.2f}%)"})
    return checks


def audit_packet_and_html_consistency(comp_dir: Path, pkt: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    issues = []
    page_texts: dict[str, str] = {}

    html_files = sorted((comp_dir / "html").glob("*.html"))
    if len(html_files) != 4:
        issues.append({"severity": "P0", "gate": "Gate2-Files", "detail": f"HTML数量不为4: {len(html_files)}"})
        return issues, page_texts

    for hf in html_files:
        ext = VisibleTextExtractor()
        ext.feed(hf.read_text(encoding="utf-8"))
        txt = ext.text()
        page_texts[hf.name] = txt
        issues.extend(check_punctuation_and_typos(txt, f"{comp_dir.name}/{hf.name}"))

    # Dump per-company text into review/rendered_text_dump.txt for isolated text/data subagent!
    review_dir = comp_dir / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    dump_text = "\n\n".join(f"--- {comp_dir.name}/{fn} ---\n{txt}" for fn, txt in sorted(page_texts.items()))
    (review_dir / "rendered_text_dump.txt").write_text(dump_text, encoding="utf-8")

    segs = pkt["segments"]
    pct_sum = sum(float(s["share_pct"]) for s in segs)
    if abs(pct_sum - 100.0) > 0.06:
        issues.append({"severity": "P0", "gate": "Gate2-SegPct", "detail": f"分部占比合计不为100%: {pct_sum:.2f}%"})
    denom_val = parse_cn_usd_b(pkt["segment_mix"]["denominator"]["value"])
    seg_val_sum = sum(parse_cn_usd_b(s["value"]) or 0.0 for s in segs)
    if denom_val and abs(seg_val_sum - denom_val) / denom_val > 0.005:
        issues.append({"severity": "P0", "gate": "Gate2-SegSum", "detail": f"分部金额之和(${seg_val_sum:.2f}B) != 分母(${denom_val:.2f}B)"})

    mcap_b = parse_cn_usd_b(pkt["panorama_top_grid"]["当前市值"]["value"])
    holders = pkt["major_holders"]
    stakes = [parse_pct(h["stake"]) or 0.0 for h in holders]
    if stakes != sorted(stakes, reverse=True):
        issues.append({"severity": "P1", "gate": "Gate2-HolderSort", "detail": f"股东未按持股比例严格降序: {stakes}"})
    if mcap_b:
        for h in holders:
            st = parse_pct(h["stake"])
            ev = parse_cn_usd_b(h["estimated_value"])
            if st and ev:
                expected = mcap_b * st / 100.0
                err = abs(ev - expected) / max(expected, 1.0) * 100.0
                if err > 3.0:
                    issues.append({"severity": "P1", "gate": "Gate2-HolderMath", "detail": f"股东 {h['name']} 估值勾稽偏差 {err:.1f}%: 写${ev:.1f}B vs {st}%×${mcap_b:.0f}B=${expected:.1f}B"})

    p3_txt = page_texts.get("03_经营全景.html", "")
    for k, v in pkt["panorama_top_grid"].items():
        val_str = v["value"]
        nums = re.findall(r"\$?[\d,]+\.\d+万?亿|\d+\.\d+倍|\d+\.\d+%", val_str)
        for n in nums[:1]:
            if n not in p3_txt:
                issues.append({"severity": "P0", "gate": "Gate2-HTMLSync", "detail": f"JSON指标 {k}={val_str} 未在 03_经营全景.html 中找到匹配项 '{n}'"})

    mcap_pat = re.compile(r"市值\s*(\$[\d,\.]+\s*(?:万亿|亿))")
    rank_pat = re.compile(r"(?:全球市值第|全球第|A股市值第|A股第)\s*(\d+)")
    mcaps_found = set()
    ranks_by_scope = {}
    for pname, txt in page_texts.items():
        mm = mcap_pat.search(txt)
        if mm:
            mcaps_found.add(mm.group(1))
        for rm in rank_pat.finditer(txt):
            scope = "A股" if "A股" in rm.group(0) else "全球"
            ranks_by_scope.setdefault(scope, set()).add(rm.group(1))
        if not txt.strip().endswith("by 江明"):
            issues.append({"severity": "P0", "gate": "Gate2-Sig", "detail": f"{pname} 末尾未以独立 'by 江明' 结尾"})
    if len(mcaps_found) != 1:
        issues.append({"severity": "P0", "gate": "Gate2-CrossPage", "detail": f"四页顶部市值不一致: {mcaps_found}"})
    for scope, rset in ranks_by_scope.items():
        if len(rset) > 1:
            issues.append({"severity": "P0", "gate": "Gate2-CrossRank", "detail": f"四页内出现矛盾的{scope}排名数字: {sorted(rset)}"})

    p1_txt = page_texts.get("01_公司档案.html", "")
    p1_mcap_short = pkt["panorama_top_grid"]["当前市值"]["value"]
    if p1_mcap_short not in p1_txt:
        issues.append({"severity": "P1", "gate": "Gate2-CrossPage", "detail": f"第1页未出现第3页同口径市值 {p1_mcap_short}"})

    return issues, page_texts


def run_chrome_geometry_audit(html_paths: list[str], mode: str = "company") -> list[dict[str, Any]]:
    node_code = f"""
import {{ spawn }} from "node:child_process";
import {{ mkdtempSync, rmSync }} from "node:fs";
import {{ tmpdir }} from "node:os";
import {{ join }} from "node:path";
import {{ pathToFileURL }} from "node:url";

const paths = {json.dumps(html_paths)};
const mode = {json.dumps(mode)};
const profile = mkdtempSync(join(tmpdir(), "audit-geom-"));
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
await send("Emulation.setDeviceMetricsOverride", {{ width: 960, height: 3400, screenWidth: 960, screenHeight: 3400, deviceScaleFactor: 1, mobile: false }}, sessionId);

const results = [];
for (const hp of paths) {{
  const ld = waitFor("Page.loadEventFired");
  await send("Page.navigate", {{ url: pathToFileURL(hp).href }}, sessionId);
  await ld;
  await send("Runtime.evaluate", {{ expression: "document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))", awaitPromise: true }}, sessionId);
  const res = await send("Runtime.evaluate", {{
    expression: `(() => {{
      const scrollW = document.documentElement.scrollWidth;
      const bodyW = document.body.getBoundingClientRect().width;
      const imgs = [...document.querySelectorAll('img')].map(im => ({{
        ok: im.complete && im.naturalWidth > 0,
        natW: im.naturalWidth, natH: im.naturalHeight
      }}));
      const dupPeriodPills = document.querySelectorAll('.sec-period-pill').length;
      const topPeriodPills = document.querySelectorAll('.masthead-bar .period-badge').length;

      const orphans = [];
      const checkSel = '.driver-card h3, .driver-metric, .driver-meaning, .sec-title, .sec-caption, .action-tag, .holder-tag, .tl-sub, .quote-text, .seg-name, .seg-note, .gp-insight-head div, .gp-insight-head span, .split-item-label span, .pf-v';
      for (const el of document.querySelectorAll(checkSel)) {{
        const txt = (el.innerText || '').trim();
        if (!txt || txt.length < 4) continue;
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        const lines = [];
        let node;
        while ((node = walker.nextNode())) {{
          const s = node.nodeValue || '';
          for (let i = 0; i < s.length; i++) {{
            if (s[i] === String.fromCharCode(10) || s[i] === String.fromCharCode(13)) continue;
            const rg = document.createRange();
            rg.setStart(node, i); rg.setEnd(node, i + 1);
            const rect = rg.getBoundingClientRect();
            if (rect.width === 0 && rect.height === 0) continue;
            const yKey = Math.round(rect.top / 4);
            let cur = lines.find(l => Math.abs(l.y - yKey) <= 1);
            if (!cur) {{ cur = {{ y: yKey, text: '' }}; lines.push(cur); }}
            cur.text += s[i];
          }}
        }}
        lines.sort((a, b) => a.y - b.y);
        if (lines.length >= 2) {{
          const last = lines[lines.length - 1].text.trim();
          const lastClean = last.replace(/[。，、；：！？“”‘’（）()\\s]/g, '');
          const isPill = el.classList.contains('action-tag') || el.classList.contains('holder-tag') || el.classList.contains('tl-sub') || el.classList.contains('sec-title') || el.classList.contains('sec-caption') || el.classList.contains('seg-name');
          if (isPill) {{
            orphans.push({{ cls: el.className, kind: 'wrapped_single_slot', lines: lines.map(l => l.text.trim()) }});
          }} else if (lastClean.length <= 1 && last.length <= 3) {{
            orphans.push({{ cls: el.className, kind: '1char_widow', last, full: txt.slice(0, 48) }});
          }}
        }}
      }}

      const svgOverlaps = [];
      for (const svg of document.querySelectorAll('svg')) {{
        const sRect = svg.getBoundingClientRect();
        if (sRect.width < 120) continue;
        const tNodes = [...svg.querySelectorAll('text')].map(t => ({{
          txt: (t.textContent || '').trim(),
          r: t.getBoundingClientRect()
        }})).filter(x => x.txt && x.r.width > 0 && x.r.height > 0);
        for (let i = 0; i < tNodes.length; i++) {{
          const a = tNodes[i];
          if (a.r.left < sRect.left - 2 || a.r.right > sRect.right + 2 || a.r.top < sRect.top - 2 || a.r.bottom > sRect.bottom + 2) {{
            svgOverlaps.push({{ kind: 'svg_clip', txt: a.txt }});
          }}
          for (let j = i + 1; j < tNodes.length; j++) {{
            const b = tNodes[j];
            const ox = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
            const oy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
            if (ox > 2 && oy > 2) {{
              svgOverlaps.push({{ kind: 'svg_text_overlap', a: a.txt, b: b.txt, ox: Math.round(ox), oy: Math.round(oy) }});
            }}
          }}
        }}
      }}

      return {{ scrollW, bodyW, imgs, dupPeriodPills, topPeriodPills, orphans, svgOverlaps }};
    }})()`,
    returnByValue: true
  }}, sessionId);
  if (res.exceptionDetails) {{
    results.push({{ path: hp, error: res.exceptionDetails.text || JSON.stringify(res.exceptionDetails) }});
  }} else {{
    results.push({{ path: hp, ...(res.result && res.result.value ? res.result.value : {{}}) }});
  }}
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


def audit_company_targets(comp_dirs: list[Path], sec_dir: Path, verify_release: bool) -> dict[str, Any]:
    yf_summary = json.loads((sec_dir / "yf_summary.json").read_text(encoding="utf-8")) if (sec_dir / "yf_summary.json").exists() else {}
    all_htmls = []
    report: dict[str, Any] = {"companies": {}, "summary": {"P0": 0, "P1": 0, "WARN": 0, "OK": 0}}
    text_dump_lines = []

    for d in comp_dirs:
        pkt = json.loads((d / "research_packet.json").read_text(encoding="utf-8"))
        vr = subprocess.run(["python3", VALIDATOR_PY, str(d / "research_packet.json")], capture_output=True, text=True)
        g0 = [{"severity": "OK", "gate": "Gate0-Schema", "detail": "validate_company_packet.py PASS"}] if vr.returncode == 0 else [{"severity": "P0", "gate": "Gate0-Schema", "detail": vr.stdout + vr.stderr}]
        g1 = audit_company_source_xbrl(d.name, pkt, sec_dir, yf_summary)
        g23, ptexts = audit_packet_and_html_consistency(d, pkt)
        g5 = verify_independent_signoff(d) if verify_release else []

        report["companies"][d.name] = {"checks": g0 + g1 + g23 + g5}
        text_dump_lines.append(f"\n==================== {d.name} ====================")
        for fn, txt in sorted(ptexts.items()):
            text_dump_lines.append(f"--- {d.name}/{fn} ---\n{txt}")
        for hf in sorted((d / "html").glob("*.html")):
            all_htmls.append(str(hf))

    geom_results = run_chrome_geometry_audit(all_htmls, mode="company")
    for gr in geom_results:
        hp = Path(gr["path"])
        cname = hp.parent.parent.name
        pname = hp.name
        c_checks = report["companies"][cname]["checks"]
        if gr.get("error"):
            c_checks.append({"severity": "P0", "gate": "Gate4-DOM", "page": pname, "detail": gr["error"]})
            continue
        if gr["scrollW"] > 961:
            c_checks.append({"severity": "P0", "gate": "Gate4-Overflow", "page": pname, "detail": f"横向溢出 scrollW={gr['scrollW']}"})
        if gr["dupPeriodPills"] > 0 or gr["topPeriodPills"] != 1:
            c_checks.append({"severity": "P0", "gate": "Gate4-PeriodBadge", "page": pname, "detail": f"时间标注异常: top={gr['topPeriodPills']} dup={gr['dupPeriodPills']}"})
        for im in gr["imgs"]:
            if not im["ok"]:
                c_checks.append({"severity": "P0", "gate": "Gate4-LogoImg", "page": pname, "detail": f"图片未正常加载: {im}"})
        for ov in gr["svgOverlaps"]:
            c_checks.append({"severity": "P0", "gate": "Gate4-SVG", "page": pname, "detail": f"SVG碰撞/越界: {ov}"})
        for orp in gr["orphans"]:
            c_checks.append({"severity": "P1", "gate": "Gate4-Orphan", "page": pname, "detail": f"排版孤行/折行预警: {orp}"})

    report["text_dump"] = "\n".join(text_dump_lines)
    return report


def audit_holding_dir(target_dir: Path, verify_release: bool) -> dict[str, Any]:
    """Audit standalone investor/fund holding infographic directories (HTML + PNG)."""
    html_files = sorted(target_dir.glob("*.html")) or sorted((target_dir / "html").glob("*.html"))
    checks: list[dict[str, Any]] = []
    dumps = []
    if not html_files:
        checks.append({"severity": "P0", "gate": "Gate2-Files", "detail": "未找到 HTML 源文件"})
    for hf in html_files:
        ext = VisibleTextExtractor()
        ext.feed(hf.read_text(encoding="utf-8"))
        txt = ext.text()
        dumps.append(f"--- {hf.name} ---\n{txt}")
        checks.extend(check_punctuation_and_typos(txt, hf.name))
        if not txt.strip().endswith("by 江明"):
            checks.append({"severity": "P0", "gate": "Gate2-Sig", "page": hf.name, "detail": "末尾未以独立 'by 江明' 结尾"})
        else:
            checks.append({"severity": "OK", "gate": "Gate2-Sig", "page": hf.name, "detail": "独立底部署名 by 江明 PASS"})

    if html_files:
        review_dir = target_dir / "review"
        review_dir.mkdir(parents=True, exist_ok=True)
        (review_dir / "rendered_text_dump.txt").write_text("\n\n".join(dumps), encoding="utf-8")
        for gr in run_chrome_geometry_audit([str(h) for h in html_files], mode="holding"):
            pname = Path(gr["path"]).name
            if gr.get("error"):
                checks.append({"severity": "P0", "gate": "Gate4-DOM", "page": pname, "detail": gr["error"]})
                continue
            if gr["scrollW"] > gr["bodyW"] + 2:
                checks.append({"severity": "P0", "gate": "Gate4-Overflow", "page": pname, "detail": f"横向溢出 scrollW={gr['scrollW']} > bodyW={gr['bodyW']}"})
            for im in gr["imgs"]:
                if not im["ok"]:
                    checks.append({"severity": "P0", "gate": "Gate4-Img", "page": pname, "detail": f"图片未加载: {im}"})
            for ov in gr["svgOverlaps"]:
                checks.append({"severity": "P0", "gate": "Gate4-SVG", "page": pname, "detail": f"SVG碰撞/越界: {ov}"})

    if verify_release:
        checks.extend(verify_independent_signoff(target_dir))

    return {"companies": {target_dir.name: {"checks": checks}}, "summary": {"P0": 0, "P1": 0, "WARN": 0, "OK": 0}, "text_dump": "\n\n".join(dumps)}


def main():
    ap = argparse.ArgumentParser(description="Five-Gate Infographic Integrity & Release Gate Auditor")
    ap.add_argument("target", help="Single company directory, batch parent directory, or holding directory")
    ap.add_argument("--mode", choices=["company", "holding"], default="company")
    ap.add_argument("--sec-dir", default=str(DEFAULT_SEC_DIR))
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any P0 or P1 is found")
    ap.add_argument("--verify-release", action="store_true", help="Enforce ALL 5 gates including hash-bound Gate 5 independent signoff; exit 1 on any P0/P1")
    args = ap.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: target not found: {target}", file=sys.stderr)
        sys.exit(2)

    if args.mode == "holding":
        report = audit_holding_dir(target, verify_release=args.verify_release)
        out_root = target / "review"
    else:
        if (target / "research_packet.json").exists():
            comp_dirs = [target]
            out_root = target / "review"
        else:
            comp_dirs = sorted([d for d in target.iterdir() if d.is_dir() and (d / "research_packet.json").exists()])
            out_root = (target / "_engine") if (target / "_engine").exists() else target
        if not comp_dirs:
            print(f"ERROR: no company directories with research_packet.json found under {target}", file=sys.stderr)
            sys.exit(2)
        report = audit_company_targets(comp_dirs, Path(args.sec_dir), verify_release=args.verify_release)

    for cname, data in report["companies"].items():
        p0s = [x for x in data["checks"] if x["severity"] == "P0"]
        p1s = [x for x in data["checks"] if x["severity"] == "P1"]
        warns = [x for x in data["checks"] if x["severity"] == "WARN"]
        oks = [x for x in data["checks"] if x["severity"] == "OK"]
        report["summary"]["P0"] += len(p0s)
        report["summary"]["P1"] += len(p1s)
        report["summary"]["WARN"] += len(warns)
        report["summary"]["OK"] += len(oks)
        print(f"\n[{cname}] OK={len(oks)} | P0={len(p0s)} | P1={len(p1s)} | WARN={len(warns)}")
        for x in p0s + p1s + warns:
            pg = x.get("page", "")
            print(f"  {x['severity']:4s} [{x['gate']}] {pg} {x['detail']}")

    s = report["summary"]
    gate_tag = "RELEASE GATE (5 GATES)" if args.verify_release else "AUTO AUDIT (GATES 1-4)"
    print(f"\n=== {gate_tag} SUMMARY: OK={s['OK']} | P0={s['P0']} | P1={s['P1']} | WARN={s['WARN']} ===")

    out_root.mkdir(parents=True, exist_ok=True)
    text_dump = report.pop("text_dump", "")
    (out_root / "audit_results_full.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if len(report["companies"]) > 1:
        (out_root / "all_40_pages_text_dump.txt").write_text(text_dump, encoding="utf-8")

    if (args.strict or args.verify_release) and (s["P0"] > 0 or s["P1"] > 0):
        print("RELEASE BLOCKED: P0/P1 defects must be cleared and independently signed off before delivery!", file=sys.stderr)
        sys.exit(1)
    if args.verify_release:
        print("RELEASE APPROVED: ALL 5 GATES PASSED WITH ZERO P0/P1 AND VALID HASH-BOUND INDEPENDENT SIGNOFF!")


if __name__ == "__main__":
    main()
