"""Mobile Price Prediction – Streamlit app.   Run:  streamlit run streamlit_app.py"""
import plotly.graph_objects as go
import streamlit as st

import core
from core import BRANDS, inr

st.set_page_config(page_title="Mobile Price Prediction", page_icon="📱", layout="wide")

CSS = """
<style>
.stApp{background:radial-gradient(900px 500px at 0% 0%,#2a1a8c55,transparent 60%),radial-gradient(900px 600px at 100% 100%,#6d28d955,transparent 60%),#070b2a}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0f1446,#080a28);border-right:1px solid #7882ff44}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.2rem;max-width:1500px}
.mpp-title{font-size:clamp(34px,4.4vw,54px)!important;font-weight:900;font-style:italic;letter-spacing:-1px;line-height:1.05;margin:0}
.g1{background:linear-gradient(90deg,#8ea2ff,#a78bfa);-webkit-background-clip:text;color:transparent}
.g2{background:linear-gradient(90deg,#c084fc,#ec4899);-webkit-background-clip:text;color:transparent}
.subt{color:#dfe3ff;font-weight:600;font-size:17px;margin:4px 0 14px}
.tag{font:italic 700 24px/1.15 'Brush Script MT','Segoe Script',cursive;text-align:right;color:#e6e8ff}
.stat{display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:16px;border:1px solid}
.stat .ico{width:54px;height:54px;border-radius:14px;display:grid;place-items:center;font-size:28px;flex:0 0 54px}
.stat small{display:block;color:#dfe3ff;font-weight:600;font-size:14px}.stat b{font-size:30px;font-weight:800;line-height:1.15}
.s-blue{border-color:#3b82f6;background:linear-gradient(135deg,#1e40af55,#0b1a5a88)}.s-blue .ico{background:#2563eb}.s-blue b{color:#7dd3fc}
.s-green{border-color:#22c55e;background:linear-gradient(135deg,#16653455,#06241a88)}.s-green .ico{background:#15803d}.s-green b{color:#4ade80}
.s-orange{border-color:#f59e0b;background:linear-gradient(135deg,#92400e55,#2a160888)}.s-orange .ico{background:#d97706}.s-orange b{color:#fbbf24}
.s-pink{border-color:#ec4899;background:linear-gradient(135deg,#83184355,#2a081a88)}.s-pink .ico{background:#be185d}.s-pink b{color:#f472b6}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div > div > .cardmark){background:rgba(20,26,78,.72);border-radius:18px}
.h3{font-size:18px;font-weight:800;margin:0 0 8px}
.result{border:2px solid #22c55e;border-radius:14px;padding:14px 18px;display:flex;align-items:center;gap:16px;
  background:linear-gradient(135deg,#052e1a,#0a1f3d);box-shadow:0 0 22px #22c55e55,inset 0 0 20px #22c55e22;margin-top:8px}
.result .ok{width:48px;height:48px;border-radius:50%;background:#22c55e;display:grid;place-items:center;font-size:26px;font-weight:900;flex:0 0 48px}
.result small{display:block;font-weight:700;font-size:17px}.result b{font-size:40px;font-weight:900;color:#4ade80;line-height:1.05}
.result .rng{font-size:12.5px;color:#a9b0e0}
.buy a{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:12px;border:1px solid #3b82f6aa;background:#0f1a5c;margin-bottom:10px;color:#fff!important;text-decoration:none!important}
.buy a:hover{border-color:#a78bfa}
.buy .logo{width:44px;height:44px;border-radius:10px;display:grid;place-items:center;font-weight:900;font-size:22px;flex:0 0 44px}
.buy .flipkart .logo{background:#fde047;color:#2563eb}.buy .amazon .logo{background:#fff;color:#111;font-size:9px}.buy .google .logo{background:#4f46e5;font-size:20px}
.buy b{display:block;font-size:15.5px}.buy span.s{font-size:12.5px;color:#a9b0e0}.buy .chev{margin-left:auto;font-size:22px}
.vbtn{display:inline-block;padding:5px 10px;border-radius:7px;font-weight:700;font-size:12.5px;text-decoration:none!important;white-space:nowrap}
.vbtn.amazon{background:#facc15;color:#111!important}.vbtn.flipkart{background:#2563eb;color:#fff!important}
table.tr{width:100%;border-collapse:collapse;font-size:14px}table.tr th{background:#ffffff10;text-align:left;padding:9px 10px}table.tr td{padding:9px 10px;border-bottom:1px solid #ffffff10}
.star{color:#fbbf24;font-weight:700}
.win{color:#4ade80;font-weight:800}
.note{font-size:12.5px;color:#a9b0e0}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#7c3aed,#a855f7);border:0;font-weight:800;box-shadow:0 0 24px #9333ea77}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

BR_OPTS = BRANDS
OPT = dict(ram=[2, 3, 4, 6, 8, 12, 16], storage=[16, 32, 64, 128, 256, 512], battery=[3000, 3500, 4000, 4500, 5000, 5500, 6000],
           camera=[8, 12, 16, 26, 35, 38, 48, 50, 64, 108, 200], screen=[5.0, 5.5, 6.0, 6.1, 6.4, 6.5, 6.7, 6.9])


@st.cache_data
def dash():
    return core.dashboard_data()


@st.cache_data
def ins():
    return core.insights_data()


def plotly_dark(fig, h=300):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#c7cdf5"), showlegend=False)
    fig.update_xaxes(gridcolor="rgba(160,170,255,.14)")
    fig.update_yaxes(gridcolor="rgba(160,170,255,.14)")
    return fig


def spec_form(p, defaults=("Samsung", 8, 128, 5000, 50, 6.7)):
    c = st.columns(3)
    b = c[0].selectbox("Brand", BR_OPTS, index=BR_OPTS.index(defaults[0]), key=f"{p}b")
    ram = c[1].selectbox("RAM (GB)", OPT["ram"], index=OPT["ram"].index(defaults[1]), key=f"{p}r")
    sto = c[2].selectbox("Storage (GB)", OPT["storage"], index=OPT["storage"].index(defaults[2]), key=f"{p}s")
    c = st.columns(3)
    bat = c[0].selectbox("Battery (mAh)", OPT["battery"], index=OPT["battery"].index(defaults[3]), key=f"{p}bt")
    cam = c[1].selectbox("Camera (MP)", OPT["camera"], index=OPT["camera"].index(defaults[4]), key=f"{p}c")
    scr = c[2].selectbox("Screen Size (inch)", OPT["screen"], index=OPT["screen"].index(defaults[5]), key=f"{p}sc")
    return dict(brand=b, ram=ram, storage=sto, battery=bat, camera=cam, screen=scr)


def result_box(res):
    st.markdown(f"""<div class="result"><div class="ok">✓</div><div><small>Estimated Price:</small><b>{inr(res['price'])}</b>
      <div class="rng">Likely range {inr(res['low'])} – {inr(res['high'])}</div></div><div style="margin-left:auto;font-size:44px">📈</div></div>""",
                unsafe_allow_html=True)
    if res["extrapolated"]:
        st.warning("Outside the training data for: " + ", ".join(res["extrapolated"]) + " — treat this estimate with extra caution.")


def buy_html(links=None):
    links = links or [dict(key="flipkart", url="https://www.flipkart.com/search?q=smartphones", label="Shop on Flipkart", sub="Get Best Deals"),
                      dict(key="amazon", url="https://www.amazon.in/s?k=smartphones", label="Shop on Amazon", sub="Exclusive Offers"),
                      dict(key="google", url="https://www.google.com/search?tbm=shop&q=smartphones", label="Search on Google", sub="Compare Prices")]
    logo = dict(flipkart="f", amazon="amazon.in", google="🔍")
    return '<div class="buy">' + "".join(
        f'<a class="{l["key"]}" href="{l["url"]}" target="_blank" rel="noopener"><span class="logo">{logo[l["key"]]}</span>'
        f'<div><b>{l["label"]}</b><span class="s">({l["sub"]})</span></div><span class="chev">›</span></a>' for l in links) + "</div>"


def header(title_html=None, text=None):
    c = st.columns([3, 1])
    if title_html:
        c[0].markdown(f'<p class="mpp-title">{title_html}</p><div class="subt">Predict &nbsp;•&nbsp; Compare &nbsp;•&nbsp; Buy Smart</div>', unsafe_allow_html=True)
        c[1].markdown('<div class="tag">Smarter Choice…<br>Better Deals…</div>', unsafe_allow_html=True)
    else:
        c[0].markdown(f'<p class="mpp-title" style="font-size:34px">{text}</p>', unsafe_allow_html=True)


def chat_panel():
    if "chat" not in st.session_state:
        st.session_state.chat = []
    st.markdown("**🤖 Hi! 👋 Ask me anything about mobile phones!**")
    for q in ["Which is the cheapest phone?", "Compare Samsung vs Apple", "Best phones under ₹20k", "Top 5 mobiles with best camera"]:
        if st.button("💬 " + q, key="chip_" + q, use_container_width=True):
            st.session_state.chat += [("u", q), ("b", core.chat_reply(q))]
    with st.form("chatf", clear_on_submit=True):
        c = st.columns([5, 1])
        q = c[0].text_input("q", placeholder="Type your question...", label_visibility="collapsed")
        if c[1].form_submit_button("➤") and q.strip():
            st.session_state.chat += [("u", q), ("b", core.chat_reply(q))]
    for role, m in st.session_state.chat[-6:][::-1]:
        st.chat_message("user" if role == "u" else "assistant").write(m)


def run_predict(vals, key):
    res = core.predict(vals["brand"], vals["ram"], vals["storage"], vals["battery"], vals["camera"], vals["screen"])
    st.session_state[key] = (vals, res)
    return res


# ------------------------------------------------------------------ pages
def page_home():
    d = dash()
    header('<span>Mobile</span> <span class="g1">Price</span> <span class="g2">Prediction</span>')
    s = d["stats"]
    c = st.columns(4)
    for col, cls, ico, lab, val in [(c[0], "blue", "📱", "Phone Records", f"{s['records']:,}"), (c[1], "green", "₹", "Avg Price", inr(s["avg_price"])),
                                     (c[2], "orange", "⭐", "Avg Rating", f"{s['avg_rating']} ★"), (c[3], "pink", "🎯", "Model R² (CV)", s["r2"])]:
        col.markdown(f'<div class="stat s-{cls}"><div class="ico">{ico}</div><div><small>{lab}</small><b>{val}</b></div></div>', unsafe_allow_html=True)
    st.write("")

    c1, c2, c3 = st.columns([1.08, 1.35, .95])
    with c1:
        with st.container(border=True):
            st.markdown('<div class="h3">📊 Predict Your Mobile Price</div>', unsafe_allow_html=True)
            vals = spec_form("h")
            st.button("✨ Predict Price", type="primary", use_container_width=True)  # any rerun re-predicts
            res = run_predict(vals, "pred")
            result_box(res)
        with st.container(border=True):
            st.markdown('<div class="h3">📊 RAM vs Price Analysis</div>', unsafe_allow_html=True)
            rp = d["ram_price"]
            f = go.Figure(go.Scatter(x=[f"{r['ram']}GB" for r in rp], y=[r["price"] for r in rp], mode="lines+markers", fill="tozeroy",
                                     line=dict(color="#22d3ee", width=3), fillcolor="rgba(34,211,238,.15)",
                                     hovertemplate="%{x}: ₹%{y:,.0f}<extra></extra>"))
            f.update_yaxes(title="Average Price (₹)"); f.update_xaxes(title="RAM (GB)")
            st.plotly_chart(plotly_dark(f, 250), use_container_width=True)
    with c2:
        with st.container(border=True):
            st.markdown('<div class="h3">📊 Brand-wise Average Price</div>', unsafe_allow_html=True)
            b = d["brand_avg"]
            f = go.Figure(go.Bar(x=[r["brand"] for r in b], y=[r["price"] for r in b], marker_color=[r["color"] for r in b],
                                 text=[f"₹{r['price']/1000:.1f}k" for r in b], textposition="outside", hovertemplate="%{x}: ₹%{y:,.0f}<extra></extra>"))
            f.update_yaxes(title="Average Price (₹)", range=[0, max(r["price"] for r in b) * 1.15])
            st.plotly_chart(plotly_dark(f, 340), use_container_width=True)
        with st.container(border=True):
            st.markdown('<div class="h3">🏆 Top Rated Mobiles</div>', unsafe_allow_html=True)
            rows = "".join(f'<tr><td>{r["brand"]}</td><td>{r["model"]}</td><td class="star">{r["rating"]} ★</td>'
                           f'<td><a class="vbtn {r["store"]}" href="{r["url"]}" target="_blank">View on {r["store"].capitalize()}</a></td></tr>' for r in d["top_rated"])
            st.markdown(f'<table class="tr"><tr><th>Brand</th><th>Config</th><th>Rating</th><th>Buy Now</th></tr>{rows}</table>', unsafe_allow_html=True)
    with c3:
        with st.container(border=True):
            st.markdown('<div class="h3">🛒 Buy Your Smartphone</div>', unsafe_allow_html=True)
            st.markdown(buy_html(res["links"]), unsafe_allow_html=True)
            st.markdown(f'<div class="note">Links search for “{vals["brand"]} {vals["ram"]}GB/{vals["storage"]}GB” between {inr(res["low"])} and {inr(res["high"])}.</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="h3">🤖 Ask Our AI Assistant</div>', unsafe_allow_html=True)
            chat_panel()


def page_predict():
    header(text="Price Prediction")
    st.caption("Choose the specs you want. The model estimates the price in ₹ and gives store links filtered to that price band.")
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        vals = spec_form("p")
        res = run_predict(vals, "pred2")
        result_box(res)
    with c2, st.container(border=True):
        st.markdown('<div class="h3">🛒 Buy this phone</div>', unsafe_allow_html=True)
        st.markdown(buy_html(res["links"]), unsafe_allow_html=True)
        st.markdown('<div class="note">Links open a store search for the predicted configuration, filtered to the likely price range. Availability and exact prices vary.</div>', unsafe_allow_html=True)


def page_compare():
    header(text="Comparison")
    st.caption("Configure two phones side by side. Better values are highlighted.")
    d = dash()["brand_stats"]
    ca, cb = st.columns(2)
    with ca, st.container(border=True):
        st.markdown('<div class="h3">Phone A</div>', unsafe_allow_html=True); va = spec_form("A")
    with cb, st.container(border=True):
        st.markdown('<div class="h3">Phone B</div>', unsafe_allow_html=True); vb = spec_form("B", ("Apple", 12, 256, 4500, 48, 6.1))
    ra, rb = [core.predict(v["brand"], v["ram"], v["storage"], v["battery"], v["camera"], v["screen"]) for v in (va, vb)]
    rows = [("RAM", "ram", " GB"), ("Storage", "storage", " GB"), ("Battery", "battery", " mAh"), ("Camera", "camera", " MP"), ("Screen", "screen", '"')]
    for col, v, r, other, v2, r2 in [(ca, va, ra, vb, rb, None), (cb, vb, rb, va, ra, None)]:
        with col, st.container(border=True):
            bs = d.get(v["brand"], {})
            cheaper = r["price"] <= other_p if (other_p := (rb if col is ca else ra)["price"]) else False
            html = f'<div class="h3">{v["brand"]}</div><div style="font-size:30px;font-weight:900;color:#4ade80">{inr(r["price"])}</div>'
            html += f'<div class="note">likely {inr(r["low"])} – {inr(r["high"])}</div>'
            if cheaper:
                html += '<div class="win">Lower price</div>'
            html += "<br>"
            for lab, k, unit in rows:
                other_v = (vb if col is ca else va)[k]
                cls = "win" if v[k] > other_v else ""
                html += f'<div style="display:flex;justify-content:space-between"><span class="note">{lab}</span><span class="{cls}">{v[k]}{unit}</span></div>'
            html += f'<div style="display:flex;justify-content:space-between"><span class="note">Brand avg rating</span><span>⭐ {bs.get("rating", "–")}</span></div>'
            html += f'<div style="display:flex;justify-content:space-between"><span class="note">Brand avg price</span><span>{inr(bs["price"]) if bs else "–"}</span></div><br>'
            st.markdown(html + buy_html(r["links"]), unsafe_allow_html=True)


def page_insights():
    i = ins()
    header(text="Insights")
    st.caption("What the supplied datasets say about phone specs, sales and the market.")
    P = ["#3b82f6", "#a855f7", "#22c55e", "#f59e0b", "#ec4899", "#14b8a6", "#ef4444", "#06b6d4", "#8b5cf6", "#f97316"]

    def bar(title, x, y, color, horiz=False, h=300, xt=None, yt=None):
        with st.container(border=True):
            st.markdown(f'<div class="h3">{title}</div>', unsafe_allow_html=True)
            f = go.Figure(go.Bar(x=(y if horiz else x), y=(x if horiz else y), orientation="h" if horiz else "v", marker_color=color))
            if horiz: f.update_yaxes(autorange="reversed")
            if xt: f.update_xaxes(title=xt)
            if yt: f.update_yaxes(title=yt)
            st.plotly_chart(plotly_dark(f, h), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        bar("🧠 What drives the price? (feature importance, %)", [x["name"] for x in i["importance"]], [round(x["v"] * 100, 1) for x in i["importance"]], P[1], True, 280)
        bar("🏆 All-time best sellers (million units)", [x["name"] for x in i["best_all"]], [x["units"] for x in i["best_all"]], P[3], True, 380)
        bar("🏭 Units by manufacturer (top-seller list, M)", [x["name"] for x in i["by_make"]], [x["units"] for x in i["by_make"]], P, h=280)
        bar("🌍 Brands by country (top 10)", [x["name"] for x in i["countries"]], [x["n"] for x in i["countries"]], P[4], h=280)
    with c2:
        bar("📶 Average RAM by price tier (2,000-phone dataset)", i["tiers"], i["tier_ram"], P, h=280, yt="RAM (MB)")
        bar("📅 Best sellers of 2020 (million units)", [x["name"] for x in i["best_2020"]], [x["units"] for x in i["best_2020"]], P[2], True, 380)
        bar("📱 Device models released per company (2021)", [x["name"] for x in i["devices"]], [x["n"] for x in i["devices"]], P[7], h=280)
        with st.container(border=True):
            st.markdown('<div class="h3">🔋 Battery &amp; memory by price tier</div>', unsafe_allow_html=True)
            f = go.Figure([go.Bar(name="Battery (mAh)", x=i["tiers"], y=i["tier_battery"], marker_color=P[3]),
                           go.Bar(name="Internal memory (GB)", x=i["tiers"], y=i["tier_mem"], marker_color=P[1], yaxis="y2")])
            f.update_layout(yaxis=dict(rangemode="tozero"), yaxis2=dict(overlaying="y", side="right", rangemode="tozero"), barmode="group")
            plotly_dark(f, 280); f.update_layout(showlegend=True, legend=dict(orientation="h", y=1.15))
            st.plotly_chart(f, use_container_width=True)


def page_about():
    m = core.METRICS
    header(text="About")
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown(f"""
**How it works.** A **{m['best_model']}** regression model estimates the price (₹) from RAM, storage, screen size, primary camera, selfie camera and battery. The chosen brand applies a small multiplier derived from the brand catalog.

