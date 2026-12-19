"""Shared data / model / assistant logic for the Streamlit app."""
import json
import re
from pathlib import Path
from urllib.parse import quote_plus

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
RAW, PROC = ROOT / "data/raw", ROOT / "data/processed"

# ---------------------------------------------------------------- load data / model
def _load_bundle():
    """Load the saved model; if it is missing or was pickled with another scikit-learn version, retrain."""
    path = ROOT / "models/price_model.joblib"
    try:
        return joblib.load(path)
    except Exception:
        import train_model
        train_model.main()
        return joblib.load(path)


BUNDLE = _load_bundle()
MODEL, FEATURES = BUNDLE["model"], BUNDLE["features"]
BAND, BRAND_MULT, DEFAULTS = BUNDLE["band"], BUNDLE["brand_mult"], BUNDLE["defaults"]
METRICS = json.loads((ROOT / "models/metrics.json").read_text())

CATALOG = pd.read_csv(PROC / "catalog.csv")            # xlsx: brand-labelled, 1,500 rows
TRAIN = pd.read_csv(PROC / "training_data.csv")        # cleaned csv used for the model
SELL_ALL = pd.read_csv(RAW / "best_selling_all_time.csv")
SELL_2020 = pd.read_csv(RAW / "best_selling_2020.csv")
SELL_2020.columns = ["No", "Phone", "Company", "Sold_m"]
SELL_2020["Phone"] = SELL_2020.Phone.str.strip()
SELL_2020["Company"] = SELL_2020.Company.str.strip().replace({"Xiami": "Xiaomi"})
COUNTRY = pd.read_csv(RAW / "brands_by_country.csv", skipinitialspace=True)
DEVICES = pd.read_csv(RAW / "devices_by_company_2021.csv")
SPECS = pd.read_csv(RAW / "mobile_price_range.csv")

BRANDS = sorted(CATALOG.Brand.unique())
BRAND_COLORS = {"Samsung": "#3b82f6", "Apple": "#f59e0b", "Realme": "#22c55e", "Xiaomi": "#a855f7",
                "Vivo": "#ec4899", "Oppo": "#14b8a6", "OnePlus": "#ef4444", "Motorola": "#06b6d4",
                "Nokia": "#8b5cf6", "Infinix": "#f97316"}


# ---------------------------------------------------------------- helpers
def inr(v):
    s = f"{int(round(v)):d}"
    head, tail = s[:-3], s[-3:]
    if head:
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        return f"₹{head},{tail}"
    return f"₹{tail}"


def predict_price(brand, ram, rom, size, cam, battery, selfie=None):
    """Spec model price (INR) * weak brand multiplier. Returns (price, low, high)."""
    row = pd.DataFrame([{"RAM": ram, "ROM": rom, "Mobile_Size": size, "Primary_Cam": cam,
                         "Selfi_Cam": selfie if selfie else DEFAULTS["Selfi_Cam"], "Battery_Power": battery}])[FEATURES]
    base = float(np.exp(MODEL.predict(row)[0]))
    mult = BRAND_MULT.get(brand, 1.0)
    price = base * mult
    price = round(price / 100) * 100 or 100
    return price, round(price * np.exp(-BAND) / 100) * 100, round(price * np.exp(BAND) / 100) * 100


def buy_links(brand, ram, rom, price, low=None, high=None):
    q = f"{brand} {ram}GB RAM {rom}GB smartphone"
    lo, hi = int((low or price * 0.85)), int((high or price * 1.15))
    return [
        {"store": "Flipkart", "label": "Shop on Flipkart", "sub": "Get Best Deals", "key": "flipkart",
         "url": f"https://www.flipkart.com/search?q={quote_plus(q)}&p%5B%5D=facets.price_range.from%3D{lo}"
                f"&p%5B%5D=facets.price_range.to%3D{hi}&sort=popularity_desc"},
        {"store": "Amazon", "label": "Shop on Amazon", "sub": "Exclusive Offers", "key": "amazon",
         "url": f"https://www.amazon.in/s?k={quote_plus(q)}&rh=p_36%3A{lo*100}-{hi*100}"},
        {"store": "Google", "label": "Search on Google", "sub": "Compare Prices", "key": "google",
         "url": f"https://www.google.com/search?tbm=shop&q={quote_plus(q + f' under {int(hi)}')}"},
    ]


