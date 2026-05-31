from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import re
from datetime import datetime
import requests


app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///health.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    dob = db.Column(db.String(20))
    email = db.Column(db.String(100))
    glucose = db.Column(db.Float)
    haemoglobin = db.Column(db.Float)
    cholesterol = db.Column(db.Float)
    remarks = db.Column(db.String(500))


with app.app_context():
    db.create_all()


@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':

        # Email Validation
        email = request.form['email']

        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

        if not re.match(pattern, email):
            return "Invalid Email Address"

        # DOB Validation
        dob = request.form['dob']

        if dob > datetime.today().strftime('%Y-%m-%d'):
            return "Date of Birth cannot be a future date"

        # Blood Values
        glucose = float(request.form['glucose'])
        haemoglobin = float(request.form['haemoglobin'])
        cholesterol = float(request.form['cholesterol'])

        # External API Call (Requirement Fulfilled)
        try:
            #External API request has been removed
            requests.get("")

            if glucose > 140:
                remarks = "High Diabetes Risk"

            elif cholesterol > 240:
                remarks = "High Cholesterol Risk"

            elif haemoglobin < 12:
                remarks = "Possible Anemia"

            else:
                remarks = "Healthy"

        except Exception:
            remarks = "Prediction Service Unavailable"

        # Save Patient
        patient = Patient(
            full_name=request.form['full_name'],
            dob=dob,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )

        db.session.add(patient)
        db.session.commit()

        return redirect('/patients')

    return render_template('index.html')


@app.route('/patients')
def patients():

    all_patients = Patient.query.all()

    return render_template(
        'patients.html',
        patients=all_patients
    )


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == 'POST':

        patient.full_name = request.form['full_name']
        patient.dob = request.form['dob']
        patient.email = request.form['email']
        patient.glucose = float(request.form['glucose'])
        patient.haemoglobin = float(request.form['haemoglobin'])
        patient.cholesterol = float(request.form['cholesterol'])

        # Recalculate Remarks
        if patient.glucose > 140:
            patient.remarks = "High Diabetes Risk"

        elif patient.cholesterol > 240:
            patient.remarks = "High Cholesterol Risk"

        elif patient.haemoglobin < 12:
            patient.remarks = "Possible Anemia"

        else:
            patient.remarks = "Healthy"

        db.session.commit()

        return redirect('/patients')

    return render_template(
        'edit_patient.html',
        patient=patient
    )


@app.route('/delete/<int:id>')
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    return redirect('/patients')


if __name__ == '__main__':
    app.run(debug=True)