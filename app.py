# =====================================================
#  GOLD JEWELLERY BILLING APP  (version 2)
#  New: many items in one bill, shop name/logo/GST on the bill,
#       discount, CGST + SGST split, advance and balance.
#  Needs these files in the SAME folder as app.py:
#     gold_style.py, jewellery_data.csv, design_data.csv, inventory.csv
#  Run with:  streamlit run app.py
# =====================================================
import base64
import datetime
import json
from html import escape
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

import sqlite3
from contextlib import closing

import gold_style

st.set_page_config(page_title="Gold Billing", page_icon="💎", layout="wide")
gold_style.apply()

BASE = Path(__file__).parent
SHOP_FILE = BASE / "shop.json"
LOGO_FILE = BASE / "shop_logo.bin"
BILLS = BASE / "bills.csv"
PURITY = {"24K": 24 / 24, "22K": 22 / 24, "18K": 18 / 24}
ITEM_IMAGES = {
    "Ring": "gold_rings.jpg",
    "Chain": "gold_chains.jpg",
    "Necklace": "gold_necklaces.jpg",
    "Bangle": "gold_bangles.jpg",
    "Bracelet": "gold_bracelets.jpg",
    "Earrings": "gold_earrings.jpg",
    "Pendant": "gold_necklace_detail.jpg",
    "Mangalsutra": "bridal_gold_jewellery.jpg",
    "Coin": "gold_rings.jpg",
    "Other": "gold_chains.jpg",
}

# ---------- memory that survives each click ----------
ss = st.session_state
ss.setdefault("cart", [])       # items added to the current bill
# changes after each item is added (clears item boxes)
ss.setdefault("fid", 0)
# changes for each new bill (clears customer boxes)
ss.setdefault("bid", 0)
ss.setdefault("bill_no", datetime.datetime.now().strftime("GB%y%m%d%H%M%S"))
fid, bid = ss["fid"], ss["bid"]


# =====================================================
#  HELPERS
# =====================================================
def load_table(name):
    """Reads one table from gold.db and returns it like a spreadsheet"""
    with closing(sqlite3.connect(BASE / "gold.db")) as con:
        return pd.read_sql(f"SELECT * FROM {name}", con)


def money(x):
    """Show numbers like ₹1,23,456.00"""
    whole, dec = f"{x:.2f}".split(".")
    if len(whole) > 3:
        head, tail, parts = whole[:-3], whole[-3:], []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts) + "," + tail
    return f"₹{whole}.{dec}"


def show(name, value, total=False):
    """Draw one result box"""
    cls = "amt total" if total else "amt"
    st.markdown(f'<div class="{cls}"><div class="name">{name}</div>'
                f'<div class="val">{money(value)}</div></div>', unsafe_allow_html=True)


@st.cache_data(ttl=600)
def get_gold_rate():
    """24K spot rate in ₹ per gram, or None if it fails."""
    try:
        gold = requests.get(
            "https://api.gold-api.com/price/XAU", timeout=10).json()
        fx = requests.get(
            "https://open.er-api.com/v6/latest/USD", timeout=10).json()
        return gold["price"] * fx["rates"]["INR"] / 31.1035
    except Exception:
        return None


def load_shop():
    shop = {"name": "", "tagline": "", "address": "",
            "phone": "", "gstin": "", "logo_mime": ""}
    try:
        shop.update(json.loads(SHOP_FILE.read_text(encoding="utf-8")))
    except Exception:
        pass
    return shop


# =====================================================
#  TOP: HEADER + STICKY TOTAL BAR (filled in at the end)
# =====================================================
saved_shop = load_shop()
gold_style.header(
    "GOLD JEWELLERY BILLING",
    "Elegance • Tradition • Excellence",
    images=(
        ("images/bridal_gold_jewellery.jpg", "Indian bridal gold jewellery"),
        ("images/gold_necklace_detail.jpg",
         "Traditional gold necklace with gemstone details"),
    ),
)
top = st.container(key="totalbar")
with top:
    total_slot = st.empty()

# =====================================================
#  LOAD DATA FILES
# =====================================================
df = load_table("jewellery")
design_df = load_table("designs")
inventory_df = load_table("inventory")
inventory_df["tag"] = inventory_df["tag"].str.strip().str.upper()
inventory_df["size"] = inventory_df["size"].str.strip().str.upper()

