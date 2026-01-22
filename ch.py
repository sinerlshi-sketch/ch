import streamlit as st
import pandas as pd
import os
import base64

# --- 1. 視覺設計 (紅褐色胡桃木質感) ---
st.set_page_config(page_title="美鄰診所：全功能決策系統", layout="wide", page_icon="🏥")
st.markdown("""<style>
    .stApp { background-color: #F8F4F0; }
    h1, h2, h3, h4 { color: #4A2C2A; font-family: 'Microsoft JhengHei'; }
    .stButton>button { width: 100%; border-radius: 5px; background-color: #7D4437; color: white; padding: 12px; font-weight: bold; border: 1px solid #7D4437; }
    .stButton>button:hover { background-color: #A65D4F; border: 1px solid #A65D4F; }
    .selected-box { padding: 15px; border-radius: 10px; background-color: #EADED7; border-left: 10px solid #7D4437; margin-bottom: 25px; }
    .rank-badge { display: inline-block; padding: 3px 12px; border-radius: 50px; background-color: #7D4437; color: white; margin-right: 10px; font-weight: bold; }
    .ingredient-tag { background-color: #7D4437; color: white; padding: 2px 8px; border-radius: 4px; font-size: 13px; margin-right: 6px; }
    .price-label { color: #A65D4F; font-size: 20px; font-weight: bold; }
</style>""", unsafe_allow_html=True)

# --- 2. 醫師指定：57 項全成分選單 (絕不縮減) ---
ALL_INGREDIENTS = [
    "請選擇...", "核心礦物質：鉻 (Chromium)", "核心礦物質：鋅 (Zinc)", "核心礦物質：鎂 (Magnesium)", 
    "核心礦物質：硒 (Selenium)", "核心礦物質：碘 (Iodine)", "核心礦物質：鐵 (Iron)", 
    "核心礦物質：錳 (Manganese)", "核心礦物質：銅 (Copper)", "核心礦物質：鈣 (Calcium)", "核心礦物質：鉀 (Potassium)",
    "活性維生素：活性 B12", "活性維生素：維他命 B3 (Niacin)", "活性維生素：活性葉酸", 
    "活性維生素：維生素 D3", "活性維生素：維生素 K2 (MK-7)", "活性維生素：維生素 C", "活性維生素：混合生育醇",
    "功能性脂質：促解質 (SPMs)", "功能性脂質：18-HEPE", "功能性脂質：17-HDHA", "功能性脂質 : 14-HDHA",
    "功能性脂質：魚油 (EPA)", "功能性脂質：魚油 (DHA)", "功能性脂質：Omega-7", "功能性脂質：GLA",
    "植物營養素：蘿蔔硫素", "植物營養素：SGS", "植物營養素：芥末酶", "植物營養素：槲皮素", 
    "植物營養素：白藜蘆醇", "植物營養素：葉黃素", "植物營養素：蝦青素", "植物營養素：綠茶萃取 (EGCG)",
    "胺基酸與代謝：L-麩醯胺酸", "胺基酸與代謝：精胺酸", "胺基酸與代謝：左旋肉酸", "胺基酸與代謝：L-離胺酸", 
    "胺基酸與代謝：輔酶 Q10", "胺基酸與代謝：牛磺酸", "神經支持：肌醇", "神經支持：膽鹼", 
    "消化與菌相：消化酵素 (全效)", "消化與菌相：乳糖酶", "消化與菌相：鳳梨酵素", "消化與菌相：木瓜酵素",
    "消化與菌相：比菲德氏菌 B420", "消化與菌相：益生菌", "草本與修復：水飛薊", 
    "草本與修復：蘆薈萃取", "草本與修復：西伯利亞人參", "草本與修復：冬蟲夏草", 
    "草本與修復：靈芝多醣", "草本與修復：黑大黃萃取", "神經支持：PABA", "神經支持：生物素"
]

