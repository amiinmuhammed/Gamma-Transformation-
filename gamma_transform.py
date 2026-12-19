import os
import sys
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = "results"
GAMMAS = [0.3, 0.5, 1.0, 2.0, 3.0]
COLOR_GAMMAS = (1.0, 0.5, 2.0, 3.0)
C = 1.0


def make_test_image(size=256):
    img = np.tile(np.linspace(0, 255, size), (size, 1)).astype(np.uint8)
    cv2.circle(img, (size // 4, size // 2), size // 6, 40, -1)
    cv2.rectangle(img, (size // 2, size // 4), (size // 2 + 70, size // 4 + 70), 200, -1)
    cv2.circle(img, (3 * size // 4, 3 * size // 4), size // 8, 90, -1)
    return img


def load_image(path=None):
    if path is None:
        return make_test_image(), None

    color = cv2.imread(path, cv2.IMREAD_COLOR)
    if color is None:
        raise FileNotFoundError(f"Could not read image: {path}")

    gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY)
    return gray, color


def gamma_manual(img, gamma, c=C):
    r = img.astype(np.float64) / 255.0
    s = np.clip(c * np.power(r, gamma), 0.0, 1.0)
    return np.round(s * 255.0).astype(np.uint8)


def build_lut(gamma, c=C):
    levels = np.arange(256, dtype=np.float64) / 255.0
    table = np.clip(c * np.power(levels, gamma), 0.0, 1.0) * 255.0
    return np.round(table).astype(np.uint8)


def gamma_lut(img, gamma, c=C):
    return cv2.LUT(img, build_lut(gamma, c))


def figure_results(img, name):
    n = len(GAMMAS)
    fig, axes = plt.subplots(2, n, figsize=(3.2 * n, 6))

    for i, g in enumerate(GAMMAS):
        out = gamma_lut(img, g)

        axes[0, i].imshow(out, cmap="gray", vmin=0, vmax=255)
        axes[0, i].set_title(f"gamma = {g}\nmean = {out.mean():.0f}")
        axes[0, i].axis("off")

        axes[1, i].hist(out.ravel(), bins=64, range=(0, 255), color="steelblue")
        axes[1, i].set_xlim(0, 255)
        axes[1, i].set_xlabel("intensity")
        if i == 0:
            axes[1, i].set_ylabel("pixel count")

        cv2.imwrite(os.path.join(OUT_DIR, f"{name}_gamma_{g}.png"), out)

    fig.suptitle("Gamma transformation: results and histograms")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, f"{name}_results.png"), dpi=150)


def figure_curves():
    r = np.linspace(0, 1, 256)
    fig = plt.figure(figsize=(6, 5))

    for g in [0.1, 0.2, 0.4, 0.67, 1.0, 1.5, 2.5, 5.0, 10.0]:
        plt.plot(r, C * r ** g, label=f"gamma = {g}")

    plt.xlabel("input intensity r")
    plt.ylabel("output intensity s")
    plt.title("Power-law transformation curves (c = 1)")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "gamma_curves.png"), dpi=150)


def figure_color_comparison(color, name, gammas=COLOR_GAMMAS):
    fig, axes = plt.subplots(1, len(gammas), figsize=(4 * len(gammas), 6))

    for ax, g in zip(axes, gammas):
        out = gamma_lut(color, g)
        ax.imshow(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
        ax.set_title("original" if g == 1.0 else f"gamma = {g}")
        ax.axis("off")

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, f"{name}_color_comparison.png"), dpi=150)


def timed(func, *args):
    start = time.perf_counter()
    func(*args)
    return time.perf_counter() - start


def compare_manual_vs_lut(img):
    print("\nManual (NumPy) vs cv2.LUT")
    print("-" * 52)

    big = cv2.resize(img, (2000, 2000))

    for g in GAMMAS:
        manual, lut = gamma_manual(img, g), gamma_lut(img, g)
        max_diff = int(np.abs(manual.astype(int) - lut.astype(int)).max())

        t_manual = timed(gamma_manual, big, g)
        t_lut = timed(gamma_lut, big, g)

        print(
            f"gamma={g:<4} max diff={max_diff}  "
            f"manual={t_manual * 1000:7.1f} ms  LUT={t_lut * 1000:6.1f} ms  "
            f"speedup x{t_manual / max(t_lut, 1e-9):.0f}"
        )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    path = sys.argv[1] if len(sys.argv) > 1 else None
    gray, color = load_image(path)
    name = os.path.splitext(os.path.basename(path))[0] if path else "synthetic"

    cv2.imwrite(os.path.join(OUT_DIR, f"{name}_original.png"), gray)
    print(f"Image: {name}, shape={gray.shape}, mean intensity={gray.mean():.1f}")

    figure_results(gray, name)
    figure_curves()
    compare_manual_vs_lut(gray)

    if color is not None:
        figure_color_comparison(color, name)
        for g in (0.5, 2.0):
            cv2.imwrite(os.path.join(OUT_DIR, f"{name}_color_gamma_{g}.png"), gamma_lut(color, g))

    print(f"\nAll figures saved in '{OUT_DIR}/'")
    plt.show()


if __name__ == "__main__":
    main()