**Model quality** (5-fold CV)
""" + "\n".join(f"- {n}: R² **{s['cv_r2']}**, mean error ≈ ₹{s['cv_mae']:,.0f}{'  ← selected' if n == m['best_model'] else ''}" for n, s in m["candidates"].items()) + f"""
- Trained on {m['train_rows']} cleaned rows. Treat estimates as ballpark figures.

**Data notes**
- *Cleaned price dataset* → model training (duplicates, 44" typos, 0 GB RAM and prices < ₹4,000 removed).
- *Brand catalog (xlsx, 1,500 phones)* → brand stats, ratings, top-rated list, assistant. Its prices show no relationship with specs, so the brand effect is intentionally tiny (±4%).
- *Spec/price-tier, best-sellers, brands by country, devices per company* → Insights and assistant.
- **Buy links are store search links** (Flipkart, Amazon.in, Google Shopping) for the predicted config and price band, not specific listings.
""")
    with c2, st.container(border=True):
        st.markdown('<div class="h3">Reference design</div>', unsafe_allow_html=True)
        st.image("assets/reference_design.jpg")


PAGES = {"🏠 Home": page_home, "🧮 Price Prediction": page_predict, "⚖️ Comparison": page_compare, "📊 Insights": page_insights, "ℹ️ About": page_about}
with st.sidebar:
    st.markdown("### 📱 Mobile Price<br>Prediction", unsafe_allow_html=True)
    choice = st.radio("Navigate", list(PAGES), label_visibility="collapsed")
    st.markdown('<br><br><p style="font:italic 800 24px/1.1 \'Brush Script MT\',cursive;color:#ffd166;transform:rotate(-6deg)">Smart<br>Choice<br>Better Deals</p>', unsafe_allow_html=True)
PAGES[choice]()
