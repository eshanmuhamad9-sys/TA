from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = 'secret123'

#db
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="rawat_inap"
    )

#loginn dan register
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        role = request.form.get('role')
        username = request.form.get('username')
        password = request.form.get('password')

        # 🔥 VALIDASI ROLE
        if not role:
            return render_template("login.html", error="Pilih role dulu!")

        db = get_db()
        cur = db.cursor(dictionary=True)

        cur.execute("""
            SELECT * FROM users 
            WHERE username=%s AND password=%s AND role=%s
        """, (username, password, role))

        user = cur.fetchone()

        if user:
            session['login'] = True
            session['role'] = user['role']
            session['username'] = user['username']
            return redirect('/')
        else:
            return render_template("login.html", error="Login gagal!")

    return render_template("login.html")

@app.route('/register', methods=['POST'])
def register():
    db = get_db()
    cur = db.cursor()

    username = request.form['username']
    password = request.form['password']
    role = request.form['role']

    # cek username sudah ada
    cur.execute("SELECT * FROM users WHERE username=%s", (username,))
    if cur.fetchone():
        return "Username sudah digunakan!"

    cur.execute("""
        INSERT INTO users (username, password, role)
        VALUES (%s, %s, %s)
    """, (username, password, role))

    db.commit()
    return redirect('/login')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

#dashboard
@app.route('/')
def dashboard():
    if 'login' not in session:
        return redirect('/login')
    
    db = get_db()
    cur = db.cursor(dictionary=True)

    #total pasien
    cur.execute("SELECT COUNT(*) as total FROM pasien")
    total_pasien = cur.fetchone()['total']

    #total transaksi
    cur.execute("SELECT COUNT(*) as total FROM transaksi")
    total_transaksi = cur.fetchone()['total']

    #total pendapatan
    cur.execute("SELECT SUM(biaya_tindakan) as total FROM transaksi")
    total_uang = cur.fetchone()['total'] or 0

    #data chart (per hari)
    cur.execute("""
        SELECT tanggal, SUM(biaya_tindakan) as total
        FROM transaksi
        GROUP BY tanggal
        ORDER BY tanggal
    """)
    chart = cur.fetchall()

    # data chart per jam
    try:
        cur.execute("""
            SELECT HOUR(created_at) as jam, SUM(biaya_tindakan) as total
            FROM transaksi
            WHERE DATE(created_at) = CURDATE()
            GROUP BY HOUR(created_at)
            ORDER BY jam
        """)
        rows = cur.fetchall()
        chart_jam = [{'jam': str(r['jam']), 'total': float(r['total'])} for r in rows]
    except Exception:
        chart_jam = []

    return render_template(
        'dashboard.html',
        pasien=total_pasien,
        transaksi=total_transaksi,
        uang=total_uang,
        chart=chart,
        chart_jam=chart_jam
    )
    
@app.route('/rawat')
def rawat():
    if 'login' not in session:
        return redirect('/login')

    db = get_db()
    cur = db.cursor(dictionary=True)

    #join tampil nama pasien
    cur.execute("""
        SELECT r.id_rawat_inap, r.id_pasien, p.nama_pasien, r.id_kasur, r.status
        FROM rawat_inap r
        JOIN pasien p ON r.id_pasien = p.nik
    """)
    rawat = cur.fetchall()

    # dropdown pasien
    cur.execute("SELECT * FROM pasien")
    pasien = cur.fetchall()

    # dropdown kasur
    cur.execute("SELECT * FROM kasur")
    kasur = cur.fetchall()

    return render_template('rawat.html', rawat=rawat, pasien=pasien, kasur=kasur)

# ================= TAMBAH RAWAT =================
@app.route('/tambah_rawat', methods=['POST'])
def tambah_rawat():
    if 'login' not in session:
        return redirect('/login')

    pasien = request.form['pasien']
    kasur = request.form['kasur']
    masuk = request.form['masuk']
    keluar = request.form['keluar']

    db = get_db()
    cur = db.cursor()

    cur.execute("""
        INSERT INTO rawat_inap (id_pasien, id_kasur, tanggal_masuk, tanggal_keluar, status)
        VALUES (%s, %s, %s, %s, %s)
    """, (pasien, kasur, masuk, keluar, 'Dirawat'))

    db.commit()

    return redirect('/rawat')


