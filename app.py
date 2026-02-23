"""
BORJOMI HAUS — Flask Backend
===========================
გაშვება: python app.py
მოთხოვნები: pip install flask
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
from datetime import datetime

app = Flask(__name__)

# -------- კონფიგურაცია --------
BOOKINGS_FILE = "bookings.json"  # ჯავშნების ლოკალური შენახვა

def load_bookings():
    """ჩატვირთე ჯავშნები ფაილიდან"""
    if os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_booking(booking_data):
    """შეინახე ახალი ჯავშანი"""
    bookings = load_bookings()
    bookings.append(booking_data)
    with open(BOOKINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(bookings, f, ensure_ascii=False, indent=2)


# -------- მარშრუტები --------

@app.route("/")
def index():
    """მთავარი გვერდი"""
    return send_from_directory(".", "index.html")

@app.route("/style.css")
def stylesheet():
    """CSS ფაილი"""
    return send_from_directory(".", "style.css")

@app.route("/send", methods=["POST"])
def send_booking():
    """
    ჯავშნის/მოთხოვნის მიღება.
    ველები: name, contact, checkin, checkout, guests, message
    """
    try:
        # ველების წაკითხვა
        name     = request.form.get("name", "").strip()
        contact  = request.form.get("contact", "").strip()
        checkin  = request.form.get("checkin", "")
        checkout = request.form.get("checkout", "")
        guests   = request.form.get("guests", "1-2 სტუმარი")
        message  = request.form.get("message", "").strip()

        # ვალიდაცია
        if not name or not contact:
            return jsonify({
                "success": False,
                "message": "სახელი და საკონტაქტო ინფორმაცია სავალდებულოა!"
            }), 400

        # ჯავშნის ობიექტი
        booking = {
            "id":        len(load_bookings()) + 1,
            "name":      name,
            "contact":   contact,
            "checkin":   checkin,
            "checkout":  checkout,
            "guests":    guests,
            "message":   message,
            "submitted": datetime.now().isoformat(),
            "status":    "pending"  # pending | confirmed | cancelled
        }

        # შენახვა
        save_booking(booking)

        print(f"\n✅ ახალი ჯავშანი #{booking['id']}:")
        print(f"   სახელი:   {name}")
        print(f"   კონტაქტი: {contact}")
        print(f"   თარიღები: {checkin} → {checkout}")
        print(f"   სტუმრები: {guests}")
        print(f"   შენიშვნა: {message or '—'}\n")

        return jsonify({
            "success": True,
            "message": "თქვენი მოთხოვნა მიღებულია! 24 საათში დაგიკავშირდებით.",
            "booking_id": booking["id"]
        })

    except Exception as e:
        print(f"❌ შეცდომა: {e}")
        return jsonify({
            "success": False,
            "message": "სერვერზე შეცდომა. სცადეთ ისევ."
        }), 500


@app.route("/admin/bookings")
def admin_bookings():
    """
    ადმინ პანელი — ყველა ჯავშნის სია (JSON).
    პროდაქშენში აქ უნდა იყოს ავთენტიფიკაცია!
    """
    bookings = load_bookings()
    return jsonify({
        "total": len(bookings),
        "bookings": bookings
    })


@app.route("/api/info")
def house_info():
    """სახლის ძირითადი ინფო API"""
    return jsonify({
        "name": "BorjomiHaus",
        "location": {
            "city":    "ბორჯომი",
            "region":  "სამცხე-ჯავახეთი",
            "country": "საქართველო",
            "lat":     41.8330,
            "lng":     43.3949
        },
        "price_per_night_gel": 150,
        "max_guests": 8,
        "rooms": 4,
        "rating": 4.9,
        "amenities": [
            "Wi-Fi",
            "პარკინგი",
            "BBQ ადგილი",
            "კამინი",
            "სამზარეულო",
            "სასმელი წყალი"
        ],
        "contact": {
            "phone":    "+995 5XX XXX XXX",
            "email":    "borjomihaus@gmail.com",
            "whatsapp": "+995 5XX XXX XXX"
        }
    })


# -------- გაშვება --------
if __name__ == "__main__":
    print("=" * 50)
    print("🌲 BORJOMI HAUS — სერვერი გაშვებულია")
    print("=" * 50)
    print("🌐 გახსენი: http://localhost:5000")
    print("📋 ჯავშნები: http://localhost:5000/admin/bookings")
    print("ℹ️  API:      http://localhost:5000/api/info")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5000)
