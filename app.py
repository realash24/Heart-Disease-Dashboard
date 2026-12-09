from pathlib import Path
import math

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="BRFSS 2020 Heart Disease Dashboard",
    layout="wide",
)

DATA_FILE = Path(__file__).with_name("heart_2020_cleaned.csv")
AGE_ORDER = [
    "18-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
    "55-59", "60-64", "65-69", "70-74", "75-79", "80 or older",
]
HEALTH_DAY_LABELS = ["0 days", "1-7 days", "8-14 days", "15-30 days"]
HEALTH_DAY_BINS = [-1, 0, 7, 14, 30]
FEATURE_TITLES = {
    "BMI group": "BMI Group",
    "Days with poor physical health": "Days With Poor Physical Health",
    "Days with poor mental health": "Days With Poor Mental Health",
    "Smoking": "Smoking",
    "AlcoholDrinking": "Alcohol Drinking",
    "Stroke": "Stroke",
    "DiffWalking": "Difficulty Walking",
    "PhysicalActivity": "Physical Activity",
    "Diabetic": "Diabetes Status",
    "GenHealth": "General Health",
    "Asthma": "Asthma",
    "KidneyDisease": "Kidney Disease",
    "SkinCancer": "Skin Cancer",
    "AgeCategory": "Age Group",
    "Sex": "Sex",
    "Race": "Race",
}
CATEGORY_ORDERS = {
    "BMI group": ["Underweight", "Healthy", "Overweight", "Obesity I", "Obesity II", "Obesity III"],
    "Days with poor physical health": HEALTH_DAY_LABELS,
    "Days with poor mental health": HEALTH_DAY_LABELS,
    "AgeCategory": AGE_ORDER,
}


@st.cache_data(show_spinner=False)
def load_data():
    """Load BRFSS data and add ordered groups used by the dashboard."""
    data = pd.read_csv(DATA_FILE)
    data["BMI group"] = pd.cut(
        data["BMI"],
        bins=[0, 18.5, 25, 30, 35, 40, float("inf")],
        labels=CATEGORY_ORDERS["BMI group"],
        right=False,
    )
    data["Days with poor physical health"] = pd.cut(
        data["PhysicalHealth"], bins=HEALTH_DAY_BINS, labels=HEALTH_DAY_LABELS
    )
    data["Days with poor mental health"] = pd.cut(
        data["MentalHealth"], bins=HEALTH_DAY_BINS, labels=HEALTH_DAY_LABELS
    )
    return data


