from flask import Flask, render_template, request, redirect, session, jsonify
import mysql.connector
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = 'secret123'

# ─── DB Connection ────────────────────────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="wt"
    )

# ─── Login / Logout ───────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role     = request.form.get('role')
        username = request.form.get('username')
        password = request.form.get('password')

        if not role:
            return render_template("login.html", error="Pilih role dulu!")

        db  = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s AND role=%s",
            (username, password, role)
        )
        user = cur.fetchone()

        if user:
            session['login']    = True
            session['role']     = user['role']
            session['username'] = user['username']
            return redirect('/')
        else:
            return render_template("login.html", error="Username, password, atau role salah!")

    return render_template("login.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        db  = get_db()
        cur = db.cursor()

        username = request.form['username']
        password = request.form['password']
        role     = request.form['role']

        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        if cur.fetchone():
            return render_template("register.html", error="Username sudah digunakan!")

        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, password, role)
        )
        db.commit()
        return redirect('/login')

    return render_template("register.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ─── Dashboard ────────────────────────────────────────────────────────────────
# --- Bagian Dashboard ---
# --- Bagian Dashboard ---
@app.route('/')
def dashboard():
    if 'login' not in session:
        return redirect('/login')

    db = get_db()
    cur = db.cursor(dictionary=True)

    # Info Pasien (Dapat dilihat semua role)
    cur.execute("SELECT COUNT(*) as total FROM pasien")
    total_pasien = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) as total FROM rawat_inap WHERE status='Dirawat'")
    pasien_dirawat = cur.fetchone()['total']

    # Inisialisasi variabel keamanan
    total_transaksi = 0
    total_uang = 0
    chart = []
    chart_jam = []

    # Khusus Admin: Ambil data keuangan & grafik detail
    if session.get('role') == 'admin':
        cur.execute("SELECT COUNT(*) as total FROM transaksi")
        total_transaksi = cur.fetchone()['total']
        cur.execute("SELECT COALESCE(SUM(total_biaya), 0) as total FROM transaksi")
        total_uang = cur.fetchone()['total']

        # Grafik Harian: Hari, Tanggal Bulan Tahun[cite: 8]
        cur.execute("""
            SELECT DATE_FORMAT(created_at, '%W, %d %b %Y') as label_hari, 
                   SUM(total_biaya) as total 
            FROM transaksi 
            GROUP BY DATE(created_at) 
            ORDER BY created_at ASC
        """)
        chart = cur.fetchall()

        # Grafik Detail: Jam:Menit Hari Ini[cite: 8]
        cur.execute("""
            SELECT DATE_FORMAT(created_at, '%H:%i') as label_jam, 
                   total_biaya as total
            FROM transaksi 
            WHERE DATE(created_at) = CURDATE() 
            ORDER BY created_at ASC
        """)
        chart_jam = cur.fetchall()

    # Pastikan nama file template sesuai (dashboard.html)[cite: 8]
    return render_template(
        'dashboard.html',
        pasien=total_pasien,
        transaksi=total_transaksi,
        uang=total_uang,
        chart=chart,
        chart_jam=chart_jam,
        pasien_dirawat=pasien_dirawat
    )