# =====================================================
#  SECTION 1: SHOP DETAILS (saved in shop.json)
# =====================================================
with st.expander("🏪 Shop details (shown on the bill)"):
    s1, s2 = st.columns(2)
    shop_name = s1.text_input("Shop name", value=saved_shop["name"])
    shop_tagline = s2.text_input("Tagline", value=saved_shop["tagline"])
    shop_address = st.text_area(
        "Shop address", value=saved_shop["address"], height=70)
    s3, s4 = st.columns(2)
    shop_phone = s3.text_input("Shop phone", value=saved_shop["phone"])
    shop_gstin = s4.text_input("GST number (GSTIN)", value=saved_shop["gstin"])
    logo_upload = st.file_uploader(
        "Shop logo (png or jpg)", type=["png", "jpg", "jpeg"])

    if st.button("💾 Save shop details"):
        data = {"name": shop_name, "tagline": shop_tagline, "address": shop_address,
                "phone": shop_phone, "gstin": shop_gstin, "logo_mime": saved_shop["logo_mime"]}
        if logo_upload is not None:
            LOGO_FILE.write_bytes(logo_upload.getvalue())
            data["logo_mime"] = logo_upload.type or "image/png"
        SHOP_FILE.write_text(json.dumps(data), encoding="utf-8")
        st.rerun()

# Logo for the bill (new upload first, otherwise the saved one)
logo_uri, logo_mime = "", saved_shop["logo_mime"]
if logo_upload is not None:
    logo_bytes, logo_mime = logo_upload.getvalue(), (logo_upload.type or "image/png")
elif LOGO_FILE.exists() and logo_mime:
    logo_bytes = LOGO_FILE.read_bytes()
else:
    logo_bytes = b""
if logo_bytes:
    logo_uri = f"data:{logo_mime};base64," + \
        base64.b64encode(logo_bytes).decode()

# =====================================================
#  SECTION 2: CUSTOMER DETAILS
# =====================================================
gold_style.section("👤", "Customer details")
c1, c2 = st.columns(2)
customer = c1.text_input("Customer name", key=f"cust_{bid}")
phone = c2.text_input("Phone number", key=f"phone_{bid}")
address = st.text_area("Address (optional)", height=70, key=f"addr_{bid}")

# =====================================================
#  SECTION 3: ADD AN ITEM
# =====================================================
gold_style.section("💍", "Add an item")
live_rate = get_gold_rate()
if live_rate is None:
    st.warning("Could not fetch the live rate. Please type it in.")

p1, p2 = st.columns(2)
purity = p1.radio("Gold purity", list(PURITY.keys()),
                  index=1, horizontal=True, key="purity")
rate = p2.number_input(f"Gold rate ({purity}, ₹ per gram)", min_value=0.0, step=10.0, format="%.2f",
                       value=float((live_rate or 0.0) * PURITY[purity]), key=f"rate_{purity}_{fid}")

a, b = st.columns(2)
jewel = a.selectbox("Jewellery type", df["jewel"], key="jewel")
defaults = df[df["jewel"] == jewel].iloc[0]
sizes = [s for s in str(defaults["sizes"]).split(
    ";") if s and s != "nan"] or ["Standard"]
size = b.selectbox("Size", sizes, key=f"size_{jewel}")

design_cards = (
    ("Plain", "Plain", "gold_earrings.jpg", "plain"),
    ("Antique", "Antique", "gold_bangles.jpg", "antique"),
    ("Traditional", "Traditional", "bridal_gold_jewellery.jpg", "traditional"),
    ("Temple Jewellery", "Temple Jewellery",
     "gold_necklace_detail.jpg", "temple-jewellery"),
    ("Stone Design", "Stone Design", "gold_rings.jpg", "stone-design"),
    ("Modern Design", "Modern Design", "gold_bracelets.jpg", "modern-design"),
    ("Modern", "Modern", "gold_bracelets.jpg", "modern"),
    ("Handmade", "Handmade", "bridal_gold_jewellery.jpg", "handmade"),
    ("Temple", "Temple", "gold_necklace_detail.jpg", "temple"),
    ("Kundan", "Kundan", "gold_rings.jpg", "kundan"),
)
ss.setdefault("design", "Plain")


def choose_design(value):
    ss["design"] = value


gold_style.section("✧", "Design selection")
st.caption("Choose a design style. Existing designs remain available.")
with st.container(key="design-selection-grid"):
    design_columns = st.columns(len(design_cards))
    for index, (label, value, image_name, slug) in enumerate(design_cards):
        selected = ss["design"] == value
        card_key = f"design-card-{slug}" + ("-selected" if selected else "")
        with design_columns[index]:
            with st.container(border=True, key=card_key):
                st.image(str(BASE / "images" / image_name), caption=label,
                         width="stretch")
                st.button(
                    "Selected" if selected else "Choose design",
                    key=f"design-select-{slug}",
                    type="primary" if selected else "secondary",
                    on_click=choose_design,
                    args=(value,),
                    width="stretch",
                )

design = ss["design"]
design_extra = float(
    design_df.loc[design_df["design"] == design, "extra_making_pct"].iloc[0])

