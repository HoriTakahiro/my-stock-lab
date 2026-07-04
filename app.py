import json
import math
import os
import random

import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import date, timedelta

st.set_page_config(page_title="日本株ダッシュボード", layout="wide")

st.html("""
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;600;700&family=IBM+Plex+Mono:wght@300;400;600&display=swap" rel="stylesheet">
<style>
:root {
  --bg:       #0D1117;
  --surface:  #161C26;
  --surface2: #1F2937;
  --border:   #2C3854;
  --amber:    #C9A55A;
  --gain:     #E5484D;
  --loss:     #4B8EFF;
  --text:     #D4D8E8;
  --muted:    #8B9AB5;
  --mono:     'JetBrains Mono', 'Courier New', monospace;
  --num:      'IBM Plex Mono', 'Courier New', monospace;
}
/* ── Layout ── */
section.main .block-container { padding: 1.2rem 2.5rem 4rem; max-width: 1600px; }
/* ── Sidebar ── */
section[data-testid="stSidebar"] {
  background: var(--surface) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] h1 { font-size: 13px !important; margin-bottom: 0.5rem !important; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] strong { font-size: 10px !important; }
section[data-testid="stSidebar"] .stCaption p { font-size: 9px !important; }
/* ── Buttons ── */
.stButton > button {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  color: var(--muted) !important;
  font-family: var(--mono) !important;
  font-size: 10px !important;
  letter-spacing: 0.04em !important;
  border-radius: 2px !important;
  padding: 3px 8px !important;
  transition: border-color 0.15s, color 0.15s !important;
  font-weight: 400 !important;
}
.stButton > button:hover {
  border-color: var(--amber) !important;
  color: var(--amber) !important;
  background: rgba(201,165,90,0.06) !important;
}
.stButton > button[kind="primary"] {
  border-color: var(--amber) !important;
  color: var(--amber) !important;
  background: rgba(201,165,90,0.1) !important;
}
/* ── Inputs ── */
.stTextInput input {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  color: var(--text) !important;
  border-radius: 2px !important;
  font-family: var(--mono) !important;
  font-size: 11px !important;
  padding: 3px 8px !important;
}
.stTextInput label { color: var(--muted) !important; font-size: 9px !important; }
/* ── Selectbox ── */
.stSelectbox > div > div {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 2px !important;
}
.stSelectbox label { color: var(--muted) !important; font-size: 11px !important; }
/* ── Form ── */
div[data-testid="stForm"] {
  border: 1px solid var(--border) !important;
  border-radius: 3px;
  padding: 1rem;
}
/* ── Divider ── */
hr { border-color: var(--border) !important; opacity: 0.7 !important; }
/* ── Caption ── */
.stCaption p { color: var(--muted) !important; font-size: 11px !important; letter-spacing: 0.04em; }

/* -- LOADING SCREEN -- */
@keyframes spin    { to { transform: rotate(360deg); } }
@keyframes blink   { 0%,100%{opacity:0.2} 50%{opacity:1} }
.loading-screen {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  min-height: 55vh; gap: 18px;
}
.loading-ring {
  width: 44px; height: 44px;
  border: 2px solid var(--border);
  border-top-color: var(--amber);
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
}
.loading-label {
  font-family: var(--mono); font-size: 11px;
  color: var(--muted); letter-spacing: 0.22em; text-transform: uppercase;
}
.loading-ticker {
  font-family: var(--mono); font-size: 18px;
  color: var(--amber); letter-spacing: 0.08em;
  animation: blink 1.4s ease-in-out infinite;
}
/* spinner override */
.stSpinner > div { border-top-color: var(--amber) !important; }

/* -- PRICE HEADER -- */
.price-header {
  display: flex;
  align-items: flex-end;
  gap: 2.5rem;
  padding: 0.8rem 0 1.2rem;
  border-bottom: 1px solid var(--amber);
  margin-bottom: 1.6rem;
  flex-wrap: wrap;
}
.ph-identity { display: flex; flex-direction: column; min-width: 130px; }
.ph-ticker {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--muted);
  letter-spacing: 0.18em;
  margin-bottom: 5px;
}
.ph-fav { color: var(--amber); }
.ph-name { font-size: 14px; color: var(--text); font-weight: 600; }
.ph-price-block { display: flex; flex-direction: column; gap: 5px; }
.ph-price {
  font-family: var(--num);
  font-size: 58px;
  font-weight: 600;
  color: var(--amber);
  line-height: 1;
  letter-spacing: -0.01em;
  font-feature-settings: "tnum";
}
.ph-change { font-family: var(--num); font-size: 15px; letter-spacing: 0.02em; font-feature-settings: "tnum"; }
.ph-change.gain { color: var(--gain); }
.ph-change.loss { color: var(--loss); }
.ph-stats { display: flex; gap: 2.5rem; margin-left: auto; align-items: flex-end; padding-bottom: 2px; }
.ph-stat-label {
  font-size: 10px; color: var(--muted);
  letter-spacing: 0.1em; margin-bottom: 5px; text-transform: uppercase;
}
.ph-stat-value { font-family: var(--num); font-size: 17px; color: var(--text); font-feature-settings: "tnum"; }
.ph-stat-value.gain { color: var(--gain); }
.ph-stat-value.loss { color: var(--loss); }
.ph-period-badge { display: flex; flex-direction: column; align-items: flex-end; gap: 5px; padding-bottom: 2px; }
.ph-badge {
  font-family: var(--mono); font-size: 10px; color: var(--muted);
  border: 1px solid var(--border); padding: 3px 8px;
  border-radius: 2px; letter-spacing: 0.12em;
}

/* -- FUNDAMENTALS LEDGER -- */
.section-header {
  font-family: var(--mono);
  font-size: 10px;
  letter-spacing: 0.22em;
  color: var(--muted);
  text-transform: uppercase;
  padding: 0 0 14px;
  margin-top: 0.2rem;
}
.ledger-wrap { overflow-x: auto; }
.ledger-table { width: 100%; border-collapse: collapse; }
.ledger-table th {
  font-family: var(--mono);
  font-size: 10px; color: var(--muted);
  letter-spacing: 0.1em; text-align: right;
  padding: 5px 18px 9px; border-bottom: 1px solid var(--border);
  font-weight: 400; text-transform: uppercase;
}
.ledger-table th.l-ind { text-align: left; padding-left: 0; }
.ledger-table td {
  padding: 11px 18px; font-family: var(--num);
  font-size: 14px; color: var(--text);
  text-align: right; border-bottom: 1px solid rgba(44,56,84,0.45);
  font-feature-settings: "tnum";
}
.ledger-table td.l-ind {
  text-align: left; font-family: -apple-system,'Hiragino Kaku Gothic ProN','Yu Gothic',system-ui,sans-serif;
  font-size: 13px; color: var(--muted); font-weight: 400;
  letter-spacing: 0.03em; padding-left: 0;
}
.ledger-table tr:last-child td { border-bottom: none; }
.ledger-table tr:hover td { background: var(--surface2); }
.ledger-table tr:hover td.l-ind { color: var(--text); }
.l-gain { color: var(--gain) !important; }
.l-loss { color: var(--loss) !important; }
.l-na   { color: var(--border) !important; font-size: 12px !important; }

/* -- RELATED STOCKS -- */
.rel-strip {
  display: grid; grid-template-columns: repeat(3,1fr);
  gap: 1px; background: var(--border);
  border: 1px solid var(--border); border-radius: 3px;
  overflow: hidden; margin-top: 0.4rem;
}
.rel-cell {
  background: var(--surface); padding: 16px 20px;
  display: flex; flex-direction: column; gap: 4px;
}
.rel-tk { font-family: var(--mono); font-size: 10px; color: var(--muted); letter-spacing: 0.16em; }
.rel-name { font-size: 14px; color: var(--text); font-weight: 600; margin-bottom: 6px; }
.rel-price { font-family: var(--mono); font-size: 22px; color: var(--text); font-weight: 600; }
.rel-chg { font-family: var(--mono); font-size: 13px; }
.rel-chg.gain { color: var(--gain); }
.rel-chg.loss { color: var(--loss); }
</style>
""")

