# Automated Hydraulic Valve Characterization & DAQ Bench

An end-to-end experimental instrumentation and data acquisition (DAQ) pipeline combining **Arduino (ATmega328P)** embedded firmware with **Python** telemetry logging and interactive visualization. The system automates opening and closing sweeps of a servo-actuated control valve to identify its **installed flow curve**, **inherent flow coefficient ($K_v$)**, and **mechanical hysteresis loop**.

---

## Engineering & Fluid Mechanics Overview

### 1. Synchronized Hardware-in-the-Loop Sweep (`firmware/valve_characterization.ino`)
* **Serial Handshake Trigger (`'S'`):** Prevents partial or transient data logging by holding the actuator closed until the host Python script initiates the run.
* **Bidirectional Hysteresis Cycle:** Steps the servo actuator from $0^\circ \rightarrow 100^\circ$ (opening) and back from $100^\circ \rightarrow 0^\circ$ (closing) in $2^\circ$ increments, capturing **10 steady-state samples** every $100\text{ ms}$ per angular position.
* **Atomic Pulse Counting:** Uses `INT0` falling-edge hardware interrupts with `< 1 µs` `noInterrupts()`/`interrupts()` critical sections to measure turbine flowmeter frequency without dropping pulses during ADC conversions or UART transmissions.
* **Transducer Signal Conditioning:** Converts 10-bit ADC readings from upstream and differential pressure sensors into physical units ($\text{kPa}$) via their linear transfer function:
  $$P = \frac{\frac{V_{\text{out}}}{V_s} - 0.04}{0.018}\quad [\text{kPa}]$$

### 2. Inherent Characteristic ($K_v$) & Hysteresis Quantification
To decouple the valve's intrinsic geometry from line pressure fluctuations on the test bench, the Python pipeline computes the standard metric flow coefficient $K_v$:

$$K_v = \frac{Q}{\sqrt{\Delta P}}$$

where $Q$ is the volumetric flow rate in $\text{m}^3/\text{h}$ ($Q_{\text{L/min}} \times 0.06$) and $\Delta P$ is the pressure drop across the valve in $\text{bar}$ ($\Delta P_{\text{kPa}} / 100$). Splitting the dataset at the peak opening angle isolates mechanical backlash and stem friction as a shaded **hysteresis loop area**.

---

## Hardware Pinout (ATmega328P)

| Component | Arduino Pin | Peripheral / Mode | Notes |
| :--- | :---: | :---: | :--- |
| **Hall-Effect Flow Sensor** | `D2` | `INPUT_PULLUP` (`INT0`) | Falling-edge pulse counter ($Q = \frac{f + 4}{360}\text{ L/min}$) |
| **Valve Servo Actuator** | `D9` | `PWM` (`Servo.h`) | Angular sweep $0^\circ \leftrightarrow 100^\circ$ ($2^\circ$ steps) |
| **Upstream Pressure Sensor** | `A1` | `ADC1` (10-bit) | Ratiometric analog output ($V_s = 5.0\text{ V}$) |
| **Differential Pressure Sensor ($\Delta P$)** | `A3` | `ADC3` (10-bit) | Ratiometric analog output ($V_s = 5.0\text{ V}$) |
| **Host Telemetry Interface** | `D0 / D1` | `UART` (`9600 bps`) | CSV stream triggered by `'S'` |

---

## Quick Start & Usage

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Flash the firmware** (`firmware/valve_characterization.ino`) onto the Arduino Uno/Nano.

3. **Run the Serial DAQ Logger** (update `SERIAL_PORT` in `daq/serial_logger.py` if needed):
   ```bash
   python daq/serial_logger.py
   ```
   Press `Enter` when prompted to send `'S'` and record the timestamped `.csv` dataset.

4. **Visualize Results:**
   * **Interactive Hysteresis Dashboard (Streamlit + Plotly):**
     ```bash
     streamlit run dashboard/app.py
     ```
   * **Static 4-Panel Engineering Report (Matplotlib):**
     ```bash
     python analysis/static_plots.py path/to/valve_data.csv
     ```

---

## Experimental Results

### Static Characterization (Unidirectional Sweep)
The sample dataset included in [`data/valve_characterization_data.csv`](data/valve_characterization_data.csv) contains a **unidirectional return (closing) sweep** ($108^\circ \rightarrow 0^\circ$) recorded on the hydraulic test bench. Because this specific file covers only a single sweep direction, it is intended to reproduce the static characterization curves via `analysis/static_plots.py` and does not include a full bidirectional hysteresis loop.

<p align="center">
  <img src="assets/static_characterization.png" alt="Static Valve Characterization Curves" width="750"/>
  <br>
  <em>Static characterization generated from the included unidirectional closing sweep (0°–108°): installed flow rate, inherent flow coefficient (Kv), upstream line pressure, and differential pressure.</em>
</p>

### Bidirectional Hysteresis Analysis
From a separate full-cycle bidirectional sweep (forward closing vs. return opening), the dashboard isolates the mechanical backlash and stem dead-band of the proportional valve across both volumetric flow rate ($Q_1$) and line pressure ($P_1$):

<p align="center">
  <img src="assets/hysteresis_loop.png" alt="Proportional Valve Hysteresis Analysis" width="750"/>
  <br>
  <em>Bidirectional sweep illustrating mechanical hysteresis between forward (closing) and return (opening) regimes in flow rate (Q1) and line pressure (P1).</em>
</p>

## Context & Acknowledgments

Developed during undergraduate research activities at **GIMSCOP** (Group of Modeling, Simulation, Control and Optimization of Processes) at the **Federal University of Rio Grande do Sul (UFRGS)**.
