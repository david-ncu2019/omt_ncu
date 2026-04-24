# Standalone 1D Adaptive OMT (DIA Framework)

Welcome! This program automatically evaluates and iteratively improves a functional deformation model for a 1D timeseries using the Detection, Identification, and Adaptation (DIA) framework based on the Overall Model Test (OMT).

It was designed to be modular and completely standalone, meaning you do not need any complex InSAR processing software (like MintPy or ISCE) installed to use it.

## 1. Prerequisites

Before running the program, you need Python installed on your computer. If you are new to Python, we recommend installing [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Anaconda](https://www.anaconda.com/products/distribution).

### Installing Dependencies

Open your terminal (or Anaconda Prompt) and navigate to the directory containing this program. Then, install the required Python packages using the provided `requirements.txt` file:

```bash
pip install -r requirements.txt
```

*This will install `numpy`, `pandas`, `scipy`, `matplotlib`, `PyYAML`, and `openpyxl` (for reading Excel files).*

## 2. Preparing Your Data

Your input data should be a **CSV** (`.csv`) or **Excel** (`.xlsx`, `.xls`) file containing at least two columns:
1. **Date/Time:** The acquisition dates. The program automatically understands most formats (e.g., `YYYY-MM-DD`, `YYYYMMDD`, `MM/DD/YYYY`).
2. **Displacement/Target Value:** The measured value at that date.

## 3. Configuring the Program

All settings are controlled via the `config.yaml` file.

### Key Sections in `config.yaml`
- **`data`**: Tell the program where your file is and what the columns are named.
- **`model`**: Define the starting model. `polynomial: 1` (a linear trend) is a good starting point.
- **`omt`**: Set statistical thresholds. 
  - `sigma_mm`: Your assumed prior noise standard deviation in millimeters.
  - `alpha`: The significance level (default 0.05).

## 4. Running the Program

Run the program from your terminal:

```bash
python main.py config.yaml
```

## 5. Understanding the Output

When it finishes, it generates:
1. **`iter_X_fit.png`**: Plots of each iteration.
2. **`iter_X_fit_final.png`**: The plot of the final, accepted model.
3. **`adaptive_omt_1d_report.md`**: A summary Markdown report detailing the exact mathematical model used at each step, OMT statistics, and reasons for adaptation.
