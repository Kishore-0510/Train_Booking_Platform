from __future__ import annotations

import datetime as dt
import secrets
from dataclasses import dataclass
from functools import wraps
from typing import Any, Callable, Dict, List, Optional

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "dev-secret-change-me"  # demo-only; for production use env var


# -----------------------------
# Data Models
# -----------------------------

@dataclass
class Train:
    train_id: str
    name: str
    from_city: str
    to_city: str
    depart_time: str  # "HH:MM"
    arrive_time: str  # "HH:MM"
    fare: int
    seats_available: int


@dataclass
class Booking:
    booking_id: str
    username: str
    train_id: str
    travel_date: str  # "YYYY-MM-DD"
    passengers: int
    created_at: str  # ISO string


# -----------------------------
# In-Memory Storage
# -----------------------------

USERS: Dict[str, Dict[str, str]] = {}
TRAINS: Dict[str, Train] = {}
BOOKINGS: List[Booking] = []


# -----------------------------
# Helper Functions
# -----------------------------

def _seed_data() -> None:
    """Seed in-memory storage with initial data"""
    global USERS, TRAINS, BOOKINGS

    if USERS:
        return  # Already seeded

    USERS = {
        "admin": {
            "password_hash": generate_password_hash("admin123"),
            "role": "admin",
        },
        "user": {
            "password_hash": generate_password_hash("user123"),
            "role": "user",
        },
    }

    seed_trains = [
        ("Express Line 101", "Chennai", "Bengaluru", "06:30", "10:45", 450, 120),
        ("Coastal Runner 202", "Mumbai", "Goa", "07:10", "14:20", 650, 80),
        ("Capital Connect 303", "Delhi", "Jaipur", "08:15", "12:10", 380, 150),
        ("Night Owl 404", "Hyderabad", "Pune", "21:00", "06:15", 900, 60),
        ("Valley Special 505", "Kolkata", "Siliguri", "05:50", "14:05", 720, 90),
        ("Southern Breeze 606", "Madurai", "Coimbatore", "09:30", "13:05", 320, 110),
        ("City Shuttle 707", "Ahmedabad", "Surat", "10:20", "12:00", 180, 200),
        ("Heritage Route 808", "Agra", "Varanasi", "13:40", "21:15", 840, 70),
    ]

    for name, from_city, to_city, depart, arrive, fare, seats in seed_trains:
        train_id = _new_id("TR")
        TRAINS[train_id] = Train(
            train_id=train_id,
            name=name,
            from_city=from_city,
            to_city=to_city,
            depart_time=depart,
            arrive_time=arrive,
            fare=fare,
            seats_available=seats,
        )

    BOOKINGS = []


def _new_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(4).upper()}"


def _safe_next_url(next_url: str) -> str:
    """Allow only local redirects to prevent open-redirect issues."""
    if not next_url:
        return ""
    next_url = next_url.strip()
    if next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    return ""


def current_user() -> Optional[str]:
    return session.get("user")


def current_role() -> Optional[str]:
    return session.get("role")


