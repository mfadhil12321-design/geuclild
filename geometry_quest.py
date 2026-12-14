import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(page_title="Geometry Quest", page_icon="🧭", layout="wide")

# -------------------- DATA MISI --------------------
MISSIONS = [
    {
        "name": "Misi 1 — Gerbang Translasi",
        "topic": "Translasi",
        "story": "Gerbang hanya akan terbuka jika segitiga berpindah sesuai perintah penjaga.",
        "points": [(1, 1), (4, 1), (2, 3)],
        "steps": [("translasi", (2, 1))],
        "instruction": "Translasikan setiap titik dengan vektor T = (2, 1).",
        "formula": "(x, y) → (x + 2, y + 1)",
    },
    {
        "name": "Misi 2 — Cermin Hutan",
        "topic": "Refleksi",
        "story": "Temukan bayangan segitiga pada cermin yang berada di sumbu-Y.",
        "points": [(-4, 1), (-2, 1), (-3, 4)],
        "steps": [("refleksi_y", None)],
        "instruction": "Refleksikan segitiga terhadap sumbu-Y.",
        "formula": "(x, y) → (−x, y)",
    },
    {
        "name": "Misi 3 — Menara Rotasi",
        "topic": "Rotasi",
        "story": "Putar simbol kuno agar mengarah ke posisi yang benar.",
        "points": [(1, 1), (3, 1), (2, 4)],
        "steps": [("rotasi_90", None)],
        "instruction": "Rotasikan segitiga sebesar 90° berlawanan arah jarum jam dengan pusat O(0, 0).",
        "formula": "(x, y) → (−y, x)",
    },
    {
        "name": "Misi 4 — Portal Dilatasi",
        "topic": "Dilatasi",
        "story": "Portal membutuhkan bentuk yang diperbesar dua kali dari pusat koordinat.",
        "points": [(1, 1), (2, 1), (1, 3)],
        "steps": [("dilatasi", 2)],
        "instruction": "Dilatasikan segitiga dengan faktor skala k = 2 dan pusat O(0, 0).",
        "formula": "(x, y) → (2x, 2y)",
    },
    {
        "name": "Misi 5 — Tantangan Akhir",
        "topic": "Komposisi transformasi",
        "story": "Gabungkan dua kekuatan transformasi untuk membuka peti terakhir.",
        "points": [(1, 1), (2, 1), (1, 2)],
        "steps": [("translasi", (1, 0)), ("rotasi_90", None)],
        "instruction": "Lakukan translasi T = (1, 0), kemudian rotasi 90° berlawanan arah jarum jam berpusat di O(0, 0).",
        "formula": "Tahap 1: (x, y) → (x + 1, y). Tahap 2: (x, y) → (−y, x) pada hasil tahap 1.",
    },
]

def apply_step(points, step):
    kind, value = step
    out = []
    for x, y in points:
        if kind == "translasi":
            a, b = value
            out.append((x + a, y + b))
        elif kind == "refleksi_y":
            out.append((-x, y))
        elif kind == "rotasi_90":
            out.append((-y, x))
        elif kind == "dilatasi":
            out.append((value * x, value * y))
    return out

def solve_mission(mission):
    result = mission["points"]
    for step in mission["steps"]:
        result = apply_step(result, step)
    return result

def draw_plane(original, transformed=None):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.axhline(0, color="black", linewidth=1)
    ax.axvline(0, color="black", linewidth=1)
    ax.grid(True, linestyle=":", alpha=0.6)
    all_pts = list(original) + (list(transformed) if transformed else [])
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    lo = min(xs + [-5]) - 2
    hi = max(xs + [5]) + 2
    ax.set_xlim(lo, hi)
    ax.set_ylim(min(ys + [-5]) - 2, max(ys + [5]) + 2)
    ax.set_aspect("equal", adjustable="box")

    def polygon(points, color, label, suffix):
        closed = points + [points[0]]
        ax.plot([p[0] for p in closed], [p[1] for p in closed],
                marker="o", linewidth=2, label=label, color=color)
        for i, (x, y) in enumerate(points):
            ax.annotate(f"{suffix}{i+1} ({x},{y})", (x, y),
                        textcoords="offset points", xytext=(5, 6), fontsize=8)

    polygon(original, "tab:blue", "Bangun awal", "")
    if transformed is not None:
        polygon(transformed, "tab:orange", "Hasil transformasi", "'")
    ax.set_xlabel("Sumbu X")
    ax.set_ylabel("Sumbu Y")
    ax.legend(loc="best")
    fig.tight_layout()
    return fig

def coords_text(points):
    return "  |  ".join(f"{chr(65+i)}=({x}, {y})" for i, (x, y) in enumerate(points))

# -------------------- TAMPILAN --------------------
st.title("🧭 Geometry Quest")
st.subheader("Petualangan Transformasi Geometri")
st.write("Selesaikan misi translasi, refleksi, rotasi, dilatasi, dan komposisi transformasi. Masukkan koordinat bayangan untuk membuka misi berikutnya.")

