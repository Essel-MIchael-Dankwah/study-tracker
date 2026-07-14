import streamlit as st
import pandas as pd
from datetime import date, datetime
import os

# Page Configuration
st.set_page_config(page_title="Weekly Objective Tracker", page_icon="🎯", layout="wide")

# File to store all goals (current and historical)
GOALS_FILE = "study_goals_history.csv"

# --- DATA UTILITIES ---
def load_goals_data():
    if os.path.exists(GOALS_FILE):
        df = pd.read_csv(GOALS_FILE)
        df['Date Added'] = pd.to_datetime(df['Date Added']).dt.date
        df['Completed'] = df['Completed'].astype(bool)
        return df
    return pd.DataFrame(columns=["Date Added", "Week Number", "Subject", "Goal", "Completed"])

def save_goals(df):
    df.to_csv(GOALS_FILE, index=False)

# Get current ISO week number (e.g., "2026-W29" to easily group weeks)
current_date = date.today()
current_week_str = f"{current_date.year}-W{current_date.isocalendar()[1]:02d}"

# Load dataset
goals_df = load_goals_data()

# --- APP HEADER ---
st.title("🎯 Weekly Objective & History Tracker")
st.write("Set your weekly targets, check them off when done, and look back at what you've achieved.")
st.markdown("---")

# --- CURRENT WEEK SECTION ---
st.header(f"📅 Active Objectives (Week: {current_week_str})")

# Split current week into Add Form (left) and Active Checklist (right)
col_add, col_list = st.columns([1, 1.5], gap="large")

with col_add:
    st.subheader("➕ Add a New Objective")
    with st.form("add_goal_form", clear_on_submit=True):
        goal_text = st.text_input("What do you want to accomplish?", placeholder="e.g., Learn French verbs")
        goal_subject = st.selectbox(
            "Subject",
            ["Calculus", "Circuit Analysis", "Python & Scraping", "Machine Learning", "French Grammar", "Other"]
        )
        submit_btn = st.form_submit_button("Add Objective")
        
        if submit_btn and goal_text:
            new_goal = pd.DataFrame([{
                "Date Added": current_date,
                "Week Number": current_week_str,
                "Subject": goal_subject,
                "Goal": goal_text,
                "Completed": False
            }])
            goals_df = pd.concat([goals_df, new_goal], ignore_index=True)
            save_goals(goals_df)
            st.success(f"Added: '{goal_text}'")
            st.rerun()

with col_list:
    st.subheader("📋 This Week's Checklist")
    
    # Filter goals specifically for the current active week
    active_mask = goals_df["Week Number"] == current_week_str
    active_week_goals = goals_df[active_mask]
    
    if not active_week_goals.empty:
        # Loop over active goals and render checkboxes
        for idx, row in active_week_goals.iterrows():
            # Checkbox label showing the subject and the goal
            checkbox_label = f"**{row['Subject']}** : {row['Goal']}"
            
            # Draw checkbox and detect changes
            is_checked = st.checkbox(checkbox_label, value=row['Completed'], key=f"active_{idx}")
            
            if is_checked != row['Completed']:
                # Update the main DataFrame when the checkbox state changes
                goals_df.at[idx, 'Completed'] = is_checked
                save_goals(goals_df)
                st.rerun()
                
        # Simple completion stats for the current week
        total_active = len(active_week_goals)
        completed_active = active_week_goals['Completed'].sum()
        st.markdown(f"**Progress this week:** Completed {completed_active} out of {total_active} tasks.")
    else:
        st.info("No objectives set for this week yet. Add one using the form on the left!")

# --- HISTORICAL ARCHIVE ---
st.markdown("---")
st.header("📜 Historical Archives")
st.write("Filter and review your completed and missed objectives from previous weeks.")

if not goals_df.empty:
    # Get all unique weeks stored in our history to populate a dropdown selector
    all_weeks = sorted(goals_df["Week Number"].unique(), reverse=True)
    
    selected_week = st.selectbox("Select a previous week to view:", all_weeks)
    
    # Filter the data for the selected week
    archive_filtered = goals_df[goals_df["Week Number"] == selected_week].copy()
    
    if not archive_filtered.empty:
        # Map boolean True/False to clean visual markers
        archive_filtered["Status"] = archive_filtered["Completed"].apply(lambda x: "✅ Completed" if x else "❌ Incomplete")
        
        # Display the archived week's checklist in a clean table format
        st.dataframe(
            archive_filtered[["Subject", "Goal", "Status"]], 
            hide_index=True, 
            use_container_width=True
        )
    else:
        st.write("No records found for the selected week.")
else:
    st.info("Your historical archive will start building up once you add and save your objectives.")

# --- DATA RESET ---
st.markdown("---")
with st.expander("⚠️ Danger Zone (Reset App)"):
    if st.button("Delete All Goals & History"):
        if os.path.exists(GOALS_FILE):
            os.remove(GOALS_FILE)
        st.warning("All history has been permanently cleared.")
        st.rerun()