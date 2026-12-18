
import streamlit as st
import sqlite3

# Page configuration
st.set_page_config(
    page_title="CineBook",
    page_icon="🎬",
    layout="wide"
)

# Custom CSS Design
st.markdown("""
<style>
.stApp {
    background-color: #101018;
    color: white;
}

h1 {
    color: #ff4b6e;
    text-align: center;
    font-size: 45px;
}

h2, h3 {
    color: #ff758f;
}

.stButton > button {
    background-color: #e6395b;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 25px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #ff758f;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #1c1c2b;
}

</style>
""", unsafe_allow_html=True)


# Database connection
def get_connection():
    return sqlite3.connect("cinebook.db")


# Get already booked seats
def get_booked_seats(movie, timing):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT seats FROM bookings
        WHERE movie_name = ? AND show_time = ?
    """, (movie, timing))

    rows = cursor.fetchall()
    conn.close()

    booked = []

    for row in rows:
        if row[0]:
            booked.extend(row[0].split(","))

    return booked


# Save booking
def save_booking(customer, movie, timing, seats, total):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT seats FROM bookings
        WHERE movie_name = ? AND show_time = ?
    """, (movie, timing))

    rows = cursor.fetchall()
    booked = []

    for row in rows:
        if row[0]:
            booked.extend(row[0].split(","))

    unavailable = [
        seat for seat in seats if seat in booked
    ]

    if unavailable:
        conn.close()
        return None, unavailable

    cursor.execute("""
        INSERT INTO bookings
        (customer_name, movie_name, show_time, seats, total_amount)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer,
        movie,
        timing,
        ",".join(seats),
        total
    ))

    booking_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return booking_id, []


# Website heading
st.title("🎬 CineBook")

st.markdown(
    "<h3 style='text-align:center;'>"
    "Your Movie. Your Seats. Your Experience."
    "</h3>",
    unsafe_allow_html=True
)

st.divider()


# Movie posters
st.header("🎥 Now Showing")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.image(
        "images/Leo.jpg",
        caption="Leo",
        use_container_width=True
    )

with col2:
    st.image(
        "images/jawan.jpg",
        caption="Jawan",
        use_container_width=True
    )

with col3:
    st.image(
        "images/Avatar.jpg",
        caption="Avatar",
        use_container_width=True
    )

with col4:
    st.image(
        "images/Vikram.jpg",
        caption="Vikram",
        use_container_width=True
    )

st.divider()


# Booking details
st.header("🎟️ Book Your Tickets")

col1, col2 = st.columns(2)

with col1:
    movie = st.selectbox(
        "Select Movie",
        ["Leo", "Jawan", "Avatar", "Vikram"]
    )

with col2:
    timing = st.selectbox(
        "Select Show Timing",
        ["10:00 AM", "1:00 PM", "4:00 PM", "7:00 PM"]
    )

customer = st.text_input("Enter Your Name")


# Seat layout
st.header("🪑 Select Your Seats")

booked_seats = get_booked_seats(movie, timing)

st.info("🎥 SCREEN THIS WAY")

st.markdown(
    "<h3 style='text-align:center;'>"
    "──────── SCREEN ────────"
    "</h3>",
    unsafe_allow_html=True
)

selected_seats = []

for row in ["A", "B", "C", "D"]:

    st.write(f"**Row {row}**")

    columns = st.columns(4)

    for i, column in enumerate(columns, start=1):

        seat = f"{row}{i}"

        with column:

            if seat in booked_seats:

                st.checkbox(
                    f"🔴 {seat} (Booked)",
                    value=False,
                    disabled=True,
                    key=f"{movie}_{timing}_{seat}"
                )

            else:

                selected = st.checkbox(
                    f"🟢 {seat}",
                    key=f"{movie}_{timing}_{seat}"
                )

                if selected:
                    selected_seats.append(seat)


st.caption(
    "🟢 Available / Selectable     "
    "🔴 Already Booked"
)


# Price calculation
price = 150

total = len(selected_seats) * price

st.divider()

st.write(f"**Price per seat:** ₹{price}")

st.write(
    f"**Selected Seats:** "
    f"{', '.join(selected_seats) if selected_seats else 'None'}"
)

st.subheader(f"Total Amount: ₹{total}")


# Confirm booking
if st.button("Confirm Booking", type="primary"):

    if customer.strip() == "":
        st.warning("Please enter your name.")

    elif not selected_seats:
        st.warning("Please select at least one seat.")

    else:

        booking_id, unavailable = save_booking(
            customer.strip(),
            movie,
            timing,
            selected_seats,
            total
        )

        if unavailable:

            st.error(
                "These seats were just booked: "
                + ", ".join(unavailable)
            )

            st.rerun()

        elif booking_id:

            st.session_state["last_booking"] = {
                "id": booking_id,
                "customer": customer.strip(),
                "movie": movie,
                "timing": timing,
                "seats": ", ".join(selected_seats),
                "total": total
            }

            st.rerun()


# Booking confirmation
if "last_booking" in st.session_state:

    booking = st.session_state["last_booking"]

    st.success("Booking Successful! 🎉")

    st.subheader(
        f"Your Booking ID: CB{booking['id']:04d}"
    )

    st.write(f"Customer: {booking['customer']}")
    st.write(f"Movie: {booking['movie']}")
    st.write(f"Show Time: {booking['timing']}")
    st.write(f"Seats: {booking['seats']}")
    st.write(f"Total Amount: ₹{booking['total']}")


# Booking history
st.divider()

st.header("📋 Booking History")

conn = get_connection()

history = conn.execute("""
    SELECT * FROM bookings
    ORDER BY id DESC
""").fetchall()

conn.close()

if history:

    for booking in history:

        st.write(
            f"**Booking ID:** CB{booking[0]:04d}"
        )

        st.write(f"Customer: {booking[1]}")
        st.write(f"Movie: {booking[2]}")
        st.write(f"Show Time: {booking[3]}")
        st.write(f"Seats: {booking[4]}")
        st.write(f"Total Amount: ₹{booking[5]}")

        st.divider()

else:

    st.info("No bookings available yet.")