# ─── Rawat Inap ───────────────────────────────────────────────────────────────
@app.route('/rawat')
def rawat():
    if 'login' not in session:
        return redirect('/login')

    db  = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT r.id_rawat_inap, r.id_pasien, p.nama_pasien,
               r.id_kasur, k.nomor_kasur,
               ru.nama_ruangan, ru.kelas, ru.harga_per_malam,
               r.tanggal_masuk, r.tanggal_keluar,
               r.jumlah_hari, r.biaya_kamar, r.status
        FROM rawat_inap r
        JOIN pasien p   ON r.id_pasien = p.nik
        JOIN kasur  k   ON r.id_kasur  = k.id_kasur
        JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
        ORDER BY r.status DESC, r.tanggal_masuk DESC
    """)
    rawat_list = cur.fetchall()

    cur.execute("SELECT nik, nama_pasien FROM pasien ORDER BY nama_pasien")
    pasien = cur.fetchall()

    cur.execute("""
        SELECT k.id_kasur, k.nomor_kasur, ru.nama_ruangan, ru.kelas, ru.harga_per_malam
        FROM kasur k
        JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
        WHERE k.status = 'Kosong'
        ORDER BY ru.kelas, k.nomor_kasur
    """)
    kasur_tersedia = cur.fetchall()
    print("DEBUG KASUR:", kasur_tersedia)

    return render_template(
        'rawat.html',
        rawat=rawat_list,
        pasien=pasien,
        kasur_tersedia=kasur_tersedia
    )
    
@app.route('/tambah_rawat', methods=['POST'])
def tambah_rawat():
    if 'login' not in session:
        return redirect('/login')

    id_pasien = request.form['pasien']
    id_kasur  = request.form['kasur']
    masuk     = request.form['masuk']

    db  = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT ru.harga_per_malam
        FROM kasur k
        JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
        WHERE k.id_kasur = %s
    """, (id_kasur,))
    row = cur.fetchone()
    harga_per_malam = float(row['harga_per_malam']) if row else 0

    cur2 = db.cursor()
    cur2.execute("""
        INSERT INTO rawat_inap (id_pasien, id_kasur, tanggal_masuk, status)
        VALUES (%s, %s, %s, 'Dirawat')
    """, (id_pasien, id_kasur, masuk))

    cur2.execute("UPDATE kasur SET status='Terisi' WHERE id_kasur=%s", (id_kasur,))
    db.commit()

    return redirect('/rawat')

@app.route('/pulangkan_rawat/<int:id>', methods=['POST'])
def pulangkan_rawat(id):
    if 'login' not in session:
        return redirect('/login')

    tgl_keluar = request.form.get('tgl_keluar', date.today().isoformat())
    db  = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT r.tanggal_masuk, r.id_kasur,
               ru.harga_per_malam
        FROM rawat_inap r
        JOIN kasur k ON r.id_kasur = k.id_kasur
        JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
        WHERE r.id_rawat_inap = %s
    """, (id,))
    row = cur.fetchone()

    tgl_masuk = row['tanggal_masuk']
    harga     = float(row['harga_per_malam'])
    id_kasur  = row['id_kasur']

    tgl_k = datetime.strptime(tgl_keluar, '%Y-%m-%d').date()
    jumlah_hari = max((tgl_k - tgl_masuk).days, 1)
    biaya_kamar = jumlah_hari * harga

    cur2 = db.cursor()
    cur2.execute("""
        UPDATE rawat_inap
        SET tanggal_keluar=%s, jumlah_hari=%s, biaya_kamar=%s, status='Pulang'
        WHERE id_rawat_inap=%s
    """, (tgl_keluar, jumlah_hari, biaya_kamar, id))

    cur2.execute("UPDATE kasur SET status='Kosong' WHERE id_kasur=%s", (id_kasur,))
    db.commit()

    return redirect('/rawat')

# ─── Dokter ───────────────────────────────────────────────────────────────────
@app.route('/dokter')
def dokter():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM dokter")
    return render_template('dokter.html', dokter=cur.fetchall())

@app.route('/tambah_dokter', methods=['POST'])
def tambah_dokter():
    db  = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO dokter (nama_dokter, spesialis) VALUES (%s,%s)",
        (request.form['nama'], request.form['spesialis'])
    )
    db.commit()
    return redirect('/dokter')

# ─── Perawat ──────────────────────────────────────────────────────────────────
@app.route('/perawat')
def perawat():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM perawat")
    return render_template('perawat.html', perawat=cur.fetchall())

@app.route('/tambah_perawat', methods=['POST'])
def tambah_perawat():
    db  = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO perawat (nama_perawat) VALUES (%s)", (request.form['nama'],))
    db.commit()
    return redirect('/perawat')

# ─── Pasien ───────────────────────────────────────────────────────────────────
@app.route('/pasien')
def pasien():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM pasien")
    return render_template('pasien.html', pasien=cur.fetchall())

@app.route('/tambah_pasien', methods=['POST'])
def tambah_pasien():
    db  = get_db()
    cur = db.cursor()
    cur.execute("""
        INSERT INTO pasien (nik, no_rekam_medis, nama_pasien, tanggal_lahir, jenis_kelamin, alamat, tanggal_daftar)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (
        request.form['nik'],
        request.form['rm'],
        request.form['nama'],
        request.form['tgl'],
        request.form['jk'],
        request.form['alamat'],
        request.form['daftar']
    ))
    db.commit()
    return redirect('/pasien')

