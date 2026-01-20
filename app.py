import streamlit as st
import pandas as pd
import time

# ==========================================
# 1. データベース & 設定定義 (ナレッジベース)
# ==========================================

# PCデータ (URL付き)
pc_database = [
    {
        "name": "DELL Inspiron 14", 
        "price": 140000, "cpu": 18000, "design": 7, "storage": 512, "brand": 0.7, 
        "url": "https://www.dell.com/ja-jp/shop/scc/sc/laptops",
        "img": "💻", "desc": "高コスパ・バランス型"
    },
    {
        "name": "IIYAMA STYLE",    
        "price": 120000, "cpu": 22000, "design": 4, "storage": 1000, "brand": 0.6, 
        "url": "https://www.mouse-jp.co.jp/store/list/notebook/",
        "img": "⚙️", "desc": "国内BTO・高性能"
    },
    {
        "name": "大学生協 推奨PC",    
        "price": 220000, "cpu": 12000, "design": 5, "storage": 256, "brand": 1.0, 
        "url": "https://www.univ.coop/prev/pc/",
        "img": "🛡️", "desc": "4年保証・安心サポート"
    },
    {
        "name": "MacBook Air",   
        "price": 180000, "cpu": 20000, "design": 10, "storage": 512, "brand": 0.9, 
        "url": "https://www.apple.com/jp/macbook-air/",
        "img": "🍎", "desc": "ブランド・デザイン"
    },
]

# 学部ごとの推奨設定
dept_presets = {
    "情報・理工学部": {
        "desc": "プログラミング重視。性能と容量を優先します。",
        "weights": {"価格": 3, "性能": 5, "デザイン": 2, "容量": 5, "ブランド": 3}
    },
    "文系・教育学部": {
        "desc": "レポート作成重視。持ち運びやすさと価格を優先します。",
        "weights": {"価格": 5, "性能": 2, "デザイン": 5, "容量": 2, "ブランド": 3}
    },
    "芸術・デザイン学部": {
        "desc": "クリエイティブ重視。デザインと処理性能を優先します。",
        "weights": {"価格": 2, "性能": 5, "デザイン": 5, "容量": 4, "ブランド": 3}
    }
}

# ==========================================
# 2. 計算ロジック関数
# ==========================================
def calculate_score(pc, budget, weights):
    scores = {}
    
    # A. 価格 (予算オーバーは0点)
    if pc["price"] > budget: scores["価格"] = 0
    else:
        scores["価格"] = max(0, 10 * ((budget - pc["price"]) / budget * 2 + 0.2))
        if scores["価格"] > 10: scores["価格"] = 10

    # B. 性能 (25000点満点)
    scores["性能"] = min(10, (pc["cpu"] / 25000) * 10)
    # C. デザイン
    scores["デザイン"] = pc["design"]
    # D. 容量 (階段関数)
    if pc["storage"] >= 1000: scores["容量"] = 10
    elif pc["storage"] >= 512: scores["容量"] = 7
    elif pc["storage"] >= 256: scores["容量"] = 3
    else: scores["容量"] = 1
    # E. ブランド
    scores["ブランド"] = pc["brand"] * 10

    # 総合スコア
    total = (
        scores["価格"] * weights["価格"] +
        scores["性能"] * weights["性能"] +
        scores["デザイン"] * weights["デザイン"] +
        scores["容量"] * weights["容量"] +
        scores["ブランド"] * weights["ブランド"]
    ) 
    return round(total, 1), scores

# ==========================================
# 3. Streamlit UI構築
# ==========================================

# ページ設定
st.set_page_config(page_title="PC選定システム", layout="wide")

st.title("💻 関数マトリックス法による PC選定知的システム")
st.markdown("あなたの所属や好みに合わせて、論理的に最適なPCを提案します。")

# --- サイドバー (入力エリア) ---
st.sidebar.header("Step 1: 所属と予算")
selected_dept = st.sidebar.selectbox("所属学部を選択", list(dept_presets.keys()))
budget = st.sidebar.number_input("予算上限 (円)", value=200000, step=10000)

# 学部設定のロード
current_preset = dept_presets[selected_dept]
st.sidebar.info(f"💡 **{selected_dept}向け設定**\n\n{current_preset['desc']}")

st.sidebar.markdown("---")
st.sidebar.header("Step 2: こだわり調整 (重み)")
st.sidebar.caption("学部推奨値がセットされていますが、自由に変更可能です。")

# 重みスライダーの生成
user_weights = {}
for key, val in current_preset['weights'].items():
    user_weights[key] = st.sidebar.slider(f"{key}の重要度", 1, 5, val)

# --- メインエリア (結果表示) ---
if st.button("🔍 最適なPCを診断する", type="primary"):
    
    # プログレスバーの演出
    with st.spinner('スペックデータベースと照合中...'):
        time.sleep(1) # 計算している感を出す
        
        # 計算実行
        results = []
        for pc in pc_database:
            total_score, breakdown = calculate_score(pc, budget, user_weights)
            results.append({
                "name": pc["name"],
                "total": total_score,
                "breakdown": breakdown,
                "price": pc["price"],
                "url": pc["url"],
                "img": pc["img"],
                "desc": pc["desc"]
            })
        
        # ソート (点数高い順)
        results.sort(key=lambda x: x["total"], reverse=True)
        winner = results[0]

    # === 結果発表 ===
    st.markdown("---")
    st.subheader("🏆 診断結果: あなたへの推奨モデル")

    # 1位の表示カラム
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.success(f"**第1位: {winner['img']} {winner['name']}**")
        st.markdown(f"### 総合スコア: **{winner['total']}** 点")
        st.write(f"特徴: {winner['desc']}")
        
        # 予算判定メッセージ
        if winner['price'] > budget:
            st.error(f"注意: 予算を {winner['price'] - budget:,}円 オーバーしています")
        else:
            st.info(f"予算内で購入可能です (価格: ¥{winner['price']:,})")

        # 購入ボタン
        st.link_button(f"👉 {winner['name']} の公式ページを見る", winner['url'])

    with col2:
        # レーダーチャート風に各項目スコアを表示 (バーチャートで代用)
        st.write("📊 **スコア内訳**")
        score_df = pd.DataFrame(
            list(winner['breakdown'].items()),
            columns=["項目", "点数 (10点満点)"]
        )
        st.bar_chart(score_df.set_index("項目"), color="#4CAF50")

    # === 比較ランキング (2位以下) ===
    st.markdown("---")
    with st.expander("詳細ランキングと分析データを見る"):
        st.write("候補全機種のスコア比較:")
        
        # データフレーム用のデータ作成
        df_data = []
        for res in results:
            row = {"機種名": res["name"], "総合点": res["total"], "価格": f"¥{res['price']:,}"}
            # 内訳も追加
            for k, v in res['breakdown'].items():
                row[k] = v
            df_data.append(row)
            
        st.dataframe(pd.DataFrame(df_data))
        
        # アドバイス
        st.caption("※点数は、あなたの設定した重みに基づき算出されています。")

else:
    st.info("👈 左のサイドバーから条件を設定し、「診断する」ボタンを押してください。")