st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-color: #0e1117 !important;
        color: #f3f5f7 !important;
    }
    [data-testid="stHeader"] { background: #0e1117; }
    .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3, p, label, [data-testid="stWidgetLabel"] {
        color: #f3f5f7 !important;
    }
    h1 { font-weight: 700; }
    [data-testid="stCaptionContainer"] { color: #b7c1c9 !important; }
    [data-baseweb="select"] > div {
        background-color: #161b22;
        color: #f3f5f7;
        border-color: #46515c;
    }
    [data-baseweb="slider"] > div:first-child > div:last-child {
        background-color: #d66b58 !important;
    }
    [data-baseweb="slider"] [role="slider"] {
        background-color: #d66b58 !important;
        border-color: #d66b58 !important;
    }
    [data-baseweb="slider"] [role="slider"]:focus {
        box-shadow: 0 0 0 2px rgba(214, 107, 88, 0.3) !important;
    }
    [data-testid="stMetric"] {
        background: #161b22;
        border: 1px solid #303943;
        border-left: 4px solid #167d76;
        border-radius: 4px;
        padding: 0.85rem 1rem;
    }
    [data-testid="stMetricLabel"] { color: #b7c1c9 !important; }
    [data-testid="stMetricValue"] { color: #f3f5f7 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

data = load_data()
feature_options = list(FEATURE_TITLES)

st.title("BRFSS 2020 | Heart Disease Patterns")
st.markdown(
    "Explore survey associations across lifestyle and biological factors. "
    "These results are descriptive and do not establish cause and effect."
)

st.subheader("Filters")
first_row = st.columns([1.5, 1])
with first_row[0]:
    feature = st.selectbox(
        "Compare",
        options=feature_options,
        index=feature_options.index("Smoking"),
        format_func=lambda value: FEATURE_TITLES[value],
    )
with first_row[1]:
    sex = st.selectbox("Sex", ["All respondents", "Female", "Male"])

age_range = st.select_slider(
    "Age Group",
    options=AGE_ORDER,
    value=(AGE_ORDER[0], AGE_ORDER[-1]),
)
age_start = AGE_ORDER.index(age_range[0])
age_end = AGE_ORDER.index(age_range[1])

bmi_min = float(math.floor(data["BMI"].min()))
bmi_max = float(math.ceil(data["BMI"].max()))
range_columns = st.columns(2)
with range_columns[0]:
    bmi_range = st.slider(
        "BMI Range",
        min_value=bmi_min,
        max_value=bmi_max,
        value=(bmi_min, bmi_max),
        step=1.0,
        format="%.0f",
    )
with range_columns[1]:
    sleep_range = st.slider(
        "Sleep (Hours)",
        min_value=1,
        max_value=24,
        value=(1, 24),
        step=1,
    )

selected_ages = AGE_ORDER[age_start:age_end + 1]
filtered = data.loc[
    data["BMI"].between(bmi_range[0], bmi_range[1])
    & data["SleepTime"].between(sleep_range[0], sleep_range[1])
    & data["AgeCategory"].isin(selected_ages)
]
if sex != "All respondents":
    filtered = filtered.loc[filtered["Sex"] == sex]

st.subheader("Summary")
if filtered.empty:
    st.info("No respondents match these filters. Widen the selected ranges.")
else:
    cases = int(filtered["HeartDisease"].eq("Yes").sum())
    prevalence = cases / len(filtered) * 100
    metrics = st.columns(3)
    metrics[0].metric("Respondents", f"{len(filtered):,}")
    metrics[1].metric("Heart Disease Cases", f"{cases:,}")
    metrics[2].metric("Prevalence", f"{prevalence:.1f}%")

    summary = (
        filtered.groupby(feature, observed=True)["HeartDisease"]
        .agg(respondents="size", cases=lambda values: values.eq("Yes").sum())
        .reset_index()
    )
    summary["prevalence"] = summary["cases"] / summary["respondents"] * 100
    if feature in CATEGORY_ORDERS:
        summary[feature] = pd.Categorical(
            summary[feature], categories=CATEGORY_ORDERS[feature], ordered=True
        )
        summary = summary.sort_values(feature)
    else:
        summary = summary.sort_values(feature, key=lambda values: values.astype(str))

    display_title = FEATURE_TITLES[feature]
    category_labels = summary[feature].astype(str)
    tick_labels = category_labels.replace({
        "American Indian/Alaskan Native": "American Indian/Alaskan<br>Native"
    })
    customdata = summary[["cases", "respondents"]].to_numpy()
    chart = go.Figure(go.Bar(
        x=category_labels,
        y=summary["prevalence"],
        customdata=customdata,
        marker_color="#167d76",
        hovertemplate=(
            "%{x}<br>Prevalence: %{y:.1f}%"
            "<br>Cases: %{customdata[0]:,.0f}"
            "<br>Respondents: %{customdata[1]:,.0f}<extra></extra>"
        ),
    ))
    chart.update_layout(
        title=f"Heart Disease Prevalence (%) By {display_title}",
        xaxis_title=display_title,
        yaxis_title="Heart Disease Prevalence (%)",
        template="plotly_dark",
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        height=470,
        margin={"l": 65, "r": 25, "t": 75, "b": 80},
    )
    chart.update_xaxes(
        tickangle=0,
        tickmode="array",
        tickvals=category_labels,
        ticktext=tick_labels,
    )

    st.subheader("Prevalence by Group")
    st.plotly_chart(
        chart, theme=None, use_container_width=True, config={"displayModeBar": False}
    )

st.header("Key Findings")
st.markdown(
    "These charts summarize patterns across the full cleaned dataset, independently "
    "of the dashboard filters. They show descriptive survey associations, not causal "
    "estimates. Sleep comparisons focus on 4-10 hours, where respondent counts are "
    "substantial; sample sizes are available on hover."
)

findings = data.copy()
findings["HeartDiseaseFlag"] = findings["HeartDisease"].eq("Yes").astype(int)

age_summary = (
    findings.groupby(["AgeCategory", "Sex"], observed=True)["HeartDiseaseFlag"]
    .agg(respondents="size", cases="sum")
    .reset_index()
)
age_summary["prevalence_pct"] = age_summary["cases"] / age_summary["respondents"] * 100
age_summary["AgeCategory"] = pd.Categorical(
    age_summary["AgeCategory"], categories=AGE_ORDER, ordered=True
)
age_summary = age_summary.sort_values("AgeCategory")

findings_hover = (
    "Cases: %{customdata[0]:,.0f}"
    "<br>Respondents: %{customdata[1]:,.0f}"
    "<br>Prevalence (%): %{customdata[2]:.1f}%<extra></extra>"
)
age_figure = px.line(
    age_summary,
    x="AgeCategory",
    y="prevalence_pct",
    color="Sex",
    markers=True,
    custom_data=["cases", "respondents", "prevalence_pct"],
    title="Heart Disease Prevalence Across Age Groups By Sex",
    labels={"AgeCategory": "Age group", "prevalence_pct": "Prevalence (%)"},
    color_discrete_map={"Female": "#d66b58", "Male": "#167d76"},
)
age_figure.update_traces(
    hovertemplate=findings_hover,
    hoverlabel={
        "bgcolor": "#0e1117",
        "bordercolor": "#ffffff",
        "font": {"color": "#ffffff"},
    },
)
age_figure.update_layout(
    template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#0e1117", height=410
)

sleep_data = findings.loc[findings["SleepTime"].between(4, 10)]
sleep_summary = (
    sleep_data.groupby(["SleepTime", "Sex"], observed=True)["HeartDiseaseFlag"]
    .agg(respondents="size", cases="sum")
    .reset_index()
)
sleep_summary["prevalence_pct"] = (
    sleep_summary["cases"] / sleep_summary["respondents"] * 100
)
sleep_figure = px.line(
    sleep_summary,
    x="SleepTime",
    y="prevalence_pct",
    color="Sex",
    markers=True,
    custom_data=["cases", "respondents", "prevalence_pct"],
    title="Heart Disease Prevalence By Sleep Duration (4-10 Hours)",
    labels={"SleepTime": "Sleep per day (hours)", "prevalence_pct": "Prevalence (%)"},
    color_discrete_map={"Female": "#d66b58", "Male": "#167d76"},
)
sleep_figure.update_traces(
    hovertemplate=findings_hover,
    hoverlabel={
        "bgcolor": "#0e1117",
        "bordercolor": "#ffffff",
        "font": {"color": "#ffffff"},
    },
)
sleep_figure.update_layout(
    template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#0e1117", height=410
)

youngest_rates = age_summary.loc[
    age_summary["AgeCategory"] == AGE_ORDER[0]
].set_index("Sex")["prevalence_pct"]
oldest_rates = age_summary.loc[
    age_summary["AgeCategory"] == AGE_ORDER[-1]
].set_index("Sex")["prevalence_pct"]
st.markdown(
    f"**Ages 18-24:** female prevalence is {youngest_rates['Female']:.1f}% "
    f"and male prevalence is {youngest_rates['Male']:.1f}%. "
    f"**Ages 80+:** female prevalence is {oldest_rates['Female']:.1f}% "
    f"and male prevalence is {oldest_rates['Male']:.1f}%."
)
st.plotly_chart(
    age_figure, theme=None, use_container_width=True, config={"displayModeBar": False}
)
st.plotly_chart(
    sleep_figure, theme=None, use_container_width=True, config={"displayModeBar": False}
)

st.caption(
    "Survey results are group-level descriptions, not an individual risk assessment "
    "or diagnosis. For personal health concerns, consult a qualified health professional."
)

st.header("References")
st.caption(
    "Koushal Kumar, & BP Pande. (2025). BRFSS 2020 Heart Disease Dataset(Cleaned Version) "
    "[Dataset]. Zenodo. https://doi.org/10.5281/zenodo.15336526"
)
st.caption(
    "AI assisted with implementing the interactive dashboard and visualizations; "
    "human judgement for used for dataset selection, defining analysis goals, and "
    "actively shaping the dashboard through iterative review and feedback."
)