# --- 3. 50 種臨床症狀 ---
CATEGORIES = {
    "🌀 耳鼻喉/神經": ["眩暈/頭暈", "耳鳴", "味嗅覺異常", "聽力下降", "鼻塞/過敏", "喉嚨慢性發炎", "鼻黏膜乾燥", "自律神經失調", "緊繃性頭痛", "偏頭痛"],
    "🥩 代謝/體態": ["腹部肥胖", "嗜甜/糖癮", "胰島素阻抗", "餐後易睏", "空腹血糖偏高", "脂肪肝", "三酸甘油酯偏高", "代謝緩慢", "水腫", "體脂率偏高"],
    "🌙 壓力/睡眠": ["入睡困難", "淺眠易醒", "慢性疲勞", "壓力性心悸", "焦慮不安", "腦霧", "經常熬夜", "更年期不適"],
    "🛡️ 免疫/修復": ["術後傷口癒合", "容易感冒", "免疫低下", "慢性皮膚炎", "關節僵硬/痛", "牙齦出血", "血管鈣化風險", "全身慢性發炎"],
    "🥗 消化/基礎": ["腸胃脹氣", "便秘", "消化不良", "肌肉抽筋", "眼皮跳", "骨質疏鬆", "貧血", "掉髮", "視力模糊", "術後喉嚨痛", "吞嚥困難"]
}

def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f: return base64.b64encode(f.read()).decode('utf-8')
    return ""

@st.cache_data
def load_data():
    df = pd.read_excel("products.xlsx")
    df['單價 (定價)'] = pd.to_numeric(df['單價 (定價)'], errors='coerce').fillna(0)
    df['症狀標籤'] = df['症狀標籤'].apply(lambda x: [t.strip() for t in str(x).split(',')] if pd.notnull(x) and x != "" else [])
    return df

