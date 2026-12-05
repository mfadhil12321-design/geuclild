import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="GeoLab", page_icon="", layout="wide")

st.title(" GeoLab")
st.caption("Visualisasi dan analisis transformasi isometri serta affine pada bidang Euclid")

def regular_polygon(n, radius=3.0, center=(0.0, 0.0), start_angle=90):
    angles = np.deg2rad(start_angle + np.arange(n) * 360 / n)
    cx, cy = center
    return np.column_stack((cx + radius * np.cos(angles),
                            cy + radius * np.sin(angles)))

def polygon_area(points):
    x, y = points[:, 0], points[:, 1]
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2

def side_lengths(points):
    return np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)

def interior_angles(points):
    result = []
    n = len(points)
    for i in range(n):
        v1 = points[(i - 1) % n] - points[i]
        v2 = points[(i + 1) % n] - points[i]
        denom = np.linalg.norm(v1) * np.linalg.norm(v2)
        if denom == 0:
            result.append(float("nan"))
        else:
            cosang = np.clip(np.dot(v1, v2) / denom, -1.0, 1.0)
            result.append(float(np.degrees(np.arccos(cosang))))
    return np.array(result)

def transform_points(points, matrix):
    homogeneous = np.column_stack([points, np.ones(len(points))])
    transformed = (matrix @ homogeneous.T).T
    return transformed[:, :2] / transformed[:, 2:3]

def close_points(points):
    return np.vstack([points, points[0]])

def metric_summary(points):
    lengths = side_lengths(points)
    angles = interior_angles(points)
    return {
        "Luas": polygon_area(points),
        "Keliling": lengths.sum(),
        "Panjang sisi minimum": lengths.min(),
        "Panjang sisi maksimum": lengths.max(),
        "Sudut minimum": np.nanmin(angles),
        "Sudut maksimum": np.nanmax(angles),
    }

def fmt(x):
    return f"{x:.4f}"

st.sidebar.header("1. Objek geometri")
shape = st.sidebar.selectbox(
    "Pilih bangun",
    ["Segitiga", "Persegi", "Segilima beraturan", "Segienam beraturan", "Poligon beraturan", "Koordinat manual"]
)

if shape == "Segitiga":
    points = np.array([[0.0, 0.0], [4.0, 0.0], [1.5, 3.0]])
elif shape == "Persegi":
    points = np.array([[-2.0, -2.0], [2.0, -2.0], [2.0, 2.0], [-2.0, 2.0]])
elif shape == "Segilima beraturan":
    points = regular_polygon(5)
elif shape == "Segienam beraturan":
    points = regular_polygon(6)
elif shape == "Poligon beraturan":
    n = st.sidebar.slider("Jumlah sisi", 3, 12, 7)
    radius = st.sidebar.slider("Jari-jari poligon", 1.0, 5.0, 3.0, 0.5)
    points = regular_polygon(n, radius)
else:
    st.sidebar.markdown("Masukkan satu titik per baris dengan format `x,y`.")
    raw = st.sidebar.text_area(
        "Koordinat titik",
        "0,0\n4,0\n2,3",
        height=130
    )
    try:
        rows = []
        for line in raw.strip().splitlines():
            if line.strip():
                x, y = line.replace(";", ",").split(",")
                rows.append([float(x.strip()), float(y.strip())])
        points = np.array(rows, dtype=float)
        if len(points) < 3:
            raise ValueError("Masukkan minimal tiga titik.")
    except Exception as exc:
        st.sidebar.error(f"Koordinat tidak valid: {exc}")
        st.stop()

if len(points) < 3:
    st.error("Bangun harus memiliki minimal tiga titik.")
    st.stop()

st.sidebar.header("2. Jenis transformasi")
category = st.sidebar.radio("Kelompok", ["Isometri", "Affine"])

M = np.eye(3)
transform_label = ""

