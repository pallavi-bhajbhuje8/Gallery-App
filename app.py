from flask import Flask, render_template, request, redirect
from werkzeug.utils import secure_filename
from flask_mysqldb import MySQL
import os


app=Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'gallery_app'
mysql=MySQL(app)
@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products")
    data = cur.fetchall()
    cur.close()
    return render_template('index.html',products=data)

@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        img = request.files['image']

        filename = secure_filename(img.filename)
        img.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO products(name,price,image) VALUES(%s,%s,%s)",
            (name,price,filename)
        )
        mysql.connection.commit()
        cur.close()

        return redirect('/')

    return render_template('add.html')

@app.route('/delete/<int:id>')
def delete(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM products WHERE id=%s",(id,))
    mysql.connection.commit()
    cur.close()
    return redirect('/')
@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):
    cur = mysql.connection.cursor()
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        img = request.files.get('image')
        # If a new image was uploaded, save it and update record
        if img and img.filename:
            filename = secure_filename(img.filename)
            img.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            cur.execute(
                "UPDATE products SET name=%s, price=%s, image=%s WHERE id=%s",
                (name, price, filename, id)
            )
        else:
            cur.execute(
                "UPDATE products SET name=%s, price=%s WHERE id=%s",
                (name, price, id)
            )
        mysql.connection.commit()
        cur.close()
        return redirect('/')

    # GET -> fetch product and show form
    cur.execute("SELECT * FROM products WHERE id=%s", (id,))
    product = cur.fetchone()
    cur.close()
    return render_template('edit.html', product=product)

if __name__ == "__main__":
    app.run(debug=True)