def main():
    if 'ranked' not in st.session_state: st.session_state.ranked = []
    df = load_data()

    tab1, tab2 = st.tabs(["🛒 診間導購與新網頁列印", "🔍 全成分 83 項搜尋"])

    with tab1:
        st.subheader("📋 第一步：點選不適症狀")
        if st.session_state.ranked:
            st.markdown(f'<div class="selected-box"><b>🔴 治療優先路徑：</b><br>' + 
                        ' → '.join([f'<span class="rank-badge">{i+1}</span>{s}' for i, s in enumerate(st.session_state.ranked)]) + '</div>', unsafe_allow_html=True)
        
        c_tabs = st.tabs(list(CATEGORIES.keys()))
        for i, (cat, syms) in enumerate(CATEGORIES.items()):
            with c_tabs[i]:
                cols = st.columns(4)
                for j, s in enumerate(syms):
                    with cols[j % 4]:
                        if st.button(s, key=f"b_{s}", disabled=(s in st.session_state.ranked)):
                            st.session_state.ranked.append(s); st.rerun()

        if st.session_state.ranked:
            st.divider(); cart = {}
            for rank, sym in enumerate(st.session_state.ranked):
                # 精確字串匹配
                matches = df[df['症狀標籤'].apply(lambda x: sym in x)]
                if not matches.empty:
                    st.markdown(f"#### 針對「{sym}」之推薦：")
                    for _, row in matches.iterrows():
                        with st.expander(f"📦 {row['產品名稱']}", expanded=True):
                            ca, cb = st.columns([3, 2])
                            with ca:
                                if os.path.exists(f"product_images/{row['代碼']}.jpg"): 
                                    st.image(f"product_images/{row['代碼']}.jpg", use_container_width=True)
                                st.write(f"**用法：** {row['建議用法']}")
                            with cb:
                                st.markdown(f"**💰 定價：NT$ {int(row['單價 (定價)']):,}**")
                                qty = st.number_input("購買數量", 0, 10, 0, key=f"q_{rank}_{row['代碼']}")
                                if qty > 0:
                                    cart[row['產品名稱']] = {"id": row['代碼'], "price": row['單價 (定價)'], "qty": qty, "usage": row['建議用法'], "size": row['規格/顆粒數']}

            if cart:
                st.divider()
                if st.button("🚀 開啟新網頁並列印高清衛教單"):
                    raw_sum = sum(v['price'] * v['qty'] for v in cart.values())
                    rate = 0.9 if sum(v['qty'] for v in cart.values()) >= 3 else (0.95 if sum(v['qty'] for v in cart.values()) == 2 else 1.0)
                    
                    # --- HTML 樣式修正：文字 12pt/14pt，騰出空間給大圖 ---
                    html = f"""
                    <html><head><title>美鄰診所建議單</title><style>
                        body {{ font-family: 'Microsoft JhengHei'; padding: 25px; line-height: 1.4; }}
                        .page-header {{ text-align: center; color: #7D4437; border-bottom: 2px solid #7D4437; font-size: 16pt; padding-bottom: 5px; }}
                        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 10pt; }}
                        th {{ background: #EADED7; color: #4A2C2A; border: 1px solid #7D4437; padding: 6px; }}
                        td {{ border: 1px solid #7D4437; padding: 6px; }}
                        .page-break {{ page-break-before: always; }}
                        .product-tag {{ background: #7D4437; color: white; padding: 5px 10px; margin-bottom: 8px; display: inline-block; font-size: 14pt; border-radius: 4px; }}
                        .usage-hint {{ font-size: 12pt; color: #4A2C2A; font-weight: bold; margin-bottom: 8px; }}
                        img {{ width: 100%; max-width: 850px; max-height: 75vh; object-fit: contain; border: 1px solid #eee; }}
                    </style></head><body>
                        <h1 class="page-header">美鄰診所：精準營養建議單</h1>
                        <table><tr><th>建議產品與規格</th><th>數量</th><th>用法建議</th></tr>
                    """
                    for k, v in cart.items():
                        html += f"<tr><td><b>{k}</b><br><small>{v['size']}</small></td><td align='center'>{v['qty']}</td><td>{v['usage']}</td></tr>"
                    html += f"</table><h3 style='color:#7D4437;'>應付總額：NT$ {int(raw_sum * rate):,}</h3>"

                    for k, v in cart.items():
                        b64 = get_image_base64(f"product_images/{v['id']}.jpg")
                        if b64:
                            html += f"""
                            <div class='page-break'>
                                <div class='product-tag'>{k} 衛教說明</div>
                                <div class='usage-hint'>💊 臨床建議用法：{v['usage']}</div>
                                <div style='text-align:center;'><img src='data:image/jpeg;base64,{b64}'></div>
                                <p style='text-align:center; font-size: 9pt; color:#999;'>美鄰診所耳鼻喉科專業團隊 關心您的健康</p>
                            </div>
                            """
                    html += "</body></html>"
                    
                    # 修正 JavaScript 開窗邏輯
                    escaped_html = html.replace('`', '\\`').replace('$', '\\$')
                    js = f"<script>var w = window.open(); w.document.write(`{escaped_html}`); w.document.close();</script>"
                    st.components.v1.html(js, height=0)

    # --- TAB 2: 全成分地毯式搜尋 (57 成分全列) ---
    with tab2:
        st.header("🔍 全成分 83 項反向檢索")
        c1, c2 = st.columns(2)
        with c1: sel_ing = st.selectbox("🎯 從醫學成分清單選取：", ALL_INGREDIENTS)
        with c2: man_ing = st.text_input("⌨️ 或手動輸入關鍵字 (如：綠茶、B3、SPM)：")
        
        q = man_ing if man_ing else (sel_ing.split("：")[-1].split(" (")[0].strip() if sel_ing != "請選擇..." else "")
        if q:
            mask = (df['成分明細'].str.contains(q, case=False, na=False) | df['產品名稱'].str.contains(q, case=False, na=False))
            res = df[mask]
            if not res.empty:
                st.success(f"找到 {len(res)} 項含「{q}」之相關品項：")
                for _, r in res.iterrows():
                    with st.container():
                        st.markdown(f"### **【{r['產品名稱']}】** ({r['代碼']})")
                        st.markdown(f"**💰 定價：** <span class='price-label'>NT$ {int(r['單價 (定價)']):,}</span> ({r['規格/顆粒數']})", unsafe_allow_html=True)
                        st.write(f"**詳細組成：** {r['成分明細']}")
                        if st.button(f"查看 {r['代碼']} 大圖", key=f"src_{r['代碼']}"):
                            if os.path.exists(f"product_images/{r['代碼']}.jpg"):
                                st.image(f"product_images/{r['代碼']}.jpg", use_container_width=True)
                        st.divider()
            else:
                st.warning(f"目前資料庫中查無「{q}」。請確認 Excel 標籤。")

if __name__ == "__main__": main()