from flask import Flask,render_template,redirect,request,flash
from flask import current_app as app #it refers to the app object created

from .models import *# both resides in same folder
import random
import string
#imports for graphs
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")

@app.route("/")
def base():
    return render_template("base.html")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        pwd = request.form.get("pwd")
        this_user = User.query.filter_by(username=username).first()
        id = this_user.id
        if this_user:
            if this_user.password == pwd:
                if this_user.type == "admin":
                    return redirect("/admin")
                else:
                    return redirect(f"/user_dash/{id}")
            else:
                return "password is incorrect"
        else:
            return "user does not exist"
        
    return render_template("login.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        pwd = request.form.get("pwd")
        pin = request.form.get("pin")
        this_user = User.query.filter_by(username=username).first()
        if this_user:
            return "user already exists"
        else:
            new_user = User(username=username,email_id=email,password=pwd,pincode=pin)
            db.session.add(new_user)
            db.session.commit()
            return redirect("/login")
    return render_template("register.html")

@app.route("/user_dash/<int:id>",methods=["GET","POST"])
def user_dash(id):
    user = User.query.get(id)
    if request.method == "POST":
        key = request.form.get("search_key")
        attribute = request.form.get("query")
        if key == "location":
            all_lots = ParkingLot.query.filter(ParkingLot.location_name.ilike(f"%{attribute}%"))
            return render_template("user_dash.html",user=user,lots=all_lots,at=attribute)
        if key == "pincode":
            all_lots = ParkingLot.query.filter(ParkingLot.pincode.ilike(f"%{attribute}%"))
            return render_template("user_dash.html",user=user,lots=all_lots,at=attribute)

    return render_template("user_dash.html",user=user)

@app.route("/book_spot/<int:user_id>/<int:lot_id>")
def book_spot(user_id,lot_id):
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='available').first()
    return render_template("book_spot.html",uid=user_id,lid=lot_id,spot=spot)


@app.route("/admin")
def admin():
    all_lots = ParkingLot.query.all()
    return render_template("admin_dash.html", all_lots=all_lots)

@app.route("/user_list")
def user_list():
    all_users = User.query.filter_by(type='general').all()
    return render_template("user_list.html", users=all_users)

@app.route("/search_lot",methods=["GET","POST"])
def search_lot():
    if request.method == "POST":
        key = request.form.get("search_key")
        attribute = request.form.get("query")
        if key == "location":
            all_lots = ParkingLot.query.filter(ParkingLot.location_name.ilike(f"%{attribute}%"))
            return render_template("admin_search.html",all_lots=all_lots,key=key,attri=attribute)
        if key == "pincode":
            all_lots = ParkingLot.query.filter(ParkingLot.pincode.ilike(f"%{attribute}%"))
            return render_template("admin_search.html",all_lots=all_lots,key=key,attri=attribute)
    return render_template("admin_search.html")

@app.route("/add_lot",methods=["GET","POST"])
def add_lot():
    if request.method == "POST":
        loc = request.form.get("location")
        pin = request.form.get("pin")
        price = request.form.get("price")
        num = int(request.form.get("number"))
        lot = ParkingLot(location_name=loc,pincode=pin,price_per_hour=price,number_of_spots=num)
        db.session.add(lot)
        db.session.commit()
        id = lot.id
        for i in range(num):
            spot = ParkingSpot(lot_id=id)
            db.session.add(spot)
            db.session.commit()
        return redirect("/admin")
    return render_template("add_lot.html")

@app.route("/edit_lot/<int:lot_id>",methods=["GET","POST"])
def edit_lot(lot_id):
    if request.method == "POST":
        id = lot_id
        loc = request.form.get("loc")
        pin = request.form.get("pin")
        price = request.form.get("price")
        lot = ParkingLot.query.get(id)
        lot.location_name = loc
        lot.pincode = pin
        lot.price_per_hour = price
        db.session.commit()
        return redirect("/admin")
    return render_template("edit_lot.html",lot_id=lot_id)

@app.route("/delete_lot/<int:lot_id>")
def delete_lot(lot_id):
    id = lot_id
    lot = ParkingLot.query.get(id)
    spots = lot.spots
    db.session.delete(lot)
    db.session.commit()
    for spot in spots:
        db.session.delete(spot)
    db.session.commit()
    return redirect("/admin")

@app.route("/view_delete/<int:spot_id>",methods=["GET","POST"])
def view_delete(spot_id):
    spot = ParkingSpot.query.get(spot_id)
    return render_template("view_delete.html",spot=spot)

@app.route("/delete_spot/<int:spot_id>")
def delete_spot(spot_id):
    spot = ParkingSpot.query.get(spot_id)
    if spot.status != 'occupied':
        db.session.delete(spot)
        db.session.commit()
    return redirect("/admin")

@app.route("/add_spot/<int:lot_id>")
def add_spot(lot_id):
    spot = ParkingSpot(lot_id=lot_id)
    db.session.add(spot)
    db.session.commit()
    return redirect("/admin")