if category == "Isometri":
    kind = st.sidebar.selectbox("Transformasi", ["Translasi", "Rotasi", "Refleksi"])
    if kind == "Translasi":
        dx = st.sidebar.number_input("Pergeseran sumbu x", value=2.0, step=0.5)
        dy = st.sidebar.number_input("Pergeseran sumbu y", value=1.0, step=0.5)
        M = np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1]], dtype=float)
        transform_label = f"Translasi ({dx:g}, {dy:g})"
    elif kind == "Rotasi":
        angle = st.sidebar.slider("Sudut rotasi (derajat)", -360, 360, 45, 5)
        cx = st.sidebar.number_input("Pusat rotasi x", value=0.0, step=0.5)
        cy = st.sidebar.number_input("Pusat rotasi y", value=0.0, step=0.5)
        a = np.deg2rad(angle)
        R = np.array([[np.cos(a), -np.sin(a), 0],
                      [np.sin(a),  np.cos(a), 0],
                      [0, 0, 1]])
        to_origin = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
        from_origin = np.array([[1, 0, cx], [0, 1, cy], [0, 0, 1]])
        M = from_origin @ R @ to_origin
        transform_label = f"Rotasi {angle}° terhadap ({cx:g}, {cy:g})"
    else:
        axis = st.sidebar.selectbox("Garis refleksi", ["Sumbu-X", "Sumbu-Y", "Garis y = x", "Titik pusat O"])
        matrices = {
            "Sumbu-X": np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=float),
            "Sumbu-Y": np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float),
            "Garis y = x": np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1]], dtype=float),
            "Titik pusat O": np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=float),
        }
        M = matrices[axis]
        transform_label = f"Refleksi terhadap {axis}"

else:
    kind = st.sidebar.selectbox("Transformasi", ["Shear", "Dilatasi", "Similarity"])
    if kind == "Shear":
        sx = st.sidebar.number_input("Faktor shear horizontal", value=1.0, step=0.25)
        sy = st.sidebar.number_input("Faktor shear vertikal", value=0.0, step=0.25)
        M = np.array([[1, sx, 0], [sy, 1, 0], [0, 0, 1]], dtype=float)
        transform_label = f"Shear (horizontal={sx:g}, vertikal={sy:g})"
    elif kind == "Dilatasi":
        k = st.sidebar.number_input("Faktor skala k", min_value=0.1, value=1.5, step=0.1)
        cx = st.sidebar.number_input("Pusat dilatasi x", value=0.0, step=0.5)
        cy = st.sidebar.number_input("Pusat dilatasi y", value=0.0, step=0.5)
        M = np.array([[k, 0, cx * (1-k)], [0, k, cy * (1-k)], [0, 0, 1]], dtype=float)
        transform_label = f"Dilatasi skala {k:g} terhadap ({cx:g}, {cy:g})"
    else:
        angle = st.sidebar.slider("Sudut rotasi (derajat)", -360, 360, 30, 5)
        k = st.sidebar.number_input("Faktor skala", min_value=0.1, value=1.5, step=0.1)
        dx = st.sidebar.number_input("Translasi x", value=1.0, step=0.5)
        dy = st.sidebar.number_input("Translasi y", value=0.0, step=0.5)
        a = np.deg2rad(angle)
        A = k * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        M = np.array([[A[0,0], A[0,1], dx],
                      [A[1,0], A[1,1], dy],
                      [0, 0, 1]], dtype=float)
        transform_label = f"Similarity: rotasi {angle}°, skala {k:g}, translasi ({dx:g}, {dy:g})"

try:
    transformed = transform_points(points, M)
except Exception:
    st.error("Transformasi tidak dapat dihitung. Periksa matriks transformasi.")
    st.stop()

before = metric_summary(points)
after = metric_summary(transformed)
linear = M[:2, :2]
det = float(np.linalg.det(linear))
is_isometry = np.allclose(linear.T @ linear, np.eye(2), atol=1e-8)

# -------------------- Tampilan --------------------
st.subheader("3. Visualisasi transformasi")
col1, col2 = st.columns([1.35, 1])

