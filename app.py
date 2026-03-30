import os

from flask import Flask, jsonify, render_template, request, redirect, url_for,session,flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy  import SQLAlchemy
from datetime import datetime



app = Flask(__name__)
app.secret_key= os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blood.db'
# app.config['SECRET_KEY'] = 'your-secret-key-here'


db = SQLAlchemy(app)
from datetime import datetime

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    blood_group = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    state = db.Column(db.String(100))
    city = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))
    contact = db.Column(db.String(20))

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    donation_type = db.Column(db.String(20))  # Camp / Individual
    camp_name = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100))
    city = db.Column(db.String(100))
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    issued_to = db.Column(db.String(100), nullable=False)
    issue_type = db.Column(db.String(20))  # Hospital / Person
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
class BloodRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    blood_group = db.Column(db.String(10))
    units = db.Column(db.Integer)
    hospital = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    city = db.Column(db.String(100))

class BloodStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blood_center = db.Column(db.String(100))
    state = db.Column(db.String(50))
    district = db.Column(db.String(50))
    blood_group = db.Column(db.String(5))
    units = db.Column(db.Integer)
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100))
    category = db.Column(db.String(50)) 

    # 🔴 RBC (Red Blood Cells)
    a_pos = db.Column(db.Integer)
    b_pos = db.Column(db.Integer)
    o_pos = db.Column(db.Integer)
    ab_pos = db.Column(db.Integer)

    # 🟡 Platelets
    plt_a = db.Column(db.Integer)
    plt_b = db.Column(db.Integer)
    plt_o = db.Column(db.Integer)
    plt_ab = db.Column(db.Integer)

    # 🔵 Plasma
    plasma_a = db.Column(db.Integer)
    plasma_b = db.Column(db.Integer)
    plasma_o = db.Column(db.Integer)
    plasma_ab = db.Column(db.Integer)

    last_update = db.Column(db.String(50))

    
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    password = db.Column(db.String(100))
    email=db.Column(db.String(100),unique=True)
    state = db.Column(db.String(100))
    city = db.Column(db.String(100))

class Stock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blood_bank_name = db.Column(db.String(100))
    blood_group = db.Column(db.String(10))
    units = db.Column(db.Integer)

class Request(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer)
    requester_name = db.Column(db.String(100))
    status = db.Column(db.String(20), default="Pending")    
   
class Camp(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    org_name = db.Column(db.String(100))
    org_type = db.Column(db.String(100))
    organizer_mobile = db.Column(db.String(20))
    organizer_email = db.Column(db.String(100))
    co_mobile = db.Column(db.String(20))
    co_name = db.Column(db.String(100))
    blood_bank = db.Column(db.String(100))
    camp_name = db.Column(db.String(100))
    camp_address = db.Column(db.String(200))
    state = db.Column(db.String(50))
    district = db.Column(db.String(50))
    city = db.Column(db.String(50))
    remarks = db.Column(db.String(200))

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120))
    subject = db.Column(db.String(200))
    message = db.Column(db.Text)


@app.route("/")
def index():
    return render_template("index.html")

@app.route('/auth')
def auth():
    show = request.args.get('show', 'login')
    return render_template("auth.html", show=show)
# # @app.route("/home")
# # def home():

# #     if "user_id" not in session:
# #         return redirect(url_for("auth"))



#     return render_template("home.html")


@app.route("/home")
def home():

    # 🔐 login check (ye same rahega)
    if "user_id" not in session:
        return redirect(url_for("auth"))

    # 🔽 yaha se naya code start
    state = request.args.get("state")

    if state and state != "All":
        total_banks = BloodStock.query.filter_by(state=state).count()
        total_donors = Donor.query.filter_by(state=state).count()

        total_units = db.session.query(
            db.func.sum(
                BloodStock.a_pos + BloodStock.b_pos +
                BloodStock.o_pos + BloodStock.ab_pos
            )
        ).filter_by(state=state).scalar()

    else:
        total_banks = BloodStock.query.count()
        total_donors = Donor.query.count()

        total_units = db.session.query(
            db.func.sum(
                BloodStock.a_pos + BloodStock.b_pos +
                BloodStock.o_pos + BloodStock.ab_pos
            )
        ).scalar()

    total_units = total_units or 0

    # 🔽 return me variables add karo
    return render_template("home.html",
                           total_banks=total_banks,
                           total_donors=total_donors,
                           total_units=total_units,
                           total_camps=0)

