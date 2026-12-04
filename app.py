"""
🌙 Truth or Dare Bulan
Game Truth or Dare untuk ramai-ramai, bertema bulan.
Semua data (pemain, giliran, riwayat, soal buatan sendiri) disimpan di
st.session_state, jadi hilang saat tab ditutup. Tidak ada database/file.
"""

import html
import random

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
            "Apa rahasia kecil yang belum pernah kamu ceritakan ke grup ini?",
            "Siapa orang yang diam-diam kamu iri-in, dan kenapa?",
            "Pesan apa yang belum sempat kamu kirim ke seseorang?",
            "Apa penyesalan terbesarmu tahun ini?",
        ],
        "dare": [
            "Bacakan chat terakhirmu (yang tidak rahasia) dengan gaya pembaca berita.",
            "Jadi reporter: wawancarai pemain di sebelahmu selama 30 detik.",
            "Buat puisi 4 baris tentang orang di sebelah kananmu.",
            "Tirukan gaya guru atau dosen favoritmu.",
            "Kirim voice note berisi pantun dadakan ke salah satu temanmu.",
            "Bicara hanya dengan berbisik sampai giliranmu datang lagi.",
            "Tahan tawa selama 30 detik sementara teman-temanmu mencoba melucu.",
            "Peragakan sebuah profesi tanpa suara, biarkan yang lain menebak.",
        ],
    },
    "nekat": {
        "truth": [
            "Siapa di ruangan ini yang paling kamu percaya, dan siapa yang paling kamu ragukan?",
            "Apa hal yang kamu lakukan diam-diam dan berharap tidak ada yang tahu?",
            "Kalau harus menghapus satu kenangan, kenangan apa itu?",
            "Apa kesalahan terbesar yang pernah kamu lakukan pada sahabatmu?",
            "Sebutkan satu sifat tiap orang di sini yang paling membuatmu kesal (jujur tapi sopan)!",
            "Mimpi apa yang kamu tinggalkan karena takut gagal?",
            "Pernah berbohong untuk menghindari acara kumpul? Ceritakan!",
            "Chat siapa yang terakhir kamu baca tapi tidak kamu balas, dan kenapa?",
        ],
        "dare": [
            "Cicipi kombinasi camilan aneh yang dipilih kelompok (yang aman dimakan).",
            "Biarkan grup menentukan satu kata yang harus kamu pakai di setiap kalimat selama 3 putaran.",
            "Bicaralah dalam bentuk pantun selama 3 putaran giliran.",
            "Joget lagu pilihan grup selama 30 detik, dan semua boleh merekam.",
            "Tampilkan monolog drama yang sangat dramatis tentang sendok yang hilang.",
            "Kirim emoji 🌚 ke kontak ke-7 di daftar chatmu tanpa penjelasan apa pun.",
            "Pakai kaus kaki sebagai boneka tangan dan buat dialog selama 1 menit.",
            "Biarkan grup menulis satu kata di status WhatsApp-mu selama 30 menit.",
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
.block-container { max-width: 620px; padding-top: 2rem; padding-bottom: 4rem; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* ===== Judul ===== */
.app-title {
    font-family: 'Fraunces', serif; font-weight: 800; font-size: 2.3rem;
    color: var(--moon); margin: 0; letter-spacing: -0.5px;
}
.app-sub { color: var(--muted); margin: .25rem 0 1.2rem 0; }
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
    .moon, .prompt.reveal { animation: none; }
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
    if not nama:
        st.session_state.err_player = "Nama pemain wajib diisi."
    elif nama.lower() in [p.lower() for p in daftar]:
        st.session_state.err_player = f"Nama “{nama}” sudah ada. Pakai nama lain."
    elif len(daftar) >= 12:
        st.session_state.err_player = "Maksimal 12 pemain."
    else:
        daftar.append(nama)
        st.session_state.err_player = None
        st.session_state.in_player = ""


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
    st.session_state.current = None
    st.session_state.turn = (st.session_state.turn + 1) % len(st.session_state.players)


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
    st.session_state.custom.append(
        {
            "kind": st.session_state.in_custom_kind,
            "level": st.session_state.in_custom_level,
            "text": teks,
        }
    )
    st.session_state.err_custom = None
    st.session_state.in_custom_text = ""
    st.toast("Soal ditambahkan ke bank soal.", icon="✍️")


# ─────────────────────────────────────────────
# TAMPILAN
# ─────────────────────────────────────────────
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<h1 class="app-title">Truth or Dare Bulan</h1>'
    '<p class="app-sub">Tambah pemain, pilih level, lalu jawab jujur di bawah sinar bulan.</p>',
    unsafe_allow_html=True,
)

players = st.session_state.players
level = st.session_state.level

# --- Pemain ---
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
    animasi = " reveal" if st.session_state.pop("new_draw", False) else ""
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
if not st.session_state.history:
    st.markdown('<div class="empty">🌙 Belum ada ronde. Pilih Truth atau Dare untuk mulai.</div>', unsafe_allow_html=True)
else:
    for h in st.session_state.history[:8]:
        ikon, label = JENIS[h["kind"]]
        selesai = h["status"] == "selesai"
        status = "Selesai" if selesai else "Dilewati"
        kelas_status = "hist-status" if selesai else "hist-status lewat"
        st.markdown(
            f'<div class="hist"><span class="hist-icon">{ikon}</span>'
            f'<div class="hist-body"><div class="hist-top">{html.escape(h["player"])} • {label}</div>'
            f'<div class="hist-text">{html.escape(h["text"])}</div></div>'
            f'<span class="{kelas_status}">{status}</span></div>',
            unsafe_allow_html=True,
        )

# --- Soal buatan sendiri ---
with st.expander("✍️ Tambah soal sendiri"):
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

# --- Reset ---
if st.session_state.history or st.session_state.current:
    st.write("")
    st.button("🔁 Ulangi dari awal", on_click=reset_game, key="btn_reset")
