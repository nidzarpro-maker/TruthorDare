"""
🌙 Truth or Dare Bulan
Game Truth or Dare untuk ramai-ramai, bertema bulan.
Semua data (pemain, giliran, riwayat, soal buatan sendiri) disimpan di
st.session_state dan bisa disimpan atau dipulihkan lewat berkas JSON.
Tidak ada database atau penyimpanan otomatis.
"""

import html
import io
import json
import math
import random
import struct
import wave

import streamlit as st

st.set_page_config(page_title="Truth or Dare Bulan", page_icon="🌙", layout="centered")

# ─────────────────────────────────────────────
# DATA: LEVEL & BANK SOAL
# ─────────────────────────────────────────────
# "moon" = nama kelas CSS yang menentukan fase bulan di layar
LEVELS = {
    "santai": {"emoji": "🌕", "nama": "Santai", "moon": "full", "ket": "Ringan dan lucu, aman untuk semua."},
    "seru": {"emoji": "🌓", "nama": "Seru", "moon": "half", "ket": "Mulai mengorek cerita dan menguji nyali."},
    "nekat": {"emoji": "🌑", "nama": "Nekat", "moon": "crescent", "ket": "Berani dan memalukan, tapi tetap sopan."},
    "campur": {"emoji": "🌗", "nama": "Campur", "moon": "gibbous", "ket": "Semua level diacak jadi satu."},
}
LEVEL_ASLI = ["santai", "seru", "nekat"]
JENIS = {"truth": ("🌝", "Truth"), "dare": ("🌚", "Dare")}

BANK = {
    "santai": {
        "truth": [
            "Makanan apa yang paling kamu suka tapi malu mengakuinya?",
            "Apa kebiasaan anehmu saat sendirian di rumah?",
            "Lagu apa yang diam-diam sering kamu putar ulang?",
            "Apa kejadian paling lucu yang pernah menimpamu di sekolah atau kampus?",
            "Kalau besok bisa pindah ke negara mana pun, kamu pilih mana dan kenapa?",
            "Apa julukan masa kecilmu dan dari mana asalnya?",
            "Film atau drama apa yang pernah bikin kamu menangis?",
            "Apa barang yang paling kamu sayang dan tidak mau dipinjamkan?",
        ],
        "dare": [
            "Tirukan suara hewan pilihan teman-temanmu selama 10 detik.",
            "Nyanyikan reff lagu favoritmu tanpa musik.",
            "Bicara dengan logat daerah lain selama 3 putaran giliran.",
            "Menari selama 15 detik tanpa musik.",
            "Sebutkan 5 nama buah dalam 5 detik!",
            "Pasang ekspresi paling sedih sedunia selama 10 detik.",
            "Ceritakan satu lelucon. Kalau tidak ada yang tertawa, ulangi sekali lagi.",
            "Berdiri dengan satu kaki sambil menyebut abjad dari A sampai J.",
        ],
    },
    "seru": {
        "truth": [
            "Apa kebohongan kecil yang paling sering kamu ucapkan?",
            "Siapa di sini yang menurutmu paling sulit dibohongi?",
            "Apa hal paling memalukan yang pernah kamu lakukan di depan umum?",
            "Kapan terakhir kali kamu menangis, dan karena apa?",
            "Kemampuan atau hobi apa yang ingin kamu tunjukkan ke teman-teman?",
            "Hal apa yang kamu kagumi dari salah satu pemain di sini?",
            "Kalimat penyemangat apa yang ingin kamu sampaikan kepada grup?",
            "Apa penyesalan terbesarmu tahun ini?",
        ],
        "dare": [
            "Buat pesan fiktif yang lucu lalu bacakan dengan gaya pembaca berita.",
            "Jadi reporter: wawancarai pemain yang bersedia selama 30 detik.",
            "Buat puisi 4 baris untuk pemain yang bersedia.",
            "Tirukan gaya tokoh fiksi favoritmu.",
            "Buat pantun dadakan dan bacakan kepada grup.",
            "Bicara hanya dengan berbisik sampai giliranmu datang lagi.",
            "Tahan tawa selama 30 detik sementara teman-temanmu mencoba melucu.",
            "Peragakan sebuah profesi tanpa suara, biarkan yang lain menebak.",
        ],
    },
    "nekat": {
        "truth": [
            "Siapa di sini yang paling cocok jadi rekan satu tim petualangan? Kenapa?",
            "Kebiasaan unik apa yang ingin kamu ceritakan, kalau kamu nyaman membagikannya?",
            "Momen menyenangkan apa yang ingin kamu ulang sekali lagi?",
            "Pelajaran apa yang pernah kamu dapat dari sebuah kesalahan?",
            "Sebutkan satu hal positif yang kamu hargai dari setiap pemain!",
            "Mimpi apa yang kamu tinggalkan karena takut gagal?",
            "Pernah berbohong untuk menghindari acara kumpul? Ceritakan!",
            "Ceritakan momen saat kamu lupa membalas pesan, tanpa menyebut nama atau isi pesannya.",
        ],
        "dare": [
            "Buat iklan dramatis untuk camilan favoritmu tanpa harus memakannya.",
            "Biarkan grup menentukan satu kata yang harus kamu pakai di setiap kalimat selama 3 putaran.",
            "Bicaralah dalam bentuk pantun selama 3 putaran giliran.",
            "Joget lagu pilihan grup selama 30 detik, lalu ajak grup meniru gerakan penutupmu.",
            "Tampilkan monolog drama yang sangat dramatis tentang sendok yang hilang.",
            "Bertukar ekspresi 🌚 dengan pemain yang bersedia selama 10 detik tanpa tertawa.",
            "Pakai kaus kaki sebagai boneka tangan dan buat dialog selama 1 menit.",
            "Buat tagline fiktif tentang dirimu dan ucapkan seperti pembawa acara.",
        ],
    },
}

