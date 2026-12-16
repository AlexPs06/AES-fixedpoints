import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from collections import defaultdict

# =========================
# 1. Leer archivos y parsear
# =========================

density = np.zeros((256, 50), dtype=int)
fixed_points = defaultdict(lambda: defaultdict(list))
j = 0

for i in range(32):
    filename = f"fixed-point-thread-{i}.txt"
    try:
        with open(filename, "r") as f:
            lines = f.readlines()
    except FileNotFoundError:
        continue

    pattern = r"Fixed Point:\s*([0-9a-fA-F]+)\s*\|\s*Rounds:\s*(\d+)\s*\|\s*Key:\s*([0-9a-fA-F]+)"

    for line in lines:
        j += 1
        line = line.strip()
        match = re.search(pattern, line)

        if match:
            fixed_point = match.group(1)
            rounds = int(match.group(2))
            key_hex = match.group(3)
            key_byte = int(key_hex[:2], 16)

            fixed_points[fixed_point][key_byte].append(rounds)

print(f"Líneas procesadas: {j}")

# =========================
# 2. Construir matriz B1B2
# =========================

B1B2 = np.zeros((256, 256), dtype=int)
max_keys = 0
max_fixed_points = 0
repeat_cyles = 0

for fp, keys in fixed_points.items():
    if len(keys) > max_keys:
        max_keys = len(keys)
        max_fixed_points = fp
    if len(keys) > 1:
        repeat_cyles += 1
        b1 = int(fp[0:2], 16)
        b2 = int(fp[2:4], 16)
        B1B2[b1][b2] += len(keys)

# ==========================================
# 3. Preparar datos filtrados: B1 <= 16 y B2 <= 16 (0x00 a 0x10)
# ==========================================

x = []
y = []
values = []

# Rango de 0x00 (0) a 0x10 (16 inclusive)
range_0x10 = range(0, 17)

for b1 in range_0x10:      # Eje X: 0x00 a 0x10
    for b2 in range_0x10:  # Eje Y: 0x00 a 0x10
        value = B1B2[b1][b2]
        if value > 0:
            x.append(b1)
            y.append(b2)
            values.append(value)

# ==========================================
# 4. Figura y Scatter Plot (Región 0x00 - 0x10)
# ==========================================

plt.figure(figsize=(10, 9))

if values:
    scatter = plt.scatter(
        x,
        y,
        s=620,           # Tamaños ajustados para el grid 17x17
        c=values,
        cmap='turbo',
        edgecolors='black',
        linewidth=0.8,
        alpha=0.9
    )

    # Colorbar
    cbar = plt.colorbar(scatter, pad=0.03)
    cbar.set_label("Number of keys", fontsize=30)
    cbar.ax.tick_params(labelsize=18)

    # Mostrar valores sobre los puntos (opcional)
    for xi, yi, val in zip(x, y, values):
        plt.text(
            xi, yi, str(val),
            ha='center', va='center',
            color='white', fontsize=16, fontweight='bold'
        )
else:
    plt.text(8, 8, "No hay puntos fijos compartidos en [0x00, 0x10]", 
             ha='center', va='center', fontsize=14, color='red')

# ==========================================
# 5. Configuración de Ejes ajustada al rango [0x00, 0x10]
# ==========================================

ticks = np.arange(0, 17)
labels = [f"0x{i:02X}" for i in ticks]

plt.xticks(ticks, labels, fontsize=20, rotation=45)
plt.yticks(ticks, labels, fontsize=20)

# Definir límites exactos del rango [0x00, 0x10]
plt.xlim(-0.5, 16.5)
plt.ylim(-0.5, 16.5)

plt.xlabel("P1 (0x00 - 0x10)", fontsize=30)
plt.ylabel("P2 (0x00 - 0x10)", fontsize=30)

# plt.title("Region: [0x00, 0x10] x [0x00, 0x10]", fontsize=26, pad=15)

plt.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.show()