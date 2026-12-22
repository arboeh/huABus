# huABus - Huawei Solar Modbus via MQTT + Auto-Discovery

Reads data from your Huawei inverter via Modbus TCP and publishes it via MQTT with automatic Home Assistant discovery.

> **⚠️ CRITICAL: Only ONE Modbus Connection Allowed!**
>
> Huawei inverters have a **hardware limitation**: They allow **only ONE active Modbus TCP connection** at a time.
>
> ### Before Installation - CHECK:
>
> 1. **Remove competing connections:**
>    - Settings → Devices & Services → Remove ALL Huawei integrations
>    - Disable monitoring software and mobile apps with Modbus access
> 2. **FusionSolar Cloud:**
>    - Works parallel to Modbus but may show "Abnormal Communication" → **ignore it!**
> 3. **Symptom of multiple connections:**
>    ```
>    ERROR - Timeout while waiting for connection
>    ERROR - No response received after 3 retries
>    ```
>
> **Rule:** Only ONE Modbus connection = stable system ✅

## 🚀 Quick Start

### 1. Installation

1. Settings → Addons → Addon Store⋮ (top right) → Repositories
2. Add: `https://github.com/arboeh/huABus`
3. Install "huABus | Huawei Solar Modbus to MQTT"

### 2. Minimal Configuration

```yaml
modbus_host: "192.168.1.100" # Your inverter IP
modbus_auto_detect_slave_id: true # Auto-detect (default)
log_level: "INFO"
```

**Optional:** Set manual Slave ID if auto-detection fails:

```yaml
modbus_auto_detect_slave_id: false
slave_id: 1 # Try 0, 1, 2, or 100
```

### 3. Verification

**Success indicators in logs:**

```
INFO - Inverter: 192.168.1.100:502 (Slave ID: auto-detect)
INFO - Trying Slave ID 0... ⏸️
INFO - Trying Slave ID 1... ✅
INFO - Connected (Slave ID: 1)
INFO - Registers: 58 essential
INFO - 📊 Published - PV: 4500W | AC Out: 4200W | ...
```

**Enable sensors:**

- Settings → Devices & Services → MQTT → "Huawei Solar Inverter"

### 4. Common First-Time Issues

| Symptom              | Quick Fix                             |
| -------------------- | ------------------------------------- |
| All Slave IDs fail   | Check inverter IP, enable Modbus TCP  |
| `Connection refused` | Verify Modbus TCP enabled in inverter |
| No sensors appear    | Wait 30s, refresh MQTT integration    |

## Features

- **Automatic Slave ID Detection:** Tries common values (0, 1, 2, 100) automatically
- **Auto MQTT Configuration:** Uses Home Assistant MQTT Service credentials automatically
- **Fast Modbus TCP connection** (58 essential registers, 2-5s cycle time)
- **total_increasing Filter:** Prevents false counter resets
  - Filters negative values and counter decreases
  - No warmup phase - immediate protection
  - Automatic reset on connection errors
- **Error Tracking:** Intelligent error aggregation with downtime tracking
- **Derived values:** PV power per string, house consumption, autarky and self-consumption ratio, battery charge/discharge split (computed from existing registers, no extra Modbus reads)
- **Bridge diagnostics:** error count, cycle duration, uptime and batch mode as diagnostic entities
- **Comprehensive Monitoring:**
  - PV power (PV1-4 with voltage/current)
  - Grid power (Import/Export, 3-phase)
  - Battery (SOC, power, daily/total energy)
  - Smart Meter (3-phase, if available)
  - Inverter status and efficiency
- **Configurable logging** with TRACE, DEBUG, INFO, WARNING, ERROR levels
- **Performance monitoring** with automatic warnings

## Configuration Options

### Modbus Settings

- **modbus_host** (required): IP address of inverter (e.g., `192.168.1.100`)
- **modbus_port** (default: `502`): Modbus TCP port
- **modbus_auto_detect_slave_id** (default: `true`): Auto-detect Slave ID
- **slave_id** (default: `1`, range: 0-247): Manual Slave ID (only used when auto-detect disabled)

### MQTT Settings

- **mqtt_host** (default: `core-mosquitto`): Broker hostname (leave empty for auto-config)
- **mqtt_port** (default: `1883`): Broker port
- **mqtt_user** (optional): Username (leave empty to use HA MQTT Service)
- **mqtt_password** (optional): Password (leave empty to use HA MQTT Service)
- **mqtt_topic** (default: `huawei-solar`): Base topic for data

**💡 Pro Tip:** Leave MQTT credentials empty - automatically uses Home Assistant MQTT Service!

### Advanced Settings

- **log_level** (default: `INFO`):
  - `TRACE`: Ultra-detailed with Modbus byte arrays
  - `DEBUG`: Detailed performance metrics, Slave ID detection attempts
  - `INFO`: Important events, filter summaries every 20 cycles (recommended)
  - `WARNING/ERROR`: Problems only
