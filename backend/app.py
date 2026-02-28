from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rehab.db'
app.config['JWT_SECRET_KEY'] = 'super-secret-key-kazakhstan-2026'
db = SQLAlchemy(app)
jwt = JWTManager(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    iin = db.Column(db.String(12), unique=True, nullable=False)
    fio = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(10), nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer)
    name = db.Column(db.String(100))
    time = db.Column(db.String(20))
    taken = db.Column(db.Boolean, default=False)

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    new_user = User(iin=data['iin'], fio=data['fio'], role='patient', password=data['password'])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"msg": "Patient registered"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(iin=data['login']).first()
    if user and user.password == data['password']:
        token = create_access_token(identity={'id': user.id, 'role': user.role, 'fio': user.fio})
        return jsonify(token=token, role=user.role, fio=user.fio)
    return jsonify({"msg": "Invalid credentials"}), 401

@app.route('/patient/meds', methods=['GET'])
@jwt_required()
def get_meds():
    user = get_jwt_identity()
    meds = Medication.query.filter_by(patient_id=user['id']).all()
    return jsonify([{"id": m.id, "name": m.name, "time": m.time, "taken": m.taken} for m in meds])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)