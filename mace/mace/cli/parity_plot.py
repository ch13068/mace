# -*- coding: utf-8 -*-
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import r2_score, mean_absolute_error
import json

# Ορισμός των δύο αρχείων
dft_file = "/home/dchry/projects/DATA/WMoSSe_final.xyz"
pred_file = "prediction.xyz"

# -----------------------------
# PLOT STYLE CONFIGURATION
# -----------------------------
plt.rcParams.update({
    "font.size": 34,
    "axes.labelsize": 38,
    "axes.titlesize": 40,
    "axes.titleweight": "bold",

    "xtick.labelsize": 32,
    "ytick.labelsize": 32,

    "legend.fontsize": 30,

    "figure.dpi": 200,
    "savefig.dpi": 800,

    "axes.grid": True,
    "grid.alpha": 0.3
})

def get_float(line, key):
    try:
        return float(line.split(key)[1].split()[0].replace('"', ''))
    except:
        return None


def get_lattice_volume(header):
    """Υπολογίζει τον όγκο της κυψελίδας (Volume) από το Lattice string."""
    try:
        lat_str = header.split('Lattice="')[1].split('"')[0]
        v = np.fromstring(lat_str, sep=" ").reshape(3, 3)
        return np.abs(np.linalg.det(v))
    except:
        return None


def parse_both_xyz(dft_path, pred_path):
    E_dft, E_pred = [], []
    F_dft, F_pred = [], []
    V_dft, V_pred = [], []

    with open(dft_path) as f_dft, open(pred_path) as f_pred:
        lines_dft = f_dft.readlines()
        lines_pred = f_pred.readlines()

    i = 0
    while i < min(len(lines_dft), len(lines_pred)):
        if lines_dft[i].strip().isdigit():
            n = int(lines_dft[i])
            header_dft = lines_dft[i+1]
            header_pred = lines_pred[i+1]

            # --- ENERGIES ---
            e_dft = get_float(header_dft, "energy=")
            e_pred = get_float(header_pred, "MACE_energy=")

            # --- VIRIALS / STRESS ---
            v_dft_val = None
            v_pred_val = None

            if "virial=" in header_dft:
                try:
                    v = header_dft.split('virial="')[1].split('"')[0]
                    v_dft_val = np.fromstring(v, sep=" ")
                except:
                    pass

            if "MACE_stress=" in header_pred:
                try:
                    v = header_pred.split('MACE_stress="')[1].split('"')[0]
                    if "_JSON" in v:
                        v = v.replace("_JSON", "").strip()
                        stress_matrix = np.array(json.loads(v))
                        
                        # Υπολογισμός Volume
                        vol = get_lattice_volume(header_pred)
                        if vol is not None:
                            # ΔΙΟΡΘΩΣΗ: Το stress είναι ήδη σε eV/A^3, οπότε Virial = - Stress * Volume
                            virial_matrix = - stress_matrix * vol
                            v_pred_val = virial_matrix.flatten()
                except:
                    pass

            # Κρατάμε το frame αν υπάρχουν δεδομένα και στα δύο αρχεία
            if e_dft is not None and e_pred is not None:
                E_dft.append(e_dft)
                E_pred.append(e_pred)

            if v_dft_val is not None and v_pred_val is not None:
                V_dft.append(v_dft_val)
                V_pred.append(v_pred_val)

            # --- FORCES ---
            block_dft = lines_dft[i+2 : i+2+n]
            block_pred = lines_pred[i+2 : i+2+n]

            dft_f, pred_f = [], []

            for l_dft, l_pred in zip(block_dft, block_pred):
                p_dft = l_dft.split()
                p_pred = l_pred.split()

                if len(p_dft) >= 7:
                    dft_f.append([float(p_dft[4]), float(p_dft[5]), float(p_dft[6])])

                if len(p_pred) >= 7:
                    pred_f.append([float(p_pred[4]), float(p_pred[5]), float(p_pred[6])])

            if len(dft_f) == n and len(pred_f) == n:
                F_dft.append(np.array(dft_f).flatten())
                F_pred.append(np.array(pred_f).flatten())

            i += n + 2
        else:
            i += 1

    return (
        np.array(E_dft), np.array(E_pred),
        np.concatenate(F_dft) if F_dft else np.array([]),
        np.concatenate(F_pred) if F_pred else np.array([]),
        np.concatenate(V_dft) if V_dft else np.array([]),
        np.concatenate(V_pred) if V_pred else np.array([])
    )


# -----------------------------
# PLOT FUNCTION
# -----------------------------
def parity_plot(x, y, title, filename, unit, smart_zoom=False):
    if len(x) == 0 or len(y) == 0 or len(x) != len(y):
        print(f"Skipping {title} (empty or mismatched size: {len(x)} vs {len(y)})")
        return

    fig, ax = plt.subplots(figsize=(10, 10), dpi=800)

    # Scatter plot με στυλ tab:blue
    ax.scatter(
        x, y,
        s=75,
        alpha=0.8,
        color='tab:blue',
        edgecolors='none',
        zorder=3
    )

    # Limits
    if smart_zoom:
        min_val = np.percentile(x, 0)
        max_val = np.percentile(x, 100)
    else:
        min_val = min(x.min(), y.min())
        max_val = max(x.max(), y.max())

    pad = 0.05 * (max_val - min_val) if max_val != min_val else 1.0
    limits = [min_val - pad, max_val + pad]

    # Διαγώνιος Parity line
    ax.plot(
        limits, limits,
        'k--',
        lw=1.5,
        alpha=0.7,
        zorder=1
    )

    ax.set_xlim(limits)
    ax.set_ylim(limits)
    ax.set_aspect('equal')

    ax.set_xlabel(f"DFT Reference ({unit})")
    ax.set_ylabel(f"MACE Prediction ({unit})")
    ax.tick_params(axis='both',which='major',labelsize=32)
    ax.set_title("")

    # Metrics
    r2 = r2_score(x, y)
    mae = mean_absolute_error(x, y)

    stats_text = (
        f"R$^2$: {r2:.4f}\n"
        f"MAE: {mae:.2e}"
    )

    ax.text(
        0.05, 0.95,
        stats_text,
        fontsize=40,
        transform=ax.transAxes,
        verticalalignment='top',
        bbox=dict(
            boxstyle="round,pad=0.5",
            facecolor='white',
            alpha=0.8,
            edgecolor='gray'
        )
    )

    plt.tight_layout()

    plt.savefig(
        f"{filename}.png",
        dpi=800,
    )
    plt.savefig(
        f"{filename}.pdf",
    )
    plt.close()


# -----------------------------
# RUN
# -----------------------------
print("Reading both files...")
E_dft, E_pred, F_dft, F_pred, V_dft, V_pred = parse_both_xyz(dft_file, pred_file)

print(f"Loaded {len(E_dft)} energy pairs, {len(F_dft)} force components, {len(V_dft)} virial components.")

print("Energy...")
parity_plot(
    E_dft, E_pred,
    "Energy Parity",
    "energy_parity",
    unit="eV",
    smart_zoom=True
)

print("Forces...")
parity_plot(
    F_dft, F_pred,
    "Forces Parity",
    "forces_parity",
    unit="eV/Å"
)

print("Virials...")
parity_plot(
    V_dft, V_pred,
    "Virial Parity",
    "virial_parity",
    unit="eV/A$^3$"
)

print("Done! All parity plots saved.")
