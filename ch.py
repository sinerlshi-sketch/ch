import streamlit as st
import pandas as pd
import os
import base64

# --- 1. 系統初始化與數據載入 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "products.xlsx")

st.set_page_config(page_title="仁友皮膚科：全方位連動營養系統", layout="wide", page_icon="🏥")

@st.cache_data
def load_data():
    if not os.path.exists(FILE_PATH):
        st.error("❌ 找不到 products.xlsx，請確認檔案位置。")
        return None
    df = pd.read_excel(FILE_PATH)
    df.columns = [str(c).strip() for c in df.columns]
    df['單價 (定價)'] = pd.to_numeric(df['單價 (定價)'], errors='coerce').fillna(0)
    return df

df_master = load_data()

# --- 2. 全局狀態同步引擎 (核心) ---
if df_master is not None:
    if 'master_cart' not in st.session_state:
        st.session_state.master_cart = {row['產品名稱']: 0 for _, row in df_master.iterrows()}
    if 'ranked' not in st.session_state:
        st.session_state.ranked = []

# 同步函數：確保修改一處，全域變更
def sync_qty(name, key_prefix):
    key = f"{key_prefix}_{name}"
    if key in st.session_state:
        st.session_state.master_cart[name] = st.session_state[key]

def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f: return base64.b64encode(f.read()).decode('utf-8')
    return ""

# --- 3. 視覺風格 (仁友胡桃木色) ---
st.markdown("""<style>
    .stApp { background-color: #F8F4F0; }
    h1, h2, h3, h4 { color: #4A2C2A; font-family: 'Microsoft JhengHei'; }
    .stButton>button { width: 100%; border-radius: 5px; background-color: #7D4437; color: white; padding: 10px; font-weight: bold; }
    .selected-box { padding: 15px; border-radius: 10px; background-color: #EADED7; border-left: 10px solid #7D4437; margin-bottom: 25px; }
    .price-label { color: #A65D4F; font-size: 18px; font-weight: bold; }
    .discount-red { color: #D9534F; font-weight: bold; font-size: 20px; }
    .sidebar-cart { background: white; padding: 20px; border-radius: 10px; border: 1px solid #7D4437; box-shadow: 2px 2px 10px rgba(0,0,0,0.1); }
</style>""", unsafe_allow_html=True)

# --- 4. 數據定義 (絕不偷懶) ---
CATEGORIES = {
    "✨ 皮膚健康": ["青春痘/痤瘡", "異位性皮膚炎", "乾癬/類乾癬", "皮膚乾燥", "術後傷口", "皮膚暗沉", "掉髮/髮質稀疏", "慢性皮膚炎", "皮膚老化", "黑斑/色素沉著"],
    "🥩 三高管理": ["胰島素阻抗", "空腹血糖偏高", "嗜甜", "三酸甘油酯", "膽固醇管理", "血管硬化", "血壓管理", "腹部肥胖", "體脂率偏高", "代謝緩慢"],
    "🧪 肝排毒/腸道": ["脂肪肝", "肝臟解毒不佳", "便秘", "腸胃脹氣", "消化不良", "胃食道逆流", "餐後易睏", "水腫", "食物過敏/敏感", "腸漏症"],
    "🧠 神經/壓力": ["入睡困難", "淺眠易醒", "自律神經失調", "腦霧", "焦慮不安", "緊繃性頭痛", "偏頭痛", "壓力性心悸", "注意力不集中", "慢性疲勞"],
    "🛡️ 免疫/循環": ["容易感冒", "免疫低下", "關節僵硬/痛", "全身慢性發炎", "視力模糊", "更年期不適", "聽力下降", "耳鳴", "口腔黏膜修復", "循環不佳"]
}

ALL_INGREDIENTS = [
    "請選擇...", "核心礦物質：鉻 (Chromium)", "核心礦物質：鋅 (Zinc)", "核心礦物質：鎂 (Magnesium)", 
    "核心礦物質：硒 (Selenium)", "核心礦物質：碘 (Iodine)", "核心礦物質：鐵 (Iron)", 
    "活性維生素：活性 B12", "活性維生素：維他命 B3 (Niacin)", "活性維生素：維生素 C", 
    "功能性脂質：促解質 (SPMs)", "功能性脂質：18-HEPE", "功能性脂質：魚油 (EPA/DHA)", "功能性脂質：GLA",
    "植物營養素：蘿蔔硫素", "植物營養素：綠茶萃取 (EGCG)", "植物營養素：槲皮素", "胺基酸與代謝：L-麩醯胺酸",
    "胺基酸與代謝：輔酶 Q10", "消化與菌相：益生菌", "草本與修復：黑大黃萃取", "神經支持：肌醇"
]

