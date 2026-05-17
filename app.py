import streamlit as st
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
import os
import plotly.graph_objects as go

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="SmartCalories", layout="wide")

# =========================
# STYLE (MINIMAL CARD UI)
# =========================
st.markdown("""
<style>
.block-container {padding-top: 2rem;}

.card {
    padding: 20px;
    border-radius: 18px;
    background: white;
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    text-align: center;
    margin-bottom: 10px;
}

.card-title {
    font-size: 14px;
    color: #6b7280;
}

.card-value {
    font-size: 26px;
    font-weight: bold;
    color: #111827;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SESSION STATE
# =========================
defaults = {
    "prediction": 0,
    "total_calories": 0,
    "total_protein": 0,
    "selected_foods": [],
    "food_calories_breakdown": {},
    "name": ""
}

for key in defaults:
    if key not in st.session_state:
        st.session_state[key] = defaults[key]

# =========================
# SIDEBAR
# =========================
st.sidebar.title("🔥 SmartCalories")
page = st.sidebar.radio("Navigation", ["User", "Dashboard", "History", "Bulk Scanner"])

# =========================
# LOAD DATA
# =========================
model = joblib.load("best_model.pkl")
scaler = joblib.load("scaler.pkl")

food_df = pd.read_csv("Indian_Food_Nutrition_Processed.csv")
food_df = food_df.rename(columns={
    "Dish Name": "food",
    "Calories (kcal)": "Calories",
    "Protein (g)": "Protein"
})

if not os.path.exists("user_data.csv"):
    pd.DataFrame(columns=["Name","Date","Calories_Burned","Calories_Intake"]).to_csv("user_data.csv", index=False)

# =========================
# USER PAGE
# =========================
if page == "User":

    st.title("👤 User Profile")

    # Ask name first
    if st.session_state.name == "":
        name = st.text_input("Enter your name")
        if name:
            st.session_state.name = name
            st.rerun()
        st.stop()

    st.success(f"Welcome, {st.session_state.name}")

    if st.button("🔄 Change User"):
        st.session_state.name = ""
        st.session_state.selected_foods = []
        st.rerun()

    # Inputs
    col1, col2 = st.columns(2)

    with col1:
        gender = st.selectbox("Gender", ["Male", "Female"])
        age = st.slider("Age", 10, 80, 25)
        height = st.number_input("Height", 140, 210, 170)

    with col2:
        weight = st.number_input("Weight", 40, 150, 70)
        duration = st.slider("Exercise", 5, 120, 30)
        heart_rate = st.slider("Heart Rate", 60, 200, 100)

    temp = st.slider("Body Temp", 35.0, 42.0, 37.0)

    # Predict
    if st.button("🔥 Predict Calories"):
        data = scaler.transform([[1 if gender=="Male" else 0, age, height, weight, duration, heart_rate, temp]])
        st.session_state.prediction = model.predict(data)[0]

    # Prediction Card
    if st.session_state.prediction:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">🔥 Calories Burned</div>
            <div class="card-value">{st.session_state.prediction:.0f}</div>
        </div>
        """, unsafe_allow_html=True)

    # FOOD
    st.subheader("🍽️ Food")

    search = st.text_input("Search food")
    filtered = food_df[food_df["food"].str.contains(search, case=False, na=False)]

    selected = st.multiselect("Select food", filtered["food"])

    if st.button("➕ Add Food"):
        for f in selected:
            if f not in st.session_state.selected_foods:
                st.session_state.selected_foods.append(f)

    quantities = {}
    for food in st.session_state.selected_foods:
        quantities[food] = st.number_input(food, 10, 500, 100, key=food)

    # Calculate
    if st.button("🍽️ Calculate"):
        total_cal, total_pro, breakdown = 0, 0, {}

        for food, qty in quantities.items():
            row = food_df[food_df["food"] == food].iloc[0]
            cal = (row["Calories"]/100)*qty
            pro = (row["Protein"]/100)*qty

            total_cal += cal
            total_pro += pro
            breakdown[food] = cal

        st.session_state.total_calories = total_cal
        st.session_state.total_protein = total_pro
        st.session_state.food_calories_breakdown = breakdown

    # =========================
    # NUTRITION (ONLY USER PAGE)
    # =========================
    st.subheader("🥗 Nutrition")

    c1, c2 = st.columns(2)

    c1.markdown(f"<div class='card'><div class='card-title'>Calories</div><div class='card-value'>{st.session_state.total_calories:.0f}</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='card'><div class='card-title'>Protein</div><div class='card-value'>{st.session_state.total_protein:.0f} g</div></div>", unsafe_allow_html=True)

    # =========================
    # SAVE BUTTON (ONLY USER PAGE)
    # =========================
    st.markdown("### 💾 Save")

    if st.button("💾 Save Data"):

        if st.session_state.total_calories == 0:
            st.warning("⚠️ Calculate calories first")
        else:
            new = pd.DataFrame([{
                "Name": st.session_state.name,
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Calories_Burned": st.session_state.prediction,
                "Calories_Intake": st.session_state.total_calories
            }])

            new.to_csv("user_data.csv", mode='a', header=False, index=False)
            st.success("✅ Data Saved Successfully!")