# ── 定数 ───────────────────────────────────────────────
DEFAULT_STOCKS = {
    "日立製作所 (6501.T)": "6501.T",
    "三菱商事 (8058.T)": "8058.T",
}

PERIODS = {
    "昨日":  None,
    "1ヶ月": "1mo",
    "3ヶ月": "3mo",
    "6ヶ月": "6mo",
    "1年":   "1y",
    "2年":   "2y",
    "3年":   "3y",
    "年初来": "ytd",
}

INTERVALS = {
    "日足": "1d",
    "週足": "1wk",
    "月足": "1mo",
}

FAV_FILE = os.path.join(os.path.dirname(__file__), "favorites.json")

# セクター別の主要日本株データベース
STOCK_DB: dict[str, tuple[str, str]] = {
    # 電機・電子部品
    "6501.T": ("日立製作所",     "electronics"),
    "6502.T": ("東芝",           "electronics"),
    "6752.T": ("パナソニック",   "electronics"),
    "6758.T": ("ソニーグループ", "electronics"),
    "6762.T": ("TDK",            "electronics"),
    "6861.T": ("キーエンス",     "electronics"),
    "6954.T": ("ファナック",     "electronics"),
    "6976.T": ("太陽誘電",       "electronics"),
    "6971.T": ("京セラ",         "electronics"),
    # 自動車・部品
    "7203.T": ("トヨタ自動車",   "automotive"),
    "7267.T": ("ホンダ",         "automotive"),
    "7269.T": ("スズキ",         "automotive"),
    "7201.T": ("日産自動車",     "automotive"),
    "6902.T": ("デンソー",       "automotive"),
    # 商社
    "8001.T": ("伊藤忠商事",     "trading"),
    "8002.T": ("丸紅",           "trading"),
    "8031.T": ("三井物産",       "trading"),
    "8053.T": ("住友商事",       "trading"),
    "8058.T": ("三菱商事",       "trading"),
    # 銀行
    "8306.T": ("三菱UFJ FG",     "banking"),
    "8316.T": ("三井住友 FG",    "banking"),
    "8411.T": ("みずほ FG",      "banking"),
    # 通信
    "9432.T": ("NTT",            "telecom"),
    "9433.T": ("KDDI",           "telecom"),
    "9984.T": ("ソフトバンクG",  "telecom"),
    # 製薬
    "4502.T": ("武田薬品",       "pharma"),
    "4503.T": ("アステラス製薬", "pharma"),
    "4519.T": ("中外製薬",       "pharma"),
    "4568.T": ("第一三共",       "pharma"),
    # 素材・化学
    "4063.T": ("信越化学工業",   "materials"),
    "4188.T": ("三菱ケミカル",   "materials"),
    "5401.T": ("日本製鉄",       "materials"),
    "5411.T": ("JFE HD",         "materials"),
    # 小売
    "9983.T": ("ファーストリテ", "retail"),
    "3382.T": ("セブン&アイ",    "retail"),
    "8267.T": ("イオン",         "retail"),
    # ゲーム・エンタメ
    "7974.T": ("任天堂",         "gaming"),
    "9697.T": ("カプコン",       "gaming"),
    "7832.T": ("バンナム HD",    "gaming"),
    # 不動産
    "8801.T": ("三井不動産",     "real_estate"),
    "8802.T": ("三菱地所",       "real_estate"),
    "8830.T": ("住友不動産",     "real_estate"),
}

