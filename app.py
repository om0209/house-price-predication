from flask import Flask, render_template, request, redirect
import pymysql

app = Flask(__name__)

conn = pymysql.connect(
    host="datahouse.c5kokyqycx8i.ap-south-1.rds.amazonaws.com",
    user="admin",
    password="omnhalave",
    database="datahouse"
)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    area = int(request.form['area'])
    house_type = request.form.get('house_type', 'Flat')

    rate_type = request.form['rate_type']
    rate = 3000
    if rate_type == "manual" and request.form.get('rate'):
        rate = int(request.form['rate'])

    base_price = area * rate

    if house_type == "Banglo":
        base_price = int(base_price * 1.15)

    # Bedrooms
    bedrooms_count = int(request.form.get('bedrooms_count') or 0)
    bedroom_type = request.form.get('bedroom_type', 'small')
    b_multiplier = {'small':0.10,'medium':0.15,'luxury':0.20}[bedroom_type]
    base_price += bedrooms_count * (base_price * b_multiplier)

    # Bathrooms
    bath_count = int(request.form.get('bath_count') or 0)
    bath_type = request.form.get('bath_type', 'small')
    bath_multiplier = {'small':0.10,'luxury':0.20}[bath_type]
    base_price += bath_count * (base_price * bath_multiplier)

    # Kitchens
    kitchen_count = int(request.form.get('kitchen_count') or 0)
    kitchen_type = request.form.get('kitchen_type', 'small')
    kitchen_multiplier = {'small':0.10,'luxury':0.20}[kitchen_type]
    base_price += kitchen_count * (base_price * kitchen_multiplier)

    # Halls
    hall_count = int(request.form.get('hall_count') or 0)
    hall_type = request.form.get('hall_type', 'small')
    hall_multiplier = {'small':0.10,'luxury':0.20}[hall_type]
    base_price += hall_count * (base_price * hall_multiplier)

    price = int(base_price)

    # Save to DB
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO prediction(area, house_type, bedrooms_small, bedrooms_master, bedrooms_luxury,
        bath_small, bath_luxury, kitchen_small, kitchen_luxury, hall_small, hall_luxury,
        rate, price)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        area, house_type,
        bedrooms_count if bedroom_type=='small' else 0,
        bedrooms_count if bedroom_type=='medium' else 0,
        bedrooms_count if bedroom_type=='luxury' else 0,
        bath_count if bath_type=='small' else 0,
        bath_count if bath_type=='luxury' else 0,
        kitchen_count if kitchen_type=='small' else 0,
        kitchen_count if kitchen_type=='luxury' else 0,
        hall_count if hall_type=='small' else 0,
        hall_count if hall_type=='luxury' else 0,
        rate, price
    ))
    conn.commit()

    return render_template('index.html', price=f"Estimated Price: ₹ {price}")

@app.route('/feedback', methods=['GET','POST'])
def feedback():
    if request.method == 'POST':
        name = request.form['name']
        rating = int(request.form['rating'])
        comment = request.form['comment']

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO feedback(name, rating, comment) VALUES(%s,%s,%s)",
            (name, rating, comment)
        )
        conn.commit()
        return redirect('/')

    return render_template('feedback.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