# =========================
# DASHBOARD
# =========================
elif page == "Dashboard":

    st.title("📊 Dashboard")

    burn = st.session_state.prediction
    intake = st.session_state.total_calories
    balance = intake - burn

    c1, c2, c3 = st.columns(3)

    c1.markdown(f"<div class='card'><div class='card-title'>Burned</div><div class='card-value'>{burn:.0f}</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='card'><div class='card-title'>Intake</div><div class='card-value'>{intake:.0f}</div></div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='card'><div class='card-title'>Balance</div><div class='card-value'>{balance:.0f}</div></div>", unsafe_allow_html=True)

    st.plotly_chart(go.Figure(data=[go.Bar(x=["Burned","Intake"], y=[burn, intake])]), use_container_width=True)

    # Pie + Top Foods
    if st.session_state.food_calories_breakdown:
        foods = list(st.session_state.food_calories_breakdown.keys())
        values = list(st.session_state.food_calories_breakdown.values())

        st.plotly_chart(go.Figure(data=[go.Pie(labels=foods, values=values, hole=0.4)]), use_container_width=True)

        st.subheader("🏆 Top Foods")
        top = sorted(st.session_state.food_calories_breakdown.items(), key=lambda x: x[1], reverse=True)[:2]

        cols = st.columns(2)
        for i, (f, cal) in enumerate(top):
            cols[i].markdown(f"<div class='card'><div class='card-title'>{f}</div><div class='card-value'>{cal:.0f} kcal</div></div>", unsafe_allow_html=True)

# =========================
# HISTORY
# =========================
elif page == "History":

    st.title("📜 History")
    df = pd.read_csv("user_data.csv")

    if st.session_state.name:
        st.dataframe(df[df["Name"] == st.session_state.name])
    else:
        st.warning("Enter name first")

# =========================
# BULK SCANNER
# =========================
elif page == "Bulk Scanner":

    st.title("📂 Bulk Scanner")

    # =========================
    # SAMPLE DATA
    # =========================
    sample_df = pd.DataFrame({
        "food": ["rice", "dal", "chicken"],
        "quantity": [200, 150, 250]
    })

    # CSV + JSON sample
    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "⬇️ Download CSV Sample",
            sample_df.to_csv(index=False),
            "sample.csv",
            "text/csv"
        )

    with col2:
        st.download_button(
            "⬇️ Download JSON Sample",
            sample_df.to_json(orient="records", indent=2),
            "sample.json",
            "application/json"
        )

    st.markdown("---")

    # =========================
    # FILE UPLOAD
    # =========================
    uploaded_file = st.file_uploader(
        "Upload CSV or JSON",
        type=["csv", "json"]
    )

    # =========================
    # PROCESS FILE
    # =========================
    if uploaded_file:

        # Detect type
        file_type = uploaded_file.name.split(".")[-1]

        try:
            # CSV
            if file_type == "csv":
                df = pd.read_csv(uploaded_file)

            # JSON
            elif file_type == "json":
                df = pd.read_json(uploaded_file)

            # Lowercase columns
            df.columns = df.columns.str.lower()

            total_cal = 0
            total_pro = 0
            results = []

            for _, row in df.iterrows():

                food_name = str(row["food"]).lower()
                qty = float(row["quantity"])

                match = food_df[
                    food_df["food"].str.contains(food_name, case=False, na=False)
                ]

                if not match.empty:

                    matched_food = match.iloc[0]

                    cal = (matched_food["Calories"] / 100) * qty
                    pro = (matched_food["Protein"] / 100) * qty

                    total_cal += cal
                    total_pro += pro

                    results.append({
                        "Food": matched_food["food"],
                        "Quantity": qty,
                        "Calories": round(cal, 1),
                        "Protein": round(pro, 1)
                    })

            # =========================
            # RESULTS
            # =========================
            st.success(f"🔥 Total Calories: {total_cal:.0f}")
            st.info(f"💪 Total Protein: {total_pro:.0f} g")

            result_df = pd.DataFrame(results)

            st.dataframe(result_df, use_container_width=True)

            # Save session
            st.session_state.total_calories = total_cal
            st.session_state.total_protein = total_pro

        except Exception as e:
            st.error(f"Error reading file: {e}")