# 5th_sem_el Dashboard

This repository contains an academic-style dashboard for analyzing energy scaling in LLMs during inference. Built with Streamlit, it allows interactive exploration of model, GPU, and scaling law data.

## Structure
- `dashboard.py`: Main dashboard app
- `data/`: Place your CSV datasets here (e.g., gemma.csv, phi.csv, qwen.csv, tinyllama.csv)
- `plots/`: Output plots and figures
- `utils/`: Utility scripts (metrics, scaling law calculations)

## Quick Start
1. Install dependencies:
   ```bash
   pip install streamlit pandas plotly numpy
   ```
2. Run the dashboard:
   ```bash
   streamlit run dashboard.py
   ```

## Dashboard Sections
- Overview & Objectives
- Model & Experiment Setup
- Measurement & Data Collection
- Analysis & Scaling Laws
- Architecture Comparison
- Final Insights

---