gallery_items = (
    ("Gold Rings", "Ring", "gold_rings.jpg", "rings"),
    ("Gold Chains", "Chain", "gold_chains.jpg", "chains"),
    ("Gold Necklaces", "Necklace", "gold_necklaces.jpg", "necklaces"),
    ("Gold Bangles", "Bangle", "gold_bangles.jpg", "bangles"),
    ("Gold Earrings", "Earrings", "gold_earrings.jpg", "earrings"),
    ("Gold Bracelets", "Bracelet", "gold_bracelets.jpg", "bracelets"),
)
gold_style.section("✧", "Jewellery collection")
st.caption(f"Selected in billing: {jewel}")
with st.container(key="jewel-gallery-grid"):
    gallery_columns = st.columns(len(gallery_items))
    for index, (category, jewel_type, image_name, slug) in enumerate(gallery_items):
        selected = jewel == jewel_type
        card_key = f"jewel-gallery-{slug}" + ("-selected" if selected else "")
        with gallery_columns[index]:
            with st.container(border=True, key=card_key):
                st.image(str(BASE / "images" / image_name), caption=category,
                         width="stretch")
                if selected:
                    st.markdown('<div class="gallery-selected">Selected for billing</div>',
                                unsafe_allow_html=True)


def apply_tag(box_key):
    """When a tag is typed, auto-select jewel, design, size, purity and stone."""
    t = ss.get(box_key, "").strip().upper()
    hit = inventory_df[inventory_df["tag"] == t]
    if hit.empty:
        return
    r = hit.iloc[0]
    if r["jewel"] in set(df["jewel"]):
        ss["jewel"] = r["jewel"]
        row = df[df["jewel"] == r["jewel"]].iloc[0]
        opts = [s for s in str(row["sizes"]).split(";")
                if s and s != "nan"] or ["Standard"]
        ss[f"size_{r['jewel']}"] = str(r["size"]) if str(
            r["size"]) in opts else opts[0]
    if r["design"] in set(design_df["design"]):
        ss["design"] = r["design"]
    if r["purity"] in PURITY:
        ss["purity"] = r["purity"]
    ss["stone"] = r["stone"]


def add_item(item):
    ss["cart"].append(item)
    ss["fid"] += 1


def remove_item(index):
    ss["cart"].pop(index)


d1, d2 = st.columns(2)
stone = d1.radio("Stone", ["Without stone", "With stone"],
                 horizontal=True, key="stone")
tag_key = f"tag_{fid}"
tag = d2.text_input("🏷️ Item tag number (optional)", key=tag_key,
                    on_change=apply_tag, args=(tag_key,))

default_weight, default_stone, tag_note = 0.0, 0.0, ""
default_making, default_wastage = None, None
if tag.strip():
    found = inventory_df[inventory_df["tag"] == tag.strip().upper()]
    if found.empty:
        st.warning("Tag not found. Please type the weight yourself.")
    else:
        r = found.iloc[0]
        default_weight = float(r["weight_g"])
        default_making = float(r["making_pct"])
        default_wastage = float(r["wastage_pct"])
        default_stone = float(r["stone_amount"])
        tag_note = tag.strip().upper()
        size_txt = f", size {r['size']}" if str(r["size"]) else ""
        stone_txt = (f" | {r['stone_type']} {r['stone_wt_ct']} ct"
                     if r["stone"] == "With stone" else "")
        st.success(f"Found: {r['jewel']} ({r['design']}){size_txt}, "
                   f"{r['purity']}, {default_weight} g{stone_txt}")

# Weight -> gold price
left, right = st.columns(2)
weight = left.number_input("Gold weight (g)", min_value=0.0, step=0.1, format="%.3f",
                           value=default_weight, key=f"wt_{tag_note}_{fid}")
gold_price = rate * weight                                       # FORMULA
with right:
    show("Gold price amt", gold_price)

# Making % -> making amount
left, right = st.columns(2)
making_pct = left.number_input("Making charge %", min_value=0.0, step=0.5, format="%.2f",
                               value=default_making if default_making is not None
                               else float(defaults["making_pct"]) + design_extra,
                               key=f"mk_{tag_note}_{jewel}_{design}_{fid}")
making_amt = gold_price * making_pct / 100                       # FORMULA
with right:
    show("Making amt", making_amt)

# Wastage % -> wastage amount
left, right = st.columns(2)
wastage_pct = left.number_input("Wastage %", min_value=0.0, step=0.5, format="%.2f",
                                value=default_wastage if default_wastage is not None
                                else float(defaults["wastage_pct"]),
                                key=f"ws_{tag_note}_{jewel}_{fid}")
wastage_amt = gold_price * wastage_pct / 100                     # FORMULA
with right:
    show("Wastage amt", wastage_amt)

# Stone charges
left, right = st.columns(2)
stone_charge = 0.0
if stone == "With stone":
    stone_charge = left.number_input(
        "Stone charges (₹)", min_value=0.0, step=100.0,
        value=default_stone, key=f"sc_{tag_note}_{fid}")
with right:
    show("Stone amt", stone_charge)

