# ============================================================
# SETTINGS.PY: pengaturan utama project RuangTulis
# ============================================================
import os                  # untuk membaca pengaturan rahasia (variabel lingkungan) dari Render
from pathlib import Path

import dj_database_url     # membaca alamat database dari satu baris teks

# BASE_DIR: folder utama project (folder yang berisi manage.py).
# Dipakai sebagai patokan lokasi file lain, misalnya database.
BASE_DIR = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------
# KEAMANAN
# ------------------------------------------------------------
# Kunci rahasia untuk mengamankan sesi login dan token CSRF.
# Di Render, kunci diambil dari pengaturan rahasia bernama SECRET_KEY (diisi di Langkah 17).
# Kalau tidak ada (misalnya di laptop), dipakai kunci lama sebagai cadangan.
SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-m_qir_0x-_jecoz%lrd%wu@zm#%uq%x%)k*vdc6cd(bnm_!uh',
)

# Render otomatis membuat variabel bernama RENDER di servernya.
# - Di laptop: RENDER tidak ada, jadi DEBUG = True (mode pengembangan seperti biasa)
# - Di Render: RENDER ada, jadi DEBUG = False (mode produksi, detail error tidak ditampilkan ke pengunjung)
DEBUG = 'RENDER' not in os.environ

# Daftar alamat yang boleh membuka aplikasi. Di laptop cukup dua ini.
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# Daftar alamat yang dipercaya saat mengirim form (pemeriksaan CSRF). Diisi otomatis di bawah.
CSRF_TRUSTED_ORIGINS = []

# Render otomatis mengisi RENDER_EXTERNAL_HOSTNAME dengan alamat aplikasimu,
# misalnya ruangtulis.onrender.com. Alamat itu ditambahkan ke dua daftar di atas.
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

# Render menerima koneksi HTTPS dari pengunjung, lalu meneruskannya ke Django.
# Baris ini memberi tahu Django bahwa koneksi aslinya HTTPS,
# supaya form login dan registrasi tidak ditolak.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Khusus mode produksi: cookie login hanya dikirim lewat HTTPS
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# ------------------------------------------------------------
# APLIKASI YANG DIPAKAI
# ------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',          # panel admin bawaan (/admin/)
    'django.contrib.auth',           # sistem akun: login, logout, password
    'django.contrib.contenttypes',   # pendukung auth dan admin
    'django.contrib.sessions',       # menyimpan status login pengguna
    'django.contrib.messages',       # pesan singkat seperti "Tulisan berhasil disimpan"
    'django.contrib.staticfiles',    # pengelola file CSS, gambar, JavaScript
    'tulisan',                       # aplikasi kita
]

# Middleware: "penyaring" yang dilewati setiap request sebelum sampai ke views.py.
# Urutannya penting, jangan ditukar.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',            # header keamanan
    'whitenoise.middleware.WhiteNoiseMiddleware',               # menampilkan file statis (CSS, ikon) saat online
    'django.contrib.sessions.middleware.SessionMiddleware',     # membaca sesi login
    'django.middleware.common.CommonMiddleware',                # pengaturan umum URL
    'django.middleware.csrf.CsrfViewMiddleware',                # memeriksa csrf_token di setiap form
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # mengisi request.user
    'django.contrib.messages.middleware.MessageMiddleware',      # mengaktifkan messages
    'django.middleware.clickjacking.XFrameOptionsMiddleware',   # mencegah halaman disisipkan di situs lain
]

# File daftar URL utama (config/urls.py)
ROOT_URLCONF = 'config.urls'

# Pengaturan template HTML
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,   # Django otomatis mencari template di folder tulisan/templates/
        'OPTIONS': {
            # context_processors: variabel yang otomatis tersedia di semua template
            'context_processors': [
                'django.template.context_processors.request',     # {{ request }}
                'django.contrib.auth.context_processors.auth',    # {{ user }}
                'django.contrib.messages.context_processors.messages',  # {{ messages }}
            ],
        },
    },
]

# Titik masuk aplikasi saat dijalankan di server (dipakai saat deploy)
WSGI_APPLICATION = 'config.wsgi.application'


# ------------------------------------------------------------
# DATABASE
# - Di laptop: tetap pakai SQLite (file db.sqlite3) seperti biasa
# - Di Render: pakai PostgreSQL di Neon. Alamatnya diambil dari
#   pengaturan rahasia bernama DATABASE_URL (diisi di Langkah 16 dan 17)
# ------------------------------------------------------------
DATABASES = {
    'default': dj_database_url.config(
        # default: dipakai kalau DATABASE_URL tidak ada, yaitu SQLite di laptop
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,          # koneksi ke database dipakai ulang selama 10 menit, jadi lebih cepat
        conn_health_checks=True,   # cek dulu koneksinya masih hidup sebelum dipakai ulang
    )
}


# ------------------------------------------------------------
# VALIDASI KATA SANDI (dipakai saat registrasi)
# ------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},  # tidak boleh mirip nama pengguna
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},           # minimal 8 karakter
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},          # tidak boleh terlalu umum, misal "12345678"
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},         # tidak boleh angka semua
]


# ------------------------------------------------------------
# BAHASA DAN WAKTU
# ------------------------------------------------------------
LANGUAGE_CODE = 'id'            # pesan bawaan Django dalam Bahasa Indonesia
TIME_ZONE = 'Asia/Jakarta'      # jam mengikuti WIB
USE_I18N = True                 # mengaktifkan terjemahan
USE_TZ = True                   # menyimpan waktu dengan zona waktu


# ------------------------------------------------------------
# FILE STATIS (CSS, gambar, JavaScript)
# ------------------------------------------------------------
STATIC_URL = 'static/'          # awalan alamat file statis, misal /static/tulisan/style.css

# Folder tempat semua file statis dikumpulkan saat deploy (perintah collectstatic).
# Folder ini sudah ada di .gitignore, jadi tidak ikut ke GitHub.
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Cara Django menyimpan file:
# - default: file biasa (bawaan Django)
# - staticfiles: WhiteNoise mengompres file statis dan menambahkan kode unik di namanya,
#   supaya browser selalu mengambil CSS versi terbaru setiap kali ada perubahan
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}

# Tipe kolom id otomatis untuk setiap tabel
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ------------------------------------------------------------
# AKUN DAN LOGIN
# ------------------------------------------------------------
# Model akun yang dipakai: model User buatan kita di app "tulisan", bukan bawaan Django
AUTH_USER_MODEL = 'tulisan.User'

# Halaman login, dipakai saat orang yang belum login membuka halaman yang butuh login
LOGIN_URL = 'login'

# Tujuan cadangan setelah login. Sebenarnya sudah diatur per role di MasukView,
# jadi ini hanya dipakai kalau suatu saat MasukView tidak dipakai.
LOGIN_REDIRECT_URL = 'beranda'

# Tujuan setelah logout: kembali ke beranda
LOGOUT_REDIRECT_URL = 'beranda'