# Power-Law (Gamma) Transformation

An image processing course project that implements the power-law (gamma) transformation in Python, with OpenCV, NumPy and Matplotlib.

The transformation controls the brightness and contrast of an image with a single parameter:

```
s = c · r^γ        (r and s are normalized to the range [0, 1])
```

| Gamma | Effect |
|---|---|
| γ < 1 | Brightens the image (stretches the dark values) |
| γ = 1 | Identity, nothing changes |
| γ > 1 | Darkens the image (stretches the bright values) |

## What the project does

- Applies the gamma transformation with several values below and above 1 (0.3, 0.5, 1.0, 2.0, 3.0).
- Shows the results next to their histograms and mean intensities.
- Plots the transformation curves for many gamma values on one graph.
- Implements the transformation in two ways and compares them:
  - **Manual:** NumPy applied to every pixel.
  - **Lookup table:** `cv2.LUT` with a precomputed 256-entry table.
- Saves a color comparison of the results.

## Requirements

- Python 3
- OpenCV, NumPy, Matplotlib

```
pip install opencv-python numpy matplotlib
```

## Usage

Put your image in the same folder as the script, then run:

```
python gamma_transform.py night.jpg
python gamma_transform.py day.jpg
```

On Windows you can use `py` instead of `python`. If you run the script with no image name, it uses a built-in synthetic test image.

All results are saved in the `results/` folder, and the plot windows open at the end. Close them to finish the script.

## Project structure

```
.
├── gamma_transform.py     # the full implementation
├── night.jpg              # dark test image
├── day.jpg                # bright test image
├── results/               # generated output images
└── README.md
```

## How it works

**Manual version (`gamma_manual`)**

1. Normalize: `r = pixel / 255`
2. Apply the power: `s = c · r^γ`
3. Clip the result to the range 0 to 1
4. Scale back: multiply by 255, round and convert to `uint8`

**Lookup-table version (`build_lut`, `gamma_lut`)**

An 8-bit image has only 256 possible pixel values. The script computes the transformation once for each of them, stores the results in a table, and `cv2.LUT` replaces every pixel with its table entry. This gives exactly the same output with far fewer calculations.

## Results

### Dark image (γ < 1 reveals detail)

The night photo has a mean intensity of 68 out of 255. With γ = 0.5 the mean rises to 125, and the buildings and trees become visible. γ = 3.0 goes in the wrong direction and makes the image nearly black.

![Night results](results/night_results.png)

### Bright image (γ > 1 restores contrast)

The sunlit lake photo has strong glare. With γ = 2.0 the mean drops from 111 to 67, the glare tightens and the water shows more structure. γ = 0.5 washes the image out.

![Day results](results/day_results.png)

### Transformation curves

![Gamma curves](results/gamma_curves.png)

### Manual vs lookup table

On a 2000 × 2000 image (times depend on the machine):

| Gamma | Max difference | Manual | cv2.LUT | Speed-up |
|---|---|---|---|---|
| 0.3 | 0 | 168.6 ms | 1.4 ms | ×119 |
| 0.5 | 0 | 71.6 ms | 1.5 ms | ×48 |
| 1.0 | 0 | 70.8 ms | 1.7 ms | ×43 |
| 2.0 | 0 | 70.5 ms | 1.5 ms | ×47 |
| 3.0 | 0 | 182.3 ms | 1.4 ms | ×130 |

Both implementations give identical results (maximum difference 0), and the lookup table is about 43 to 130 times faster.

## Limitations

- Pixels already at 255 stay at 255 for every gamma, so blown-out areas cannot be recovered.
- One gamma is applied to the whole image, so improving the bright areas can crush the shadows (and the reverse).

## Real-world uses

- Display correction: monitors respond roughly like a power law with γ ≈ 2.2, so images are corrected before display.
- Enhancing dark images such as night photos, X-rays and satellite images.
- Brightness normalization as a preprocessing step for computer vision.

## Team

- Amin Muhammed Amin
- Ibrahiem Elsayed Mohammed

Course: Image Processing, Practical Presentation Project.

## Credits

- Night street photo: pandeyrr
- Lake photo: belle::3