item_amount = gold_price + making_amt + wastage_amt + stone_charge
desc = f"{jewel} ({size}, {design}, {stone}), {purity}" + \
    (f" [Tag {tag_note}]" if tag_note else "")

st.button(
    "➕ Add this item to the bill",
    disabled=item_amount <= 0,
    on_click=add_item,
    args=({
        "desc": desc, "weight": weight, "rate": rate,
        "jewel": jewel, "purity": purity,
        "making_pct": making_pct, "wastage_pct": wastage_pct,
        "gold": gold_price, "making": making_amt, "wastage": wastage_amt,
        "stone": stone_charge, "amount": item_amount,
    },),
)

# =====================================================
#  SECTION 4: ITEMS IN THIS BILL
# =====================================================
gold_style.section("🧾", "Items in this bill")
cart = ss["cart"]
if not cart:
    st.info("No items yet. Fill in an item above and click 'Add this item to the bill'.")
for i, it in enumerate(cart):
    item_jewel = it.get("jewel") or it["desc"].split(" (", 1)[0]
    item_purity = it.get("purity") or it["desc"].rsplit(", ", 1)[-1].split(
        " [Tag ", 1)[0]
    image_name = ITEM_IMAGES.get(item_jewel)
    if image_name is None:
        raise ValueError(
            f"No product thumbnail configured for jewellery type {item_jewel!r}.")

    with st.container(border=True, key=f"bill-item-card-{i}"):
        thumb, details = st.columns([1.2, 5.8])
        with thumb:
            st.image(str(BASE / "images" / image_name), width="stretch")
        with details:
            title, remove = st.columns([10, 1])
            title.markdown(
                f'<div class="bill-item-title"><span>{i + 1}. '
                f'{escape(item_jewel)}</span><span class="bill-item-purity">'
                f'{escape(item_purity)}</span></div>',
                unsafe_allow_html=True,
            )
            title.markdown(
                f'<div class="bill-item-description">{escape(it["desc"])}</div>',
                unsafe_allow_html=True,
            )
            remove.button(
                "🗑️", key=f"rm_{i}_{bid}", help="Remove this item",
                on_click=remove_item, args=(i,))

            metrics = [
                ("Weight", f"{it['weight']:g} g"),
                ("Gold rate", f"{money(it['rate'])} / g"),
                ("Gold price", money(it["gold"])),
                ("Making charges", money(it["making"])),
                ("Wastage charges", money(it["wastage"])),
            ]
            if it["stone"] > 0:
                metrics.append(("Stone charges", money(it["stone"])))
            metrics.append(("Total item amount", money(it["amount"])))
            metric_markup = "".join(
                f'<div class="bill-item-metric{" total" if label == "Total item amount" else ""}">'
                f'<span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
                for label, value in metrics
            )
            st.markdown(
                f'<div class="bill-item-details">{metric_markup}</div>',
                unsafe_allow_html=True,
            )

# =====================================================
#  SECTION 5: DISCOUNT, GST AND PAYMENT
# =====================================================
gold_style.section("💰", "Discount, GST and payment")
e1, e2, e3 = st.columns(3)
disc_pct = e1.number_input(
    "Discount on making charges (%)", min_value=0.0, step=0.5, key=f"dp_{bid}")
disc_flat = e2.number_input(
    "Extra discount (₹)", min_value=0.0, step=100.0, key=f"df_{bid}")
tax_pct = e3.number_input("GST % (total)", min_value=0.0, value=3.0, step=0.5)

# Old gold exchange
old_value, old_wt, old_purity = 0.0, 0.0, ""
if st.checkbox("♻️ Customer is giving old gold", key=f"oldchk_{bid}"):
    o1, o2 = st.columns(2)
    old_wt = o1.number_input(
        "Old gold weight (g)", min_value=0.0, step=0.1, format="%.3f", key=f"ow_{bid}")
    old_purity = o2.selectbox("Old gold purity", list(
        PURITY.keys()), index=1, key=f"op_{bid}")
    o3, o4 = st.columns(2)
    old_deduct = o3.number_input(
        "Deduction %", min_value=0.0, value=2.0, step=0.5, key=f"od_{bid}")
    old_rate = o4.number_input("Old gold rate (₹ per gram)", min_value=0.0, step=10.0,
                               value=float((live_rate or 0.0) *
                                           PURITY[old_purity]),
                               key=f"or_{old_purity}_{bid}")
    old_value = old_wt * (1 - old_deduct / 100) * old_rate       # FORMULA
    show("Old gold value", old_value)

advance = st.number_input(
    "Advance paid (₹)", min_value=0.0, step=500.0, key=f"adv_{bid}")