def search_link(store, brand, ram, rom):
    q = quote_plus(f"{brand} {ram}GB RAM {rom}GB smartphone")
    return (f"https://www.amazon.in/s?k={q}" if store == "amazon" else f"https://www.flipkart.com/search?q={q}")


# ---------------------------------------------------------------- dashboard data (computed from the files)
def dashboard_data():
    brand_avg = CATALOG.groupby("Brand").Price.mean().round().sort_values(ascending=False)
    ram_df = TRAIN.groupby("RAM").Price.agg(["mean", "count"])
    ram_df = ram_df[ram_df["count"] >= 5]

    # top rated: best-rated config per brand (ties -> higher RAM/ROM), top 5 brands
    top = (CATALOG.sort_values(["Ratings", "RAM", "ROM"], ascending=False).groupby("Brand").head(1)
           .sort_values(["Ratings", "RAM", "ROM"], ascending=False).head(5))
    top_rows = [{"brand": r.Brand, "model": f"{int(r.RAM)}GB / {int(r.ROM)}GB", "rating": float(r.Ratings),
                 "price": int(r.Price), "store": "amazon" if i % 2 == 0 else "flipkart",
                 "url": search_link("amazon" if i % 2 == 0 else "flipkart", r.Brand, int(r.RAM), int(r.ROM))}
                for i, r in enumerate(top.itertuples())]
    return {
        "stats": {"records": int(len(CATALOG) + len(TRAIN)), "avg_price": int(round(CATALOG.Price.mean())),
                  "avg_rating": round(float(CATALOG.Ratings.mean()), 2), "r2": METRICS["candidates"][METRICS["best_model"]]["cv_r2"],
                  "brands": len(BRANDS)},
        "brand_avg": [{"brand": b, "price": int(p), "color": BRAND_COLORS.get(b, "#64748b")} for b, p in brand_avg.items()],
        "ram_price": [{"ram": int(r), "price": int(round(v["mean"])), "n": int(v["count"])} for r, v in ram_df.iterrows()],
        "top_rated": top_rows,
        "brand_stats": {b: {"price": int(round(g.Price.mean())), "rating": round(float(g.Ratings.mean()), 2), "n": int(len(g))}
                        for b, g in CATALOG.groupby("Brand")},
    }


def insights_data():
    tiers = ["Budget", "Mid-range", "Upper-mid", "Flagship"]
    s = SPECS.groupby("price_range").agg(ram=("ram", "mean"), battery=("battery_power", "mean"),
                                         mem=("int_memory", "mean"), pc=("pc", "mean")).round(1)
    allt = SELL_ALL.sort_values("units_sold_m", ascending=False).head(10)
    by_make = SELL_ALL.groupby("manufacturer").units_sold_m.sum().sort_values(ascending=False).head(8)
    cc = COUNTRY.assign(Country=COUNTRY.Country.str.strip()).groupby("Country").size().sort_values(ascending=False).head(10)
    dev = DEVICES.sort_values("Total Devices", ascending=False).head(12)
    fi = METRICS["feature_importance"]
    return {
        "tiers": tiers, "tier_ram": s.ram.tolist(), "tier_battery": s.battery.tolist(), "tier_mem": s.mem.tolist(),
        "best_all": [{"name": f"{r.manufacturer} {r.model}"[:34], "units": float(r.units_sold_m)} for r in allt.itertuples()],
        "best_2020": [{"name": r.Phone[:30], "company": r.Company, "units": float(r.Sold_m)} for r in SELL_2020.itertuples()],
        "by_make": [{"name": k, "units": round(float(v), 1)} for k, v in by_make.items()],
        "countries": [{"name": k, "n": int(v)} for k, v in cc.items()],
        "devices": [{"name": r.Phone, "n": int(r._2)} for r in dev.itertuples()],
        "importance": [{"name": k.replace("_", " "), "v": v} for k, v in sorted(fi.items(), key=lambda x: -x[1])],
        "metrics": METRICS,
    }


# ---- AI assistant (rule based, answers from the data)

def _cfg(r):
    return f"{r.Brand} {int(r.RAM)}GB/{int(r.ROM)}GB, {int(r.Primary_Cam)}MP, {int(r.Battery_Power)}mAh – {inr(r.Price)}"


def _brand_in(text):
    t = text.lower()
    return [b for b in BRANDS if b.lower() in t]