POPULAR_TICKERS = ["7203.T", "9984.T", "6758.T", "8306.T", "6501.T", "8058.T", "4063.T"]

# ── ヘルパー関数 ────────────────────────────────────────
def load_favorites() -> dict:
    if os.path.exists(FAV_FILE):
        with open(FAV_FILE) as f:
            return json.load(f)
    return {}

def save_favorites(favs: dict):
    with open(FAV_FILE, "w", encoding="utf-8") as f:
        json.dump(favs, f, ensure_ascii=False)

def get_related(ticker: str, n: int = 3) -> list[tuple[str, str]]:
    if ticker in STOCK_DB:
        sector = STOCK_DB[ticker][1]
        pool = [(t, d[0]) for t, d in STOCK_DB.items() if d[1] == sector and t != ticker]
    else:
        pool = [(t, STOCK_DB[t][0]) for t in POPULAR_TICKERS if t != ticker and t in STOCK_DB]
    return random.sample(pool, min(n, len(pool)))

@st.cache_data(ttl=300)
def get_quick_price(tk: str) -> tuple:
    try:
        fi = yf.Ticker(tk).fast_info
        price = float(fi.last_price)
        prev  = float(fi.previous_close)
        return price, (price - prev) / prev * 100
    except Exception:
        return None, None

