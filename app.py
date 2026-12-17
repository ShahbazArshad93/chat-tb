import math
import streamlit as st

# ---------------------------------------------------------------
# PAGE SETTINGS
# ---------------------------------------------------------------
st.set_page_config(page_title="CHAT-TB | QTc Calculator", page_icon="🫀", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #e8f5e9; }
    .title-box {
        background-color: #2e7d32; padding: 20px; border-radius: 12px;
        text-align: center; margin-bottom: 25px;
    }
    .title-box h1, .title-box p { color: #ffffff !important; }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <div class="title-box">
        <h1 style="margin: 0;">🫀 CHAT-TB: ECG QTc Calculator</h1>
        <p style="margin-top: 5px; font-size: 16px;">
            Heart rate, QT and QTc using Fridericia, Bazett, Framingham and Hodges
        </p>
    </div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------
# FORMULAS (each one is a small function)
# qt = QT in milliseconds, rr = RR in seconds, hr = heart rate in bpm
# ---------------------------------------------------------------
def fridericia(qt, rr, hr):
    return qt / (rr ** (1 / 3))


def bazett(qt, rr, hr):
    return qt / math.sqrt(rr)


def framingham(qt, rr, hr):
    return qt + 154 * (1 - rr)


def hodges(qt, rr, hr):
    return qt + 1.75 * (hr - 60)
def qtc_color(qtc):
    if qtc > 500:
        return "#d32f2f"   # red
    elif qtc > 450:
        return "#1565c0"   # blue
    else:
        return "#2e7d32"   # green

FORMULAS = {
    "Fridericia (recommended)": fridericia,
    "Bazett": bazett,
    "Framingham": framingham,
    "Hodges": hodges,
}

# Reference alert limits (confirm against your NTP / programme protocol)
PROLONGED_LIMIT = 450   # ms
HIGH_RISK_LIMIT = 500   # ms
BASELINE_RISE_LIMIT = 60  # ms increase from baseline


# ---------------------------------------------------------------
# INPUT SECTION
# ---------------------------------------------------------------
left_col, right_col = st.columns([1, 1], gap="large")

with left_col:
    with st.container(border=True):
        st.subheader("📋 1. Enter ECG Measurements")

        speed = st.radio(
            "ECG paper speed:",
            ["25 mm/s (standard)", "50 mm/s"],
            horizontal=True,
        )
        ms_per_box = 40 if speed.startswith("25") else 20

        rr_boxes = st.number_input(
            "Small boxes between R wave and next R wave (RR interval):",
            min_value=1.0, max_value=150.0, value=20.0, step=0.5,
        )
        qt_boxes = st.number_input(
            "Small boxes from start of Q to end of T (QT interval):",
            min_value=1.0, max_value=100.0, value=10.0, step=0.5,
        )

        formula_name = st.selectbox("Main formula to use:", list(FORMULAS.keys()))

        use_baseline = st.checkbox("Compare with baseline QTc (optional)")
        baseline = None
        if use_baseline:
            baseline = st.number_input(
                "Baseline QTc (ms):", min_value=200, max_value=700, value=400, step=1
            )

        calculate_btn = st.button("Calculate QTc", type="primary", width="stretch")

with right_col:
    with st.container(border=True):
        st.subheader("📐 ECG Measurement Guide")
        st.image(
    "ecg_guide.png",
    caption="Measure QT from the start of Q to the end of T.",
)
        st.info(
            f"* **Heart rate** = 60000 ÷ (RR boxes × {ms_per_box} ms)"
            f"  (at 25 mm/s this equals 1500 ÷ RR boxes)\n"
            f"* **QT** = QT boxes × {ms_per_box} ms\n"
            f"* **RR (seconds)** = RR boxes × {ms_per_box} ÷ 1000"
        )

# ---------------------------------------------------------------
# CALCULATION
# ---------------------------------------------------------------
if calculate_btn:
    hr = 60000 / (rr_boxes * ms_per_box)
    qt = qt_boxes * ms_per_box
    rr = rr_boxes * ms_per_box / 1000

    results = {name: func(qt, rr, hr) for name, func in FORMULAS.items()}
    main_qtc = results[formula_name]

    st.markdown("---")
    st.subheader("📊 Results")

    c1, c2, c3 = st.columns(3)
    c1.metric("Heart Rate", f"{round(hr)} bpm")
    c2.metric("Uncorrected QT", f"{round(qt)} ms")
    color = qtc_color(main_qtc)
    c3.markdown(
    f"""
    <div style="font-size:14px; color:#555;">QTc ({formula_name.split(' ')[0]})</div>
    <div style="font-size:40px; font-weight:700; color:{color};">{round(main_qtc)} ms</div>
    """,
    unsafe_allow_html=True,
)
    # Alert for the main formula
    if main_qtc > HIGH_RISK_LIMIT:
        st.error("⚠️ **High risk:** QTc is above 500 ms (increased risk of Torsades de Pointes). "
                 "Review the regimen urgently as per protocol.")
    elif main_qtc > PROLONGED_LIMIT:
        st.warning("⚠️ **Prolonged QTc:** above 450 ms. Monitor closely, correct electrolytes "
                   "and repeat the ECG.")
    else:
        st.success("✅ **Within the usual range:** QTc is 450 ms or below.")

    # Baseline comparison
    if baseline is not None:
        change = main_qtc - baseline
        if change > BASELINE_RISE_LIMIT:
            st.error(f"⚠️ QTc increased by **{round(change)} ms** from baseline "
                     f"(more than {BASELINE_RISE_LIMIT} ms).")
        else:
            st.info(f"Change from baseline: **{round(change):+d} ms**")

    # Table with all formulas
    st.subheader("🧮 All formulas compared")
    table = [{"Formula": name, "QTc (ms)": round(value)} for name, value in results.items()]
    st.table(table)

    if hr > 100 or hr < 50:
        st.caption("At heart rates above 100 or below 50 bpm, Bazett gives less reliable "
                   "results. Fridericia is preferred.")

    # Pattern warnings that often mean a measuring mistake
    if hr > 150 or hr < 30:
        st.warning("The heart rate looks unusual. Please re-check the RR box count and the paper speed.")

# ---------------------------------------------------------------
# ADVICE SECTION
# ---------------------------------------------------------------
with st.container(border=True):
    st.subheader("💡 Clinical Advice & Management")
    st.markdown("""
**Advice:**
* Make sure the QT measurement does not include a **U wave**. If it does, re-measure and recalculate.
* If there is no U wave, consider common causes of prolonged QT: electrolyte abnormalities
  (K, Mg, Ca), cardiac causes, central causes, and medications.
* If the QT is short, confirm the measurement and consider short QT syndrome.

**Management:**
* Management depends on the cause of the QT change.
* Minimise QT-prolonging drugs in patients with QT prolongation and use them only after a careful
  risk-benefit assessment.
""")
    st.caption("Decision-support tool only. Alert limits should be confirmed against the NTP Pakistan "
               "programme protocol. Final decisions rest with the treating clinician.")
