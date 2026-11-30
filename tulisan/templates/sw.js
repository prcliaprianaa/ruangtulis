{% load static %}{% comment %}
============================================================
SW.JS: service worker RuangTulis.
Service worker adalah skrip kecil yang berjalan di belakang layar browser.
Gunanya di sini:
1. Syarat supaya aplikasi bisa di-install (PWA)
2. Menampilkan halaman "Kamu sedang offline" kalau internet putus,
   bukan halaman error bawaan browser
File ini sengaja dibuka di alamat /sw.js (bukan /static/...),
karena service worker hanya bisa mengurus halaman di folder tempat dia berada.
Kalau di /sw.js, berarti dia mengurus seluruh aplikasi.
============================================================
{% endcomment %}
// Nama tempat penyimpanan (cache). Kalau isi FILE_AWAL diubah,
// ganti angkanya (misal v2) supaya cache lama otomatis dibuang.
const NAMA_CACHE = 'ruangtulis-v1';

// Alamat halaman offline
const HALAMAN_OFFLINE = '{% url "offline" %}';

// File yang langsung disimpan saat service worker pertama kali dipasang
const FILE_AWAL = [
  HALAMAN_OFFLINE,
  '{% static "tulisan/style.css" %}',
  '{% static "tulisan/ikon/icon-192.png" %}',
];

// 1. INSTALL: dijalankan sekali saat service worker baru dipasang.
//    Simpan file-file di FILE_AWAL ke cache.
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(NAMA_CACHE).then((cache) => cache.addAll(FILE_AWAL))
  );
  self.skipWaiting();   // langsung aktif, tidak menunggu tab lama ditutup
});

// 2. ACTIVATE: dijalankan saat service worker mulai aktif.
//    Hapus cache versi lama (namanya beda dengan NAMA_CACHE).
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((daftarNama) =>
      Promise.all(
        daftarNama
          .filter((nama) => nama !== NAMA_CACHE)
          .map((nama) => caches.delete(nama))
      )
    )
  );
  self.clients.claim();   // langsung mengurus semua tab yang sedang terbuka
});

// 3. FETCH: dijalankan setiap kali aplikasi meminta sesuatu ke server.
self.addEventListener('fetch', (event) => {
  const permintaan = event.request;

  // Hanya mengurus permintaan GET. Kiriman form (POST) seperti login,
  // simpan tulisan, dan moderasi dibiarkan langsung ke server.
  if (permintaan.method !== 'GET') return;

  // a. Membuka halaman: selalu ambil versi terbaru dari server.
  //    Kalau gagal (offline), tampilkan halaman offline dari cache.
  //    Halaman biasa sengaja TIDAK disimpan, karena isinya bisa berubah
  //    dan bisa berisi data akun.
  if (permintaan.mode === 'navigate') {
    event.respondWith(
      fetch(permintaan).catch(() => caches.match(HALAMAN_OFFLINE))
    );
    return;
  }

  // b. File statis (CSS, ikon) dari aplikasi sendiri:
  //    ambil dari server dulu lalu simpan salinannya.
  //    Kalau offline, pakai salinan dari cache.
  const alamat = new URL(permintaan.url);
  if (alamat.origin === self.location.origin && alamat.pathname.startsWith('/static/')) {
    event.respondWith(
      fetch(permintaan)
        .then((jawaban) => {
          const salinan = jawaban.clone();
          caches.open(NAMA_CACHE).then((cache) => cache.put(permintaan, salinan));
          return jawaban;
        })
        .catch(() => caches.match(permintaan))
    );
  }
  // Permintaan lain (misalnya Google Fonts) dibiarkan berjalan seperti biasa.
});