@st.cache_data(ttl=3600)
def get_fundamentals(tk: str) -> dict:
    t    = yf.Ticker(tk)
    info = t.info
    d    = {"info": info}
    shares = info.get("sharesOutstanding")

    # 1年前終値（時価総額・PBR 前年計算用）
    try:
        hist = yf.download(tk, period="370d", interval="1d", auto_adjust=True, progress=False)
        if hasattr(hist.columns, "droplevel"):
            try: hist.columns = hist.columns.droplevel(1)
            except: pass
        d["price_1y"] = float(hist["Close"].iloc[0]) if not hist.empty else None
    except Exception:
        d["price_1y"] = None

    # 損益計算書（売上高・営業利益・EPS）
    try:
        fin = t.financials
        if not fin.empty:
            for key in ["Total Revenue", "Revenue"]:
                if key in fin.index:
                    d["rev_cur"]  = float(fin.loc[key].iloc[0])
                    d["rev_prev"] = float(fin.loc[key].iloc[1]) if fin.shape[1] > 1 else None
                    break
            for key in ["Operating Income", "EBIT", "Total Operating Income As Reported"]:
                if key in fin.index:
                    d["op_cur"]  = float(fin.loc[key].iloc[0])
                    d["op_prev"] = float(fin.loc[key].iloc[1]) if fin.shape[1] > 1 else None
                    break
            for key in ["Net Income", "Net Income Common Stockholders"]:
                if key in fin.index and shares:
                    ni_c = float(fin.loc[key].iloc[0])
                    ni_p = float(fin.loc[key].iloc[1]) if fin.shape[1] > 1 else None
                    d["eps_cur"]  = ni_c / shares
                    d["eps_prev"] = ni_p / shares if ni_p else None
                    break
    except Exception:
        pass

    # 貸借対照表（自己資本比率・PBR 前年）
    EQ_KEYS = ["Stockholders Equity", "Common Stock Equity", "Total Stockholders Equity"]
    try:
        bs = t.balance_sheet
        if not bs.empty:
            eq_c = next((float(bs.loc[k].iloc[0]) for k in EQ_KEYS if k in bs.index), None)
            eq_p = next((float(bs.loc[k].iloc[1]) for k in EQ_KEYS if k in bs.index and bs.shape[1] > 1), None)
            ta_c = float(bs.loc["Total Assets"].iloc[0]) if "Total Assets" in bs.index else None
            ta_p = float(bs.loc["Total Assets"].iloc[1]) if "Total Assets" in bs.index and bs.shape[1] > 1 else None
            d["eq_ratio_cur"]  = eq_c / ta_c * 100 if eq_c and ta_c else None
            d["eq_ratio_prev"] = eq_p / ta_p * 100 if eq_p and ta_p else None
            # 時価総額・PBR 前年
            if d.get("price_1y") and shares:
                d["mktcap_prev"] = d["price_1y"] * shares
            if d.get("price_1y") and eq_p and shares:
                bvps = eq_p / shares
                d["pbr_prev"] = d["price_1y"] / bvps if bvps else None
    except Exception:
        pass

    return d

def _safe(val):
    return val if val is not None and not (isinstance(val, float) and math.isnan(val)) else None

def fmt_oku(val):
    v = _safe(val)
    if v is None: return "N/A"
    v = float(v)
    if abs(v) >= 1e12: return f"{v/1e12:.2f} 兆円"
    if abs(v) >= 1e8:  return f"{v/1e8:.0f} 億円"
    return f"{v:,.0f} 円"

def fmt_x(val, dec=2):
    v = _safe(val)
    return f"{float(v):,.{dec}f} 倍" if v is not None else "N/A"

def fmt_pct(val, already_pct=False):
    v = _safe(val)
    if v is None: return "N/A"
    fv = float(v) if already_pct else float(v) * 100
    if not already_pct and fv > 100: fv = float(v)
    return f"{fv:.2f} %"

def fmt_yen(val, dec=1):
    v = _safe(val)
    return f"¥ {float(v):,.{dec}f}" if v is not None else "N/A"

# ── セッション初期化 ────────────────────────────────────
if "stocks" not in st.session_state:
    st.session_state.stocks = dict(DEFAULT_STOCKS)
if "period_label" not in st.session_state:
    st.session_state.period_label = "1ヶ月"
if "interval_label" not in st.session_state:
    st.session_state.interval_label = "日足"

# 検索クリアフラグ処理（ウィジェット描画前）
if st.session_state.get("__clear_search"):
    del st.session_state["__clear_search"]
    st.session_state["__search_query"] = ""

# 現在の選択銘柄を確定（selectbox なしで直接管理）
_stock_keys = list(st.session_state.stocks.keys())
if "__stock_select" not in st.session_state or st.session_state["__stock_select"] not in _stock_keys:
    st.session_state["__stock_select"] = _stock_keys[0]
