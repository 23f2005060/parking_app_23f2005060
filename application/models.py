from .database import db
from sqlalchemy import func
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email_id = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    pincode = db.Column(db.String(6), nullable=False)
    type = db.Column(db.String(20), default='general',nullable=False)

    bookings = db.relationship('Booking', backref='user', cascade="all, delete-orphan", passive_deletes=False)


class ParkingLot(db.Model):
    __tablename__ = 'parking_lot'

    id = db.Column(db.Integer, primary_key=True)
    location_name = db.Column(db.String(150), nullable=False)
    pincode = db.Column(db.String(6), nullable=False)
    price_per_hour = db.Column(db.Integer, nullable=False)
    number_of_spots = db.Column(db.Integer, nullable=False)

    spots = db.relationship('ParkingSpot', backref='lot', cascade="all, delete-orphan", passive_deletes=False)

    @property
    def occupied(self):
        return len([spot for spot in self.spots if spot.status == 'occupied'])
    @property
    def total(self):
        return len([spot for spot in self.spots])
class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'

    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id',ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(20), default='available')  # available, booked, etc.

    bookings = db.relationship('Booking', backref='spot', cascade="all, delete-orphan", passive_deletes=False)


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id',ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id',ondelete='CASCADE'), nullable=False)
    vehicle_no = db.Column(db.String(10),nullable=False)
    parking_time = db.Column(db.DateTime,nullable=False)
    leaving_time = db.Column(db.DateTime,nullable=True)
    parking_cost = db.Column(db.Float,nullable=True)

    @property
    def fp_time(self):
        return self.parking_time.strftime('%d-%m-%Y %H:%M:%S') if self.parking_time else None
    
    @property
    def fl_time(self):
        return self.leaving_time.strftime('%d-%m-%Y %H:%M:%S') if self.parking_time else None