# ─── Apotek / Obat ────────────────────────────────────────────────────────────
@app.route('/apotek')
def apotek():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM obat")
    return render_template('apotek.html', obat=cur.fetchall())

@app.route('/tambah_obat', methods=['POST'])
def tambah_obat():
    db  = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO obat (nama_obat, jenis_obat, harga, stok) VALUES (%s,%s,%s,%s)",
        (request.form['nama'], request.form.get('jenis',''), request.form['harga'], request.form['stok'])
    )
    db.commit()
    return redirect('/apotek')

# ─── Tindakan Tambahan ────────────────────────────────────────────────────────
@app.route('/tindakan')
def tindakan():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM tindakan_tambahan ORDER BY nama_tindakan")
    return render_template('tindakan.html', tindakan=cur.fetchall())

@app.route('/tambah_tindakan', methods=['POST'])
def tambah_tindakan():
    db  = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO tindakan_tambahan (nama_tindakan, keterangan, harga) VALUES (%s,%s,%s)",
        (request.form['nama'], request.form.get('keterangan',''), request.form['harga'])
    )
    db.commit()
    return redirect('/tindakan')

@app.route('/hapus_tindakan/<int:id>')
def hapus_tindakan(id):
    db  = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM tindakan_tambahan WHERE id_tindakan=%s", (id,))
    db.commit()
    return redirect('/tindakan')

# ─── Ruangan ──────────────────────────────────────────────────────────────────
@app.route('/ruangan')
def ruangan():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT r.*, COUNT(k.id_kasur) as total_kasur,
               SUM(k.status='Kosong') as kosong,
               SUM(k.status='Terisi') as terisi
        FROM ruangan r
        LEFT JOIN kasur k ON r.id_ruangan = k.id_ruangan
        GROUP BY r.id_ruangan
        ORDER BY r.kelas, r.nama_ruangan
    """)
    ruangan = cur.fetchall()
    return render_template('ruangan.html', ruangan=ruangan)

@app.route('/tambah_ruangan', methods=['POST'])
def tambah_ruangan():
    db  = get_db()
    cur = db.cursor()
    nama   = request.form['nama']
    kelas  = request.form['kelas']
    harga  = request.form['harga']
    jumlah = int(request.form.get('jumlah_kasur', 1))

    cur.execute(
        "INSERT INTO ruangan (nama_ruangan, kelas, harga_per_malam, status) VALUES (%s,%s,%s,'Tersedia')",
        (nama, kelas, harga)
    )
    id_ruangan = cur.lastrowid

    for i in range(1, jumlah + 1):
        nomor = f"K-{id_ruangan:02d}{i:02d}"
        cur.execute(
            "INSERT INTO kasur (id_ruangan, nomor_kasur, status) VALUES (%s,%s,'Kosong')",
            (id_ruangan, nomor)
        )
    db.commit()
    return redirect('/ruangan')

# ─── Transaksi ────────────────────────────────────────────────────────────────
@app.route('/transaksi')
def transaksi():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT DISTINCT p.nik, p.nama_pasien
        FROM pasien p
        JOIN rawat_inap r ON p.nik = r.id_pasien
        ORDER BY p.nama_pasien
    """)
    pasien = cur.fetchall()

    cur.execute("SELECT * FROM obat WHERE stok > 0 ORDER BY nama_obat")
    obat = cur.fetchall()

    cur.execute("SELECT * FROM tindakan_tambahan ORDER BY nama_tindakan")
    tindakan = cur.fetchall()

    cur.execute("SELECT id_dokter, nama_dokter, spesialis FROM dokter ORDER BY nama_dokter")
    dokter = cur.fetchall()

    return render_template('transaksi.html', pasien=pasien, obat=obat, tindakan=tindakan, dokter=dokter)