@app.route("/register", methods=["GET","POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    # ❌ EMPTY FIELD
    if not name or not email or not password:
        return redirect(url_for("auth", show="register"))

    # ❌ EMAIL EXISTS
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return redirect(url_for("auth", show="login"))

    # ✅ SAVE USER
    hash_pass = generate_password_hash(password)
    new_user = User(name=name, email=email, password=hash_pass)

    db.session.add(new_user)
    db.session.commit()

    # ✅ SUCCESS → LOGIN OPEN
    return redirect(url_for("auth", show="login"))

   

@app.route("/login", methods=["POST"])
def login():

    email = request.form.get("email")
    password = request.form.get("password")

    user = User.query.filter_by(email=email).first()

    if user and check_password_hash(user.password, password):

        session["user_id"] = user.id

        return redirect(url_for("home"))

    return render_template("auth.html", error="Invalid Email or Password")


# @app.route("/logout")
# def logout():

#     session.pop("user_id", None)

#     return redirect(url_for("index"))

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    
    return render_template("contact.html")

@app.route("/gallery")
def gallery():
    return render_template("gallery.html")
@app.route("/blood_bank")
def blood_bank():
    return render_template("blood_bank.html")

@app.route('/blood_availability', methods=["GET","POST"])
def blood_availability():

    if "user_id" not in session:
     return redirect(url_for("auth"))
    
    stock =[]   # ✅ yahi wo line hai

    if request.method == "POST":


        blood_group = request.form.get("blood_group")
        state = request.form.get("state")
        district = request.form.get("district")

        stock = BloodStock.query.filter_by(
            blood_group=blood_group,
            state=state,
            district=district
        ).all()
    return render_template("blood_availability.html", stock=stock)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth"))

@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/form", methods=["GET", "POST"])
def form():
    if request.method == "POST":
        req = BloodRequest(
            name=request.form.get("patient_name"),
            blood_group=request.form.get("blood_group"),
            city=request.form.get("city"),
            phone=request.form.get("contact")
        )
        db.session.add(req)
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("form.html")


@app.route("/donor_register", methods=["GET", "POST"])
def donor_register():
    if request.method == "POST":
        # ✅ Step 1: Safely get form data
        name = request.form.get("name", "")
        blood_group = request.form.get("blood_group", "")
        phone = request.form.get("phone", "")
        state = request.form.get("state", "")
        city = request.form.get("city", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        # Hash the password
        hashed_password = generate_password_hash(password)

        # ✅ Step 2: Check if email already exists
        existing_donor = Donor.query.filter_by(email=email).first()
        if existing_donor:
            flash("This email is already registered!")
            return redirect("/donor_register")

        # ✅ Step 3: Create new donor and add to DB
        new_donor = Donor(
            name=name,
            blood_group=blood_group,
            phone=phone,
            state=state,
            city=city,
            email=email,
            password=hashed_password
        )

        try:
            db.session.add(new_donor)
            db.session.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for("donor_login"))
        except Exception as e:
            db.session.rollback()
            flash("Something went wrong. Try again!")
            return redirect("/donor_register")

    # GET request - render registration form
    return render_template("donor_register.html")

@app.route('/donor_request')
def donor_request():
    if "user_id" not in session:
        return redirect(url_for("auth"))
    donors = Donor.query.all()
    return render_template('donor_request.html', donors=donors)

# ---------------- SEND REQUEST ----------------

@app.route("/send_request/<int:donor_id>", methods=["POST"])
def send_request(donor_id):
    name = request.form["name"]

    new_request = Request(
        donor_id=donor_id,
        requester_name=name
    )

    db.session.add(new_request)
    db.session.commit()

    return redirect(url_for("home"))

# ---------------- VIEW REQUESTS ----------------

@app.route('/view_requests')
def view_requests():
    if "admin" not in session:
        return redirect("/admin")
    requests = Request.query.all()
    return render_template('requests.html', requests=requests)


@app.route('/donor_login', methods=['GET', 'POST'])
def donor_login():

    if request.method == 'POST':

        email = request.form.get('email')
        password = request.form.get('password')

        # ❌ empty check
        if not email or not password:
            return "All fields required"

        donor = Donor.query.filter_by(email=email).first()

        # ❌ donor not found
        if not donor:
            return "Donor not found"

        # ❌ password missing in DB
        if not donor.password:
            return "Password not set"

        # ✅ safe check
        if check_password_hash(donor.password, password):
            session['donor_id'] = donor.id
            return redirect(url_for('home'))

        return "Invalid Password"

    return render_template('donor_login.html')

# @app.route("/get_donors", methods=["POST"])
# def get_donors():
#     blood_group = request.form["blood_group"]
#     city = request.form["city"]

#     # Partial match ke liye ilike use kar rahe hain
#     donors = Donor.query.filter(
#         Donor.blood_group == blood_group,
#         Donor.city.ilike(f"%{city}%")
#     ).all()

#     donor_list = []
#     for d in donors:
#         donor_list.append({
#             "name": d.name,
#             "blood_group": d.blood_group,
#             "city": d.city,
#             "contact": d.contact
#         })

#     return jsonify(donor_list)

@app.route("/get_donors", methods=["POST"])
def get_donors():
    blood_group = request.form["blood_group"]
    city = request.form["city"]

    donors = Donor.query.filter(
        Donor.blood_group == blood_group,
        Donor.city.ilike(f"%{city}%")
    ).all()

    donor_list = []
    for d in donors:
        donor_list.append({
            "name": d.name,
            "blood_group": d.blood_group,
            "city": d.city,
            "contact": d.contact if "user_id" in session else "Login to see"
        })

    return jsonify(donor_list)
@app.route("/blood_request")
def blood_request():
    return render_template("blood_request.html")
@app.route("/donor_logout")
def donor_logout():
    session.pop("donor_id", None)
    return redirect(url_for("donor_login"))

@app.route("/donor_dashboard")
def donor_dashboard():
    if "donor_id" not in session:
        return redirect(url_for("donor_login"))
    
    donor = Donor.query.get(session["donor_id"])  # sirf apna data fetch
    return render_template("donor_dashboard.html", donor=donor)
@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect("/admin")

    # Total Donation
    total_donated = db.session.query(db.func.sum(Donation.units)).scalar() or 0

    # Total Issued
    total_issued = db.session.query(db.func.sum(Issue.units)).scalar() or 0

    # Total Available
    total_available = total_donated - total_issued

    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

    stock_data = []

    for bg in blood_groups:
        donated = db.session.query(db.func.sum(Donation.units)).filter_by(blood_group=bg).scalar() or 0
        issued = db.session.query(db.func.sum(Issue.units)).filter_by(blood_group=bg).scalar() or 0
           
        available = max(donated - issued, 0)

         

       
        stock_data.append({
            "blood_group": bg,
            "donated": donated,
            "issued": issued,
            "available": available,
            
        })

    recent_donations = Donation.query.order_by(Donation.date.desc()).limit(5).all()
    recent_issues = Issue.query.order_by(Issue.date.desc()).limit(5).all()
    messages = Contact.query.order_by(Contact.id.desc()).all()

    return render_template("dashboard.html",
                           total_donated=total_donated,
                           total_issued=total_issued,
                           total_available=total_available,
                           stock_data=stock_data,
                           recent_donations=recent_donations,
                           recent_issues=recent_issues,
                            messages=messages
                            )

@app.route("/delete_message/<int:id>", methods=["POST"])
def delete_message(id): 
  
    msg = Contact.query.get(id) 
    db.session.delete(msg) 
    db.session.commit() 
    return redirect("/dashboard")




@app.route('/search_page')
def search_page():
    return render_template("search_page.html")

@app.route("/directory", methods=["GET", "POST"])
def directory():
   stock = []
   if request.method == "POST":
    
        blood_group = request.form.get("blood_group")
        state = request.form.get("state")
        district = request.form.get("district")

        stock = BloodStock.query.filter_by(
            blood_group=blood_group,
            state=state,
            district=district
        ).all()
  
        return render_template("directory.html", stock=stock)
   return render_template("directory.html", stock=stock)

  


 
@app.route('/camps')
def camps():
    return render_template("camps.html")

@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("admin_login.html")

@app.route('/registration', methods=["GET","POST"])
def registration():


    if request.method == "POST":

        camp = Camp(

        org_name = request.form.get("org_name"),
        org_type = request.form.get("org_type"),

        organizer_mobile = request.form.get("organizer_mobile"),
        organizer_email = request.form.get("organizer_email"),

        co_mobile = request.form.get("co_mobile"),
        co_name = request.form.get("co_name"),

        blood_bank = request.form.get("blood_bank"),

        camp_name = request.form.get("camp_name"),
        camp_address = request.form.get("camp_address"),

        state = request.form.get("state"),
        district = request.form.get("district"),
        city = request.form.get("city"),

        remarks = request.form.get("remarks")

        )

        db.session.add(camp)
        db.session.commit()

        return "Camp Registered Successfully"

    return render_template("registration.html")



@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/add_issue", methods=["GET","POST"])
def add_issue():
    if request.method == "POST":
        blood_group = request.form.get("blood_group")
        units = int(request.form.get("units"))
        issued_to = request.form.get("issued_to")
        issue_type = request.form.get("issue_type")

        new = Issue(
            blood_group=blood_group,
            units=units,
            issued_to=issued_to,
            issue_type=issue_type
        )

        db.session.add(new)
        db.session.commit()
    
    return render_template("add_issue.html")

@app.route("/add_donation", methods=["GET","POST"])
def add_donation():
    if request.method == "POST":
        donor_name = request.form.get("donor_name")
        blood_group = request.form.get("blood_group")
        units = int(request.form.get("units"))
        donation_type = request.form.get("donation_type")

        new = Donation(
            donor_name=donor_name,
            blood_group=blood_group,
            units=units,
            donation_type=donation_type
        )

        db.session.add(new)
        db.session.commit()

    return render_template("add_donation.html")


@app.route("/low_stock")
def low_stock():
    stock = BloodStock.query.filter(
        (BloodStock.a_pos < 10) |
        (BloodStock.b_pos < 10) |
        (BloodStock.o_pos < 10) |
        (BloodStock.ab_pos < 10)
    ).all()

    return render_template("low_stock.html", stock=stock)

@app.route("/issue_history")
def issue_history():
    issues = Issue.query.all()
    return render_template("issue_history.html", issues=issues)

@app.route("/donation_history")
def donation_history():
    donations = Donation.query.all()
    return render_template("donation_history.html", donations=donations)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True,port=9088)