def chat_reply(msg):
    t = msg.lower().strip()
    brands = _brand_in(t)

    m = re.search(r"under\s*(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(k|000|lakh|l)?", t)
    if m:
        v = float(m.group(1)) * (1000 if m.group(2) in ("k",) else 100000 if m.group(2) in ("lakh", "l") else 1)
        v = v * 1000 if v < 1000 else v
        pool = CATALOG[CATALOG.Price <= v]
        if brands:
            pool = pool[pool.Brand.isin(brands)]
        if pool.empty:
            return f"I couldn't find phones under {inr(v)} in the data."
        best = pool.sort_values(["Ratings", "RAM"], ascending=False).head(3)
        return f"Best rated phones under {inr(v)} ({len(pool)} matches):\n" + "\n".join("• " + _cfg(r) + f" ⭐{r.Ratings}" for r in best.itertuples())

    if "cheap" in t or "lowest price" in t:
        r = CATALOG.sort_values("Price").iloc[0]
        cheapest_train = TRAIN.sort_values("Price").iloc[0]
        return (f"Cheapest in the brand catalog: {_cfg(r)} (⭐{r.Ratings}).\n"
                f"Cheapest in the model training data: {int(cheapest_train.RAM)}GB/{int(cheapest_train.ROM)}GB – {inr(cheapest_train.Price)}.")

    if "camera" in t:
        top = CATALOG.sort_values(["Primary_Cam", "Selfi_Cam"], ascending=False).drop_duplicates(["Brand"]).head(5)
        return "Top 5 camera phones (by primary + selfie MP):\n" + "\n".join(
            f"• {r.Brand}: {int(r.Primary_Cam)}MP + {int(r.Selfi_Cam)}MP selfie – {inr(r.Price)}" for r in top.itertuples())

    if "compare" in t or " vs " in t or "versus" in t:
        if len(brands) >= 2:
            out = []
            for b in brands[:2]:
                d = CATALOG[CATALOG.Brand == b]
                out.append(f"• {b}: avg {inr(d.Price.mean())}, rating ⭐{d.Ratings.mean():.2f}, avg RAM {d.RAM.mean():.1f}GB, {len(d)} phones")
            return "\n".join(out) + "\nOpen the Comparison page for a spec-by-spec side by side."
        return "Tell me two brands, e.g. “Compare Samsung vs Apple”."

    if "best sell" in t or "bestsell" in t or "sold" in t or "popular" in t:
        r = SELL_2020.iloc[0]
        top = SELL_ALL.sort_values("units_sold_m", ascending=False).iloc[0]
        return (f"2020's best seller: {r.Phone} ({r.Company}) – {r.Sold_m}M units.\n"
                f"All-time: {top.manufacturer} {top.model} – {top.units_sold_m}M units.")

    if "country" in t or "from " in t and "brand" in t:
        for c in COUNTRY.Country.str.strip().unique():
            if c.lower() in t:
                bs = COUNTRY[COUNTRY.Country.str.strip() == c].Brand.str.strip().tolist()
                return f"{len(bs)} brands from {c}: " + ", ".join(bs[:15]) + ("…" if len(bs) > 15 else "")
        return "Which country? e.g. “Brands from India”."

    if "rating" in t or "top rated" in t or "best" in t:
        top = CATALOG.sort_values(["Ratings", "RAM"], ascending=False).drop_duplicates("Brand").head(3)
        return "Highest rated configs:\n" + "\n".join("• " + _cfg(r) + f" ⭐{r.Ratings}" for r in top.itertuples())

    if brands:
        d = CATALOG[CATALOG.Brand == brands[0]]
        return f"{brands[0]}: {len(d)} phones, avg {inr(d.Price.mean())}, avg rating ⭐{d.Ratings.mean():.2f}, price range {inr(d.Price.min())}–{inr(d.Price.max())}."

    return ("I can answer from the dataset. Try:\n• Which is the cheapest phone?\n• Compare Samsung vs Apple\n"
            "• Best phones under ₹20k\n• Top 5 mobiles with best camera\n• Best selling phone / Brands from India")



def predict(brand, ram, storage, battery, camera, screen):
    price, low, high = predict_price(brand, ram, storage, screen, camera, battery)
    r = BUNDLE["train_ranges"]
    outside = [f for f, v in zip(["RAM", "ROM", "Mobile_Size", "Primary_Cam", "Battery_Power"], [ram, storage, screen, camera, battery])
               if not (r[f][0] <= v <= r[f][1])]
    return dict(price=price, low=low, high=high, links=buy_links(brand, int(ram), int(storage), price, low, high), extrapolated=outside)