# =====================================================
#  SECTION 6: BILL CALCULATIONS
# =====================================================
subtotal = sum(it["amount"] for it in cart)
making_total = sum(it["making"] for it in cart)
discount = min(making_total * disc_pct / 100 + disc_flat, subtotal)
taxable = subtotal - discount
gst_total = taxable * tax_pct / 100
cgst = sgst = gst_total / 2
total = taxable + gst_total
net_payable = max(total - old_value, 0)
balance = max(net_payable - advance, 0)

total_slot.markdown(
    f'<div class="totalbar"><span>TOTAL <b>{money(total)}</b></span>'
    f'<span>NET PAYABLE <b>{money(net_payable)}</b></span>'
    f'<span>BALANCE <b>{money(balance)}</b></span></div>',
    unsafe_allow_html=True,
)

summary_cards = [
    ("Items Subtotal", subtotal, "", False),
    ("Discount", discount, "", False),
    ("CGST", cgst, f"{tax_pct / 2:g}% of taxable amount", False),
    ("SGST", sgst, f"{tax_pct / 2:g}% of taxable amount", False),
    ("Total Amount", total, "", True),
    ("Net Payable", net_payable, "After discounts, GST and old gold", True),
    ("Amount Paid", advance, "Advance payment", False),
    ("Balance to Pay", balance, "Net payable minus amount paid", True),
]
summary_markup = ""
for label, value, note, emphasis in summary_cards:
    card_class = "summary-card summary-card-emphasis" if emphasis else "summary-card"
    note_markup = (
        f'<span class="summary-card-note">{escape(note)}</span>' if note else ""
    )
    summary_markup += (
        f'<div class="{card_class}">'
        f'<span class="summary-card-label">{escape(label)}</span>'
        f'{note_markup}'
        f'<strong class="summary-card-value">{money(value)}</strong>'
        '</div>'
    )
st.markdown(
    f'<div class="summary-grid" role="group" aria-label="Billing summary">'
    f'{summary_markup}</div>',
    unsafe_allow_html=True,
)

# =====================================================
#  SECTION 7: THE BILL (print + download)
# =====================================================
today = datetime.datetime.now().strftime("%d-%m-%Y %H:%M")
bill_no = ss["bill_no"]

gold_style.section("🖨️", "Print bill")
if not cart:
    st.info("Add at least one item to see the bill.")
