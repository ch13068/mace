import numpy as np

def get_min_dist(filename, target_frames):
    results = []
    with open(filename, "r") as f:
        lines = f.readlines()

    frame_idx = 0
    i = 0
    while i < len(lines):
        natoms = int(lines[i])
        if frame_idx in target_frames:
            coords = []
            for j in range(i + 2, i + 2 + natoms):
                parts = lines[j].split()
                coords.append([float(parts[1]), float(parts[2]), float(parts[3])])
            
            coords = np.array(coords)
            # Υπολογισμός όλων των αποστάσεων (πολύ απλά)
            diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
            dist = np.sqrt(np.sum(diff**2, axis=-1))
            # Αγνοούμε τη διαγώνιο (απόσταση ατόμου με τον εαυτό του)
            min_d = np.min(dist[dist > 0])
            results.append((frame_idx, min_d))
        
        i += natoms + 2
        frame_idx += 1
    return results

# IDs από το προηγούμενο report (βάλε μερικά από τα χειρότερα)
worst_ids = [5311, 5342, 5343, 5300, 5299] 
# Και μερικά τυχαία καλά WS2 frames (π.χ. από την αρχή του αρχείου που δεν ήταν στη λίστα)
good_ids = [0, 1, 2, 3, 4] 

print("--- Min Distances in Worst Frames ---")
for fid, d in get_min_dist("/home/dchry/projects/DATA/WMoSSe_for_allegro.xyz", worst_ids):
    print(f"Frame {fid}: Min Dist = {d:.4f} Å")

print("\n--- Min Distances in Good Frames ---")
for fid, d in get_min_dist("/home/dchry/projects/DATA/WMoSSe_for_allegro.xyz", good_ids):
    print(f"Frame {fid}: Min Dist = {d:.4f} Å")