@app.route('/get_rawat_pasien/<nik>')
def get_rawat_pasien(nik):
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT r.id_rawat_inap, r.tanggal_masuk, r.biaya_kamar,
               r.jumlah_hari, ru.kelas, ru.harga_per_malam,
               k.nomor_kasur, ru.nama_ruangan
        FROM rawat_inap r
        JOIN kasur k ON r.id_kasur = k.id_kasur
        JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
        WHERE r.id_pasien = %s
        ORDER BY r.tanggal_masuk DESC
    """, (nik,))
    data = cur.fetchall()
    for d in data:
        d['biaya_kamar']     = float(d['biaya_kamar'])
        d['harga_per_malam'] = float(d['harga_per_malam'])
        d['tanggal_masuk']   = str(d['tanggal_masuk'])
    return jsonify(data)

@app.route('/get_harga_tindakan/<int:id>')
def get_harga_tindakan(id):
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT harga FROM tindakan_tambahan WHERE id_tindakan=%s", (id,))
    row = cur.fetchone()
    return jsonify({'harga': float(row['harga']) if row else 0})

@app.route('/get_harga_obat/<int:id>')
def get_harga_obat(id):
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT harga, stok FROM obat WHERE id_obat=%s", (id,))
    row = cur.fetchone()
    return jsonify({'harga': float(row['harga']), 'stok': row['stok']} if row else {'harga': 0, 'stok': 0})

@app.route('/simpan_transaksi', methods=['POST'])
def simpan_transaksi():
    if 'login' not in session:
        return redirect('/login')

    db  = get_db()
    cur = db.cursor(dictionary=True)

    id_pasien         = request.form.get('pasien')
    id_rawat_inap     = request.form.get('rawat_inap') or None
    id_tindakan       = request.form.get('tindakan') or None
    metode_pembayaran = request.form.get('metode_pembayaran', 'Cash')
    keluhan           = request.form.get('keluhan', '')
    id_dokter         = request.form.get('dokter') or None

    if not id_rawat_inap:
        cur.execute("""
            SELECT id_rawat_inap FROM rawat_inap
            WHERE id_pasien=%s
            ORDER BY tanggal_masuk DESC LIMIT 1
        """, (id_pasien,))
        row = cur.fetchone()
        id_rawat_inap = row['id_rawat_inap'] if row else None

    biaya_kamar = 0
    if id_rawat_inap:
        cur.execute("""
            SELECT ru.harga_per_malam,
                   GREATEST(DATEDIFF(COALESCE(r.tanggal_keluar, CURDATE()), r.tanggal_masuk), 1) as jumlah_hari
            FROM rawat_inap r
            JOIN kasur k ON r.id_kasur = k.id_kasur
            JOIN ruangan ru ON k.id_ruangan = ru.id_ruangan
            WHERE r.id_rawat_inap=%s
        """, (id_rawat_inap,))
        row = cur.fetchone()
        if row:
            biaya_kamar = float(row['harga_per_malam'] or 0) * int(row['jumlah_hari'] or 1)

    biaya_tindakan = 0
    if id_tindakan:
        cur.execute("SELECT harga FROM tindakan_tambahan WHERE id_tindakan=%s", (id_tindakan,))
        row = cur.fetchone()
        if row:
            biaya_tindakan = float(row['harga'] or 0)

    total_obat = 0
    obat_data  = []
    obat_id  = request.form.get('obat') or None
    obat_jml = request.form.get('jumlah') or None
    if obat_id and obat_jml:
        try:
            obat_jml_int = int(obat_jml)
        except Exception:
            obat_jml_int = 0
        if obat_jml_int > 0:
            cur.execute("SELECT harga FROM obat WHERE id_obat=%s", (obat_id,))
            row = cur.fetchone()
            if row:
                harga_obat = float(row['harga'] or 0)
                subtotal   = harga_obat * obat_jml_int
                total_obat = subtotal
                obat_data.append((obat_id, obat_jml_int, subtotal))

    total_biaya = biaya_kamar + biaya_tindakan + total_obat

    cur2 = db.cursor()
    cur2.execute("""
        INSERT INTO transaksi
            (id_pasien, id_rawat_inap, id_tindakan, id_dokter, keluhan,
             biaya_kamar, biaya_tindakan, total_biaya, metode_pembayaran, tanggal, created_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,CURDATE(),NOW())
    """, (id_pasien, id_rawat_inap, id_tindakan, id_dokter, keluhan,
          biaya_kamar, biaya_tindakan, total_biaya, metode_pembayaran))

    id_transaksi = cur2.lastrowid

    for oid, jml, subtotal in obat_data:
        cur2.execute(
            "INSERT INTO detail_obat (id_transaksi, id_obat, jumlah, subtotal) VALUES (%s,%s,%s,%s)",
            (id_transaksi, oid, jml, subtotal)
        )
        cur2.execute("UPDATE obat SET stok = stok - %s WHERE id_obat=%s", (jml, oid))

    db.commit()
    return redirect(f'/struk/{id_transaksi}')  # ← langsung ke struk setelah simpan

@app.route('/data_transaksi')
def data_transaksi():
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT t.id_transaksi, p.nama_pasien,
               COALESCE(tt.nama_tindakan, '-') as nama_tindakan,
               t.biaya_kamar, t.biaya_tindakan, t.total_biaya,
               t.tanggal, t.created_at
        FROM transaksi t
        JOIN pasien p ON t.id_pasien = p.nik
        LEFT JOIN tindakan_tambahan tt ON t.id_tindakan = tt.id_tindakan
        ORDER BY t.created_at DESC
    """)
    return render_template('data_transaksi.html', data=cur.fetchall())

