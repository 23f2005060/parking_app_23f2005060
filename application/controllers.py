from flask import Flask,render_template,redirect,request
from flask import current_app as app #it refers to the app object created

from .models import *# both resides in same folder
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
    bookings = Booking.query.filter_by(user_id=id).all()  
    key = request.args.get("search_key")
    attribute = request.args.get("query")
    if key == "location":
        all_lots = ParkingLot.query.filter(ParkingLot.location_name.ilike(f"%{attribute}%"))
        return render_template("user_dash.html",user=user,lots=all_lots,at=attribute,bookings=bookings)
    if key == "pincode":
        all_lots = ParkingLot.query.filter(ParkingLot.pincode.ilike(f"%{attribute}%"))
        return render_template("user_dash.html",user=user,lots=all_lots,at=attribute,bookings=bookings)

    return render_template("user_dash.html",user=user,bookings=bookings)

@app.route("/book_spot/<int:user_id>/<int:lot_id>",methods=["GET","POST"])
def book_spot(user_id,lot_id):
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='available').first()
    time = datetime.now()
    ftime = time.strftime('%H:%M:%S %d-%m-%Y')
    if request.method == "POST":
        vno=request.form.get("vehicle_no")
        book = Booking(spot_id=spot.id,user_id=user_id,vehicle_no=vno,parking_time=time)
        db.session.add(book)
        db.session.commit()
        spot.status='occupied'
        db.session.commit()
        return redirect(f"/user_dash/{user_id}")
    return render_template("book_spot.html",uid=user_id,lid=lot_id,spot=spot,time=ftime)

@app.route("/leave_spot/<int:book_id>",methods=["GET","POST"])
def leave_spot(book_id):
    book = Booking.query.get(book_id)
    in_time = book.parking_time
    out_time = datetime.now()
    fptime = in_time.strftime('%H:%M:%S %d-%m-%Y')
    fltime = out_time.strftime('%H:%M:%S %d-%m-%Y')
    duration = out_time - book.parking_time
    no_hours = duration.total_seconds()/3600
    price = book.spot.lot.price_per_hour
    cost = round(no_hours*price,2)
    if request.method=="POST":
        book.leaving_time=out_time
        book.spot.status="available"
        book.parking_cost=cost
        db.session.commit()
        return redirect(f"/user_dash/{book.user_id}")
    return render_template("leave_spot.html",id=book_id,book=book,ptime=fptime,ltime=fltime,cost=cost)


@app.route("/admin")
def admin():
    all_lots = ParkingLot.query.all()
    return render_template("admin_dash.html", all_lots=all_lots)

@app.route("/user_list")
def user_list():
    all_users = User.query.filter_by(type='general').all()
    return render_template("user_list.html", users=all_users)

@app.route("/search_lot")
def search_lot():
    key = request.args.get("search_key")
    attribute = request.args.get("query")
    if key == "username":
        all_lots = (ParkingLot.query.join(ParkingLot.spots).join(ParkingSpot.bookings).join(Booking.user).filter(User.username.ilike(f"%{attribute}%"),ParkingSpot.status == 'occupied').distinct().all())
        return render_template("admin_search.html",all_lots=all_lots,key=key,attri=attribute)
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
        add = int(request.form.get("add"))
        lot = ParkingLot.query.get(id)
        lot.location_name = loc
        lot.pincode = pin
        lot.price_per_hour = price
        lot.number_of_spots = lot.number_of_spots + add
        db.session.commit()
        for i in range(add):
            spot = ParkingSpot(lot_id=id)
            db.session.add(spot)
            db.session.commit()
        return redirect("/admin")
    return render_template("edit_lot.html",lot_id=lot_id)

@app.route("/delete_lot/<int:lot_id>")
def delete_lot(lot_id):
    lot = ParkingLot.query.get(lot_id)
    db.session.delete(lot)
    db.session.commit()
    return redirect("/admin")

@app.route("/view_delete/<int:spot_id>",methods=["GET","POST"])
def view_delete(spot_id):
    spot = ParkingSpot.query.get(spot_id)
    return render_template("view_delete.html",spot=spot)

@app.route("/spot_details/<int:id>")
def spot_details(id):
    book = Booking.query.filter_by(spot_id=id,leaving_time=None,parking_cost=None).first()
    return render_template("spot_details.html",book=book)

@app.route("/delete_spot/<int:spot_id>")
def delete_spot(spot_id):
    spot = ParkingSpot.query.get(spot_id)
    if spot.status != 'occupied':
        spot.lot.number_of_spots = spot.lot.number_of_spots - 1
        db.session.delete(spot)
        db.session.commit()
    return redirect("/admin")

@app.route("/admin_summary")
def admin_summary():
    users = len(User.query.all())-1
    spots = len(ParkingSpot.query.all())
    revenue = db.session.query(func.sum(Booking.parking_cost)).filter(Booking.parking_cost != None).scalar()
    os = len(ParkingSpot.query.filter_by(status='occupied').all())
    a_s = len(ParkingSpot.query.filter_by(status='available').all())
    #graphs
    #pie chart (occupied & available)
    if os != 0 or a_s != 0:
        labels = ["Occupied","Available"]
        sizes =[os,a_s]
        colors = ["red","green"]
        plt.pie(sizes,labels=labels,colors=colors,autopct = "%1.1f%%")
        plt.title("Parking Spots")
        plt.savefig("static/admin_pie.png")
        plt.clf()
    #bar chart for revenue per lot
    results = db.session.query(ParkingLot.location_name,func.sum(Booking.parking_cost))\
    .join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id)\
    .join(Booking, Booking.spot_id == ParkingSpot.id)\
    .filter(Booking.parking_cost != None)\
    .group_by(ParkingLot.location_name).all()
    locations = [row[0] for row in results]
    totals = [row[1] for row in results]
    plt.bar(locations, totals, color='skyblue')
    plt.xlabel("Location")
    plt.ylabel("Total Revenue")
    plt.title("Revenue per lot")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("static/admin_bar.png")
    plt.clf()
    return render_template("admin_sum.html",users=users,spots=spots,revenue=revenue,os=os,a_s=a_s)

@app.route("/user_summary/<int:user_id>")
def user_summary(user_id):
    user = User.query.get(user_id)
    cin = len(Booking.query.filter_by(user_id=user_id, leaving_time=None).all())
    cout = len(Booking.query.filter(Booking.user_id == user_id,Booking.leaving_time != None).all())
    exp = db.session.query(func.sum(Booking.parking_cost))\
        .filter(Booking.user_id == user_id, Booking.parking_cost != None)\
        .scalar()
    results = db.session.query(ParkingLot.location_name,func.sum(Booking.parking_cost))\
            .join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id) \
            .join(Booking, Booking.spot_id == ParkingSpot.id) \
            .filter(Booking.user_id == user_id,Booking.parking_cost != None) \
            .group_by(ParkingLot.location_name) \
            .all()

    # Extracting data for plotting
    locations = [row[0] for row in results]
    totals = [row[1] for row in results]

    # Plotting the bar chart
    plt.bar(locations, totals, color='mediumseagreen')
    plt.xlabel('Location')
    plt.ylabel('Expense')
    plt.title('Expense per lot')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("static/user_bar.png")
    plt.clf()
    return render_template("user_sum.html",user=user,cin=cin,cout=cout,exp=exp)