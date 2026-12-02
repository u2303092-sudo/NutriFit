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

@app.route('/predict', methods=['POST'])
def predict():

    # User Inputs
    age = abs(int(request.form['age']))
    weight = abs(float(request.form['weight']))
    height = abs(float(request.form['height']))
    goal = request.form['goal']
    activity = request.form['activity']

    # BMR Calculation
    bmr = 10 * weight + 6.25 * height - 5 * age + 5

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

    # Food Recommendations based on goal
    if goal == "muscle_gain":
        foods = df[df['Category'] == 'Muscle Gain'].sort_values(by='Protein_100g', ascending=False).head(5)
    elif goal == "fat_loss":
        foods = df[df['Category'] == 'Fat Loss'].sort_values(by='Calories_100g', ascending=True).head(5)
    else:
        foods = df[df['Category'] == 'Maintenance'].sort_values(by='Protein_100g', ascending=False).head(5)

    # Supplements
    if goal == "muscle_gain":
        supplements = ["Whey Protein", "Creatine", "Fish Oil"]
    elif goal == "fat_loss":
        supplements = ["L-Carnitine", "Green Tea Extract", "CLA"]
    else:
        supplements = ["Multivitamin", "Omega-3", "Vitamin D"]

    return render_template(
        'index.html',
        calories=round(calories),
        protein=round(protein),
        foods=foods.to_dict(orient='records'),
        supplements=supplements
    )

if __name__ == '__main__':
    app.run(debug=True)