selected_name = st.session_state["__stock_select"]
ticker = st.session_state.stocks[selected_name]
_cur_display = selected_name.split("(")[0].strip()

# ── サイドバー ─────────────────────────────────────────
st.sidebar.title("銘柄管理")

# ── 現在表示中の銘柄 ──────────────────────────────────
st.sidebar.markdown(f"""
<div style="background:var(--surface2);border:1px solid var(--border);
            border-radius:3px;padding:7px 10px;margin-bottom:6px;">
  <div style="font-family:var(--mono);font-size:8px;color:var(--muted);
              letter-spacing:0.18em;margin-bottom:2px;">NOW VIEWING</div>
  <div style="font-size:12px;color:var(--text);font-weight:600;">{_cur_display}</div>
  <div style="font-family:var(--num);font-size:9px;color:var(--muted);margin-top:2px;">{ticker}</div>
</div>
""", unsafe_allow_html=True)

# お気に入りトグルボタン（登録か解除のどちらか一方のみ表示）
_favs_now = load_favorites()
if ticker in _favs_now:
    if st.sidebar.button("★ お気に入り解除", use_container_width=True, key="sb_fav_toggle"):
        del _favs_now[ticker]
        save_favorites(_favs_now)
        st.rerun()
else:
    if st.sidebar.button("☆ お気に入り登録", use_container_width=True, type="primary", key="sb_fav_toggle"):
        _favs_now[ticker] = selected_name
        save_favorites(_favs_now)
        st.rerun()

st.sidebar.divider()

# ── 銘柄を検索 ────────────────────────────────────────
st.sidebar.markdown("**🔍 銘柄を検索**")
_search_query = st.sidebar.text_input(
    "search", key="__search_query",
    placeholder="銘柄名・コードで検索",
    label_visibility="collapsed",
)

if _search_query.strip():
    _sq = _search_query.strip().upper()
    _candidates: list[tuple[str, str]] = []
    _seen: set[str] = set()
    # STOCK_DB を名称・コードで絞り込み
    for _tk, (_nm, _) in STOCK_DB.items():
        if _sq in _tk or _sq in _nm.upper():
            if _tk not in _seen:
                _candidates.append((_tk, _nm))
                _seen.add(_tk)
    # ユーザー登録済み銘柄も検索
    for _nm2, _tk2 in st.session_state.stocks.items():
        _d2 = _nm2.split("(")[0].strip()
        if _sq in _tk2.upper() or _sq in _d2.upper():
            if _tk2 not in _seen:
                _candidates.append((_tk2, _d2))
                _seen.add(_tk2)

    if _candidates:
        for _tk, _nm in _candidates[:6]:
            if st.sidebar.button(
                f"{_nm}　{_tk}", key=f"cand_{_tk}", use_container_width=True
            ):
                if _nm not in st.session_state.stocks:
                    st.session_state.stocks[_nm] = _tk
                st.session_state["__stock_select"] = _nm
                st.session_state["__clear_search"] = True
                st.rerun()
    else:
        # STOCK_DB にない場合は直接追加オプションを表示
        _add_tk = _sq if "." in _sq else _sq + ".T"
        st.sidebar.caption(f"候補なし — {_add_tk} を追加しますか？")
        if st.sidebar.button(f"+ {_add_tk} を追加", key="cand_direct_add", use_container_width=True):
            try:
                _i = yf.Ticker(_add_tk).info
                _add_nm = _i.get("longName") or _i.get("shortName") or _add_tk
            except Exception:
                _add_nm = _add_tk
            st.session_state.stocks[_add_nm] = _add_tk
            st.session_state["__stock_select"] = _add_nm
            st.session_state["__clear_search"] = True
            st.rerun()

# ── お気に入りリスト ──────────────────────────────────
_favs_list = load_favorites()
if _favs_list:
    st.sidebar.divider()
    st.sidebar.markdown("**⭐ お気に入り**")
    for _fav_tk, _fav_nm in _favs_list.items():
        _btn_lbl = f"{'▶ ' if _fav_tk == ticker else ''}{_fav_nm}"
        if st.sidebar.button(_btn_lbl, key=f"fav_{_fav_tk}", use_container_width=True):
            if _fav_nm not in st.session_state.stocks:
                st.session_state.stocks[_fav_nm] = _fav_tk
            st.session_state["__stock_select"] = _fav_nm
            st.rerun()