with col1:
    fig, ax = plt.subplots(figsize=(8, 6))
    p0 = close_points(points)
    p1 = close_points(transformed)
    ax.plot(p0[:, 0], p0[:, 1], marker="o", linewidth=2, label="Bangun awal")
    ax.plot(p1[:, 0], p1[:, 1], marker="o", linewidth=2, linestyle="--", label="Hasil transformasi")
    for i, (x, y) in enumerate(points):
        ax.annotate(f"P{i+1}", (x, y), xytext=(5, 5), textcoords="offset points")
    for i, (x, y) in enumerate(transformed):
        ax.annotate(f"P{i+1}'", (x, y), xytext=(5, -12), textcoords="offset points")
    ax.axhline(0, linewidth=0.8)
    ax.axvline(0, linewidth=0.8)
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True, alpha=0.3)
    ax.set_xlabel("Sumbu x")
    ax.set_ylabel("Sumbu y")
    ax.set_title(transform_label)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.markdown("### Cara kerja matriks")
    st.caption("Koordinat setiap titik ditulis sebagai vektor, lalu dikalikan dengan matriks transformasi.")
    st.latex(r"\begin{bmatrix}x'\\y'\\1\end{bmatrix} = \begin{bmatrix}a&b&e\\c&d&f\\0&0&1\end{bmatrix}\begin{bmatrix}x\\y\\1\end{bmatrix}")

    st.markdown("**Matriks untuk pilihan saat ini**")
    matrix_df = pd.DataFrame(
        M,
        index=["Baris koordinat x′", "Baris koordinat y′", "Baris homogen"],
        columns=["Koefisien x", "Koefisien y", "Konstanta"],
    )
    st.dataframe(
        matrix_df.style.format("{:.3f}"),
        use_container_width=True,
    )

    st.markdown("**Status transformasi**")
    if is_isometry:
        st.success("Isometri: jarak dipertahankan.")
    else:
        st.info("Bukan isometri secara umum: jarak dapat berubah.")
    st.write(f"Determinan bagian linear: **{det:.4f}**")
    st.caption("Nilai mutlak determinan menunjukkan faktor perubahan luas untuk transformasi affine.")

st.subheader("4. Perbandingan koordinat")
coord_df = pd.DataFrame({
    "Titik": [f"P{i+1}" for i in range(len(points))],
    "x awal": points[:, 0],
    "y awal": points[:, 1],
    "x hasil": transformed[:, 0],
    "y hasil": transformed[:, 1],
})
st.dataframe(coord_df.style.format({
    "x awal": "{:.4f}", "y awal": "{:.4f}",
    "x hasil": "{:.4f}", "y hasil": "{:.4f}"
}), use_container_width=True)

st.subheader("5. Analisis sifat geometris")
metric_df = pd.DataFrame({
    "Besaran": list(before.keys()),
    "Sebelum": list(before.values()),
    "Sesudah": list(after.values()),
})
metric_df["Perubahan"] = metric_df["Sesudah"] - metric_df["Sebelum"]
st.dataframe(metric_df.style.format({
    "Sebelum": "{:.4f}", "Sesudah": "{:.4f}", "Perubahan": "{:+.4f}"
}), use_container_width=True)

if is_isometry:
    st.success("Kesimpulan: matriks linear memenuhi AᵀA = I, sehingga transformasi mempertahankan seluruh jarak.")
else:
    st.info(
        f"Kesimpulan: transformasi ini tidak memenuhi syarat isometri. "
        f"Perbandingan luas sesudah/sebelum = {after['Luas']/before['Luas']:.4f} "
        f"(sesuai |det(A)| = {abs(det):.4f}, jika transformasi affine tak singular)."
    )

st.subheader("6. Ekspor hasil")
csv = coord_df.to_csv(index=False).encode("utf-8")
st.download_button("Unduh tabel koordinat (CSV)", data=csv,
                   file_name="hasil_transformasi_geometri.csv", mime="text/csv")