from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    date = db.Column(db.String(50), nullable=False)

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(100), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)

with app.app_context():
    db.create_all()

# Routes
@app.route('/events', methods=['POST'])
def create_event():
    data = request.get_json()
    if not data or 'title' not in data or 'date' not in data:
        return jsonify({"error": "Title and Date are required"}), 400
    
    event = Event(title=data['title'], description=data.get('description', ''), date=data['date'])
    db.session.add(event)
    db.session.commit()
    return jsonify({"message": "Event created successfully", "event_id": event.id}), 201

@app.route('/events', methods=['GET'])
def get_events():
    events = Event.query.all()
    result = [{"id": e.id, "title": e.title, "description": e.description, "date": e.date} for e in events]
    return jsonify(result), 200

@app.route('/register', methods=['POST'])
def register_event():
    data = request.get_json()
    if not data or 'user_name' not in data or 'user_email' not in data or 'event_id' not in data:
        return jsonify({"error": "user_name, user_email, and event_id are required"}), 400
    
    event = Event.query.get(data['event_id'])
    if not event:
        return jsonify({"error": "Event not found"}), 404

    registration = Registration(user_name=data['user_name'], user_email=data['user_email'], event_id=data['event_id'])
    db.session.add(registration)
    db.session.commit()
    return jsonify({"message": "Successfully registered for event", "registration_id": registration.id}), 201

@app.route('/registrations', methods=['GET'])
def get_registrations():
    registrations = Registration.query.all()
    result = [{"id": r.id, "user_name": r.user_name, "user_email": r.user_email, "event_id": r.event_id} for r in registrations]
    return jsonify(result), 200

@app.route('/registrations/<int:reg_id>', methods=['DELETE'])
def cancel_registration(reg_id):
    registration = Registration.query.get(reg_id)
    if not registration:
        return jsonify({"error": "Registration not found"}), 404
    
    db.session.delete(registration)
    db.session.commit()
    return jsonify({"message": "Registration cancelled successfully"}), 200

if __name__ == '__main__':
    app.run(debug=True)