# --- 5. 主程式架構 ---
def main():
    if df_master is None: return

    # --- 左側：實時購物車與連動結帳 ---
    st.sidebar.header("🛒 仁友即時報價單")
    cart_items = {name: qty for name, qty in st.session_state.master_cart.items() if qty > 0}
    
    if cart_items:
        st.sidebar.markdown("<div class='sidebar-cart'>", unsafe_allow_html=True)
        raw_sum = 0; total_qty = 0
        for name, qty in cart_items.items():
            row = df_master[df_master['產品名稱'] == name].iloc[0]
            st.sidebar.write(f"**{name}**")
            st.sidebar.caption(f"數量: {qty} | 小計: {int(row['單價 (定價)'] * qty):,}")
            raw_sum += row['單價 (定價)'] * qty; total_qty += qty
        
        rate = 0.9 if total_qty >= 3 else (0.95 if total_qty == 2 else 1.0)
        final_sum = raw_sum * rate; discount = raw_sum - final_sum

        st.sidebar.divider()
        st.sidebar.write(f"定價總計：NT$ {int(raw_sum):,}")
        if discount > 0:
            st.sidebar.markdown(f"<span class='discount-red'>優惠折抵：- NT$ {int(discount):,}</span>", unsafe_allow_html=True)
            st.sidebar.caption(f"方案：{'滿三瓶9折' if rate==0.9 else '滿二瓶95折'}")
        
        st.sidebar.markdown(f"### **應付總額：NT$ {int(final_sum):,}**")
        
        if st.sidebar.button("🗑️ 全部清空"):
            st.session_state.master_cart = {k: 0 for k in st.session_state.master_cart}
            st.session_state.ranked = []; st.rerun()

        # 生成 HTML 列印模板
        html_code = f"""<html><head><style>body{{font-family:'Microsoft JhengHei';padding:20px;}}table{{width:100%;border-collapse:collapse;}}.tag{{background:#7D4437;color:white;padding:8px;font-size:14pt;}}.page-break{{page-break-before:always;}}img{{width:100%;max-width:800px;max-height:65vh;object-fit:contain;}}</style></head><body><h1 style='text-align:center;'>仁友皮膚科診所：精準營養建議單</h1><table border='1'><tr><th>產品規格</th><th>數量</th><th>單價</th><th>用法建議</th></tr>"""
        for name, qty in cart_items.items():
            row = df_master[df_master['產品名稱'] == name].iloc[0]
            html_code += f"<tr><td>{name}<br><small>{row['規格/顆粒數']}</small></td><td align='center'>{qty}</td><td align='right'>{int(row['單價 (定價)']):,}</td><td>{row['建議用法']}</td></tr>"
        html_code += f"<tr><td colspan='2' align='right'>定價總計</td><td colspan='2'>NT$ {int(raw_sum):,}</td></tr>"
        if discount > 0: html_code += f"<tr style='color:#D9534F;'><td colspan='2' align='right'>特惠折抵 ({int((1-rate)*100)}折)</td><td colspan='2'>- NT$ {int(discount):,}</td></tr>"
        html_code += f"<tr style='background:#FDF9F6;'><td colspan='2' align='right'><h3>應付總額</h3></td><td colspan='2'><h3>NT$ {int(final_sum):,}</h3></td></tr></table>"
        for name, qty in cart_items.items():
            row = df_master[df_master['產品名稱'] == name].iloc[0]
            b64 = get_image_base64(os.path.join(BASE_DIR, f"product_images/{row['代碼']}.jpg"))
            if b64: html_code += f"<div class='page-break'><div class='tag'>{name} 衛教說明</div><p><b>臨床建議：</b>{row['建議用法']}</p><div style='text-align:center;'><img src='data:image/jpeg;base64,{b64}'></div></div>"
        html_code += "</body></html>"

        st.sidebar.divider()
        if st.sidebar.button("🚀 開啟高清列印預覽"):
            escaped = html_code.replace('`', '\\`').replace('$', '\\$')
            st.components.v1.html(f"<script>var w=window.open(); w.document.write(`{escaped}`); w.document.close();</script>", height=0)
        st.sidebar.download_button("💾 下載建議單 (手機)", html_code, "RenYou_Advice.html", "text/html")
        st.sidebar.markdown("</div>", unsafe_allow_html=True)
    else:
        st.sidebar.info("🛒 購物車為空")

    # --- 右側：連動工作區 ---
    tab1, tab2, tab3 = st.tabs(["🏥 臨床症狀導購", "🔍 成分地毯檢索", "📋 全目錄快速下單盤"])

    # --- TAB 1: 症狀導購 (除錯連動版) ---
    with tab1:
        st.subheader("📋 第一步：點選臨床主訴")
        if st.session_state.ranked:
            st.markdown(f'<div class="selected-box"><b>🔴 當前治療優先路徑：</b><br>' + 
                        ' → '.join([f'<span class="rank-badge">{idx+1}</span>{s}' for idx, s in enumerate(st.session_state.ranked)]) + '</div>', unsafe_allow_html=True)
        c_tabs = st.tabs(list(CATEGORIES.keys()))
        for i, (cat, syms) in enumerate(CATEGORIES.items()):
            with c_tabs[i]:
                cols = st.columns(4)
                for j, s in enumerate(syms):
                    with cols[j % 4]:
                        if st.button(s, key=f"btn1_{s}", disabled=(s in st.session_state.ranked)):
                            st.session_state.ranked.append(s); st.rerun()

        if st.session_state.ranked:
            # --- 關鍵修復：先收集所有推薦品項並去重 ---
            recommendations = {} # {產品名稱: [症狀1, 症狀2]}
            for sym in st.session_state.ranked:
                matches = df_master[df_master['症狀標籤'].str.contains(sym, na=False)]
                for _, row in matches.iterrows():
                    p_name = row['產品名稱']
                    if p_name not in recommendations:
                        recommendations[p_name] = [sym]
                    else:
                        recommendations[p_name].append(sym)
            
            # --- 渲染合併後的產品卡片 ---
            for p_name, sym_list in recommendations.items():
                row = df_master[df_master['產品名稱'] == p_name].iloc[0]
                with st.expander(f"📦 {p_name} (針對: {', '.join(sym_list)})", expanded=True):
                    ca, cb = st.columns([3, 2])
                    with ca:
                        img_p = os.path.join(BASE_DIR, f"product_images/{row['代碼']}.jpg")
                        if os.path.exists(img_p): st.image(img_p, use_container_width=True)
                        st.write(f"💡 **效果：** {row['功能描述']}")
                    with cb:
                        st.markdown(f"<span class='price-label'>定價：NT$ {int(row['單價 (定價)']):,}</span>", unsafe_allow_html=True)
                        st.number_input("數量", 0, 10, value=st.session_state.master_cart[p_name], key=f"q1_{p_name}", on_change=sync_qty, args=(p_name, "q1"))

    # --- TAB 2: 成分檢索 ---
    with tab2:
        st.header("🔍 成分地毯式檢索")
        c1, c2 = st.columns(2)
        with c1: sel_ing = st.selectbox("🎯 快速選擇成分：", ALL_INGREDIENTS)
        with c2: man_ing = st.text_input("⌨️ 或輸入關鍵字 (如：B3、EGCG)：")
        q = man_ing if man_ing else (sel_ing.split("：")[-1].split(" (")[0].strip() if sel_ing != "請選擇..." else "")
        if q:
            res = df_master[df_master['成分明細'].str.contains(q, case=False, na=False) | df_master['產品名稱'].str.contains(q, case=False, na=False)]
            for _, r in res.iterrows():
                with st.container():
                    st.markdown(f"### **【{r['產品名稱']}】** ({r['代碼']})")
                    cx, cy = st.columns([3, 1])
                    with cx:
                        st.write(f"💰 **定價：** NT$ {int(r['單價 (定價)']):,} | **成分：** {r['成分明細']}")
                        if st.button(f"大圖 {r['代碼']}", key=f"src2_{r['代碼']}"):
                            st.image(os.path.join(BASE_DIR, f"product_images/{r['代碼']}.jpg"), use_container_width=True)
                    with cy:
                        st.number_input("數量", 0, 10, value=st.session_state.master_cart[r['產品名稱']], key=f"q2_{r['產品名稱']}", on_change=sync_qty, args=(r['產品名稱'], "q2"))
                st.divider()

    # --- TAB 3: 全目錄下單盤 ---
    with tab3:
        st.header("📋 仁友全目錄快速下單盤")
        h1, h2, h3, h4 = st.columns([1, 4, 2, 2])
        h1.write("**序號**"); h2.write("**名稱與效果**"); h3.write("**定價**"); h4.write("**數量**")
        st.divider()
        for _, r in df_master.iterrows():
            c1, c2, c3, c4 = st.columns([1, 4, 2, 2])
            c1.write(f"`{r['代碼']}`")
            c2.write(f"**{r['產品名稱']}**\n\n<small>{r['功能描述']}</small>", unsafe_allow_html=True)
            c3.write(f"NT$ {int(r['單價 (定價)']):,}")
            c4.number_input("加點", 0, 10, value=st.session_state.master_cart[r['產品名稱']], key=f"q3_{r['產品名稱']}", on_change=sync_qty, args=(r['產品名稱'], "q3"))

if __name__ == "__main__": main()
