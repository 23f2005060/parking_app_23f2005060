from flask import Flask,render_template,redirect,request
from flask import current_app as app #it refers to the app object created

from .models import *# both resides in same folder
import random
import string
#imports for graphs
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        pwd = request.form.get("pwd")
        this_user = User.query.filter_by(username=username).first()
        if this_user:
            if this_user.password == pwd:
                if this_user.type == "admin":
                    return render_template("admin_dash.html",username = username)
                else:
                    return render_template("user_dash.html",username = username)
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
        this_user = User.query.filter_by(username=username).first()
        if this_user:
            return "user already exists"
        else:
            db.create_all()
            new_user = User(username=username,email=email,password=pwd)
            db.session.add(new_user)
            db.session.commit()
            return redirect("/login")
    return render_template("register.html")
