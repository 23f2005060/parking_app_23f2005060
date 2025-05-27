from flask import Flask,render_template,redirect,request
from flask import current_app as app #it refers to the app object created

from .models import *# both resides in same folder
import random
import string
#imports for graphs
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")