- **status_timeout** (default: `180s`, range: 30-600): Offline timeout
- **poll_interval** (default: `30s`, range: 10-300): Modbus query interval  
  Recommended: **30-60s** for optimal stability

## MQTT Topics

- **Sensor Data:** `huawei-solar` (JSON with all sensor data + timestamp)
- **Status:** `huawei-solar/status` (online/offline for availability)

## Home Assistant Entities

Find entities at: **Settings → Devices & Services → MQTT → "Huawei Solar Inverter"**

### Main Entities (enabled by default)

**Power:**

- `sensor.solar_power`, `sensor.input_power`, `sensor.grid_power`, `sensor.battery_power`, `sensor.pv1_power`

**Derived (computed by the bridge, no extra Modbus reads):**

- `sensor.house_power` (AC output minus grid power), `sensor.autarky`, `sensor.self_consumption` (%)
- `sensor.battery_charge_power`, `sensor.battery_discharge_power` (battery power split, both positive)
- PV power per string: `sensor.pv1_power` (PV2–4 disabled by default)

**Sign convention:** `grid_power` > 0 = feed-in, < 0 = grid import. `battery_power` > 0 = charging, < 0 = discharging.

**Limits:**

- House power and ratios describe this inverter and its meter only. A second inverter, a wallbox or another producer behind the same meter is not included.
- If the meter value is missing or `meter_status` reports offline (0), house power and ratios are not published and show "unknown".
- For the Energy dashboard use the kWh counters (`sensor.battery_total_charge` etc.). The split power sensors do not replace them.

**Energy (filter-protected):**

- `sensor.solar_daily_yield`, `sensor.solar_total_yield`\*
- `sensor.grid_energy_exported`_, `sensor.grid_energy_imported`_
- `sensor.battery_charge_today`, `sensor.battery_discharge_today`
- `sensor.battery_total_charge`_, `sensor.battery_total_discharge`_

\*Filter-protected sensors use last valid value on Modbus errors instead of 0

**Battery:**

- `sensor.battery_soc`, `sensor.battery_bus_voltage`, `sensor.battery_bus_current`

**Grid:**

- `sensor.grid_voltage_phase_a/b/c`, `sensor.grid_line_voltage_ab/bc/ca`
- `sensor.grid_frequency`, `sensor.grid_current_phase_a/b/c`

**Inverter:**

- `sensor.inverter_temperature`, `sensor.inverter_efficiency`
- `sensor.model_name`, `sensor.serial_number`

**Status:**

- `binary_sensor.huawei_solar_status` (online/offline)
- `sensor.inverter_status`, `sensor.battery_status`

### Bridge Diagnostic Entities (enabled by default)

- `sensor.bridge_errors`: cycle-level errors (Modbus and MQTT) since add-on start. Not reset on recovery; a restart resets it.
- `sensor.bridge_cycle_duration`: seconds for Modbus read, transform and filter of the last cycle, without MQTT publish
- `sensor.bridge_uptime`: seconds since add-on start
- `sensor.bridge_batch_mode`: `batch`, `fallback` or `sequential` (read mode)

These values are published only after a successful cycle. During an outage the entities show "unavailable" until the first successful cycle after recovery.

### Diagnostic Entities (disabled by default)

Enable manually: PV2/3/4 details, phase currents, detailed powers

## Performance & Monitoring

**Cycle performance:**

```
INFO - Essential read: 2.1s (58/58)
INFO - 📊 Published - PV: 4500W | AC Out: 4200W | Grid: -200W | Battery: 800W
DEBUG - Cycle: 2.3s (Modbus: 2.1s, Transform: 0.005s, MQTT: 0.194s)
```

**Automatic Slave ID detection:**

```
INFO - Inverter: 192.168.1.100:502 (Slave ID: auto-detect)
INFO - Trying Slave ID 0... ⏸️
INFO - Trying Slave ID 1... ✅
INFO - Connected (Slave ID: 1)
```

**Filter activity (when values filtered):**

```
INFO - 📊 Published - PV: 788W | ... | Battery: 569W 🔍[2 filtered]
DEBUG - 🔍 Filter details: {'energy_yield_accumulated': 1, 'battery_charge_total': 1}
```

**Filter summary (every 20 cycles):**

```
INFO - 🔍 Filter summary (last 20 cycles): 0 values filtered - all data valid ✓
```

**Automatic warnings:**

```
WARNING - Cycle 52.1s > 80% poll_interval (30s)
```

**Error recovery:**

```
INFO - Connection restored after 47s (3 failed attempts, 2 error types)
```

### Recommended Settings

| Scenario     | Poll Interval | Status Timeout |
| ------------ | ------------- | -------------- |
| Standard     | 30s           | 180s           |
| Fast         | 20s           | 120s           |
| Slow Network | 60s           | 300s           |
| Debugging    | 10s           | 60s            |

## Troubleshooting

### All Slave IDs Fail

**Symptom:** `ERROR - All Slave IDs failed`

**Solutions:**

