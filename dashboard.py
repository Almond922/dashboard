
# --- UPGRADED INTERACTIVE SCALING LAWS DASHBOARD ---
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import glob
import os
import numpy as np



st.set_page_config(page_title="LLM Scaling Laws Dashboard", layout="wide", initial_sidebar_state="expanded")


# --- Helper: List CSVs in data/ ---
def list_csvs():
    return glob.glob(os.path.join("data", "*.csv"))

# --- Load all model data ---
def load_all_data():
    dfs = {}
    for f in list_csvs():
        try:
            df = pd.read_csv(f)
            dfs[os.path.splitext(os.path.basename(f))[0]] = df
        except Exception as e:
            pass
    return dfs


model_data = load_all_data()
model_names = list(model_data.keys())

# --- Allow user to assign model size for each CSV ---
model_sizes = {}
if model_names:
    st.sidebar.subheader("Assign Model Size (B)")
    for m in model_names:
        default_size = 7 if '7b' in m.lower() else 5 if '5b' in m.lower() else 1
        size = st.sidebar.number_input(f"{m} size (B)", min_value=0.1, max_value=100.0, value=float(default_size), step=0.1)
        model_sizes[m] = size

# --- Sidebar Navigation with Icons ---



# --- Game-like Scoreboard Sidebar ---
st.sidebar.title("🎮 LLM Energy Game Dashboard")
st.sidebar.markdown("---")
score = st.sidebar.number_input("🏆 Efficiency Score", min_value=0, value=0, step=1, key="score")
level = st.sidebar.slider("Level", 1, 10, 1, key="level")
st.sidebar.progress(level / 10)
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Go to",
    [
        "🏁 Play Simulation",
        "📊 Model Comparison",
        "📈 Scaling Graphs",
        "🔮 Prediction Calculator",
        "⚡ Real-Time Monitoring",
        "💡 Energy Efficiency"
    ]
)




# --- Play Simulation (Game-like Main Page) ---
if page.startswith("🏁"):
    st.title("🏁 LLM Energy Efficiency Simulator")
    st.markdown("Welcome to the LLM Energy Game! Adjust the sliders and try to maximize your efficiency score.")
    st.markdown("---")
    # Interactive widgets
    col1, col2 = st.columns(2)
    with col1:
        model_size = st.slider("Model Size (B)", 1, 70, 7)
        prompts = st.number_input("Number of Prompts", min_value=1, value=10)
        batch = st.number_input("Batch Size", min_value=1, value=1)
    with col2:
        power = st.slider("Power Draw (W)", 10, 100, 32)
        runtime = st.slider("Runtime (s)", 1, 600, 60)
    # Game logic (simple example)
    total_energy = power * runtime
    efficiency = int(10000 / (model_size * power * batch))
    # Animated metric cards
    st.metric("Total Energy (J)", f"{total_energy}")
    st.metric("Efficiency Score", f"{efficiency}")
    # Achievement banner
    if efficiency > 100:
        st.success(f"🎉 Achievement Unlocked: Efficient Operator! Score: {efficiency}")
        st.balloons()
    elif efficiency < 20:
        st.error(f"⚠️ Inefficient! Try lowering model size, power, or batch size.")
    # Progress bar for efficiency
    st.progress(min(efficiency, 100) / 100)
    # Update sidebar score
    st.sidebar.write(f"Current Score: {efficiency}")
    st.sidebar.write(f"Total Energy: {total_energy} J")
    st.sidebar.write(f"Prompts: {prompts}")
    st.sidebar.write(f"Batch Size: {batch}")
    st.sidebar.write(f"Model Size: {model_size}B")
    st.sidebar.write(f"Power: {power}W")
    st.sidebar.write(f"Runtime: {runtime}s")
    st.sidebar.write(f"Level: {level}")
    st.sidebar.write("---")
    st.info("Tip: Try to maximize your score by tuning the sliders!")

