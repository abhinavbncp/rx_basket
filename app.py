import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="RxBasket | Generic & Margin Simulator", layout="centered"
)
st.title("💊 RxBasket: Generic Switch & Margin Simulator")
st.caption(
    "Compare branded monthly prescriptions against Jan Aushadhi equivalents."
)
st.warning(
    "⚠️ **Medical Notice:** Before changing any dose or prescription, always"
    " consult a registered doctor or licensed pharmacist."
)


# Load dataset safely
@st.cache_data
def load_data():
  return pd.read_csv("jan-aushadhi-brand-savings-list.csv")


df = load_data()

# Store custom unlisted medicines across reruns
if "custom_drugs" not in st.session_state:
  st.session_state.custom_drugs = []

# --- SHARED PRESCRIPTION BUILDER ---
st.subheader("Step 1: Build Monthly Prescription Basket")

selected_drugs = st.multiselect(
    "Search & select medicines from the 362-brand database:",
    options=df["Brand Name"].tolist(),
    default=["Dolo 650"],
)

basket = []

# Add database selections
for drug in selected_drugs:
  row = df[df["Brand Name"] == drug].iloc[0]
  b_mrp = float(row["Brand MRP (₹)"])
  g_mrp = float(row["Jan Aushadhi Price (₹)"])
  pack_size = str(row["Pack Size"])

  strips = st.number_input(
      f"**{drug}** ({row['Active Salt']}) | Pack: **{pack_size}** | Branded:"
      f" ₹{b_mrp:.2f} vs. Jan Aushadhi: ₹{g_mrp:.2f} — Strips/month:",
      min_value=1,
      max_value=30,
      value=2,
      key=f"db_{drug}",
  )
  basket.append({
      "Medicine": drug,
      "Active Salt": row["Active Salt"],
      "Pack Size": pack_size,
      "Strips/Mo": strips,
      "Branded MRP (₹)": b_mrp,
      "Jan Aushadhi MRP (₹)": g_mrp,
      "Branded Bill (₹)": round(b_mrp * strips, 2),
      "Jan Aushadhi Bill (₹)": round(g_mrp * strips, 2),
  })

# Add unlisted medicines (supports multiple custom entries)
with st.expander(
    "➕ Add Medicine Not Listed in Database (e.g., CTD 12.5, Roxid 150)"
):
  with st.form("custom_drug_form", clear_on_submit=True):
    c1, c2, c3 = st.columns([2, 2, 1.5])
    c_name = c1.text_input("Brand Name (e.g., CTD 12.5)")
    c_salt = c2.text_input("Active Salt (e.g., Chlorthalidone 12.5mg)")
    c_pack = c3.text_input("Pack Size", value="10 Tablets")

    c4, c5, c6 = st.columns(3)
    c_b_mrp = c4.number_input(
        "Branded Strip MRP (₹)", min_value=0.0, step=1.0, format="%.2f"
    )
    c_g_mrp = c5.number_input(
        "Jan Aushadhi MRP (₹)", min_value=0.0, step=1.0, format="%.2f"
    )
    c_strips = c6.number_input("Strips/Month", min_value=1, max_value=30, value=2)

    submitted = st.form_submit_button("Add to Prescription")
    if submitted:
      if c_name.strip() and c_b_mrp > 0:
        st.session_state.custom_drugs.append({
            "Medicine": f"{c_name.strip()} (Custom)",
            "Active Salt": c_salt.strip() if c_salt.strip() else "Not specified",
            "Pack Size": c_pack.strip() if c_pack.strip() else "1 Strip",
            "Strips/Mo": c_strips,
            "Branded MRP (₹)": c_b_mrp,
            "Jan Aushadhi MRP (₹)": c_g_mrp,
            "Branded Bill (₹)": round(c_b_mrp * c_strips, 2),
            "Jan Aushadhi Bill (₹)": round(c_g_mrp * c_strips, 2),
        })
        st.success(f"Added {c_name.strip()} ({c_pack.strip()}) to basket.")
      else:
        st.warning("Please enter a medicine name and a Branded MRP above ₹0.")

  if st.session_state.custom_drugs:
    st.write(
        f"**Custom medicines added:** {len(st.session_state.custom_drugs)}"
    )
    if st.button("Clear Custom Medicines"):
      st.session_state.custom_drugs = []
      st.rerun()

# Merge custom entries into main basket
basket.extend(st.session_state.custom_drugs)

