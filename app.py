
from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# Load nutrition dataset
df = pd.read_excel("NutriFit_Foods_Dataset.xlsx")


# Homepage – Landing Page
@app.route('/')
def home():
    return render_template('landing.html')


# Nutrition Planner – Input Form
@app.route('/plan')
def plan():
    return render_template('index.html')


# Generate Nutrition Plan
@app.route('/predict', methods=['POST'])
def predict():

    # User Inputs
    gender = request.form['gender']
    age = abs(int(request.form['age']))
    weight = abs(float(request.form['weight']))
    height = abs(float(request.form['height']))
    goal = request.form['goal']
    activity = request.form['activity']

    # Height is received in cm and weight in kg
    height_m = height / 100

    # BMI Calculation
    bmi = weight / (height_m ** 2)

    # BMI Classification
    if bmi < 18.5:
        bmi_category = "Underweight"
    elif bmi < 25:
        bmi_category = "Normal Weight"
    elif bmi < 30:
        bmi_category = "Overweight"
    else:
        bmi_category = "Obese"

    # BMR Calculation (Mifflin-St Jeor)
    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    # Activity Multiplier
    multipliers = {
        "low": 1.2,
        "moderate": 1.55,
        "high": 1.725
    }

    tdee = bmr * multipliers[activity]

    # Goal Calories
    if goal == "muscle_gain":
        calories = tdee + 300
    elif goal == "fat_loss":
        calories = tdee - 400
    else:
        calories = tdee

    # Protein Recommendation
    protein = weight * 2

    # Food Recommendations
    if goal == "muscle_gain":
        foods = df[df['Category'] == 'Muscle Gain'].sort_values(
            by='Protein_100g', ascending=False
        ).head(5)

    elif goal == "fat_loss":
        foods = df[df['Category'] == 'Fat Loss'].sort_values(
            by='Calories_100g', ascending=True
        ).head(5)

    else:
        foods = df[df['Category'] == 'Maintenance'].sort_values(
            by='Protein_100g', ascending=False
        ).head(5)

    # Supplement Recommendations
    if goal == "muscle_gain":
        supplements = ["Whey Protein", "Creatine", "Fish Oil"]

    elif goal == "fat_loss":
        supplements = ["L-Carnitine", "Green Tea Extract", "CLA"]

    else:
        supplements = ["Multivitamin", "Omega-3", "Vitamin D"]

    # Display Results
    return render_template(
        'index.html',
        bmi=round(bmi, 2),
        bmi_category=bmi_category,
        calories=round(calories),
        protein=round(protein),
        foods=foods.to_dict(orient='records'),
        supplements=supplements
    )


if __name__ == '__main__':
    app.run(debug=True)