@app.route('/dokter')
def dokter():
    if 'login' not in session:
        return redirect('/login')

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM dokter")
    data = cur.fetchall()

    return render_template('dokter.html', dokter=data)


@app.route('/tambah_dokter', methods=['POST'])
def tambah_dokter():
    db = get_db()
    cur = db.cursor()

    nama = request.form['nama']
    spesialis = request.form['spesialis']

    cur.execute("INSERT INTO dokter (nama_dokter, spesialis) VALUES (%s,%s)", (nama, spesialis))
    db.commit()

    return redirect('/dokter')

@app.route('/perawat')
def perawat():
    if 'login' not in session:
        return redirect('/login')

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM perawat")
    data = cur.fetchall()

    return render_template('perawat.html', perawat=data)


@app.route('/tambah_perawat', methods=['POST'])
def tambah_perawat():
    db = get_db()
    cur = db.cursor()

    nama = request.form['nama']

    cur.execute("INSERT INTO perawat (nama_perawat) VALUES (%s)", (nama,))
    db.commit()

    return redirect('/perawat')

@app.route('/pasien')
def pasien():
    if 'login' not in session:
        return redirect('/login')

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM pasien")
    data = cur.fetchall()

    return render_template('pasien.html', pasien=data)


@app.route('/tambah_pasien', methods=['POST'])
def tambah_pasien():
    db = get_db()
    cur = db.cursor()

    nik = request.form['nik']
    no_rm = request.form['rm']  # boleh tetap 'rm' dari form
    nama = request.form['nama']
    tgl = request.form['tgl']
    jk = request.form['jk']
    alamat = request.form['alamat']
    daftar = request.form['daftar']

    cur.execute("""
        INSERT INTO pasien 
        (nik, no_rekam_medis, nama_pasien, tanggal_lahir, jenis_kelamin, alamat, tanggal_daftar)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (nik, no_rm, nama, tgl, jk, alamat, daftar))

    db.commit()

    return redirect('/pasien')

@app.route('/apotek')
def apotek():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT * FROM obat")
    data = cur.fetchall()

    return render_template('apotek.html', obat=data)


@app.route('/tambah_obat', methods=['POST'])
def tambah_obat():
    db = get_db()
    cur = db.cursor()

    nama = request.form['nama']
    harga = request.form['harga']
    stok = request.form['stok']

    cur.execute("INSERT INTO obat (nama_obat,harga,stok) VALUES (%s,%s,%s)", (nama,harga,stok))
    db.commit()

    return redirect('/apotek')

@app.route('/transaksi')
def transaksi():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT nik, nama_pasien FROM pasien")
    pasien = cur.fetchall()

    cur.execute("SELECT id_obat, nama_obat, harga FROM obat")
    obat = cur.fetchall()

    cur.execute("SELECT id_tindakan, nama_tindakan, harga FROM tindakan")
    tindakan = cur.fetchall()

    return render_template(
        'transaksi.html',
        pasien=pasien,
        obat=obat,
        tindakan=tindakan
    )

@app.route('/update_transaksi/<int:id>', methods=['POST'])
def update_transaksi(id):
    db = get_db()
    cur = db.cursor()

    pasien = request.form['pasien']
    tindakan = request.form['tindakan']
    biaya = request.form['biaya']

    cur.execute("""
        UPDATE transaksi 
        SET id_pasien=%s, id_tindakan=%s, biaya_tindakan=%s
        WHERE id_transaksi=%s
    """, (pasien, tindakan, biaya, id))

    db.commit()
    return redirect('/transaksi')

@app.route('/edit_transaksi/<int:id>')
def edit_transaksi(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    # transaksi
    cur.execute("SELECT * FROM transaksi WHERE id_transaksi=%s", (id,))
    transaksi = cur.fetchone()

    # pasien
    cur.execute("SELECT * FROM pasien")
    pasien = cur.fetchall()

    # tindakan
    cur.execute("SELECT * FROM tindakan")
    tindakan = cur.fetchall()

    # 🔥 TAMBAHKAN INI (WAJIB)
    cur.execute("SELECT * FROM obat")
    obat = cur.fetchall()

    # 🔥 ambil detail obat (kalau ada)
    cur.execute("SELECT * FROM detail_obat WHERE id_transaksi=%s", (id,))
    detail = cur.fetchone()

    return render_template('edit_transaksi.html',
        t=transaksi,
        pasien=pasien,
        tindakan=tindakan,
        obat=obat,   # 🔥 INI KUNCI
        d=detail
    )
    
@app.route('/hapus_transaksi/<int:id>')
def hapus_transaksi(id):
    db = get_db()
    cur = db.cursor()

    # hapus detail dulu (biar tidak kena FK)
    cur.execute("DELETE FROM detail_obat WHERE id_transaksi=%s", (id,))
    cur.execute("DELETE FROM transaksi WHERE id_transaksi=%s", (id,))

    db.commit()
    return redirect('/transaksi')

@app.route('/simpan_transaksi', methods=['POST'])
def simpan_transaksi():
    db = get_db()
    cur = db.cursor()

    pasien = request.form.get('pasien')
    tindakan = request.form.get('tindakan')
    biaya = request.form.get('biaya')


    cur.execute("SELECT nik FROM pasien WHERE nik=%s", (pasien,))
    if not cur.fetchone():
        return "ERROR: Pasien tidak ditemukan"

    cur.execute("SELECT id_tindakan FROM tindakan WHERE id_tindakan=%s", (tindakan,))
    if not cur.fetchone():
        return "ERROR: Tindakan tidak ditemukan"

    #insert transaksi
    cur.execute("""
        INSERT INTO transaksi (id_pasien, id_tindakan, biaya_tindakan, tanggal)
        VALUES (%s,%s,%s,CURDATE())
    """, (pasien, tindakan, biaya))

    id_transaksi = cur.lastrowid

    # OBAT (OPSIONAL)
    obat_id = request.form.get('obat')
    jumlah = request.form.get('jumlah')

    if obat_id and jumlah:
        cur.execute("SELECT harga FROM obat WHERE id_obat=%s", (obat_id,))
        harga = cur.fetchone()[0]

        subtotal = harga * int(jumlah)
        
        cur.execute("""
            INSERT INTO detail_obat (id_transaksi,id_obat,jumlah,subtotal)
            VALUES (%s,%s,%s,%s)
        """, (id_transaksi, obat_id, jumlah, subtotal))

    db.commit()

    return redirect("/data_transaksi")

@app.route('/struk/<int:id>')
def struk(id):
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
    SELECT t.*, p.nama_pasien, tk.nama_tindakan
    FROM transaksi t
    JOIN pasien p ON t.id_pasien = p.nik
    JOIN tindakan tk ON t.id_tindakan = tk.id_tindakan
    WHERE t.id_transaksi=%s
    """, (id,))
    transaksi = cur.fetchone()

    cur.execute("""
    SELECT d.*, o.nama_obat 
    FROM detail_obat d
    JOIN obat o ON d.id_obat=o.id_obat
    WHERE d.id_transaksi=%s
    """, (id,))
    detail = cur.fetchall()

    total_obat = sum(d['subtotal'] for d in detail)
    total = total_obat + transaksi['biaya_tindakan']

    return render_template('struk.html', t=transaksi, detail=detail, total=total)

@app.route('/data_transaksi')
def data_transaksi():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
    SELECT t.id_transaksi, p.nama_pasien, tk.nama_tindakan, t.biaya_tindakan
    FROM transaksi t
    JOIN pasien p ON t.id_pasien = p.nik
    JOIN tindakan tk ON t.id_tindakan = tk.id_tindakan
    """)

    data = cur.fetchall()

    return render_template('data_transaksi.html', data=data)



@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)