# --- 1. Model Comparison Panel ---
elif page.startswith("📊"):
    st.title("Model Comparison Panel")
    if not model_names:
        st.warning("No CSV files found in data/. Please add your datasets.")
    else:
        selected_models = st.multiselect("Select models to compare", model_names, default=model_names[:2])
        metric_options = [
            "CPU (%)", "GPU (%)", "Total Power (W)", "Energy (Wh)", "Time (s)"
        ]
        selected_metrics = st.multiselect("Metrics to show", metric_options, default=["Total Power (W)", "Energy (Wh)", "Time (s)"])
        # Stat cards
        cols = st.columns(len(selected_models))
        for i, m in enumerate(selected_models):
            df = model_data[m]
            try:
                n_runs = len(df)
                avg_power = df["Total Power (W)"].mean() if "Total Power (W)" in df else np.nan
                avg_runtime = df["Time (s)"].mean() if "Time (s)" in df else np.nan
                # Compute total energy in Wh: sum(Power*Time)/3600
                if "Total Power (W)" in df and "Time (s)" in df:
                    energy_wh = (df["Total Power (W)"] * df["Time (s)"]).sum() / 3600
                else:
                    energy_wh = np.nan
                cols[i].metric(f"{m}", f"{n_runs} runs")
                cols[i].metric("Avg Power (W)", f"{avg_power:.2f}" if not np.isnan(avg_power) else "-")
                cols[i].metric("Total Energy (Wh)", f"{energy_wh:.2f}" if not np.isnan(energy_wh) else "-")
                cols[i].metric("Avg Runtime (s)", f"{avg_runtime:.2f}" if not np.isnan(avg_runtime) else "-")
            except Exception as e:
                cols[i].warning(f"Data error for {m}")
        # Side-by-side comparison table
        st.subheader("Side-by-side Metrics Table")
        comp_df = pd.DataFrame()
        for m in selected_models:
            df = model_data[m]
            row = {}
            for metric in selected_metrics:
                if metric == "Energy (Wh)":
                    if "Total Power (W)" in df and "Time (s)" in df:
                        val = (df["Total Power (W)"] * df["Time (s)"]).sum() / 3600
                    else:
                        val = np.nan
                else:
                    val = df[metric].mean() if metric in df else np.nan
                row[metric] = val
            row["Model"] = m
            comp_df = pd.concat([comp_df, pd.DataFrame([row])], ignore_index=True)
        comp_df = comp_df.set_index("Model")
        st.dataframe(comp_df)


# --- 2. Interactive Scaling Graphs ---
elif page.startswith("📈"):
    st.title("Interactive Scaling Graphs")
    if not model_names:
        st.warning("No CSV files found in data/. Please add your datasets.")
    else:
        metric = st.selectbox("Metric to plot", ["CPU (%)", "GPU (%)", "Total Power (W)", "Time (s)"])
        x_axis = st.selectbox("X-axis", ["Time (s)", "Run #"])
        # Gather data for all models
        plot_df = pd.DataFrame()
        for m in model_names:
            df = model_data[m]
            if metric in df.columns:
                # Use assigned model size for each row
                size = model_sizes.get(m, np.nan)
                temp = pd.DataFrame({"Model": m, x_axis: df[x_axis] if x_axis in df.columns else np.arange(len(df)), metric: df[metric], "Model Size (B)": size})
                plot_df = pd.concat([plot_df, temp], ignore_index=True)
        # Plot
        fig = px.scatter(plot_df, x=x_axis, y=metric, color="Model", trendline="ols",
                         title=f"{metric} vs {x_axis}", hover_data=["Model", "Model Size (B)"])
        st.plotly_chart(fig, use_container_width=True)
        # Show R² for each model
        st.subheader("R² Scores (Trendline Fit)")
        for m in model_names:
            df = model_data[m]
            if metric in df.columns and x_axis in df.columns:
                try:
                    from sklearn.linear_model import LinearRegression
                    x = df[[x_axis]].values
                    y = df[metric].values
                    reg = LinearRegression().fit(x, y)
                    r2 = reg.score(x, y)
                    st.info(f"{m}: R² = {r2:.3f}")
                except Exception:
                    pass

