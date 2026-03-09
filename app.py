from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import numpy as np

app = Flask(__name__)
app.secret_key = "healthsecret"

# Load Random Forest model
model = joblib.load("hypertension_model.pkl")

def get_db():
    return sqlite3.connect("database.db")

# --- Authentication ---
@app.route('/')
def login():
    return render_template("login.html")

@app.route('/login', methods=['POST'])
def do_login():
    user = request.form['username']
    password = request.form['password']

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (user,password))
    result = cursor.fetchone()

    if result:
        session['user'] = user
        return redirect('/home')
    else:
        return render_template("login.html", error="Login Failed")

@app.route('/register')
def register():
    return render_template("register.html")

@app.route('/create', methods=['POST'])
def create():
    user = request.form['username']
    password = request.form['password']

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO users VALUES (?,?)", (user,password))
        db.commit()
    except sqlite3.IntegrityError:
        return render_template("register.html", error="Username already exists")

    # Automatically log in the new user
    session['user'] = user
    return redirect('/home')  # redirect directly to home page

@app.route('/home')
def home():
    if 'user' in session:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM prediction_history WHERE username=?", (session['user'],))
        history = cursor.fetchall()
        return render_template("home.html", username=session['user'], history=history)
    return redirect('/')

@app.route('/check')
def check():
    if 'user' not in session:
        return redirect('/')
    return render_template("check.html")

# --- Forward/Backward HMM-like risk ---
def compute_hmm_risk(features):
    states = []
    if features['age'] < 30: states.append(0)
    elif features['age'] < 50: states.append(1)
    else: states.append(2)
    states.append(features['genetic'])
    states.append(features['smoking'])
    states.append(features['alcohol'])
    if features['stress'] <= 3: states.append(0)
    elif features['stress'] <= 7: states.append(1)
    else: states.append(2)
    if 7 <= features['sleep'] <= 8: states.append(0)
    elif 5 <= features['sleep'] <= 10: states.append(1)
    else: states.append(2)
    states.append(0 if features['exercise']==1 else 2)
    if features['bmi'] < 18.5: states.append(1)
    elif features['bmi'] < 25: states.append(0)
    elif features['bmi'] < 30: states.append(1)
    else: states.append(2)
    high_risk_count = sum([1 for s in states if s==2])
    total = len(states)
    risk_percentage = round((high_risk_count / total) * 100, 2)
    return risk_percentage, risk_percentage

# --- Prediction ---
@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect('/')

    features = {
        'age': int(request.form['age']),
        'genetic': int(request.form['genetic']),
        'smoking': int(request.form['smoking']),
        'alcohol': int(request.form['alcohol']),
        'stress': int(request.form['stress']),
        'sleep': float(request.form['sleep']),
        'exercise': int(request.form['exercise']),
        'bmi': float(request.form['bmi'])
    }

    data = np.array([[features['age'], features['genetic'], features['smoking'],
                      features['alcohol'], features['stress'], features['sleep'],
                      features['exercise'], features['bmi']]])
    result = model.predict(data)
    output = "High Risk of Hypertension" if result[0]==1 else "Low Risk of Hypertension"

    forward_score, backward_score = compute_hmm_risk(features)

    # Save history
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
    INSERT INTO prediction_history
    (username, age, genetic, smoking, alcohol, stress, sleep, exercise, bmi, result)
    VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (
        session['user'],
        features['age'],
        features['genetic'],
        features['smoking'],
        features['alcohol'],
        features['stress'],
        features['sleep'],
        features['exercise'],
        features['bmi'],
        output
    ))
    db.commit()

    return render_template("result.html", result=output,
                           forward_score=forward_score,
                           backward_score=backward_score)

# --- Delete prediction history ---
@app.route('/delete_history/<int:id>')
def delete_history(id):
    if 'user' in session:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM prediction_history WHERE id=? AND username=?", (id, session['user']))
        db.commit()
    return redirect('/home')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__=="__main__":
    app.run(debug=True)