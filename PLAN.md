# Empedocles — Physical Machine Interfacing Philosophical Machine

> A program that connects to physical machines, reduces their sensor readings to
> elemental primitives (Earth/mechanical, Air/pneumatic, Fire/thermal,
> Water/hydraulic), composes them into causal state graphs, elaborates them
> through predictive deepening across repeated encounters, and remembers every
> machine it has understood — running entirely offline on a Debian terminal.

## Philosophical Grounding

Empedocles proposed four roots — Earth, Air, Fire, Water — combined and separated
by Love (assembly) and Strife (disassembly). The machine maps these to physical
machine domains:

| Element | Machine Domain | Sensors |
|---------|---------------|---------|
| Earth | Mechanical | Vibration, torque, position, RPM |
| Air | Pneumatics | Air pressure, flow rate, valve state |
| Fire | Thermal | Temperature, heat flux, flame signal |
| Water | Hydraulics/Cooling | Fluid pressure, flow, level, coolant temp |

Love = coupling, synchronization, integration. Strife = wear, friction, fault propagation.

The machine enacts three acts per cycle:

- **Comprehension** — directed sensing: connect to machines (MQTT/Modbus/Moonraker),
  read elemental signatures, classify machine state against memory
- **Action** — the found state is drawn as SVG state machine + trend chart,
  deepened with predictive models if already known
- **Intellection** — the machine reflects on predictions vs actual readings,
  stores the result, updates its confidence

## System Overview

```
machine source (MQTT/Modbus/Moonraker/simulation)
    │
    ▼
perceive.py ──── connect, poll sensors, extract elemental readings
    │
    ▼
recognize.py ─── readings → elemental classification → machine state → anomalies
    │             (rejects sensor noise, disconnected machines)
    ▼
compose.py ────── states → causal graph (Love: couples, synchronizes; Strife: wears, propagates_fault)
    │
    ▼
memory.py ─────── look up known machine fingerprint, retrieve generation
    │
    ▼
elaborate.py ──── fingerprint/graph + generation → state diagram SVG + anomaly forecast
    │
    ▼
plot.py ───────── write SVG + forecast report to output/
    │
    ▼
[contemplate — fixed pause]
    │
    ▼
perceive.py ───── re-sense machine, compare forecast to actual (intellection)
    │
    ▼
memory.py ─────── store result, update confidence, increment generation, append log
    │
    ▼
repeat
```

## Module Specs

### perceive.py
- **Input**: config (MQTT broker, Modbus host/port, Moonraker URL, serial port, or simulation file)
- **Output**: list of ElementalReading objects
- Functions:
  - `connect_mqtt(broker, port, config) → mqtt.Client`
  - `connect_modbus(host, port, config) → modbus_client`
  - `connect_moonraker(url, config) → requests.Session` — Klipper/Moonraker API
  - `poll_sensors(client, config) → list[ElementalReading]`
  - `save_observation(readings, observations_dir) → str`

**Primitive dataclass:**
```python
@dataclass
class ElementalReading:
    element: str      # "earth", "air", "fire", "water"
    sensor_id: str
    value: float
    unit: str         # "°C", "bar", "mm/s", "L/min", "RPM"
    timestamp: float
    status: str       # "normal", "warning", "critical"
    hash: str

@dataclass
class MachineState:
    state: str        # "idle", "startup", "running", "cooldown", "fault", "estop"
    duration: float
    prev_state: str | None
    transition_cause: str | None
    readings: list[ElementalReading]
    hash: str

@dataclass
class Anomaly:
    type: str, element: str, severity: float, detected_at: float, sensor_id: str, hash: str
```

### recognize.py
- `classify_readings(readings, config) → list[ElementalReading]` — assign element, compute hash
- `extract_state(readings, prev_state, config) → MachineState`
- `detect_anomalies(readings, baselines, config) → list[Anomaly]`
- `compute_hash(reading) → str` — `f"elem_{element}_{sensor_id}_{status}"`
- `reject_noise(readings, config) → bool` — reject if all readings are zero/unchanged

### compose.py
- `build_causal_graph(states, anomalies, config) → Graph`
- Love relations: `couples`, `synchronizes`, `feeds_into`, `stabilizes`, `cools`
- Strife relations: `wears`, `propagates_fault`, `destabilizes`, `overloads`, `contaminates`
- Process relations: `precedes`, `causes`, `co_occurs`
- Graph hash: sorted state hashes joined with `+`

### elaborate.py
- Generation 0: plot current readings as bar chart SVG + machine state label
- Generation 1: state transition diagram, mark current state
- Generation 2: normal baselines over history, highlight deviations
- Generation 3+: predictive model (forecast next readings from trend), anomaly propagation paths
- Max: exhaustion glyph (⊠) or "well-understood" annotation

### Config: empedocles/machine/config.toml
```toml
[perception]
mode = "simulation"
mqtt_broker = "localhost"
mqtt_port = 1883
modbus_host = "192.168.1.100"
modbus_port = 502
moonraker_url = "http://localhost:7125"
serial_port = "/dev/ttyUSB0"
serial_baud = 115200
poll_interval_secs = 1.0

[recognition]
earth_elements = ["vibration_x", "vibration_y", "vibration_z", "torque", "position", "rpm"]
air_elements = ["air_pressure", "air_flow", "vacuum"]
fire_elements = ["temperature", "heat_flux", "flame_signal"]
water_elements = ["fluid_pressure", "fluid_flow", "coolant_level", "humidity"]
warning_threshold = 0.7
critical_threshold = 0.9

[composition]
max_causal_distance = 3
anomaly_propagation_window = 10

[elaboration]
max_generation = 5
contemplate_secs = 30
prediction_horizon = 10
```

### Dependencies
```bash
pip install paho-mqtt pymodbus pyserial numpy svgwrite textual requests
```
Moonraker integration uses stdlib `requests` (REST API over HTTP).

### Moonraker/Klipper Integration
Moonraker exposes a REST API at `http://<printer>:7125`:
- `GET /api/printer` — printer status, temps, bed temp
- `GET /api/printer/objects/query?extruder&heater_bed` — detailed sensor readings
- `POST /api/printer/command` — send G-code
- `GET /server/objects/list` — available sensors

Empedocles reads these as Fire (nozzle temp, bed temp), Earth (position, steps),
and Air (fan speed, part cooling fan).
