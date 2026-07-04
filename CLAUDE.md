# 日本株ダッシュボード — CLAUDE.md

## プロジェクト概要

Python Streamlit + yfinance + Plotly で構築した日本株分析ダッシュボード。
シングルファイル構成（`app.py`）で、銘柄管理・チャート表示・ファンダメンタルズ表示・関連銘柄を提供する。

## 起動方法

```bash
cd /Users/horitakahiro/Desktop/my-stock-lab
streamlit run app.py
```

デフォルトは http://localhost:8501

## ファイル構成

```
my-stock-lab/
├── app.py              # メインアプリ（全機能をシングルファイルで実装）
├── favorites.json      # お気に入り銘柄の永続化ファイル（自動生成）
└── .streamlit/
    └── config.toml     # Streamlit テーマ設定
```

## 技術スタック

| ライブラリ | バージョン目安 | 用途 |
|-----------|-------------|------|
| streamlit | 1.58+ | UIフレームワーク |
| yfinance  | 最新 | 株価・財務データ取得 |
| plotly    | 最新 | チャート描画 |

## デザインシステム（ダークターミナル）

`st.html()` で CSS カスタムプロパティを注入（Streamlit 1.58 では `st.markdown` の `<style>` は DOMPurify で除去されるため `st.html()` を使用）。

```css
:root {
  --bg:      #0D1117;   /* ページ背景 */
  --surface: #161C26;   /* カード背景 */
  --surface2:#1F2937;   /* ホバー・入力背景 */
  --border:  #2C3854;   /* ボーダー */
  --amber:   #C9A55A;   /* アクセント（primary） */
  --gain:    #E5484D;   /* 上昇（赤） */
  --loss:    #4B8EFF;   /* 下落（青） */
  --text:    #D4D8E8;   /* 本文 */
  --muted:   #8B9AB5;   /* サブテキスト */
  --mono:    'JetBrains Mono', monospace;
}
```

`.streamlit/config.toml` にも同じテーマを設定済み。

## 主要機能

### 1. 銘柄管理（サイドバー）
- **追加**: 銘柄コード入力 → `STOCK_DB` に登録済みなら表示名を自動入力（`on_change` コールバック）。未登録の場合は追加ボタン押下時に yfinance で名前を取得
- **削除**: セレクトボックスで選択して削除
- **切り替え**: `st.selectbox(key="__stock_select")` で選択中銘柄を管理

### 2. お気に入り
- `favorites.json` に JSON 形式で永続化
- プライスヘッダー直下の「★ お気に入り解除 / ☆ お気に入り登録」ボタンでトグル
- サイドバーのお気に入りリストからワンクリックで銘柄切り替え
- お気に入り登録中の銘柄はヘッダーに `★` マークを表示

### 3. チャート（Plotly）
- 3段サブプロット: ローソク足（58%）/ 出来高（18%）/ MACD（24%）
- 期間: 昨日・1ヶ月・3ヶ月・6ヶ月・1年・2年・3年・年初来
- 足種: 日足・週足・月足（「昨日」選択時は 15分足固定）
- 移動平均: MA5（amber）/ MA20（sky）/ MA60（purple）
- MACD(12,26,9)、シグナル、ヒストグラム
- X軸はカテゴリ軸（文字列）で非営業日ギャップを除去
- 凡例はチャート下部（`y=-0.07`）に配置してツールバーと重ならないよう対処

### 4. ローディング画面
- `st.empty()` プレースホルダー + カスタム HTML（スピナーリング + ティッカー点滅）
- チャートデータ取得中・ファンダメンタルズ取得中の2箇所に実装

### 5. ファンダメンタルズ（レジャーテーブル形式）
8指標を「当期 / 前年同期 / 前年比」3列で表示:
- 時価総額、PER、PBR、EPS、売上高、営業利益、配当利回り、自己資本比率
- 前年データは `t.financials`（損益計算書）・`t.balance_sheet`（貸借対照表）から取得
- PBR・時価総額の前年値は `yf.download(period="370d")` の最古終値 × 発行済株式数で計算
- キャッシュ: `@st.cache_data(ttl=3600)`

### 6. 関連銘柄
- `STOCK_DB` のセクター情報を使い同セクターからランダム3銘柄を表示
- 「このチャートを表示」ボタンで関連銘柄に切り替え
- 価格キャッシュ: `@st.cache_data(ttl=300)`

## 重要な実装パターン

### `__pending_switch` パターン（銘柄切り替え）

Streamlit は「ウィジェット描画後に同じキーの session_state を書き換えると例外が発生する」制約がある。
関連銘柄・お気に入りボタンのクリック時は selectbox がすでに描画済みなので直接 `__stock_select` を書けない。

```python
# ボタンクリック時（selectbox 描画後）
st.session_state["__pending_switch"] = target_name  # ← 中間変数に退避
st.rerun()

# 次の run の最初（selectbox 描画前）
if "__pending_switch" in st.session_state:
    _pending = st.session_state["__pending_switch"]
    del st.session_state["__pending_switch"]       # ← pop() は使わず明示的に del
    if _pending in stock_keys:
        st.session_state["__stock_select"] = _pending
```

### CSS 注入

```python
# NG: st.markdown でスタイルタグを書く（Streamlit 1.58 では DOMPurify に除去される）
st.markdown("<style>...</style>", unsafe_allow_html=True)

# OK: st.html() を使う
st.html("<style>...</style>")
```

### フォームクリア（追加ボタン後）

フォームを使わず `st.text_input` を個別配置しているため、追加後のクリアは `__clear_add_form` フラグ経由で次の run の先頭で実施する。

```python
if st.session_state.get("__clear_add_form"):
    del st.session_state["__clear_add_form"]
    for _k in ["__new_ticker", "__new_name"]:
        if _k in st.session_state:
            del st.session_state[_k]
```

## STOCK_DB

セクター別に約40銘柄を定義。構造: `ticker → (表示名, セクター名)`

セクター一覧: `electronics`, `automotive`, `trading`, `banking`, `telecom`, `pharma`, `materials`, `retail`, `gaming`, `real_estate`

銘柄コード入力欄では STOCK_DB をリアルタイムで参照し表示名を自動補完（`on_change` コールバック）。

## データソース・キャッシュ

| データ | 関数 | TTL |
|--------|------|-----|
| チャート OHLCV | `yf.download()` 直接呼び出し | なし（毎回取得） |
| ファンダメンタルズ | `get_fundamentals()` | 3600秒 |
| 関連銘柄クイック価格 | `get_quick_price()` | 300秒 |

## 注意事項

- `yf.download()` は `auto_adjust=True`, `progress=False` で呼び出す
- MultiIndex カラムが返る場合は `df.columns.droplevel(1)` で解消
- `t.financials` のカラムは最新年度が `iloc[0]`、前年が `iloc[1]`（降順ソート）
- `st.session_state` の `.pop()` は不安定なため、`del` を使う
