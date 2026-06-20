import numpy as np
import matplotlib.pyplot as plt
import re
from collections import defaultdict

def parse_xyz_advanced(filename, energy_key):
    data = []
    with open(filename, "r") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or not line.isdigit():
            i += 1
            continue
            
        natoms = int(line)
        header = lines[i + 1]

        # 1. Energy extraction
        e_match = re.search(energy_key + r"=([-\d\.eE+]+)", header)
        energy = float(e_match.group(1)) if e_match else None

        # 2. Config Type extraction
        ct_match = re.search(r"config_type=([^\s]+)", header)
        ct = ct_match.group(1).strip("\"'") if ct_match else "unknown"

        # 3. Species extraction
        frame_species = set()
        for j in range(i + 2, i + 2 + natoms):
            atom_line = lines[j].split()
            if atom_line:
                frame_species.add(atom_line[0])

        data.append({
            'energy': energy,
            'config_type': ct,
            'species': ", ".join(sorted(list(frame_species))),
            'species_set': frame_species
        })
        i += natoms + 2
        
    return data

# --- LOAD DATA ---
print("Reading files... ⏳")
true_data = parse_xyz_advanced("/home/dchry/projects/DATA/WMoSSe_final.xyz", "energy")
pred_data = parse_xyz_advanced("prediction.xyz", "MACE_energy")

# --- FRAME-BY-FRAME ANALYSIS ---
all_results = []
frames_above_30 = 0
species_above_30 = set()

for idx, (t, p) in enumerate(zip(true_data, pred_data)):
    error = abs(p['energy'] - t['energy'])
    
    res = {
        'frame_id': idx,
        'type': t['config_type'] if t['config_type'] != "unknown" else p['config_type'],
        'error': error,
        'atoms': t['species']
    }
    all_results.append(res)
    
    # Check for threshold
    if error > 30:
        frames_above_30 += 1
        species_above_30.update(t['species_set'])

# Sort by error
all_results.sort(key=lambda x: x['error'], reverse=True)

# --- RESULTS ---
print("\n" + "!"*50)
print(f"⚠️  Βρέθηκαν {frames_above_30} configs με σφάλμα > 30 eV")
print(f"🧪 Στοιχεία σε αυτές τις δομές: {', '.join(sorted(list(species_above_30)))}")
print("!"*50 + "\n")

header = f"{'Frame ID':<10} | {'Config Type':<40} | {'Error (eV)':<12} | {'Atoms'}"
separator = "-" * 85

print("="*85)
print(f"{'TOP 100 WORST INDIVIDUAL CONFIGURATIONS':^85}")
print("="*85)
print(header)
print(separator)

for f in all_results[:100]:
    print(f"{f['frame_id']:<10} | {f['type']:<40} | {f['error']:<12.4f} | {f['atoms']}")
print("="*85)

# Save to file
with open("worst_configs_report.txt", "w") as fout:
    fout.write(f"SUMMARY\n")
    fout.write(f"Configs with error > 30 eV: {frames_above_30}\n")
    fout.write(f"Species involved: {', '.join(sorted(list(species_above_30)))}\n\n")
    fout.write(header + "\n")
    fout.write(separator + "\n")
    for f in all_results[:100]:
        fout.write(f"{f['frame_id']:<10} | {f['type']:<40} | {f['error']:<12.4f} | {f['atoms']}\n")

# --- PLOTTING ---
true_E = np.array([d['energy'] for d in true_data])
pred_E = np.array([d['energy'] for d in pred_data])
plt.figure(figsize=(10, 8))
plt.scatter(true_E, pred_E, alpha=0.5, c=np.abs(pred_E - true_E), cmap='magma')
plt.colorbar(label='Absolute Error (eV)')
m_val, M_val = true_E.min(), true_E.max()
plt.plot([m_val, M_val], [m_val, M_val], 'r--')
plt.xlabel("Reference Energy (eV)")
plt.ylabel("Predicted Energy (eV)")
plt.savefig("energy_parity_frames.png", dpi=300)

print(f"\n✅ Η ανάλυση σώθηκε στο: worst_configs_report.txt")