# ─────────────────────────────────────────────
# CSS KUSTOM (tema malam & bulan)
# ─────────────────────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,800;1,9..144,500&display=swap');

:root {
    --night: #0e1026;
    --night-2: #1b1e45;
    --dusk: #2a2e66;
    --line: #3a3e85;
    --moon: #f6f0d6;
    --text: #ecebff;
    --muted: #9a9cc9;
    --truth: #9fb4ff;
    --dare: #ffb86b;
}

/* ===== Latar langit malam ===== */
.stApp {
    color: var(--text);
    background:
        radial-gradient(1.5px 1.5px at 8% 12%, rgba(255,255,255,.85), transparent 60%),
        radial-gradient(1px 1px at 22% 34%, rgba(255,255,255,.6), transparent 60%),
        radial-gradient(1.5px 1.5px at 38% 8%, rgba(255,255,255,.75), transparent 60%),
        radial-gradient(1px 1px at 55% 26%, rgba(255,255,255,.55), transparent 60%),
        radial-gradient(1.5px 1.5px at 71% 14%, rgba(255,255,255,.8), transparent 60%),
        radial-gradient(1px 1px at 86% 38%, rgba(255,255,255,.6), transparent 60%),
        radial-gradient(1px 1px at 93% 9%, rgba(255,255,255,.7), transparent 60%),
        radial-gradient(1.5px 1.5px at 14% 62%, rgba(255,255,255,.5), transparent 60%),
        radial-gradient(1px 1px at 78% 70%, rgba(255,255,255,.45), transparent 60%),
        linear-gradient(180deg, #0e1026 0%, #171a3d 55%, #232654 100%);
    background-attachment: fixed;
}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp li, .stMarkdown {
    font-family: 'DM Sans', sans-serif;
}
.stApp p, [data-testid="stWidgetLabel"] p { color: var(--text); }
[data-testid="stWidgetLabel"] p { font-weight: 700; }
.block-container {
    position: relative; z-index: 1;
    max-width: 620px; padding-top: 2rem; padding-bottom: 4rem;
}
.st-key-waiting_sfx {
    position: fixed !important; left: -10000px !important; top: 0;
    width: 1px !important; height: 1px !important; overflow: hidden !important;
    opacity: 0 !important; pointer-events: none !important;
}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* ===== Ornamen langit malam ===== */
.background-ornaments {
    position: fixed; inset: 0; z-index: 0; overflow: hidden; pointer-events: none;
}
.decor-moon {
    position: absolute; top: 112px; right: 8%; width: 126px; aspect-ratio: 1;
    border-radius: 50%;
    background: radial-gradient(circle at 28% 42%, transparent 0 43%, rgba(246,240,214,.34) 45% 100%);
    filter: drop-shadow(0 0 18px rgba(246,240,214,.22));
    animation: decor-moon-glow 5s ease-in-out infinite alternate;
}
.decor-cloud {
    position: absolute; width: 190px; height: 66px; opacity: .14;
    background:
        radial-gradient(ellipse at 28% 70%, #b9b6ff 0 26%, transparent 28%),
        radial-gradient(ellipse at 52% 42%, #b9b6ff 0 34%, transparent 36%),
        radial-gradient(ellipse at 76% 70%, #b9b6ff 0 25%, transparent 27%);
    filter: blur(1px);
    animation: cloud-drift 18s ease-in-out infinite alternate;
}
.decor-cloud.left { top: 36%; left: -48px; }
.decor-cloud.right { right: -54px; bottom: 17%; animation-delay: -8s; }
.decor-star {
    position: absolute; width: 5px; height: 5px; border-radius: 50%;
    background: #fffdf0; box-shadow: 0 0 10px 2px rgba(255,253,240,.55);
    animation: star-twinkle 2.8s ease-in-out infinite alternate;
}
.decor-star.one { top: 24%; right: 23%; }
.decor-star.two { top: 43%; right: 9%; width: 3px; height: 3px; animation-delay: -1s; }
.decor-star.three { bottom: 28%; left: 15%; width: 4px; height: 4px; animation-delay: -1.8s; }
.decor-star.four { bottom: 12%; right: 28%; width: 3px; height: 3px; animation-delay: -.6s; }
@keyframes decor-moon-glow {
    from { opacity: .7; transform: scale(.97); }
    to   { opacity: 1; transform: scale(1.03); }
}
@keyframes cloud-drift {
    from { transform: translateX(-8px); }
    to   { transform: translateX(18px); }
}
@keyframes star-twinkle {
    from { opacity: .35; transform: scale(.75); }
    to   { opacity: 1; transform: scale(1.2); }
}

/* ===== Judul ===== */
.app-title {
    font-family: 'Fraunces', serif; font-weight: 800; font-size: 2.3rem;
    color: var(--moon); margin: 0; letter-spacing: -0.5px;
}
.app-sub { color: var(--muted); margin: .25rem 0 1.2rem 0; }
.safety-note {
    margin: 0 0 1.2rem; padding: .8rem 1rem; border-radius: 14px;
    background: rgba(159,180,255,.09); border: 1px solid rgba(159,180,255,.3);
    color: var(--text); font-size: .88rem; line-height: 1.5;
}
.safety-note strong { color: var(--moon); }
.section-title { font-family: 'Fraunces', serif; font-weight: 600; font-size: 1.2rem; color: var(--moon); margin: 1.8rem 0 .6rem 0; }
.hint { color: var(--muted); font-size: .88rem; margin: .4rem 0 0 0; }

/* ===== Bulan (elemen utama) ===== */
.stage { text-align: center; padding: 1.4rem 0 .6rem 0; }
.moon {
    position: relative; width: 120px; height: 120px; margin: 0 auto 1rem auto;
    border-radius: 50%; overflow: hidden; background: #2a2e66;
    animation: glow 4.5s ease-in-out infinite;
}
.moon::before {
    content: ""; position: absolute; inset: 0; border-radius: 50%;
    background:
        radial-gradient(circle at 30% 30%, rgba(60,50,20,.10) 0 7%, transparent 8%),
        radial-gradient(circle at 64% 56%, rgba(60,50,20,.09) 0 12%, transparent 13%),
        radial-gradient(circle at 40% 74%, rgba(60,50,20,.08) 0 8%, transparent 9%),
        radial-gradient(circle at 35% 30%, #fffdf0, #ece4bd 75%);
}
.moon::after { content: ""; position: absolute; top: 0; height: 100%; background: #2a2e66; display: none; }
.moon.half::after    { display: block; left: 50%; width: 50%; }
.moon.crescent::after { display: block; left: 30%; width: 100%; border-radius: 50%; }
.moon.gibbous::after { display: block; left: 74%; width: 60%; border-radius: 50%; }
@keyframes glow {
    0%, 100% { box-shadow: 0 0 36px 4px rgba(246,240,214,.28); }
    50%      { box-shadow: 0 0 64px 12px rgba(246,240,214,.42); }
}
.turn-label { color: var(--muted); font-size: .9rem; }
.turn-name {
    font-family: 'Fraunces', serif; font-weight: 800; font-size: 2rem;
    color: var(--moon); line-height: 1.2;
}

/* ===== Kartu soal ===== */
.prompt {
    margin: 1rem 0 1rem 0; padding: 1.3rem 1.4rem; border-radius: 22px;
    background: var(--night-2); border: 1.5px solid var(--line);
}
.prompt.truth { border-color: var(--truth); box-shadow: 0 0 28px rgba(159,180,255,.18); }
.prompt.dare  { border-color: var(--dare);  box-shadow: 0 0 28px rgba(255,184,107,.18); }
.prompt.reveal { animation: reveal .55s cubic-bezier(.2,.9,.3,1.1); }
@keyframes reveal {
    from { opacity: 0; transform: translateY(14px) scale(.97); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}
.prompt.waiting {
    animation: wait-to-reveal 3.2s steps(1, end) forwards,
               reveal .55s cubic-bezier(.2,.9,.3,1.1) 3.2s both;
}
@keyframes wait-to-reveal {
    0%, 99% { visibility: hidden; }
    100%    { visibility: visible; }
}
.draw-overlay {
    position: fixed; inset: 0; z-index: 9999; display: flex;
    flex-direction: column; align-items: center; justify-content: center;
    gap: 1.2rem; background: rgba(14,16,38,.96);
    animation: draw-overlay 3.75s ease forwards;
}
.draw-orbit {
    position: relative; width: 170px; height: 170px; display: grid;
    place-items: center; border: 1px solid rgba(246,240,214,.35); border-radius: 50%;
    animation: orbit-spin 2.4s linear infinite;
}
.draw-moon {
    width: 100px; height: 100px; border-radius: 50%;
    background:
        radial-gradient(circle at 30% 30%, rgba(60,50,20,.10) 0 7%, transparent 8%),
        radial-gradient(circle at 64% 56%, rgba(60,50,20,.09) 0 12%, transparent 13%),
        radial-gradient(circle at 40% 74%, rgba(60,50,20,.08) 0 8%, transparent 9%),
        radial-gradient(circle at 35% 30%, #fffdf0, #ece4bd 75%);
    box-shadow: 0 0 38px 8px rgba(246,240,214,.35);
    animation: moon-pulse 1.1s ease-in-out infinite alternate;
}
.draw-orbit::after {
    content: ""; position: absolute; top: 10px; left: 50%; width: 16px; height: 16px;
    border-radius: 50%; background: #b9b6ff; box-shadow: 0 0 16px #b9b6ff;
}
.draw-message { color: var(--moon); font-family: 'Fraunces', serif; font-size: 1.35rem; }
@keyframes orbit-spin { to { transform: rotate(360deg); } }
@keyframes moon-pulse {
    from { transform: scale(.94); }
    to   { transform: scale(1.06); }
}
@keyframes draw-overlay {
    0%, 72% { opacity: 1; visibility: visible; }
    100%    { opacity: 0; visibility: hidden; }
}
.prompt-head { display: flex; justify-content: space-between; font-weight: 700; font-size: .95rem; }
.prompt.truth .prompt-head span:first-child { color: var(--truth); }
.prompt.dare .prompt-head span:first-child  { color: var(--dare); }
.prompt-level { color: var(--muted); font-weight: 500; }
.prompt-text {
    font-family: 'Fraunces', serif; font-style: italic; font-weight: 500;
    font-size: 1.4rem; line-height: 1.45; color: var(--moon); margin: .8rem 0 0 0;
}

/* ===== Radio level (pil) ===== */
[data-testid="stRadio"] [role="radiogroup"] { gap: .5rem; flex-wrap: wrap; }
[data-testid="stRadio"] label {
    background: var(--night-2); border: 1.5px solid var(--line); border-radius: 999px;
    padding: .35rem .95rem; cursor: pointer; transition: border-color .2s, background .2s;
}
[data-testid="stRadio"] label > div:first-child { display: none; }
[data-testid="stRadio"] label:hover { border-color: var(--moon); }
[data-testid="stRadio"] label:has(input:checked) { background: var(--moon); border-color: var(--moon); }
[data-testid="stRadio"] label:has(input:checked) p { color: #1a1c3d; font-weight: 700; }

/* ===== Input & form ===== */
[data-testid="stForm"] { background: transparent; border: none; padding: 0; }
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border-radius: 14px !important; background: var(--night-2) !important;
    border: 1.5px solid var(--line) !important;
}
div[data-baseweb="base-input"] { background: transparent !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within {
    border-color: var(--moon) !important; box-shadow: 0 0 0 3px rgba(246,240,214,.18) !important;
}
.stApp input { color: var(--text) !important; }
[data-testid="stExpander"] { border: 1.5px solid var(--line); border-radius: 18px; background: rgba(27,30,69,.55); }
[data-testid="stExpander"] summary p { font-weight: 700; color: var(--moon); }

/* ===== Tombol ===== */
.stButton > button, [data-testid="stFormSubmitButton"] button {
    border-radius: 999px; border: 1.5px solid var(--line); background: var(--night-2);
    color: var(--text); font-weight: 700; transition: transform .15s ease, border-color .15s ease;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    border-color: var(--moon); color: var(--moon); transform: translateY(-2px);
}
/* Tombol + Tambah dan + Simpan: lavender */
[data-testid="stFormSubmitButton"] button {
    background: #b9b6ff; border-color: #b9b6ff;
}
[data-testid="stFormSubmitButton"] button:hover {
    background: #d4d2ff; border-color: #d4d2ff;
}

/* Tombol Selesai: emas */
.st-key-btn_selesai button {
    background: #ffd978; border-color: #ffd978;
}
.st-key-btn_selesai button:hover {
    background: #ffe7a6; border-color: #ffe7a6;
}

/* Teks di dalam kedua tombol dibuat gelap supaya jelas terbaca */
[data-testid="stFormSubmitButton"] button p,
.st-key-btn_selesai button p {
    color: #1a1c3d !important;
    font-weight: 800;
}
.st-key-btn_truth button { border-color: var(--truth); }
.st-key-btn_dare button  { border-color: var(--dare); }
.st-key-btn_truth button:hover { color: var(--truth); border-color: var(--truth); }
.st-key-btn_dare button:hover  { color: var(--dare);  border-color: var(--dare); }
.stButton > button:focus-visible { outline: 2px solid var(--moon); outline-offset: 2px; }

/* ===== Daftar pemain ===== */
.chip {
    display: flex; align-items: center; gap: .7rem; padding: .5rem .9rem;
    border-radius: 16px; background: var(--night-2); border: 1.5px solid var(--line);
}
.chip.arriving {
    animation: player-arrive .65s cubic-bezier(.2,.9,.3,1.1) both;
}
@keyframes player-arrive {
    0% { opacity: 0; transform: translateX(-24px) scale(.96); }
    72% { opacity: 1; transform: translateX(4px) scale(1.02); }
    100% { opacity: 1; transform: translateX(0) scale(1); }
}
.chip.active { border-color: var(--moon); box-shadow: 0 0 18px rgba(246,240,214,.2); }
.avatar {
    width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center;
    justify-content: center; background: var(--moon); color: #1a1c3d; font-weight: 800;
}
.chip-name { font-weight: 700; color: var(--text); }
.chip-tag { margin-left: auto; color: var(--muted); font-size: .8rem; }
[class*="st-key-row_"] [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .5rem; }
[class*="st-key-row_"] [data-testid="stColumn"] { min-width: 0 !important; }
[class*="st-key-row_"] { margin-bottom: .4rem; }
[class*="st-key-del_"] button { width: 40px; height: 40px; min-height: 40px; padding: 0; border-radius: 50%; }

/* ===== Riwayat ===== */
.hist {
    display: flex; gap: .8rem; align-items: flex-start; padding: .75rem 1rem; margin-bottom: .5rem;
    border-radius: 16px; background: rgba(27,30,69,.7); border: 1px solid var(--line);
}
.hist.arriving {
    animation: history-arrive .9s cubic-bezier(.2,.9,.3,1.1) both;
}
@keyframes history-arrive {
    0% {
        opacity: 0;
        transform: translateY(-64px) scale(.94);
        box-shadow: 0 0 0 rgba(246,240,214,0);
    }
    68% {
        opacity: 1;
        transform: translateY(5px) scale(1.02);
        box-shadow: 0 0 28px rgba(246,240,214,.32);
    }
    100% {
        opacity: 1;
        transform: translateY(0) scale(1);
        box-shadow: 0 0 0 rgba(246,240,214,0);
    }
}
.hist-icon { font-size: 1.3rem; }
.hist-body { flex: 1 1 auto; min-width: 0; }
.hist-top { font-weight: 700; font-size: .9rem; }
.hist-text { color: var(--muted); font-size: .85rem; }
.hist-status { flex: 0 0 auto; font-size: .78rem; font-weight: 700; color: var(--truth); }
.hist-status.lewat { color: var(--dare); }
.empty {
    text-align: center; padding: 1.6rem 1rem; border-radius: 18px;
    border: 1.5px dashed var(--line); color: var(--muted);
}

[data-testid="stAlert"] { border-radius: 14px; }

@media (prefers-reduced-motion: reduce) {
    .moon, .prompt.reveal, .decor-moon, .decor-cloud, .decor-star { animation: none; }
}
@media (max-width: 700px) {
    .decor-moon { top: 94px; right: 5%; width: 84px; opacity: .7; }
    .decor-cloud { opacity: .1; }
}
</style>
"""


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
DEFAULTS = {
    "players": [],        # daftar nama pemain
    "turn": 0,            # index pemain yang sedang giliran
    "current": None,      # soal yang sedang tampil (dict) atau None
    "used": set(),        # pasangan (jenis, teks) yang sudah keluar
    "history": [],        # riwayat ronde (terbaru di index 0)
    "custom": [],         # soal buatan pemain
    "level": "santai",
    "err_player": None,
    "err_custom": None,
    "new_draw": False,    # True sekali saat soal baru muncul (untuk animasi)
    "history_arrival": False,
    "new_player": None,
    "sound_enabled": True,
    "session_error": None,
}
for kunci, nilai in DEFAULTS.items():
    if kunci not in st.session_state:
        st.session_state[kunci] = nilai


# ─────────────────────────────────────────────
# LOGIKA GAME (callback)
# ─────────────────────────────────────────────
def tambah_pemain():
    nama = (st.session_state.get("in_player") or "").strip()
    daftar = st.session_state.players
    st.session_state.new_player = None
    if not nama:
        st.session_state.err_player = "Nama pemain wajib diisi."
    elif nama.lower() in [p.lower() for p in daftar]:
        st.session_state.err_player = f"Nama “{nama}” sudah ada. Pakai nama lain."
    elif len(daftar) >= 12:
        st.session_state.err_player = "Maksimal 12 pemain."
    else:
        daftar.append(nama)
        st.session_state.new_player = nama
        st.session_state.err_player = None
        st.session_state.in_player = ""


def buat_suara_bulan() -> bytes:
    sample_rate = 22050
    duration = 1.35
    notes = ((659.25, 0.0), (783.99, 0.18), (987.77, 0.36))
    frames = bytearray()
    for index in range(int(sample_rate * duration)):
        waktu = index / sample_rate
        sample = 0.0
        for frekuensi, mulai in notes:
            elapsed = waktu - mulai
            if elapsed < 0:
                continue
            envelope = (1 - math.exp(-elapsed * 90)) * math.exp(-elapsed * 4.8)
            tone = (
                math.sin(2 * math.pi * frekuensi * elapsed)
                + 0.3 * math.sin(4 * math.pi * frekuensi * elapsed)
                + 0.12 * math.sin(6 * math.pi * frekuensi * elapsed)
            )
            sample += tone * envelope * 0.08
        frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, sample)) * 32767)))

    output = io.BytesIO()
    with wave.open(output, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(frames)
    return output.getvalue()


def hapus_pemain(index: int):
    daftar = st.session_state.players
    nama = daftar.pop(index)
    if index < st.session_state.turn:
        st.session_state.turn -= 1
    if st.session_state.turn >= len(daftar):
        st.session_state.turn = 0
    cur = st.session_state.current
    if cur and cur["player"] == nama:
        st.session_state.current = None


def kumpulkan_pool(jenis: str, level: str):
    """Gabungkan soal bawaan + soal buatan sendiri untuk level terpilih."""
    daftar_level = LEVEL_ASLI if level == "campur" else [level]
    pool = [(teks, lv) for lv in daftar_level for teks in BANK[lv][jenis]]
    pool += [
        (c["text"], c["level"])
        for c in st.session_state.custom
        if c["kind"] == jenis and c["level"] in daftar_level
    ]
    return pool


def ambil_soal(jenis: str):
    if len(st.session_state.players) < 2:
        return
    if jenis == "acak":
        jenis = random.choice(["truth", "dare"])
    pool = kumpulkan_pool(jenis, st.session_state.level)
    tersedia = [p for p in pool if (jenis, p[0]) not in st.session_state.used]
    if not tersedia:  # semua soal sudah keluar -> mulai putaran baru untuk jenis ini
        st.session_state.used = {u for u in st.session_state.used if u[0] != jenis}
        tersedia = pool
    teks, level_soal = random.choice(tersedia)
    st.session_state.used.add((jenis, teks))
    st.session_state.current = {
        "kind": jenis,
        "text": teks,
        "level": level_soal,
        "player": st.session_state.players[st.session_state.turn],
    }
    st.session_state.new_draw = True


def ganti_soal():
    if st.session_state.current:
        ambil_soal(st.session_state.current["kind"])


def akhiri_giliran(status: str):
    cur = st.session_state.current
    if not cur:
        return
    st.session_state.history.insert(0, {**cur, "status": status})
    st.session_state.history_arrival = status == "selesai"
    st.session_state.current = None
    st.session_state.turn = (st.session_state.turn + 1) % len(st.session_state.players)


def data_sesi():
    return {
        "version": 1,
        "players": list(st.session_state.players),
        "turn": st.session_state.turn,
        "current": st.session_state.current,
        "used": [list(item) for item in sorted(st.session_state.used)],
        "history": st.session_state.history,
        "custom": st.session_state.custom,
        "level": st.session_state.level,
        "sound_enabled": st.session_state.sound_enabled,
    }


def validasi_ronde(data, pemain, wajib_status=False):
    if not isinstance(data, dict):
        raise ValueError("Format ronde tidak valid.")
    jenis = data.get("kind")
    teks = data.get("text")
    level = data.get("level")
    pemain_ronde = data.get("player")
    if not isinstance(jenis, str) or jenis not in JENIS:
        raise ValueError("Jenis ronde tidak dikenal.")
    if not isinstance(level, str) or level not in LEVELS:
        raise ValueError("Jenis atau level pada ronde tidak dikenal.")
    if not isinstance(teks, str) or not teks.strip() or len(teks) > 500:
        raise ValueError("Teks pada ronde tidak valid.")
    if not isinstance(pemain_ronde, str) or not pemain_ronde.strip():
        raise ValueError("Nama pemain pada ronde tidak valid.")
    if wajib_status and data.get("status") not in ("selesai", "lewat"):
        raise ValueError("Status ronde tidak valid.")
    if not wajib_status and pemain_ronde not in pemain:
        raise ValueError("Pemain pada soal aktif tidak ada dalam daftar pemain.")
    ronde = {"kind": jenis, "text": teks, "level": level, "player": pemain_ronde}
    if wajib_status:
        ronde["status"] = data["status"]
    return ronde


def validasi_data_sesi(data):
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Versi atau format berkas sesi tidak didukung.")

    pemain = data.get("players")
    if not isinstance(pemain, list) or len(pemain) > 12:
        raise ValueError("Daftar pemain tidak valid (maksimal 12 pemain).")
    pemain_bersih = []
    for nama in pemain:
        if not isinstance(nama, str) or not nama.strip() or len(nama.strip()) > 20:
            raise ValueError("Nama pemain harus berisi 1 sampai 20 karakter.")
        nama_bersih = nama.strip()
        if nama_bersih.casefold() in {item.casefold() for item in pemain_bersih}:
            raise ValueError("Nama pemain tidak boleh duplikat.")
        pemain_bersih.append(nama_bersih)

    giliran = data.get("turn")
    if type(giliran) is not int or (pemain_bersih and not 0 <= giliran < len(pemain_bersih)):
        raise ValueError("Indeks giliran tidak valid.")
    if not pemain_bersih and giliran != 0:
        raise ValueError("Indeks giliran harus 0 jika belum ada pemain.")

    current = data.get("current")
    if current is not None:
        if len(pemain_bersih) < 2:
            raise ValueError("Soal aktif memerlukan minimal dua pemain.")
        current = validasi_ronde(current, pemain_bersih)

    history = data.get("history")
    if not isinstance(history, list) or len(history) > 10000:
        raise ValueError("Riwayat ronde tidak valid.")
    history_bersih = [validasi_ronde(ronde, pemain_bersih, wajib_status=True) for ronde in history]

    used = data.get("used")
    if not isinstance(used, list) or len(used) > 10000:
        raise ValueError("Daftar soal yang sudah dipakai tidak valid.")
    used_bersih = set()
    for item in used:
        if (
            not isinstance(item, list)
            or len(item) != 2
            or not isinstance(item[0], str)
            or item[0] not in JENIS
            or not isinstance(item[1], str)
            or len(item[1]) > 500
        ):
            raise ValueError("Data soal yang sudah dipakai tidak valid.")
        used_bersih.add((item[0], item[1]))

    custom = data.get("custom")
    if not isinstance(custom, list) or len(custom) > 1000:
        raise ValueError("Daftar soal buatan sendiri tidak valid.")
    custom_bersih = []
    for soal in custom:
        if not isinstance(soal, dict):
            raise ValueError("Format soal buatan sendiri tidak valid.")
        jenis = soal.get("kind")
        level = soal.get("level")
        teks = soal.get("text")
        if not isinstance(jenis, str) or jenis not in JENIS:
            raise ValueError("Jenis soal buatan sendiri tidak valid.")
        if not isinstance(level, str) or level not in LEVEL_ASLI:
            raise ValueError("Jenis atau level soal buatan sendiri tidak valid.")
        if not isinstance(teks, str) or not teks.strip() or len(teks.strip()) > 120:
            raise ValueError("Teks soal buatan sendiri harus berisi 1 sampai 120 karakter.")
        custom_bersih.append({"kind": jenis, "level": level, "text": teks.strip()})

    level = data.get("level")
    suara = data.get("sound_enabled")
    if not isinstance(level, str) or level not in LEVELS or not isinstance(suara, bool):
        raise ValueError("Pengaturan permainan tidak valid.")

    return {
        "players": pemain_bersih,
        "turn": giliran,
        "current": current,
        "used": used_bersih,
        "history": history_bersih,
        "custom": custom_bersih,
        "level": level,
        "sound_enabled": suara,
    }


def pulihkan_sesi():
    unggahan = st.session_state.get("session_upload")
    if unggahan is None:
        st.session_state.session_error = "Pilih berkas sesi JSON terlebih dahulu."
        return
    if unggahan.size > 1_000_000:
        st.session_state.session_error = "Ukuran berkas sesi maksimal 1 MB."
        return
    try:
        data = json.loads(unggahan.getvalue().decode("utf-8"))
    except UnicodeDecodeError:
        st.session_state.session_error = "Berkas harus menggunakan teks UTF-8."
        return
    except json.JSONDecodeError:
        st.session_state.session_error = "Berkas JSON tidak valid atau rusak."
        return
    try:
        sesi = validasi_data_sesi(data)
    except ValueError as error:
        st.session_state.session_error = str(error)
        return

    for kunci, nilai in sesi.items():
        st.session_state[kunci] = nilai
    st.session_state.new_draw = False
    st.session_state.history_arrival = False
    st.session_state.new_player = None
    st.session_state.err_player = None
    st.session_state.err_custom = None
    st.session_state.session_error = None
    st.toast("Sesi berhasil dipulihkan.", icon="🌙")


def reset_game():
    st.session_state.turn = 0
    st.session_state.current = None
    st.session_state.used = set()
    st.session_state.history = []
    st.toast("Permainan diulang dari awal.", icon="🌙")


def tambah_soal_sendiri():
    teks = (st.session_state.get("in_custom_text") or "").strip()
    if not teks:
        st.session_state.err_custom = "Isi soal atau tantangannya dulu."
        return
    jenis = st.session_state.in_custom_kind
    teks_normal = teks.casefold()
    duplikat_bawaan = any(
        teks_normal == soal.casefold()
        for data_level in BANK.values()
        for soal in data_level[jenis]
    )
    duplikat_custom = any(
        soal["kind"] == jenis and soal["text"].strip().casefold() == teks_normal
        for soal in st.session_state.custom
    )
    if duplikat_bawaan or duplikat_custom:
        st.session_state.err_custom = "Soal dengan jenis ini sudah ada."
        return
    st.session_state.custom.append(
        {
            "kind": jenis,
            "level": st.session_state.in_custom_level,
            "text": teks,
        }
    )
    st.session_state.err_custom = None
    st.session_state.in_custom_text = ""
    st.toast("Soal ditambahkan ke bank soal.", icon="✍️")


def hapus_soal_sendiri(index: int):
    st.session_state.custom.pop(index)


# ─────────────────────────────────────────────
# TAMPILAN
# ─────────────────────────────────────────────
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(
    '<div class="background-ornaments" aria-hidden="true">'
    '<div class="decor-moon"></div>'
    '<div class="decor-cloud left"></div><div class="decor-cloud right"></div>'
    '<span class="decor-star one"></span><span class="decor-star two"></span>'
    '<span class="decor-star three"></span><span class="decor-star four"></span>'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<h1 class="app-title">Truth or Dare Bulan</h1>'
    '<p class="app-sub">Tambah pemain, pilih level, lalu jawab jujur di bawah sinar bulan.</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="safety-note"><strong>Jaga kenyamanan bersama.</strong> '
    'Semua pemain boleh melewati tantangan kapan saja tanpa alasan. '
    'Jangan merekam, mengunggah, mengirim pesan, atau membagikan hal pribadi tanpa persetujuan.</div>',
    unsafe_allow_html=True,
)
st.checkbox("🔔 Efek suara saat memilih soal", key="sound_enabled")

players = st.session_state.players
level = st.session_state.level

# --- Pemain ---
animasi_pemain = st.session_state.pop("new_player", None)
with st.expander("👥 Pemain", expanded=True):
    with st.form("form_pemain", border=False):
        kolom_nama, kolom_tombol = st.columns([4, 2], vertical_alignment="bottom")
        kolom_nama.text_input("Nama pemain", max_chars=20, placeholder="Contoh: Rani", key="in_player")
        kolom_tombol.form_submit_button("+ Tambah", on_click=tambah_pemain)
    if st.session_state.err_player:
        st.error(st.session_state.err_player, icon="⚠️")

    for i, nama in enumerate(players):
        giliran_ini = len(players) >= 2 and i == st.session_state.turn
        kelas = "chip active" if giliran_ini else "chip"
        if nama == animasi_pemain:
            kelas += " arriving"
        tag = '<span class="chip-tag">giliran</span>' if giliran_ini else ""
        chip = (
            f'<div class="{kelas}"><span class="avatar">{html.escape(nama[0].upper())}</span>'
            f'<span class="chip-name">{html.escape(nama)}</span>{tag}</div>'
        )
        with st.container(key=f"row_{i}"):
            a, b = st.columns([6, 1], vertical_alignment="center")
            a.markdown(chip, unsafe_allow_html=True)
            b.button("✕", key=f"del_{i}", on_click=hapus_pemain, args=(i,), help="Hapus pemain")

# --- Level ---
st.markdown('<div class="section-title">Pilih level</div>', unsafe_allow_html=True)
st.radio(
    "Level",
    options=list(LEVELS),
    format_func=lambda k: f"{LEVELS[k]['emoji']} {LEVELS[k]['nama']}",
    horizontal=True,
    key="level",
    label_visibility="collapsed",
)
level = st.session_state.level
st.markdown(f'<p class="hint">{LEVELS[level]["ket"]}</p>', unsafe_allow_html=True)

# --- Panggung: bulan + giliran ---
if len(players) >= 2:
    label_giliran = "Giliran"
    nama_giliran = html.escape(players[st.session_state.turn])
else:
    label_giliran = f"Baru {len(players)} pemain, minimal 2 untuk mulai"
    nama_giliran = "Tambah pemain dulu"

st.markdown(
    f'<div class="stage"><div class="moon {LEVELS[level]["moon"]}"></div>'
    f'<div class="turn-label">{label_giliran}</div>'
    f'<div class="turn-name">{nama_giliran}</div></div>',
    unsafe_allow_html=True,
)

# --- Soal / pilihan ---
cur = st.session_state.current
if cur:
    animasi_bulan = st.session_state.pop("new_draw", False)
    animasi = " waiting" if animasi_bulan else ""
    if animasi_bulan:
        if st.session_state.sound_enabled:
            with st.container(key="waiting_sfx"):
                st.audio(buat_suara_bulan(), format="audio/wav", autoplay=True)
        st.markdown(
            '<div class="draw-overlay" role="status" aria-live="polite">'
            '<div class="draw-orbit"><div class="draw-moon"></div></div>'
            '<div class="draw-message">Bulan sedang memilih…</div></div>',
            unsafe_allow_html=True,
        )
    ikon, label = JENIS[cur["kind"]]
    lv = LEVELS[cur["level"]]
    st.markdown(
        f'<div class="prompt {cur["kind"]}{animasi}">'
        f'<div class="prompt-head"><span>{ikon} {label}</span>'
        f'<span class="prompt-level">{lv["emoji"]} {lv["nama"]}</span></div>'
        f'<p class="prompt-text">{html.escape(cur["text"])}</p></div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    c1.button("✓ Selesai", type="primary", key="btn_selesai", on_click=akhiri_giliran, args=("selesai",))
    c2.button("🔄 Ganti soal", key="btn_ganti", on_click=ganti_soal)
    c3.button("⏭ Lewati", key="btn_lewati", on_click=akhiri_giliran, args=("lewat",))
elif len(players) >= 2:
    st.session_state.pop("new_draw", None)
    c1, c2, c3 = st.columns(3)
    c1.button("🌝 Truth", key="btn_truth", on_click=ambil_soal, args=("truth",))
    c2.button("🌚 Dare", key="btn_dare", on_click=ambil_soal, args=("dare",))
    c3.button("✨ Acak", key="btn_acak", on_click=ambil_soal, args=("acak",))

# --- Riwayat ---
st.markdown('<div class="section-title">Riwayat ronde</div>', unsafe_allow_html=True)
animasi_riwayat = st.session_state.pop("history_arrival", False)
if not st.session_state.history:
    st.markdown('<div class="empty">🌙 Belum ada ronde. Pilih Truth atau Dare untuk mulai.</div>', unsafe_allow_html=True)
else:
    for i, h in enumerate(st.session_state.history[:8]):
        ikon, label = JENIS[h["kind"]]
        selesai = h["status"] == "selesai"
        status = "Selesai" if selesai else "Dilewati"
        kelas_status = "hist-status" if selesai else "hist-status lewat"
        animasi = " arriving" if animasi_riwayat and i == 0 else ""
        st.markdown(
            f'<div class="hist{animasi}"><span class="hist-icon">{ikon}</span>'
            f'<div class="hist-body"><div class="hist-top">{html.escape(h["player"])} • {label}</div>'
            f'<div class="hist-text">{html.escape(h["text"])}</div></div>'
            f'<span class="{kelas_status}">{status}</span></div>',
            unsafe_allow_html=True,
        )

# --- Soal buatan sendiri ---
with st.expander("✍️ Tambah soal sendiri"):
    st.caption("Buat tantangan yang aman dan nyaman untuk semua. Pemain tetap boleh melewati soal kapan saja.")
    with st.form("form_custom", border=False):
        j1, j2 = st.columns(2)
        j1.selectbox(
            "Jenis",
            options=list(JENIS),
            format_func=lambda k: f"{JENIS[k][0]} {JENIS[k][1]}",
            key="in_custom_kind",
        )
        j2.selectbox(
            "Level",
            options=LEVEL_ASLI,
            format_func=lambda k: f"{LEVELS[k]['emoji']} {LEVELS[k]['nama']}",
            key="in_custom_level",
        )
        st.text_input("Isi soal atau tantangan", max_chars=120, key="in_custom_text", placeholder="Tulis soal buatanmu…")
        st.form_submit_button("+ Simpan soal", on_click=tambah_soal_sendiri)
    if st.session_state.err_custom:
        st.error(st.session_state.err_custom, icon="⚠️")
    if st.session_state.custom:
        st.caption(f"{len(st.session_state.custom)} soal buatan sendiri tersimpan di sesi ini.")
        for i, soal in enumerate(st.session_state.custom):
            with st.container(key=f"custom_question_{i}"):
                kolom_soal, kolom_hapus = st.columns([6, 1], vertical_alignment="center")
                kolom_soal.caption(
                    f"{JENIS[soal['kind']][0]} {JENIS[soal['kind']][1]} · "
                    f"{LEVELS[soal['level']]['nama']}"
                )
                kolom_soal.write(soal["text"])
                kolom_hapus.button(
                    "✕",
                    key=f"del_custom_{i}",
                    on_click=hapus_soal_sendiri,
                    args=(i,),
                    help="Hapus soal",
                )

# --- Simpan / pulihkan sesi ---
with st.expander("💾 Simpan atau pulihkan sesi"):
    st.caption("Simpan pemain, giliran, soal, riwayat, dan pengaturan ke berkas JSON di perangkatmu.")
    st.download_button(
        "⬇️ Unduh sesi",
        data=json.dumps(data_sesi(), ensure_ascii=False, indent=2),
        file_name="truth-or-dare-sesi.json",
        mime="application/json",
        key="btn_export_session",
    )
    unggahan = st.file_uploader(
        "Pilih berkas sesi JSON",
        type=["json"],
        max_upload_size=1,
        key="session_upload",
    )
    st.button(
        "Pulihkan sesi dari berkas",
        on_click=pulihkan_sesi,
        disabled=unggahan is None,
        key="btn_import_session",
    )
    if st.session_state.session_error:
        st.error(st.session_state.session_error, icon="⚠️")

# --- Reset ---
if st.session_state.history or st.session_state.current:
    st.write("")
    st.button("🔁 Ulangi dari awal", on_click=reset_game, key="btn_reset")