1. Check inverter IP: `ping <inverter_ip>`
2. Enable Modbus TCP in inverter web interface
3. Check firewall rules
4. Enable `log_level: DEBUG` to see each attempt

### Connection Timeout

**Symptom:** `ERROR - Timeout while waiting for connection`

**Solutions:**

1. Auto-detect disabled? Try manual Slave IDs: `0`, `1`, `2`, `100`
2. Increase `poll_interval` from `30` to `60`
3. Check network latency

### Connection Refused

**Symptom:** `ERROR - [Errno 111] Connection refused`

**Solutions:**

- Verify IP address and port
- Enable Modbus TCP in inverter web interface
- Check firewall rules

### Broker or Inverter Not Reachable

huABus keeps running while the MQTT broker or the inverter is unavailable:

- **At start:** Broker and inverter connections are retried with increasing wait (5 s, doubling, max 60 s). Example log: `⏳ MQTT broker core-mosquitto:1883 not available (attempt 3), retrying in 20s`
- **During operation:** A failed MQTT publish skips the cycle. paho reconnects to the broker in the background. No restart needed.
- **Status:** `online` is only sent after a confirmed publish.
- **Configuration errors** (e.g. missing MQTT host, invalid port) still stop the add-on immediately.

### MQTT Connection Error

**Symptom:** `ERROR - MQTT publish failed`

**Solutions:**

- Check MQTT Broker (Settings → Addons → Mosquitto)
- Set `mqtt_host: core-mosquitto`
- Leave credentials empty for auto-config

### Performance Issues

**Symptom:** `WARNING - Cycle 52.1s > 80% poll_interval` or very slow cycle times (>30s for 64 registers)

**Root Cause:** Registers are read sequentially. High network latency or slow inverter responses are multiplied 66× (one per register).

**Quick Diagnosis:**

1. Enable detailed timing logs:

   ```yaml
   log_level: DEBUG
   poll_interval: 120 # Temporarily increase during diagnosis
   ```

2. Check logs for timing statistics:

   ```
   📊 Register timing stats: avg=1.327s, min=0.234s, max=2.156s, median=1.312s
   🐌 Slowest registers:
      • grid_voltage: 2.156s
      • input_power: 1.891s
   ```

3. Test network latency:

   ```bash
   ping <inverter_ip> -n 100
   ```

   - Expected: <10ms average, 0% packet loss
   - Problem: >50ms average, >0% packet loss

**Solutions:**

- **Smart Batching (v1.10.0+):** Automatically enabled (default: `enable_batching: true`)
  - Intelligently groups registers by Modbus address proximity
  - Reduces 66 individual reads to typically 3-5 batch requests
  - Typical reduction: 17.4s → 3.9-6.7s per cycle (77% improvement)
  - Falls back to sequential reads on batch failures
  - Configurable: `batch_max_gap: 100` (max address gap per batch)
- **Short-term:** Increase `poll_interval` to 120-180s
- **Network:** Use LAN instead of WiFi if possible (reduces latency 30-50%)
- **Hardware:** Check CPU load on HA host during cycles
- **Firmware:** Test SDongle firmware updates (some versions are faster, some slower - measure before/after!)

**Expected Performance:**

- Fast setup: 2-5s for 64 registers (~30-75ms per register)
- Slow setup: 30-90s for 64 registers (~500-1400ms per register)

If you consistently see >1s per register, this indicates network or hardware issues rather than add-on limitations.

### Filter Activity

**Occasional filtering (1-2/hour):** Normal - protects energy statistics
**Frequent filtering (every cycle):** Connection issues - enable DEBUG mode

**Understanding filter summaries:**

- `0 values filtered - all data valid ✓` → Perfect!
- `3 values filtered | Details: {...}` → Acceptable (occasional read errors)

## Tips & Best Practices

### Initial Setup

1. Use default auto-detect Slave ID
2. Leave MQTT credentials empty for auto-config
3. Use `log_level: INFO`
4. Verify "Connected" in logs
5. Wait for first data points
6. Enable desired entities in MQTT integration

### Troubleshooting

- Enable `log_level: DEBUG` for detailed diagnostics
- Check `binary_sensor.huawei_solar_status` for connection status
- Monitor filter summaries for data quality
- Watch Slave ID detection attempts in DEBUG logs

## License

huABus is licensed under AGPL-3.0-only, see [LICENSE](https://github.com/arboeh/huABus/blob/main/LICENSE). Versions up to and including 1.13.0 were MIT. Copyright and third-party notices: [NOTICE](https://github.com/arboeh/huABus/blob/main/NOTICE).

## Support

- **GitHub:** [arboeh/huABus](https://github.com/arboeh/huABus)
- **Issues:** [GitHub Issue Templates](https://github.com/arboeh/huABus/issues/new/choose)
- **Based on:** [mjaschen/huawei-solar-modbus-to-mqtt](https://github.com/mjaschen/huawei-solar-modbus-to-mqtt)