def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        if not current_user():
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        if not current_user():
            return redirect(url_for("login", next=request.path))
        if current_role() != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def _parse_int(value: str, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _train_matches(train: Train, q: str, from_city: str, to_city: str) -> bool:
    if q:
        ql = q.lower().strip()
        hay = f"{train.train_id} {train.name} {train.from_city} {train.to_city}".lower()
        if ql not in hay:
            return False
    if from_city and train.from_city.lower() != from_city.lower().strip():
        return False
    if to_city and train.to_city.lower() != to_city.lower().strip():
        return False
    return True


@app.context_processor
def inject_globals() -> Dict[str, Any]:
    return {"current_user": current_user(), "current_role": current_role()}


# -----------------------------
# Routes
# -----------------------------

@app.get("/login")
def login() -> Any:
    if current_user():
        return redirect(url_for("home"))
    return render_template("login.html", next=_safe_next_url(request.args.get("next", "")))


@app.post("/login")
def login_post() -> Any:
    _seed_data()

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    next_url = _safe_next_url(request.form.get("next", "")) or url_for("home")

    user = USERS.get(username)
    if not user or not check_password_hash(user["password_hash"], password):
        flash("Invalid username or password.", "error")
        return redirect(url_for("login", next=next_url))

    session["user"] = username
    session["role"] = user["role"]
    flash(f"Welcome, {username}!", "success")
    
    return redirect(next_url)


@app.post("/logout")
def logout() -> Any:
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.get("/")
def home() -> Any:
    _seed_data()
    return render_template("home.html")


@app.get("/trains")
@login_required
def trains() -> Any:
    _seed_data()

    q = request.args.get("q", "")
    from_city = request.args.get("from", "")
    to_city = request.args.get("to", "")

    trains_list = [t for t in TRAINS.values() if _train_matches(t, q=q, from_city=from_city, to_city=to_city)]
    trains_list.sort(key=lambda t: (t.from_city.lower(), t.to_city.lower(), t.depart_time))

    return render_template(
        "trains.html",
        trains=trains_list,
        q=q,
        from_city=from_city,
        to_city=to_city,
    )


@app.get("/book/<train_id>")
@login_required
def book(train_id: str) -> Any:
    _seed_data()
    
    train = TRAINS.get(train_id)
    if not train:
        abort(404)
    return render_template("book.html", train=train)


@app.post("/book/<train_id>")
@login_required
def book_post(train_id: str) -> Any:
    _seed_data()

    train = TRAINS.get(train_id)
    if not train:
        abort(404)

    travel_date = request.form.get("travel_date", "").strip()
    passengers = _parse_int(request.form.get("passengers", "1"), default=0)

    if not travel_date:
        flash("Please select a travel date.", "error")
        return redirect(url_for("book", train_id=train_id))

    # basic date validation
    try:
        d = dt.date.fromisoformat(travel_date)
        if d < dt.date.today():
            flash("Travel date cannot be in the past.", "error")
            return redirect(url_for("book", train_id=train_id))
    except Exception:
        flash("Invalid travel date.", "error")
        return redirect(url_for("book", train_id=train_id))

    if passengers <= 0:
        flash("Passengers must be at least 1.", "error")
        return redirect(url_for("book", train_id=train_id))

    if passengers > train.seats_available:
        flash(f"Not enough seats available. Only {train.seats_available} left.", "error")
        return redirect(url_for("book", train_id=train_id))

    # Update seats in memory
    train.seats_available -= passengers
    
    # Create booking
    booking = Booking(
        booking_id=_new_id("BK"),
        username=current_user() or "",
        train_id=train_id,
        travel_date=travel_date,
        passengers=passengers,
        created_at=dt.datetime.now(dt.timezone.utc).isoformat(),
    )
    BOOKINGS.append(booking)

    flash(f"Booking successful! Booking ID: {booking.booking_id}", "success")
    return redirect(url_for("my_bookings"))


@app.get("/my-bookings")
@login_required
def my_bookings() -> Any:
    _seed_data()

    username = current_user() or ""
    user_bookings = [b for b in BOOKINGS if b.username == username]
    user_bookings.sort(key=lambda b: b.created_at, reverse=True)

    # Resolve train details for display
    rows: List[Dict[str, Any]] = []
    for b in user_bookings:
        train = TRAINS.get(b.train_id)
        if train:
            rows.append({
                "booking": b,
                "train": train,
                "total_fare": train.fare * b.passengers,
            })

    return render_template("bookings.html", rows=rows)


@app.get("/helpline")
@login_required
def helpline() -> Any:
    _seed_data()
    return render_template("helpline.html")


# ----------------
# Admin train CRUD
# ----------------

@app.get("/admin/trains")
@admin_required
def admin_trains() -> Any:
    _seed_data()
    
    trains_list = list(TRAINS.values())
    trains_list.sort(key=lambda t: (t.from_city.lower(), t.to_city.lower(), t.depart_time))
    return render_template("admin_trains.html", trains=trains_list)


@app.post("/admin/trains/add")
@admin_required
def admin_trains_add() -> Any:
    _seed_data()

    name = request.form.get("name", "").strip()
    from_city = request.form.get("from_city", "").strip()
    to_city = request.form.get("to_city", "").strip()
    depart_time = request.form.get("depart_time", "").strip()
    arrive_time = request.form.get("arrive_time", "").strip()
    fare = _parse_int(request.form.get("fare", "0"), default=0)
    seats_available = _parse_int(request.form.get("seats_available", "0"), default=0)

    if not (name and from_city and to_city and depart_time and arrive_time):
        flash("Please fill all train fields.", "error")
        return redirect(url_for("admin_trains"))
    if fare <= 0:
        flash("Fare must be a positive number.", "error")
        return redirect(url_for("admin_trains"))
    if seats_available < 0:
        flash("Seats cannot be negative.", "error")
        return redirect(url_for("admin_trains"))

    train_id = _new_id("TR")
    train = Train(
        train_id=train_id,
        name=name,
        from_city=from_city,
        to_city=to_city,
        depart_time=depart_time,
        arrive_time=arrive_time,
        fare=fare,
        seats_available=seats_available,
    )
    TRAINS[train_id] = train

    flash(f"Train added: {train_id}", "success")
    return redirect(url_for("admin_trains"))


@app.post("/admin/trains/<train_id>/edit")
@admin_required
def admin_trains_edit(train_id: str) -> Any:
    _seed_data()

    train = TRAINS.get(train_id)
    if not train:
        abort(404)

    name = request.form.get("name", "").strip()
    from_city = request.form.get("from_city", "").strip()
    to_city = request.form.get("to_city", "").strip()
    depart_time = request.form.get("depart_time", "").strip()
    arrive_time = request.form.get("arrive_time", "").strip()
    fare = _parse_int(request.form.get("fare", str(train.fare)), default=train.fare)
    seats_available = _parse_int(request.form.get("seats_available", str(train.seats_available)), default=train.seats_available)

    if not (name and from_city and to_city and depart_time and arrive_time):
        flash("Please fill all train fields.", "error")
        return redirect(url_for("admin_trains"))
    if fare <= 0:
        flash("Fare must be a positive number.", "error")
        return redirect(url_for("admin_trains"))
    if seats_available < 0:
        flash("Seats cannot be negative.", "error")
        return redirect(url_for("admin_trains"))

    train.name = name
    train.from_city = from_city
    train.to_city = to_city
    train.depart_time = depart_time
    train.arrive_time = arrive_time
    train.fare = fare
    train.seats_available = seats_available

    flash(f"Train updated: {train_id}", "success")
    return redirect(url_for("admin_trains"))


@app.post("/admin/trains/<train_id>/delete")
@admin_required
def admin_trains_delete(train_id: str) -> Any:
    _seed_data()

    if train_id not in TRAINS:
        abort(404)

    # Prevent deletion if there are bookings for the train
    if any(b.train_id == train_id for b in BOOKINGS):
        flash("Cannot delete this train because it has existing bookings.", "error")
        return redirect(url_for("admin_trains"))

    del TRAINS[train_id]
    
    flash(f"Train deleted: {train_id}", "info")
    return redirect(url_for("admin_trains"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