@app.route('/hapus_transaksi/<int:id>')
def hapus_transaksi(id):
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM detail_obat WHERE id_transaksi=%s", (id,))
    cur.execute("DELETE FROM transaksi WHERE id_transaksi=%s", (id,))
    db.commit()
    return redirect('/data_transaksi')

# ─── Struk (Lihat) ────────────────────────────────────────────────────────────
@app.route('/struk/<int:id>')
def struk(id):
    if 'login' not in session:
        return redirect('/login')
    db  = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT t.id_transaksi, t.id_pasien, t.id_rawat_inap, t.id_tindakan,
               t.biaya_kamar, t.biaya_tindakan, t.total_biaya,
               t.metode_pembayaran, t.keluhan,
               t.tanggal, t.created_at,
               p.nama_pasien,
               COALESCE(tt.nama_tindakan, '-') as nama_tindakan,
               COALESCE(ru.kelas, '-')         as kelas,
               COALESCE(ru.nama_ruangan, '-')  as nama_ruangan,
               COALESCE(k.nomor_kasur, '-')    as nomor_kasur,
               COALESCE(d.nama_dokter, '-')    as nama_dokter,
               COALESCE(d.spesialis, '-')      as spesialis_dokter,
               r.tanggal_masuk, r.tanggal_keluar, r.jumlah_hari
        FROM transaksi t
        JOIN pasien p ON t.id_pasien = p.nik
        LEFT JOIN tindakan_tambahan tt ON t.id_tindakan = tt.id_tindakan
        LEFT JOIN dokter d             ON t.id_dokter   = d.id_dokter
        LEFT JOIN rawat_inap r  ON t.id_rawat_inap = r.id_rawat_inap
        LEFT JOIN kasur k       ON r.id_kasur = k.id_kasur
        LEFT JOIN ruangan ru    ON k.id_ruangan = ru.id_ruangan
        WHERE t.id_transaksi=%s
    """, (id,))
    trx = cur.fetchone()

    if not trx:
        return redirect('/data_transaksi')

    cur.execute("""
        SELECT d.jumlah, d.subtotal, o.nama_obat
        FROM detail_obat d
        JOIN obat o ON d.id_obat = o.id_obat
        WHERE d.id_transaksi=%s
    """, (id,))
    detail = cur.fetchall()

    # Hitung total obat untuk ditampilkan di struk
    total_obat = sum(float(d['subtotal']) for d in detail)
    total      = float(trx['biaya_kamar'] or 0) + float(trx['biaya_tindakan'] or 0) + total_obat

    return render_template('struk.html', t=trx, detail=detail, total=total)

# ─── Edit Transaksi ───────────────────────────────────────────────────────────
@app.route('/edit_transaksi/<int:id>', methods=['GET', 'POST'])
def edit_transaksi(id):
    if 'login' not in session:
        return redirect('/login')

    db  = get_db()
    cur = db.cursor(dictionary=True)

    if request.method == 'POST':
        id_tindakan    = request.form.get('tindakan') or None
        obat_id        = request.form.get('obat') or None
        obat_jml       = request.form.get('jumlah') or None

        # Ambil data transaksi lama untuk recalculate
        cur.execute("SELECT * FROM transaksi WHERE id_transaksi=%s", (id,))
        trx_lama = cur.fetchone()

        biaya_kamar = float(trx_lama['biaya_kamar'] or 0)  # biaya kamar tidak diubah

        # Hitung biaya tindakan baru
        biaya_tindakan = 0
        if id_tindakan:
            cur.execute("SELECT harga FROM tindakan_tambahan WHERE id_tindakan=%s", (id_tindakan,))
            row = cur.fetchone()
            if row:
                biaya_tindakan = float(row['harga'] or 0)

        # Kembalikan stok obat lama
        cur.execute("SELECT * FROM detail_obat WHERE id_transaksi=%s", (id,))
        obat_lama = cur.fetchall()
        cur2 = db.cursor()
        for o in obat_lama:
            cur2.execute("UPDATE obat SET stok = stok + %s WHERE id_obat=%s", (o['jumlah'], o['id_obat']))
        cur2.execute("DELETE FROM detail_obat WHERE id_transaksi=%s", (id,))

        # Hitung obat baru
        total_obat = 0
        if obat_id and obat_jml:
            try:
                obat_jml_int = int(obat_jml)
            except Exception:
                obat_jml_int = 0
            if obat_jml_int > 0:
                cur.execute("SELECT harga FROM obat WHERE id_obat=%s", (obat_id,))
                row = cur.fetchone()
                if row:
                    harga_obat = float(row['harga'] or 0)
                    subtotal   = harga_obat * obat_jml_int
                    total_obat = subtotal
                    cur2.execute(
                        "INSERT INTO detail_obat (id_transaksi, id_obat, jumlah, subtotal) VALUES (%s,%s,%s,%s)",
                        (id, obat_id, obat_jml_int, subtotal)
                    )
                    cur2.execute("UPDATE obat SET stok = stok - %s WHERE id_obat=%s", (obat_jml_int, obat_id))

        total_biaya = biaya_kamar + biaya_tindakan + total_obat

        cur2.execute("""
            UPDATE transaksi
            SET id_tindakan=%s, biaya_tindakan=%s, total_biaya=%s
            WHERE id_transaksi=%s
        """, (id_tindakan, biaya_tindakan, total_biaya, id))
        db.commit()

        return redirect(f'/struk/{id}')

    # GET: tampilkan form edit
    cur.execute("""
        SELECT t.*, p.nama_pasien,
               COALESCE(tt.nama_tindakan, '-') as nama_tindakan
        FROM transaksi t
        JOIN pasien p ON t.id_pasien = p.nik
        LEFT JOIN tindakan_tambahan tt ON t.id_tindakan = tt.id_tindakan
        WHERE t.id_transaksi=%s
    """, (id,))
    trx = cur.fetchone()

    if not trx:
        return redirect('/data_transaksi')

    cur.execute("""
        SELECT d.*, o.nama_obat
        FROM detail_obat d
        JOIN obat o ON d.id_obat = o.id_obat
        WHERE d.id_transaksi=%s
    """, (id,))
    detail_obat = cur.fetchall()

    cur.execute("SELECT * FROM tindakan_tambahan ORDER BY nama_tindakan")
    tindakan = cur.fetchall()

    cur.execute("SELECT * FROM obat ORDER BY nama_obat")
    obat = cur.fetchall()

    return render_template('edit_transaksi.html',
                           trx=trx,
                           detail_obat=detail_obat,
                           tindakan=tindakan,
                           obat=obat)

# ─── Error Handlers ───────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