if "unlocked" not in st.session_state:
    st.session_state.unlocked = 0
if "scores" not in st.session_state:
    st.session_state.scores = {}
if "checked" not in st.session_state:
    st.session_state.checked = {}

with st.sidebar:
    st.header("🎮 Pusat Petualangan")
    player = st.text_input("Nama pemain", value="Petualang")
    st.metric("Total skor", f"{sum(st.session_state.scores.values())} / 500")
    st.progress((st.session_state.unlocked + 1) / len(MISSIONS))
    st.caption(f"Misi terbuka: {st.session_state.unlocked + 1} dari {len(MISSIONS)}")
    st.divider()
    st.markdown("**Pilih misi**")
    for i, m in enumerate(MISSIONS):
        label = f"{'🔓' if i <= st.session_state.unlocked else '🔒'} {m['topic']}"
        if st.button(label, key=f"mission_{i}", disabled=i > st.session_state.unlocked, use_container_width=True):
            st.session_state.current_mission = i
    if st.button("Mulai ulang permainan", use_container_width=True):
        for key in ["unlocked", "scores", "checked", "current_mission"]:
            st.session_state.pop(key, None)
        st.rerun()

idx = st.session_state.get("current_mission", 0)
idx = min(idx, st.session_state.unlocked)
mission = MISSIONS[idx]
expected = solve_mission(mission)

st.markdown(f"### {mission['name']}")
st.info(f"📜 **Cerita misi:** {mission['story']}")
col1, col2 = st.columns([1, 1])
with col1:
    st.markdown("**Bangun awal**")
    st.write(coords_text(mission["points"]))
    st.pyplot(draw_plane(mission["points"]), use_container_width=True)
with col2:
    st.markdown("**Tantangan**")
    st.write(mission["instruction"])
    st.caption("Petunjuk rumus: " + mission["formula"])
    st.markdown("**Masukkan koordinat bayangan setiap titik**")
    st.caption("Gunakan bilangan bulat untuk misi yang tersedia. Titik A, B, dan C harus diisi semua.")

    with st.form(key=f"answer_form_{idx}"):
        cols = st.columns(3)
        inputs = []
        for i, label in enumerate(["A'", "B'", "C'"]):
            with cols[i]:
                st.markdown(f"**Titik {label}**")
                x_val = st.number_input(f"x {label}", value=0, step=1, key=f"x_{idx}_{i}")
                y_val = st.number_input(f"y {label}", value=0, step=1, key=f"y_{idx}_{i}")
                inputs.append((int(x_val), int(y_val)))
        submitted = st.form_submit_button("Periksa jawaban", use_container_width=True)

    if submitted:
        correct = inputs == expected
        st.session_state.checked[idx] = {"correct": correct, "answer": inputs}
        if correct and idx not in st.session_state.scores:
            st.session_state.scores[idx] = 100
            st.session_state.unlocked = max(st.session_state.unlocked, min(idx + 1, len(MISSIONS)-1))
        elif not correct:
            st.session_state.scores.setdefault(idx, 0)

    if idx in st.session_state.checked:
        result = st.session_state.checked[idx]
        if result["correct"]:
            st.success("Benar! Misi berhasil diselesaikan. Kamu memperoleh 100 poin.")
        else:
            st.error("Belum tepat. Periksa kembali rumus dan koordinat setiap titik, lalu coba lagi.")
        with st.expander("Lihat pembahasan dan kunci koordinat"):
            st.write("Hasil yang benar:")
            st.code(coords_text(expected))
            st.write("Rumus transformasi:")
            st.write(mission["formula"])
            st.write("Substitusikan koordinat A, B, dan C satu per satu ke rumus tersebut.")
        st.pyplot(draw_plane(mission["points"], expected), use_container_width=True)

if idx == len(MISSIONS) - 1 and idx in st.session_state.scores:
    st.balloons()
    st.success(f"🏆 Selamat, {player}! Kamu telah menuntaskan Geometry Quest.")
elif idx in st.session_state.scores:
    st.success("Misi selesai. Pilih misi berikutnya pada panel sebelah kiri.")

st.divider()
with st.expander("📚 Ringkasan materi"):
    st.markdown("""
    - **Translasi:** menggeser setiap titik dengan vektor tertentu.
    - **Refleksi:** mencerminkan titik terhadap garis tertentu.
    - **Rotasi:** memutar titik terhadap pusat dan sudut tertentu.
    - **Dilatasi:** memperbesar atau memperkecil bangun dengan faktor skala.
    - **Komposisi:** melakukan dua atau lebih transformasi secara berurutan. Urutan transformasi dapat memengaruhi hasil akhir.
    """)
st.caption("Geometry Quest • Media pembelajaran Transformasi Geometri • Dibuat dengan Python dan Streamlit")