# ── 期間ボタン ─────────────────────────────────────────
period_cols = st.columns(len(PERIODS))
for i, lbl in enumerate(PERIODS):
    if period_cols[i].button(
        lbl, use_container_width=True,
        type="primary" if st.session_state.period_label == lbl else "secondary",
        key=f"p_{lbl}",
    ):
        st.session_state.period_label = lbl

is_yesterday = st.session_state.period_label == "昨日"

if not is_yesterday:
    interval_cols = st.columns(len(INTERVALS))
    for i, lbl in enumerate(INTERVALS):
        if interval_cols[i].button(
            lbl, use_container_width=True,
            type="primary" if st.session_state.interval_label == lbl else "secondary",
            key=f"i_{lbl}",
        ):
            st.session_state.interval_label = lbl

# ── データ取得（カスタムローディング画面）─────────────
_load_slot = st.empty()
_load_slot.markdown(f"""
<div class="loading-screen">
  <div class="loading-ring"></div>
  <div class="loading-ticker">{ticker}</div>
  <div class="loading-label">チャートデータ取得中</div>
</div>
""", unsafe_allow_html=True)

if is_yesterday:
    ydate = date.today() - timedelta(days=1)
    while ydate.weekday() >= 5:
        ydate -= timedelta(days=1)
    df = yf.download(
        ticker, start=ydate, end=ydate + timedelta(days=1),
        interval="15m", auto_adjust=True, progress=False,
    )
    title_str = f"{selected_name}  —  昨日 ({ydate.strftime('%Y/%m/%d')})  15分足"
else:
    period   = PERIODS[st.session_state.period_label]
    interval = INTERVALS[st.session_state.interval_label]
    df = yf.download(ticker, period=period, interval=interval,
                     auto_adjust=True, progress=False)
    title_str = f"{selected_name}  —  {st.session_state.period_label}  {st.session_state.interval_label}"

_load_slot.empty()

if df.empty:
    st.error(f"「{ticker}」のデータを取得できませんでした。")
    st.stop()

if hasattr(df.columns, "droplevel"):
    try:
        df.columns = df.columns.droplevel(1)
    except (IndexError, ValueError):
        pass

# ── テクニカル指標 ─────────────────────────────────────
df["MA5"]  = df["Close"].rolling(5).mean()
df["MA20"] = df["Close"].rolling(20).mean()
df["MA60"] = df["Close"].rolling(60).mean()
ema12        = df["Close"].ewm(span=12, adjust=False).mean()
ema26        = df["Close"].ewm(span=26, adjust=False).mean()
df["MACD"]   = ema12 - ema26
df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
df["Hist"]   = df["MACD"] - df["Signal"]

# ── 価格ヘッダー ───────────────────────────────────────
latest     = float(df["Close"].iloc[-1])
prev_close = float(df["Close"].iloc[-2]) if len(df) > 1 else latest
first      = float(df["Close"].iloc[0])
change     = latest - prev_close
pct        = change / prev_close * 100
period_pct = (latest - first) / first * 100

is_fav        = ticker in load_favorites()
gain_cls      = "gain" if pct >= 0 else "loss"
period_cls    = "gain" if period_pct >= 0 else "loss"
chg_arrow     = "▲" if pct >= 0 else "▼"
prd_arrow     = "▲" if period_pct >= 0 else "▼"
period_lbl    = "昨日 15分足" if is_yesterday else f"{st.session_state.period_label}　{st.session_state.interval_label}"
display_name  = selected_name.split("(")[0].strip()
fav_html      = "<span class='ph-fav'>★ </span>" if is_fav else ""

st.markdown(f"""
<div class="price-header">
  <div class="ph-identity">
    <div class="ph-ticker">{fav_html}{ticker}</div>
    <div class="ph-name">{display_name}</div>
  </div>
  <div class="ph-price-block">
    <div class="ph-price">¥{latest:,.0f}</div>
    <div class="ph-change {gain_cls}">{chg_arrow} ¥{abs(change):,.0f}　({pct:+.2f}%)</div>
  </div>
  <div class="ph-stats">
    <div class="ph-stat">
      <div class="ph-stat-label">期間騰落率</div>
      <div class="ph-stat-value {period_cls}">{prd_arrow} {abs(period_pct):.2f}%</div>
    </div>
    <div class="ph-stat">
      <div class="ph-stat-label">期間高値</div>
      <div class="ph-stat-value">¥{float(df['High'].max()):,.0f}</div>
    </div>
    <div class="ph-stat">
      <div class="ph-stat-label">期間安値</div>
      <div class="ph-stat-value">¥{float(df['Low'].min()):,.0f}</div>
    </div>
  </div>
  <div class="ph-period-badge"><span class="ph-badge">{period_lbl}</span></div>
</div>
""", unsafe_allow_html=True)