else:
    invoice_images = {}
    item_rows = []
    for it in cart:
        item_jewel = it.get("jewel") or it["desc"].split(" (", 1)[0]
        item_purity = it.get("purity") or it["desc"].rsplit(", ", 1)[-1].split(
            " [Tag ", 1)[0]
        image_name = ITEM_IMAGES.get(item_jewel)
        if image_name is None:
            raise ValueError(
                f"No product thumbnail configured for jewellery type {item_jewel!r}.")
        if image_name not in invoice_images:
            image_path = BASE / "images" / image_name
            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Invoice thumbnail not found: {image_path}")
            image_mime = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
            }.get(image_path.suffix.lower())
            if image_mime is None:
                raise ValueError(
                    f"Unsupported invoice thumbnail type: {image_path.suffix}")
            image_data = base64.b64encode(
                image_path.read_bytes()).decode("ascii")
            invoice_images[image_name] = f"data:{image_mime};base64,{image_data}"

        specs = [
            ("Weight", f"{it['weight']:g} g"),
            ("Gold rate", f"{money(it['rate'])} / g"),
            ("Gold value", money(it["gold"])),
            (f"Making charges ({it['making_pct']:g}%)", money(it["making"])),
            (f"Wastage ({it['wastage_pct']:g}%)", money(it["wastage"])),
            ("Stone charges", money(it["stone"])),
        ]
        spec_markup = "".join(
            f'<div class="item-spec"><span>{escape(label)}</span>'
            f'<strong>{escape(value)}</strong></div>'
            for label, value in specs
        )
        item_rows.append(
            f'<article class="item-card">'
            f'<div class="item-head"><div class="item-identity">'
            f'<img class="product-image" src="{invoice_images[image_name]}" '
            f'alt="{escape(item_jewel)}">'
            f'<div><h3>{escape(item_jewel)}</h3>'
            f'<span class="purity">Purity: {escape(item_purity)}</span>'
            f'<p class="description">{escape(it["desc"])}</p></div></div>'
            f'<div class="item-total"><span>Item total</span>'
            f'<strong>{money(it["amount"])}</strong></div></div>'
            f'<div class="item-specs">{spec_markup}</div></article>'
        )

    def srow(label, value, detail="", cls=""):
        detail_html = f"<small>{escape(detail)}</small>" if detail else ""
        return (
            f'<tr class="{cls}"><td>{escape(label)}{detail_html}</td>'
            f'<td class="amount">{escape(value)}</td></tr>'
        )

    summary = "".join([
        srow("Items subtotal", money(subtotal)),
        srow(
            "Discount applied",
            "- " + money(discount),
            f"Making-charge discount {disc_pct:g}%; extra discount entered "
            f"{money(disc_flat)}",
            "deduction",
        ),
        srow("Taxable amount", money(taxable), "Subtotal less discount"),
        srow(f"CGST ({tax_pct / 2:g}%)", money(cgst)),
        srow(f"SGST ({tax_pct / 2:g}%)", money(sgst)),
        srow("Total amount", money(total), cls="total"),
        srow("Old gold adjustment", "- " + money(old_value), cls="deduction"),
        srow("Net payable", money(net_payable), cls="net-payable"),
        srow("Advance paid", "- " + money(advance), cls="deduction"),
        srow("Balance to pay", money(balance), cls="balance"),
    ])

    logo_html = (
        f'<img class="brand-logo" src="{logo_uri}" '
        f'alt="{escape(shop_name or "Gold Jewellery")} logo">'
        if logo_uri else ""
    )
    tagline_html = (
        f'<p class="brand-tagline">{escape(shop_tagline)}</p>'
        if shop_tagline else ""
    )
    shop_contact_parts = []
    if shop_address:
        address_html = escape(shop_address).replace("\r\n", "\n").replace(
            "\r", "\n").replace("\n", "<br>")
        shop_contact_parts.append(f'<span>{address_html}</span>')
    if shop_phone:
        shop_contact_parts.append(f'<span>Phone: {escape(shop_phone)}</span>')
    if shop_gstin:
        shop_contact_parts.append(f'<span>GSTIN: {escape(shop_gstin)}</span>')
    shop_contact = " <b class='contact-separator'>•</b> ".join(
        shop_contact_parts)
    shop_contact_html = (
        f'<div class="shop-contact">{shop_contact}</div>'
        if shop_contact else ""
    )
    customer_address = escape(address).replace("\r\n", "\n").replace(
        "\r", "\n").replace("\n", "<br>")
    display_shop_name = escape(shop_name) or "Gold Jewellery"

    bill_html = f"""
<html><head><style>
 @page {{size:A4; margin:12mm;}}
 * {{box-sizing:border-box;}}
 body {{margin:0; padding:16px; color:#3D2024; background:#FAF6EF;
        font-family:Arial,Helvetica,sans-serif; font-size:12px; line-height:1.5;}}
 .invoice {{width:100%; max-width:900px; margin:0 auto; overflow:hidden;
            border:1px solid #D8B76A; border-radius:16px; background:#FFFDF8;
            box-shadow:0 12px 32px rgba(61,32,36,.12);}}
 .invoice-header {{display:flex; justify-content:space-between; align-items:flex-start;
                   gap:20px; padding:22px 24px; color:#FFFDF8;
                   background:linear-gradient(135deg,#70232F,#54202A);
                   border-bottom:3px solid #D8B76A;}}
 .brand {{display:flex; align-items:center; gap:14px; min-width:0;}}
 .brand-logo {{width:68px; height:68px; flex:none; object-fit:contain; padding:5px;
               border-radius:10px; background:#FFFDF8;}}
 .brand-kicker {{margin:0 0 4px; color:#E9D8AF; font-size:9px; font-weight:700;
                 letter-spacing:.16em; text-transform:uppercase;}}
 h1 {{margin:0; color:#FFFDF8; font-family:Georgia,'Times New Roman',serif;
      font-size:25px; line-height:1.15; overflow-wrap:anywhere;}}
 .brand-tagline {{margin:5px 0 0; color:#F1DDAA; font-family:Georgia,'Times New Roman',serif;
                  font-size:13px; font-style:italic;}}
 .invoice-meta {{display:grid; gap:7px; min-width:160px;}}
 .invoice-meta div {{padding:6px 9px; border:1px solid rgba(216,183,106,.65);
                     border-radius:8px; background:rgba(255,253,248,.08);}}
 .meta-label {{display:block; color:#E9D8AF; font-size:9px; letter-spacing:.1em;
               text-transform:uppercase;}}
 .meta-value {{display:block; margin-top:2px; color:#FFFDF8; font-size:12px;
               font-weight:700; overflow-wrap:anywhere;}}
 .shop-contact {{display:flex; flex-wrap:wrap; align-items:center; gap:5px 10px;
                 padding:9px 24px; color:#5F4848; background:#F8F1E3;
                 border-bottom:1px solid rgba(216,183,106,.55); font-size:10px;}}
 .contact-separator {{color:#B79545;}}
 .invoice-content {{padding:20px 24px 24px;}}
 .customer-card {{margin-bottom:18px; padding:12px 14px; border:1px solid rgba(216,183,106,.62);
                  border-radius:11px; background:#FAF6EF;}}
 .section-heading {{margin:0 0 9px; color:#70232F; font-family:Georgia,'Times New Roman',serif;
                    font-size:17px;}}
 .customer-name {{margin:0 0 4px; color:#3D2024; font-size:14px; font-weight:700;}}
 .customer-details {{display:grid; grid-template-columns:1fr 1fr; gap:4px 16px;}}
 .customer-details p {{margin:0; overflow-wrap:anywhere;}}
 .customer-details b {{color:#70232F;}}
 .items-heading {{margin-top:0; padding-bottom:7px; border-bottom:1px solid #D8B76A;}}
 .item-list {{display:grid; gap:9px;}}
 .item-card {{padding:11px 12px; border:1px solid rgba(216,183,106,.58);
              border-radius:11px; background:#FFFDF8; break-inside:avoid;
              page-break-inside:avoid;}}
 .item-head {{display:flex; justify-content:space-between; align-items:flex-start; gap:12px;}}
 .item-identity {{display:flex; align-items:flex-start; gap:10px; min-width:0;}}
 .product-image {{width:58px; height:58px; flex:none; object-fit:cover;
                  border:1px solid #D8B76A; border-radius:9px;}}
 .item-identity h3 {{margin:0 0 3px; color:#70232F; font-family:Georgia,'Times New Roman',serif;
                     font-size:15px;}}
 .purity {{display:inline-block; padding:2px 7px; color:#735C25; background:#F8F1E3;
           border:1px solid rgba(216,183,106,.65); border-radius:999px;
           font-size:9px; font-weight:700;}}
 .description {{margin:4px 0 0; color:#705B57; font-size:10px; overflow-wrap:anywhere;}}
 .item-total {{min-width:105px; text-align:right;}}
 .item-total span {{display:block; color:#80652D; font-size:9px; font-weight:700;
                    letter-spacing:.08em; text-transform:uppercase;}}
 .item-total strong {{display:block; margin-top:3px; color:#70232F; font-size:15px;
                      font-variant-numeric:tabular-nums; white-space:nowrap;}}
 .item-specs {{display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
               gap:6px; margin-top:10px;}}
 .item-spec {{min-width:0; padding:6px 7px; border-radius:7px; background:#FAF6EF;}}
 .item-spec span {{display:block; color:#80652D; font-size:8px; font-weight:700;
                   letter-spacing:.04em; text-transform:uppercase;}}
 .item-spec strong {{display:block; margin-top:2px; color:#3D2024; font-size:10px;
                     overflow-wrap:anywhere;}}
 .invoice-bottom {{display:grid; grid-template-columns:minmax(0,.8fr) minmax(0,1.3fr);
                   align-items:start; gap:16px; margin-top:16px;}}
 .discount-card {{padding:12px; border:1px solid rgba(216,183,106,.62);
                  border-radius:10px; background:#FAF6EF;}}
 .discount-card h2 {{margin:0 0 8px; color:#70232F; font-family:Georgia,'Times New Roman',serif;
                     font-size:15px;}}
 .discount-detail {{display:flex; justify-content:space-between; gap:10px; padding:5px 0;
                    border-bottom:1px solid rgba(216,183,106,.3);}}
 .discount-detail:last-child {{border-bottom:0;}}
 .discount-detail strong {{color:#3D2024; text-align:right;}}
 .totals-table {{width:100%; border-collapse:collapse;}}
 .totals-table td {{padding:6px 8px; border-bottom:1px solid rgba(216,183,106,.38);
                    vertical-align:top;}}
 .totals-table td:first-child {{color:#4C3738;}}
 .totals-table small {{display:block; margin-top:2px; color:#806B68; font-size:9px;}}
 .totals-table .amount {{width:1%; color:#3D2024; font-weight:600; text-align:right;
                         white-space:nowrap;}}
 .totals-table .deduction .amount {{color:#70232F;}}
 .totals-table .total td {{color:#FFFDF8; background:#70232F; border-top:1px solid #D8B76A;
                           font-size:13px; font-weight:700;}}
 .totals-table .net-payable td {{color:#70232F; font-weight:700;}}
 .totals-table .balance td {{color:#70232F; background:#F8F1E3; border-top:1px solid #D8B76A;
                             font-size:13px; font-weight:700;}}
 .invoice-footer {{margin:18px 0 0; padding-top:10px; border-top:1px solid rgba(216,183,106,.5);
                   color:#80652D; font-family:Georgia,'Times New Roman',serif;
                   font-size:12px; font-style:italic; text-align:center;}}
 .print-button {{display:block; margin:16px auto 0; padding:10px 24px; color:#FFFDF8;
                 background:#70232F; border:1px solid #D8B76A; border-radius:9px;
                 font-size:13px; font-weight:700; cursor:pointer;}}
 .print-button:hover {{background:#54202A;}}
 @media (max-width:640px) {{
     body {{padding:5px;}}
     .invoice {{border-radius:12px;}}
     .invoice-header {{flex-direction:column; padding:15px;}}
     .invoice-meta {{width:100%; grid-template-columns:repeat(2,minmax(0,1fr));}}
     .shop-contact {{padding:9px 15px;}}
     .invoice-content {{padding:14px;}}
     .customer-details {{grid-template-columns:1fr;}}
     .item-specs {{grid-template-columns:repeat(2,minmax(0,1fr));}}
     .invoice-bottom {{grid-template-columns:1fr;}}
 }}
 @media print {{
     html, body {{width:100%; margin:0; padding:0; background:#fff;
                  -webkit-print-color-adjust:exact; print-color-adjust:exact;}}
     .invoice {{width:100%; max-width:none; margin:0; border:0; border-radius:0;
                box-shadow:none; overflow:visible;}}
     .invoice-header {{padding:14px 16px; -webkit-print-color-adjust:exact; print-color-adjust:exact;}}
     .shop-contact, .customer-card, .item-spec, .discount-card {{
         -webkit-print-color-adjust:exact; print-color-adjust:exact;
     }}
     .invoice-content {{padding:14px 16px;}}
     .item-card, .customer-card, .discount-card {{break-inside:avoid; page-break-inside:avoid;}}
     .totals-table tr {{break-inside:avoid; page-break-inside:avoid;}}
     .print-button {{display:none !important;}}
 }}
</style></head><body>
 <div class="invoice">
  <header class="invoice-header">
   <div class="brand">
    {logo_html}
    <div class="brand-copy">
     <p class="brand-kicker">Gold jewellery invoice</p>
     <h1>{display_shop_name}</h1>
     {tagline_html}
    </div>
   </div>
   <div class="invoice-meta">
    <div><span class="meta-label">Invoice number</span><strong class="meta-value">{escape(bill_no)}</strong></div>
    <div><span class="meta-label">Invoice date</span><strong class="meta-value">{escape(today)}</strong></div>
   </div>
  </header>
  {shop_contact_html}
  <main class="invoice-content">
   <section class="customer-card">
    <h2 class="section-heading">Customer details</h2>
    <p class="customer-name">{escape(customer) or "-"}</p>
    <div class="customer-details">
     <p><b>Phone:</b> {escape(phone) or "-"}</p>
     <p><b>Address:</b> {customer_address or "-"}</p>
    </div>
   </section>
   <section>
    <h2 class="section-heading items-heading">Jewellery items</h2>
    <div class="item-list">{''.join(item_rows)}</div>
   </section>
   <div class="invoice-bottom">
    <section class="discount-card">
     <h2>Discount details</h2>
     <div class="discount-detail"><span>Making-charge discount rate</span>
      <strong>{disc_pct:g}%</strong></div>
     <div class="discount-detail"><span>Extra discount entered</span>
      <strong>{money(disc_flat)}</strong></div>
    </section>
    <table class="totals-table" aria-label="Invoice totals">
     <tbody>{summary}</tbody>
    </table>
   </div>
   <p class="invoice-footer">Thank you for choosing us. We appreciate your trust.</p>
  </main>
  <button class="print-button" onclick="window.print()">Print invoice</button>
 </div>
</body></html>
"""
    try:
        st.iframe(bill_html, height="content")
    except AttributeError:                    # older Streamlit versions
        import streamlit.components.v1 as components
        components.html(bill_html, height=800 + 160 *
                        len(cart), scrolling=True)

    st.download_button("⬇️ Download bill (HTML)", bill_html,
                       file_name=f"{bill_no}.html", mime="text/html")

