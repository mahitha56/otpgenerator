from flask import Flask, render_template, request, redirect, url_for, flash
import random, time

app = Flask(__name__)
app.secret_key = "supersecretkey"  # required for flash messages

OTP_LENGTH = 6
OTP_EXPIRY = 300  # 5 min
MAX_ATTEMPTS = 3

# Simulated database: phone -> {otp, expiry, attempts}
otp_db = {}

def generate_otp():
    return str(random.randint(10**(OTP_LENGTH-1), 10**OTP_LENGTH-1))

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        phone = request.form.get("phone")
        if not phone or not phone.isdigit() or len(phone) != 10:
            flash("❌ Invalid phone number! Must be 10 digits.")
            return redirect(url_for("index"))

        otp = generate_otp()
        otp_db[phone] = {"otp": otp, "expiry": time.time() + OTP_EXPIRY, "attempts": MAX_ATTEMPTS}
        flash(f"📲 OTP sent to {phone} (DEBUG: {otp})")  # remove DEBUG in production
        return redirect(url_for("verify", phone=phone))
    return render_template("index.html")

@app.route("/verify/<phone>", methods=["GET", "POST"])
def verify(phone):
    if phone not in otp_db:
        flash("❌ No OTP found for this number. Go back and request OTP.")
        return redirect(url_for("index"))

    if request.method == "POST":
        user_otp = request.form.get("otp")
        otp_info = otp_db[phone]

        if time.time() > otp_info["expiry"]:
            flash("❌ OTP expired! Please request again.")
            return redirect(url_for("index"))

        if user_otp == otp_info["otp"]:
            flash("✅ OTP verified successfully!")
            del otp_db[phone]
            return redirect(url_for("index"))
        else:
            otp_info["attempts"] -= 1
            if otp_info["attempts"] <= 0:
                flash("❌ Too many failed attempts! Request OTP again.")
                del otp_db[phone]
                return redirect(url_for("index"))
            flash(f"❌ Incorrect OTP. {otp_info['attempts']} attempts left.")
            return redirect(url_for("verify", phone=phone))

    return render_template("verify.html", phone=phone)

if __name__ == "__main__":
    app.run(debug=True)