# ── X軸ラベルを文字列に変換（非営業日ギャップを除去）──────
if is_yesterday:
    xs = [d.strftime("%H:%M") for d in df.index]
    # 正時のみ tick 表示
    tick_vals  = [lbl for lbl in xs if lbl.endswith(":00")]
    tick_text  = tick_vals
    tick_angle = 0
else:
    xs = [d.strftime("%Y/%m/%d") for d in df.index]
    if st.session_state.interval_label == "日足":
        tick_vals  = xs[::2]      # 1日おき
        tick_text  = xs[::2]
    else:
        tick_vals  = xs           # 週足・月足は全件（各期間の始まり）
        tick_text  = xs
    tick_angle = -45

tick_update = dict(
    type="category",             # カテゴリ軸 → 非営業日を自動除去
    tickvals=tick_vals,
    ticktext=tick_text,
    tickangle=tick_angle,
)

# ── サブプロット ────────────────────────────────────────
fig = make_subplots(
    rows=3, cols=1, shared_xaxes=True,
    vertical_spacing=0.02,
    row_heights=[0.58, 0.18, 0.24],
)

fig.add_trace(go.Candlestick(
    x=xs, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
    increasing_line_color="#E5484D", decreasing_line_color="#4B8EFF",
    name="株価", showlegend=False,
), row=1, col=1)

for col_name, color, label in [("MA5","#C9A55A","5日MA"),("MA20","#38BDF8","20日MA"),("MA60","#A78BFA","60日MA")]:
    fig.add_trace(go.Scatter(
        x=xs, y=df[col_name], name=label,
        line=dict(color=color, width=1.2),
        hovertemplate=f"{label}: %{{y:,.1f}}円<extra></extra>",
    ), row=1, col=1)

vol_colors = ["#E5484D" if float(c) >= float(o) else "#4B8EFF" for c, o in zip(df["Close"], df["Open"])]
fig.add_trace(go.Bar(x=xs, y=df["Volume"], marker_color=vol_colors, name="出来高", showlegend=False), row=2, col=1)

fig.add_trace(go.Scatter(x=xs, y=df["MACD"],   name="MACD",   line=dict(color="#38BDF8", width=1.2),
    hovertemplate="MACD: %{y:.2f}<extra></extra>"), row=3, col=1)
fig.add_trace(go.Scatter(x=xs, y=df["Signal"], name="Signal", line=dict(color="#C9A55A", width=1.2),
    hovertemplate="Signal: %{y:.2f}<extra></extra>"), row=3, col=1)

hist_colors = ["#E5484D" if v >= 0 else "#4B8EFF" for v in df["Hist"].fillna(0)]
fig.add_trace(go.Bar(x=xs, y=df["Hist"], marker_color=hist_colors, name="Histogram", showlegend=False), row=3, col=1)

_axis = dict(gridcolor="#1F2937", zerolinecolor="#2C3854", tickfont=dict(color="#8B9AB5", size=11))
fig.update_layout(
    height=820, margin=dict(l=10, r=10, t=10, b=100),
    legend=dict(orientation="h", yanchor="top", y=-0.07, xanchor="center", x=0.5,
                font=dict(color="#8B9AB5", size=11)),
    xaxis_rangeslider_visible=False, hovermode="x unified",
    paper_bgcolor="#161C26", plot_bgcolor="#161C26",
    font=dict(color="#8B9AB5"),
    hoverlabel=dict(bgcolor="#1F2937", bordercolor="#2C3854",
                    font=dict(color="#D4D8E8", family="JetBrains Mono, monospace", size=12)),
)
fig.update_yaxes(title_text="株価 (円)", title_font=dict(size=11), row=1, col=1, **_axis)
fig.update_yaxes(title_text="出来高",    title_font=dict(size=11), row=2, col=1, **_axis)
fig.update_yaxes(title_text="MACD",      title_font=dict(size=11), row=3, col=1, **_axis)
fig.update_xaxes(**tick_update, **{k: v for k, v in _axis.items() if k != "zerolinecolor"})

st.plotly_chart(fig, use_container_width=True)
st.caption("データソース: Yahoo Finance (yfinance)　|　MACD(12,26,9)　|　移動平均: 単純移動平均（SMA）")

# ── ファンダメンタルズ ──────────────────────────────────
st.divider()

