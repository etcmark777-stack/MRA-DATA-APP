import streamlit as st
import pandas as pd

# === Load and clean data ===
@st.cache_data
def load_data():
    # Load Excel, skipping first 2 header rows
    df = pd.read_excel("Final Assesssment Rating (2).xlsx", sheet_name="Assestment", skiprows=2)
    
    # Rename columns for easier reference
    df.columns = [
        "NO", "EMAIL", "NAME", "ADDRESS", "SCHEDULE", "DATE_OF_BIRTH", "AGE", "SEX",
        "LICENSE_TYPE", "MOBILE_EMAIL", "WRITTEN_SCORE", "WRITTEN_TOTAL", "WRITTEN_PERCENT",
        "PRACTICAL_SCORE", "PRACTICAL_TOTAL", "PRACTICAL_PERCENT", "OTHER_SCORE", "OTHER_TOTAL",
        "OTHER_PERCENT", "DEMO_SCORE", "DEMONSTRATION_PERCENT", "FINAL_TOTAL", "FINAL_PERCENT",
        "FINAL_RATING", "CERTIFICATE_DATE_RECEIVED", "EMPTY1", "REMARKS", "EMPTY2", "EMPTY3"
    ]
    
    # Keep only rows with valid NO
    df = df[pd.to_numeric(df["NO"], errors="coerce").notnull()]
    
    # Convert numeric columns
    numeric_cols = ["AGE", "FINAL_RATING", "WRITTEN_PERCENT", "PRACTICAL_PERCENT", "DEMONSTRATION_PERCENT"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    return df

df = load_data()

# === Sidebar Filters ===
st.sidebar.header("Filters")

search_name = st.sidebar.text_input("Search by Name")
schedule_filter = st.sidebar.multiselect("Filter by Schedule", sorted(df["SCHEDULE"].dropna().unique()))
sex_filter = st.sidebar.multiselect("Filter by Sex", sorted(df["SEX"].dropna().unique()))
age_range = st.sidebar.slider("Age Range", int(df["AGE"].min()), int(df["AGE"].max()), (int(df["AGE"].min()), int(df["AGE"].max())))

# Apply filters
filtered_df = df.copy()
if search_name:
    filtered_df = filtered_df[filtered_df["NAME"].str.contains(search_name, case=False, na=False)]
if schedule_filter:
    filtered_df = filtered_df[filtered_df["SCHEDULE"].isin(schedule_filter)]
if sex_filter:
    filtered_df = filtered_df[filtered_df["SEX"].isin(sex_filter)]
filtered_df = filtered_df[(filtered_df["AGE"] >= age_range[0]) & (filtered_df["AGE"] <= age_range[1])]

# === Main title ===
st.title("Final Assessment Rating Dashboard")
st.write(f"Showing **{len(filtered_df)}** of **{len(df)}** records.")

# === Display main table ===
st.dataframe(filtered_df)

# === Summary Statistics ===
st.subheader("Summary Statistics")
st.write(filtered_df[["FINAL_RATING", "AGE"]].describe())

# === Charts ===
st.subheader("Charts")
col1, col2 = st.columns(2)

with col1:
    st.bar_chart(filtered_df.groupby("SCHEDULE")["FINAL_RATING"].mean())

with col2:
    st.bar_chart(filtered_df.groupby("SEX")["FINAL_RATING"].mean())

# === Leaderboard ===
st.subheader("🏆 Leaderboard - Top 10 Final Ratings")

leaderboard = (
    filtered_df.sort_values(by="FINAL_RATING", ascending=False)
    [["NAME", "SCHEDULE", "FINAL_RATING", "AGE", "SEX"]]
    .head(10)
    .reset_index(drop=True)
)

# Add medal emojis
if len(leaderboard) > 0:
    if len(leaderboard) >= 1:
        leaderboard.at[0, "NAME"] = "🥇 " + leaderboard.at[0, "NAME"]
    if len(leaderboard) >= 2:
        leaderboard.at[1, "NAME"] = "🥈 " + leaderboard.at[1, "NAME"]
    if len(leaderboard) >= 3:
        leaderboard.at[2, "NAME"] = "🥉 " + leaderboard.at[2, "NAME"]

# Color top 3 rows
def highlight_top3(row):
    if row.name == 0:
        return ['background-color: gold'] * len(row)
    elif row.name == 1:
        return ['background-color: silver'] * len(row)
    elif row.name == 2:
        return ['background-color: #cd7f32'] * len(row)  # Bronze
    return [''] * len(row)

st.dataframe(leaderboard.style.apply(highlight_top3, axis=1))

# === Download CSV ===
csv = filtered_df.to_csv(index=False)
st.download_button("Download Filtered Data as CSV", csv, "filtered_data.csv", "text/csv")
