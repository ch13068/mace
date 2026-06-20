import re

def count_ws2_only(filename):
    ws2_frames = 0
    total_frames = 0
    other_frames = 0
    
    # Σετ με τα στοιχεία που ορίζουμε ως "WS2-only"
    target_species = {'W', 'S'}
    
    print(f"Reading {filename}... ⏳")
    
    with open(filename, "r") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or not line.isdigit():
            i += 1
            continue
            
        natoms = int(line)
        total_frames += 1
        
        # Συλλογή στοιχείων για αυτό το frame
        current_frame_species = set()
        for j in range(i + 2, i + 2 + natoms):
            atom_line = lines[j].split()
            if atom_line:
                current_frame_species.add(atom_line[0])
        
        # Έλεγχος αν το frame περιέχει ΜΟΝΟ W και S (ή έστω ένα από τα δύο, αλλά τίποτα άλλο)
        if current_frame_species.issubset(target_species) and len(current_frame_species) > 0:
            ws2_frames += 1
        else:
            other_frames += 1
            
        i += natoms + 2

    print("-" * 40)
    print(f"📊 ΣΤΑΤΙΣΤΙΚΑ ΑΡΧΕΙΟΥ")
    print("-" * 40)
    print(f"Συνολικά Frames:       {total_frames}")
    print(f"Frames με ΜΟΝΟ W-S:    {ws2_frames}")
    print(f"Υπόλοιπα (Mo, Se, κτλ): {other_frames}")
    print("-" * 40)
    
    if ws2_frames == 404:
        print("💡 Παρατήρηση: Όλα τα WS2 frames σου είναι προβληματικά (error > 30 eV).")
    elif ws2_frames > 404:
        print(f"💡 Παρατήρηση: Έχεις {ws2_frames - 404} frames με WS2 που το μοντέλο τα προβλέπει καλά.")
    else:
        print("💡 Παρατήρηση: Τα προβληματικά frames είναι περισσότερα από τα καθαρά WS2; Τσέκαρε μήπως έχουν και άλλα στοιχεία μέσα.")

# Τρέξε το για το αρχείο σου
count_ws2_only("/home/dchry/projects/DATA/WMoSSe_for_allegro.xyz")