# --- 3. Prediction Calculator ---
elif page.startswith("🔮"):
    st.title("Prediction Calculator")
    st.markdown("Input a model size to predict resource usage and efficiency metrics.")
    if not model_names:
        st.warning("No CSV files found in data/. Please add your datasets.")
    else:
        metric = st.selectbox("Metric to predict", ["CPU (%)", "GPU (%)", "Total Power (W)", "Time (s)"])
        size = st.number_input("Model size (billions of parameters)", min_value=0.1, max_value=100.0, value=1.0, step=0.1)
        # Fit power law: y = a * x^b
        all_x = []
        all_y = []
        for m in model_names:
            df = model_data[m]
            assigned_size = model_sizes.get(m, None)
            if assigned_size is not None and metric in df.columns:
                all_x.append(assigned_size)
                all_y.append(df[metric].mean())
        if all_x and all_y and len(all_x) > 1:
            try:
                from scipy.optimize import curve_fit
                def power_law(x, a, b):
                    return a * np.power(x, b)
                popt, pcov = curve_fit(power_law, all_x, all_y, maxfev=10000)
                pred = power_law(size, *popt)
                st.success(f"Predicted {metric} for {size}B params: {pred:.2f}")
                # Confidence interval
                perr = np.sqrt(np.diag(pcov))
                st.caption(f"Fit: y = {popt[0]:.2e} * x^{popt[1]:.2f} ± {perr[1]:.2f}")
            except Exception as e:
                st.error("Prediction failed. Check data format.")
        else:
            st.info("Not enough data for prediction.")

# --- 4. Real-Time Monitoring (Stub) ---
elif page.startswith("⚡"):
    st.title("Real-Time Monitoring")
    st.info("Live integration with model_viewer.py coming soon.\n(Currently shows simulated data.)")
    # Simulated live stats
    import random
    st.metric("Currently Running Model", random.choice(model_names) if model_names else "None")
    st.metric("CPU Usage (%)", f"{random.uniform(10, 90):.1f}")
    st.metric("GPU Usage (%)", f"{random.uniform(10, 99):.1f}")
    st.metric("RAM Usage (GB)", f"{random.uniform(2, 32):.1f}")
    st.metric("Energy Consumed (Wh)", f"{random.uniform(0.1, 10):.2f}")
    # Simulated live chart
    t = np.arange(0, 60, 1)
    cpu = np.random.uniform(10, 90, size=60)
    gpu = np.random.uniform(10, 99, size=60)
    ram = np.random.uniform(2, 32, size=60)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=cpu, mode='lines', name='CPU (%)'))
    fig.add_trace(go.Scatter(x=t, y=gpu, mode='lines', name='GPU (%)'))
    fig.add_trace(go.Scatter(x=t, y=ram, mode='lines', name='RAM (GB)'))
    fig.update_layout(title="Live Resource Usage (Simulated)", xaxis_title="Time (s)")
    st.plotly_chart(fig, use_container_width=True)

# --- 5. Energy Efficiency Score ---
elif page.startswith("💡"):
    st.title("Energy Efficiency Score & Ranking")
    if not model_names:
        st.warning("No CSV files found in data/. Please add your datasets.")
    else:
        eff_df = pd.DataFrame()
        for m in model_names:
            df = model_data[m]
            # Compute total energy in Wh: sum(Power*Time)/3600
            if "Total Power (W)" in df and "Time (s)" in df:
                total_energy = (df["Total Power (W)"] * df["Time (s)"]).sum() / 3600
            else:
                total_energy = np.nan
            params = model_sizes.get(m, np.nan)
            eff = total_energy / params if params else np.nan
            eff_df = pd.concat([eff_df, pd.DataFrame({"Model": [m], "Energy/Param (Wh)": [eff], "Total Energy (Wh)": [total_energy], "Model Size (B)": [params]})], ignore_index=True)
        if not eff_df.empty:
            eff_df = eff_df.sort_values("Energy/Param (Wh)")
            st.dataframe(eff_df.set_index("Model"))
            st.subheader("Carbon Footprint & Cost Calculator")
            co2_per_wh = 0.000475  # tCO2/kWh (example)
            cost_per_kwh = 0.12    # $/kWh (example)
            total_energy = eff_df["Total Energy (Wh)"].sum() if not eff_df.empty else 0
            co2 = total_energy * co2_per_wh / 1000
            cost = total_energy / 1000 * cost_per_kwh
            st.metric("Estimated CO₂ (tons)", f"{co2:.4f}")
            st.metric("Estimated Cost ($)", f"{cost:.2f}")

st.sidebar.markdown("---")
st.sidebar.write("CSV files detected:")
for f in list_csvs():
    st.sidebar.write(f"- {os.path.basename(f)}")
st.sidebar.markdown("---")
st.sidebar.info("Developed for Energy Scaling in LLMs (5th_sem_el)")
