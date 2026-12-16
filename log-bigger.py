import re
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

# =========================
# Lectura y llenado de la matriz
# =========================
density = np.zeros((256, 50), dtype=int)

for i in range(32):
    filename = f"fixed-point-thread-{i}.txt"
    print(f"Procesando {filename}...")
    with open(filename, "r") as f:
        lines = f.readlines()

    pattern = r"Rounds:\s*(\d+)\s*\|\s*Key:\s*([0-9a-fA-F]+)"

    for line in lines:
        line = line.strip()
        match = re.search(pattern, line)

        if match:
            rounds = int(match.group(1))
            key_hex = match.group(2)
            key_byte = int(key_hex[:2], 16)
            
            if 1 <= rounds <= 50:
                density[key_byte, rounds - 1] += 1


# =========================================================
# Selección de Datos: Llaves 0x00 a 0x10 (17 llaves en total)
# =========================================================
keys_slice = slice(0, 17) # 0x00 a 0x10 (índice 0 al 16 inclusive)

sub_density_early = density[keys_slice, 0:5]   # Rondas 1 a 5
sub_density_late  = density[keys_slice, 45:50] # Rondas 46 a 50 (últimas 5 rondas)

# Escala logarítmica compartida basada en el máximo de los datos seleccionados
max_val = max(density.max(), 1)
log_norm = mcolors.LogNorm(vmin=1, vmax=max_val)

# Nombres de las etiquetas en los ejes
key_labels = [f'0x{i:02X}' for i in range(17)]
early_rounds_labels = [f'R{r}' for r in range(1, 6)]
late_rounds_labels  = [f'R{r}' for r in range(46, 51)]


# =========================================================
# Función para generar cada Plot
# =========================================================
def plot_density_subset(data, round_labels, title_text):
    fig, ax = plt.subplots(figsize=(10, 9))

    im = ax.imshow(
        data,
        aspect='auto',
        origin='lower',
        cmap='turbo',
        norm=log_norm,
        extent=[-0.5, data.shape[1] - 0.5, -0.5, data.shape[0] - 0.5]
    )

    # Configuración de Ejes
    ax.set_title(title_text, fontsize=26, pad=15)
    ax.set_xlabel('Rounds/Period/min (t >= 1)', fontsize=30)
    ax.set_ylabel('Key Byte Value', fontsize=30)

    ax.set_xticks(np.arange(data.shape[1]))
    ax.set_xticklabels(round_labels, fontsize=20)
    ax.set_yticks(np.arange(data.shape[0]))
    ax.set_yticklabels(key_labels, fontsize=20)

    # Añadir valores dentro de cada celda
    for y in range(data.shape[0]):
        for x in range(data.shape[1]):
            val = data[y, x]
            ax.text(
                x, y, str(val),
                ha='center', va='center',
                color='white', fontsize=16, fontweight='bold'
            )

    # Colorbar
    cbar = fig.colorbar(im, ax=ax, orientation='vertical', pad=0.03)
    cbar.set_label('Number of periodic points (log scale)', fontsize=30)
    cbar.ax.tick_params(labelsize=26)

    plt.tight_layout()
    plt.show()


# =========================================================
# Mostrar las dos gráficas en ventanas separadas
# =========================================================

# Plot 1: Primeras 5 Rondas
plot_density_subset(
    sub_density_early,
    early_rounds_labels,
    'Density of periodic points (Keys 0x00 - 0x10) | Rounds 1 to 5'
)

# Plot 2: Últimas 5 Rondas (46 a 50)
plot_density_subset(
    sub_density_late,
    late_rounds_labels,
    'Density of periodic points (Keys 0x00 - 0x10) | Rounds 46 to 50'
)