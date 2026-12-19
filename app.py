import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# 1. Page Configuration
st.set_page_config(
    page_title="Bank Term Deposit Campaign Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)


# 2. Load & Order Data (Cached for speed)
@st.cache_data
def load_data():
  # Uses your pre-cleaned dataset from the repo
  df = pd.read_csv("bank_cleaned.csv")

  # Enforce chronological month order
  month_order = [
      "jan",
      "feb",
      "mar",
      "apr",
      "may",
      "jun",
      "jul",
      "aug",
      "sep",
      "oct",
      "nov",
      "dec",
  ]
  df["month"] = pd.Categorical(
      df["month"].str.lower(), categories=month_order, ordered=True
  )

  # Enforce logical balance band order
  balance_order = ["negative", "0-1k", "1k-5k", "5k-20k", "20k+"]
  if "balance_group" in df.columns:
    df["balance_group"] = pd.Categorical(
        df["balance_group"], categories=balance_order, ordered=True
    )

  return df


df = load_data()

# 3. Sidebar Filters
st.sidebar.header("Campaign Segment Filters")

selected_jobs = st.sidebar.multiselect(
    "Job Segment (Leave empty for all)",
    options=sorted(df["job"].unique()),
    default=[],
)

selected_edu = st.sidebar.multiselect(
    "Education Level",
    options=sorted(df["education"].unique()),
    default=sorted(df["education"].unique()),
)

selected_contact = st.sidebar.multiselect(
    "Contact Channel",
    options=sorted(df["contact"].unique()),
    default=sorted(df["contact"].unique()),
)

selected_housing = st.sidebar.multiselect(
    "Housing Loan",
    options=sorted(df["housing"].unique()),
    default=sorted(df["housing"].unique()),
)

# Apply Filters
filtered_df = df[
    (df["education"].isin(selected_edu))
    & (df["contact"].isin(selected_contact))
    & (df["housing"].isin(selected_housing))
]
if selected_jobs:
  filtered_df = filtered_df[filtered_df["job"].isin(selected_jobs)]

# 4. Header & Top KPI Metrics
st.title("Bank Marketing Campaign Analytics")
st.markdown(
    "Investigating drivers of **term deposit subscriptions** across **11,162"
    " telemarketing contacts**: customer demographics, campaign timing, call"
    " quality, and prior campaign history."
)

sub_rate = (
    filtered_df["deposit_flag"].mean() * 100 if len(filtered_df) > 0 else 0
)
avg_dur_yes = (
    filtered_df[filtered_df["deposit_flag"] == 1]["duration_min"].mean()
    if len(filtered_df) > 0
    else 0
)
avg_dur_no = (
    filtered_df[filtered_df["deposit_flag"] == 0]["duration_min"].mean()
    if len(filtered_df) > 0
    else 0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Contacts", f"{len(filtered_df):,}")
k2.metric(
    "Subscription Rate",
    f"{sub_rate:.1f}%",
    delta=f"{sub_rate - 47.4:+.1f}% vs overall",
)
k3.metric("Avg Call (Subscribers)", f"{avg_dur_yes:.2f} min")
k4.metric("Avg Call (Non-Subscribers)", f"{avg_dur_no:.2f} min")

st.divider()

# 5. Organized Analytical Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Customer Profile (Job & Balance)",
    "Campaign Timing (Volume vs. Rate)",
    "Call Quality vs. Frequency",
    "Prior Campaign & Channel Matrix",
])

# --- TAB 1: CUSTOMER PROFILE ---
with tab1:
  c1, c2 = st.columns(2)

  with c1:
    st.subheader("Subscription Rate by Job Segment")
    job_perf = (
        filtered_df.groupby("job", observed=False)["deposit_flag"]
        .agg(["mean", "count"])
        .reset_index()
    )
    job_perf["Rate (%)"] = job_perf["mean"] * 100
    job_perf = job_perf.sort_values("Rate (%)", ascending=True)

    fig_job = px.bar(
        job_perf,
        x="Rate (%)",
        y="job",
        orientation="h",
        text=job_perf["Rate (%)"].map("{:.1f}%".format),
        hover_data={"count": True, "mean": False},
        color="Rate (%)",
        color_continuous_scale="Teal",
        labels={"job": "", "count": "Total Contacts"},
    )
    fig_job.add_vline(
        x=47.4, line_dash="dash", annotation_text="47.4% Baseline"
    )
    fig_job.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_job, use_container_width=True)

  with c2:
    st.subheader("Subscription Rate by Account Balance Band")
    bal_perf = (
        filtered_df.groupby("balance_group", observed=False)["deposit_flag"]
        .agg(["mean", "count"])
        .reset_index()
    )
    bal_perf["Rate (%)"] = bal_perf["mean"] * 100

    fig_bal = px.bar(
        bal_perf,
        x="balance_group",
        y="Rate (%)",
        text=bal_perf["Rate (%)"].map("{:.1f}%".format),
        hover_data={"count": True, "mean": False},
        color="Rate (%)",
        color_continuous_scale="Blues",
        labels={"balance_group": "Account Balance Band"},
    )
    fig_bal.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_bal, use_container_width=True)

  st.info(
      "**Key Finding:** **Students (74.7%)** and **Retirees (66.3%)** convert"
      " at nearly double the rate of **Blue-Collar (36.4%)** and"
      " **Entrepreneur (37.5%)** clients. Tertiary-educated clients also"
      " convert higher (54.1% vs. 39.4% primary)."
  )

