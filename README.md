SmartCalories
Project Overview

SmartCalories is an interactive web application developed using Python and Streamlit. It combines machine learning-based calorie prediction with food nutrition analysis and calorie intake tracking.

Key Features

Calorie Prediction: Predicts calories burned using a trained machine learning model.

Food Nutrition Analysis: Provides calorie and protein information for Indian food items.

Calorie Tracking: Tracks daily calorie intake and burned calories.

Interactive Dashboard: Displays calorie and nutrition summaries.

History Tracking: Maintains user calorie tracking records.

Bulk Scanner: Supports bulk food-related analysis.

Technologies Used

Python

Streamlit

Pandas

NumPy

Scikit-learn

Plotly

Joblib

Machine Learning

Project Structure

app.py – Main Streamlit application

model.py – Machine learning model implementation

best_model.pkl – Trained model

scaler.pkl – Feature scaler

requirements.txt – Python dependencies

Indian_Food_Nutrition_Processed.csv – Food nutrition dataset

calories.csv – Calorie dataset

Installation and Execution

Clone the repository:

git clone https://github.com/ashvani0813/SmartCalories-app.git

Navigate to the project directory:

cd SmartCalories-app

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py

Author

Ashvani Kumar

GitHub: https://github.com/ashvani0813