# --- SEPARATE INTERFACES ---
if basket:
  st.divider()
  res_df = pd.DataFrame(basket)
  res_df["Monthly Saving (₹)"] = (
      res_df["Branded Bill (₹)"] - res_df["Jan Aushadhi Bill (₹)"]
  )

  total_b = res_df["Branded Bill (₹)"].sum()
  total_g = res_df["Jan Aushadhi Bill (₹)"].sum()
  monthly_save = total_b - total_g
  annual_save = monthly_save * 12
  save_pct = (monthly_save / total_b * 100) if total_b > 0 else 0

  tab_patient, tab_retailer = st.tabs(
      ["🧑 Patient / Consumer View", "🏪 Retail Chemist View"]
  )

  # TAB 1: PATIENT / CONSUMER INTERFACE
  with tab_patient:
    st.subheader("Monthly Out-of-Pocket Savings")
    p1, p2, p3 = st.columns(3)
    p1.metric("Branded Monthly Bill", f"₹{total_b:,.2f}")
    p2.metric("Jan Aushadhi Bill", f"₹{total_g:,.2f}")
    p3.metric(
        "Annual Savings",
        f"₹{annual_save:,.2f}",
        f"{save_pct:.1f}% saved/mo",
    )

    st.write("**Itemized Prescription Comparison**")
    patient_cols = [
        "Medicine",
        "Active Salt",
        "Pack Size",
        "Strips/Mo",
        "Branded Bill (₹)",
        "Jan Aushadhi Bill (₹)",
        "Monthly Saving (₹)",
    ]
    st.dataframe(
        res_df[patient_cols], use_container_width=True, hide_index=True
    )

  # TAB 2: RETAIL CHEMIST INTERFACE
  with tab_retailer:
    st.subheader("Chemist Margin & Volume Trade-Off Simulator")
    st.caption(
        "Model how switching a chronic basket affects per-patient rupee"
        " gross profit."
    )

    m1, m2 = st.columns(2)
    b_margin = m1.slider("Branded Retailer Margin (%)", 10, 35, 20)
    g_margin = m2.slider("Jan Aushadhi Retailer Margin (%)", 10, 40, 20)

    b_profit = total_b * (b_margin / 100)
    g_profit = total_g * (g_margin / 100)
    profit_diff = g_profit - b_profit

    r1, r2, r3 = st.columns(3)
    r1.metric("Branded Gross Profit", f"₹{b_profit:,.2f}")
    r2.metric(
        "Generic Gross Profit",
        f"₹{g_profit:,.2f}",
        f"₹{profit_diff:,.2f}",
    )

    # Calculate volume multiplier needed to match branded rupee profit
    if g_profit > 0:
      vol_multiplier = b_profit / g_profit
      r3.metric("Break-Even Volume", f"{vol_multiplier:.1f}x patients")
    else:
      r3.metric("Break-Even Volume", "N/A")

    st.info(
        f"💡 **Business Insight:** At a {g_margin}% generic margin, a"
        f" chemist earns **₹{g_profit:,.2f}** per basket vs."
        f" **₹{b_profit:,.2f}** on branded drugs—requiring roughly"
        f" **{vol_multiplier:.1f}x** customer volume (or higher footfall"
        " retention) to match total rupee profit."
        if g_profit > 0
        else "Adjust generic prices above ₹0 to view unit economics."
    )

    retailer_df = res_df.copy()
    retailer_df["Branded Profit (₹)"] = (
        retailer_df["Branded Bill (₹)"] * (b_margin / 100)
    ).round(2)
    retailer_df["Generic Profit (₹)"] = (
        retailer_df["Jan Aushadhi Bill (₹)"] * (g_margin / 100)
    ).round(2)
    st.dataframe(
        retailer_df[[
            "Medicine",
            "Pack Size",
            "Branded Bill (₹)",
            "Branded Profit (₹)",
            "Jan Aushadhi Bill (₹)",
            "Generic Profit (₹)",
        ]],
        use_container_width=True,
        hide_index=True,
    )
else:
  st.info(
      "Select at least one medicine from the database or add a custom"
      " medicine above."
  )

st.divider()
st.caption(
    "**For educational use only.** • Built by **Abhinav Singh** | FY B.Pharm,"
    " SVKM's BNCP (Mumbai) • Launched: Dec 13, 2026 • Built with AI-assisted"
    " coding • [GitHub](https://github.com/abhinavbncp/rx_basket)"
)