# --- TAB 2: CAMPAIGN TIMING ---
with tab2:
  st.subheader("Monthly Outreach Volume vs. Conversion Rate")
  month_perf = (
      filtered_df.groupby("month", observed=False)["deposit_flag"]
      .agg(Rate="mean", Volume="count")
      .reset_index()
      .sort_values("month")
  )
  month_perf["Conversion Rate (%)"] = month_perf["Rate"] * 100

  m1, m2 = st.columns(2)
  with m1:
    fig_m_rate = px.line(
        month_perf,
        x="month",
        y="Conversion Rate (%)",
        markers=True,
        title="Subscription Rate (%) by Month",
        labels={"month": "Month"},
    )
    fig_m_rate.update_traces(line_color="#2ca02c", line_width=3)
    st.plotly_chart(fig_m_rate, use_container_width=True)

  with m2:
    fig_m_vol = px.bar(
        month_perf,
        x="month",
        y="Volume",
        title="Total Call Volume by Month",
        labels={"month": "Month", "Volume": "Number of Contacts"},
        color_discrete_sequence=["#7f7f7f"],
    )
    st.plotly_chart(fig_m_vol, use_container_width=True)

  st.warning(
      "**Timing Mismatch:** **May** has the highest call volume by far, yet"
      " the lowest conversion rate (**32.8%**). Meanwhile, **December (90.9%)**"
      " and **March (89.9%)** convert nearly **3x higher** with far fewer"
      " calls."
  )

# --- TAB 3: CALL QUALITY VS FREQUENCY ---
with tab3:
  col_q1, col_q2 = st.columns(2)

  with col_q1:
    st.subheader("Call Duration (Minutes) by Outcome")
    fig_dur = px.box(
        filtered_df,
        x="deposit",
        y="duration_min",
        color="deposit",
        points=False,
        labels={
            "deposit": "Subscribed?",
            "duration_min": "Call Duration (Minutes)",
        },
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
    )
    fig_dur.update_layout(showlegend=False)
    st.plotly_chart(fig_dur, use_container_width=True)

  with col_q2:
    st.subheader("Average Contacts (Campaign Dials) by Outcome")
    camp_avg = (
        filtered_df.groupby("deposit")
        .agg(
            Avg_Contacts=("campaign", "mean"),
            Avg_Duration=("duration_min", "mean"),
        )
        .reset_index()
    )
    fig_camp = px.bar(
        camp_avg,
        x="deposit",
        y="Avg_Contacts",
        color="deposit",
        text=camp_avg["Avg_Contacts"].map("{:.2f} calls".format),
        labels={
            "deposit": "Subscribed?",
            "Avg_Contacts": "Avg Contacts per Client",
        },
        color_discrete_map={"yes": "#2ca02c", "no": "#d62728"},
    )
    fig_camp.update_layout(showlegend=False)
    st.plotly_chart(fig_camp, use_container_width=True)

  st.success(
      "**Quality Over Quantity:** Subscribers averaged **~8.95 minutes** per"
      " call vs. **~3.72 minutes** for non-subscribers, while requiring"
      " **fewer repeat calls** (**2.14** vs. **2.84**). Aggressive repeat"
      " dialing yields diminishing returns."
  )

# --- TAB 4: PRIOR CAMPAIGN & CHANNEL MATRIX ---
with tab4:
  st.subheader("Conversion Rate (%): Contact Channel × Prior Campaign Outcome")

  pivot_matrix = (
      filtered_df.pivot_table(
          index="contact",
          columns="poutcome",
          values="deposit_flag",
          aggfunc="mean",
      )
      * 100
  )

  fig_heat = px.imshow(
      pivot_matrix,
      text_auto=".1f",
      aspect="auto",
      color_continuous_scale="YlGnBu",
      labels=dict(
          x="Previous Campaign Outcome",
          y="Contact Channel",
          color="Sub Rate (%)",
      ),
  )
  st.plotly_chart(fig_heat, use_container_width=True)

  st.info(
      "**Strongest Predictive Signal:** Clients with a **successful previous"
      " campaign** convert at **91.3%** (vs. **40.7%** for first-time"
      " contacts). Additionally, **cellular (54.3%)** and **telephone"
      " (50.4%)** channels vastly outperform records with **unknown"
      " contact channels (22.6%)**."
  )