_fund_slot = st.empty()
_fund_slot.markdown("""
<div style="padding:2rem 0;display:flex;align-items:center;gap:14px;">
  <div class="loading-ring" style="width:28px;height:28px;"></div>
  <span style="font-family:var(--mono);font-size:11px;color:var(--muted);letter-spacing:0.2em;">
    FINANCIALS LOADING...
  </span>
</div>
""", unsafe_allow_html=True)
fd = get_fundamentals(ticker)
_fund_slot.empty()

info = fd["info"]

def _mk_row(label, cur_val, prev_val, cur_raw=None, prev_raw=None):
    c, p = _safe(cur_raw), _safe(prev_raw)
    if c is not None and p is not None and float(p) != 0:
        rate = (float(c) - float(p)) / abs(float(p)) * 100
        arrow = "▲" if rate >= 0 else "▼"
        cls   = "l-gain" if rate >= 0 else "l-loss"
        rate_td = f'<span class="{cls}">{arrow} {abs(rate):.1f}%</span>'
    else:
        rate_td = '<span class="l-na">—</span>'
    prev_td = prev_val if prev_val else '<span class="l-na">—</span>'
    return (f"<tr><td class='l-ind'>{label}</td>"
            f"<td>{cur_val}</td><td>{prev_td}</td><td>{rate_td}</td></tr>")

rows_html = "".join([
    _mk_row("時価総額",     fmt_oku(info.get("marketCap")),           fmt_oku(fd.get("mktcap_prev")),    info.get("marketCap"),   fd.get("mktcap_prev")),
    _mk_row("PER（実績）",  fmt_x(info.get("trailingPE")),            None),
    _mk_row("PBR",          fmt_x(info.get("priceToBook")),           fmt_x(fd.get("pbr_prev")),         info.get("priceToBook"), fd.get("pbr_prev")),
    _mk_row("EPS",          fmt_yen(info.get("trailingEps")),         fmt_yen(fd.get("eps_prev")),       info.get("trailingEps"), fd.get("eps_prev")),
    _mk_row("売上高",       fmt_oku(fd.get("rev_cur") or info.get("totalRevenue")), fmt_oku(fd.get("rev_prev")), fd.get("rev_cur"), fd.get("rev_prev")),
    _mk_row("営業利益",     fmt_oku(fd.get("op_cur")),                fmt_oku(fd.get("op_prev")),        fd.get("op_cur"),        fd.get("op_prev")),
    _mk_row("配当利回り",   fmt_pct(info.get("dividendYield")),       None),
    _mk_row("自己資本比率", fmt_pct(fd.get("eq_ratio_cur"), already_pct=True), fmt_pct(fd.get("eq_ratio_prev"), already_pct=True), fd.get("eq_ratio_cur"), fd.get("eq_ratio_prev")),
])

st.markdown(f"""
<div class="section-header">ファンダメンタルズ</div>
<div class="ledger-wrap">
  <table class="ledger-table">
    <thead><tr>
      <th class="l-ind">指標</th>
      <th>当期</th><th>前年同期</th><th>前年比</th>
    </tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
""", unsafe_allow_html=True)

# ── 関連銘柄 ───────────────────────────────────────────
st.divider()

related = get_related(ticker, n=3)

cells = ""
for rel_tk, rel_name in related:
    price, chg_pct = get_quick_price(rel_tk)
    price_str = f"¥{price:,.0f}" if price else "N/A"
    chg_str   = f"{chg_pct:+.2f}%" if chg_pct is not None else "—"
    chg_cls   = "gain" if chg_pct and chg_pct >= 0 else "loss"
    cells += (f"<div class='rel-cell'>"
              f"<div class='rel-tk'>{rel_tk}</div>"
              f"<div class='rel-name'>{rel_name}</div>"
              f"<div class='rel-price'>{price_str}</div>"
              f"<div class='rel-chg {chg_cls}'>{chg_str}</div>"
              f"</div>")

st.markdown(f"""
<div class="section-header">関連銘柄</div>
<div class="rel-strip">{cells}</div>
""", unsafe_allow_html=True)

st.write("")
rel_cols = st.columns(3)
for i, (rel_tk, rel_name) in enumerate(related):
    if rel_cols[i].button("このチャートを表示", key=f"rel_{rel_tk}", use_container_width=True):
        if rel_name not in st.session_state.stocks:
            st.session_state.stocks[rel_name] = rel_tk
        st.session_state["__stock_select"] = rel_name
        st.rerun()