# =====================================================
#  SECTION 8: SAVE BILL / NEW BILL / HISTORY
# =====================================================
b1, b2 = st.columns(2)
if b1.button("💾 Save bill", disabled=not cart):
    items_text = "; ".join(f"{it['desc']} {it['weight']:g}g" for it in cart)
    row = pd.DataFrame([{
        "date": today, "bill_no": bill_no, "customer": customer, "phone": phone, "address": address,
        "items": items_text, "subtotal": round(subtotal, 2), "discount": round(discount, 2),
        "cgst": round(cgst, 2), "sgst": round(sgst, 2), "total": round(total, 2),
        "old_gold_value": round(old_value, 2), "net_payable": round(net_payable, 2),
        "advance": round(advance, 2), "balance": round(balance, 2),
    }])
    row.to_csv(BILLS, mode="a", index=False, header=not BILLS.exists())
    st.success(f"Bill {bill_no} saved!")

if b2.button("🆕 Start a new bill"):
    ss["cart"] = []
    ss["bid"] += 1
    ss["fid"] += 1
    ss["bill_no"] = datetime.datetime.now().strftime("GB%y%m%d%H%M%S")
    st.rerun()

with st.expander("📒 Bill history"):
    if BILLS.exists():
        try:
            st.dataframe(pd.read_csv(BILLS))
        except Exception:
            st.warning(
                "bills.csv has old columns. Rename it to bills_old.csv and save a new bill.")
    else:
        st.info("No bills saved yet.")
