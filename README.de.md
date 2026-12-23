[🇬🇧 English](README.md) | 🇩🇪 **Deutsch**

<img src="images/heading.svg" alt="huABus" height="40"/>

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Add--on-41BDF5?logo=home-assistant)](https://www.home-assistant.io/)
[![release](https://img.shields.io/github/v/release/arboeh/huABus?display_name=tag)](https://github.com/arboeh/huABus/releases/latest)
[![Tests](https://github.com/arboeh/huABus/actions/workflows/ci.yaml/badge.svg)](https://github.com/arboeh/huABus/actions/workflows/ci.yaml)
[![codecov](https://codecov.io/gh/arboeh/huABus/branch/main/graph/badge.svg)](https://codecov.io/gh/arboeh/huABus)
[![Security](https://img.shields.io/badge/Security-Policy-blue?logo=github)](https://github.com/arboeh/huABus/blob/main/SECURITY.md)  
[![maintained](https://img.shields.io/maintenance/yes/2026)](https://github.com/arboeh/huABus/graphs/commit-activity)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0--only-blue.svg)](https://github.com/arboeh/huABus/blob/main/LICENSE)  
[![aarch64](https://img.shields.io/badge/aarch64-yes-green.svg)](https://github.com/arboeh/huABus)
[![amd64](https://img.shields.io/badge/amd64-yes-green.svg)](https://github.com/arboeh/huABus)
[![armhf](https://img.shields.io/badge/armhf-yes-green.svg)](https://github.com/arboeh/huABus)
[![armv7](https://img.shields.io/badge/armv7-yes-green.svg)](https://github.com/arboeh/huABus)
[![i386](https://img.shields.io/badge/i386-yes-green.svg)](https://github.com/arboeh/huABus)

### Huawei Solar Modbus zu Home Assistant via MQTT + Auto-Discovery

**66 essenzielle Register * 80 Entitäten * optionaler MQTT-Heartbeat * 30s Polling**  
**Changelog:** [CHANGELOG.md](huawei_solar_modbus_mqtt/CHANGELOG.md)

> **⚠️ WICHTIG: Nur EINE Modbus-Verbindung möglich**
> Huawei-Wechselrichter erlauben **nur EINE aktive Modbus TCP-Verbindung**.
>
> - ✅ Entferne alle anderen Huawei Solar Integrationen (wlcrs/huawei_solar, HACS, etc.)
> - ✅ Deaktiviere Monitoring-Tools und Apps mit Modbus-Zugriff
> - ✅ Hinweis: FusionSolar Cloud zeigt möglicherweise "Abnormale Kommunikation" - das ist normal

## Features

- **Automatische Slave ID-Erkennung:** Probiert automatisch gängige Werte (1, 2, 100)
- **Modbus TCP → MQTT:** 80 Entitäten mit Auto-Discovery
- **Vollständiges Monitoring:** Batterie, PV (1-4), Netz (3-Phasen), Energie-Counter
- **Abgeleitete Werte:** Hausverbrauch, Autarkie- und Eigenverbrauchsquote, PV-Leistung je String, Batterie-Laden und -Entladen getrennt
- **Bridge-Diagnose:** Fehleranzahl, Zyklusdauer, Uptime und Batch-Modus als Diagnose-Entitäten
- **Total Increasing Filter:** Verhindert falsche Counter-Resets in Energie-Statistiken
- **Robuster Start und Betrieb:** Verbindungen zu Broker und Inverter werden mit wachsender Wartezeit wiederholt, huABus läuft bei Broker-Ausfällen weiter
- **Auto MQTT-Konfiguration:** Nutzt automatisch Home Assistant MQTT-Zugangsdaten
- **Batch-Modus (v1.10.1+):** Optionaler Modus für bis zu 75% schnellere Modbus-Zyklen mit automatischem Fallback und sicherem Standard-Batching.
- **Performance-Diagnostik:** Per-Register-Timing-Analyse im DEBUG-Modus zur Engpass-Identifikation
- **TRACE Log Level:** Ultra-detailliertes Debugging mit Modbus-Byte-Arrays
- **Umfassende Test-Suite:** 93% Code-Coverage
- **Performance:** ~2-5s Lesezyklus, konfigurierbares Poll-Intervall (30-60s empfohlen)
- **Plattformübergreifend:** Alle gängigen Architekturen (aarch64, amd64, armhf, armv7, i386)
- **Multi-Architektur:** Home-Assistant-Add-ons werden über eine explizite `build.yaml`-Basisabbildzuordnung erstellt

## 🚀 Schnellstart

1. [![Repository hinzufügen](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Farboeh%2FhuABus)
2. "huABus | Huawei Solar Modbus to MQTT" installieren
3. **Minimale Konfiguration:**
   ```yaml
   modbus_host: 192.168.1.100
   modbus_auto_detect_slave_id: true
   log_level: INFO
   ```
4. Addon starten → **Einstellungen → Geräte & Dienste → MQTT → "Huawei Solar Inverter"**

## Batch-Lesemodus (v1.10.1+)

Liest alle 66 Register in 3-5 Batches statt einzeln. **Performance-Verbesserung:** bis zu 75% schneller bei hoher Latenz. Automatisches Fallback zum sequenziellen Modus bei Fehlern.

**Konfiguration:**
```yaml
enable_batching: true        # Standard: intelligentes Batching aktiviert
batch_max_gap: 50             # Max. Adresslücke pro Batch (Standard: 50, empfohlen: 30-50)
```

**Details:**
- `enable_batching: true` - Gruppiert Register intelligent nach Modbus-Adress-Nähe. Reduziert 66 einzelne Reads auf typisch 3-5 Batch-Anfragen.
- `batch_max_gap: 50` - Maximale Adress-Lücke (in Modbus-Einheiten) innerhalb eines Batches. Kleinere Werte erzeugen mehr Batches mit weniger Risiko, das Inverter-Limit (~125 Register pro Batch) zu überschreiten. Größere Werte reduzieren die Batch-Anzahl, erhöhen aber das Risiko von Batch-Fehlern.
- **Empfohlen:** `30-50` für die meisten Installationen. Nur bei stabilen, schnellen Netzwerken auf `100` erhöhen.
- Deaktivieren (`enable_batching: false`), falls wiederholt Batch-Fehler auftreten.

## EVCC Integration (Kein Modbus Proxy!)

huABus stellt alle Daten in einem einzigen MQTT-Topic (`huawei-solar`) bereit, für direkte EVCC-Integration ohne Modbus-Proxy oder Konflikte.

**Voraussetzung:** MQTT im [evcc HA Addon](https://github.com/evcc-io/hassio-addon) aktivieren (evcc UI → Settings → MQTT).

**Netzzähler:**

```yaml
power:
  source: mqtt
  topic: huawei-solar
  jq: "(.meter_power_active * -1)"
```

**PV-Zähler:**

```yaml
power:
  source: mqtt
  topic: huawei-solar
  jq: ".power_input"
```

**Batterie (optional):**

```yaml
power:
  source: mqtt
  topic: huawei-solar
  jq: "(.battery_power * -1)"
soc:
  source: mqtt
  topic: huawei-solar
  jq: ".battery_soc"
capacity: 10
```

![EVCC Netzzähler Konfiguration](images/evcc_grid.png)  
![EVCC PV-Zähler Konfiguration](images/evcc_solar.png)  
![EVCC Batterie Konfiguration](images/evcc_battery.png)

## Vergleich: wlcrs/huawei_solar vs. dieses Addon

| Feature                 | wlcrs/huawei_solar<br>(Integration) | Dieses Addon<br>(MQTT-Bridge) |
| ----------------------- | ----------------------------------- | ----------------------------- |
| Batterie-Steuerung      | ✅                                  | ❌ (read-only)                |
| MQTT-nativ              | ❌                                  | ✅                            |
| Batch-Modus             | ❌                                  | ✅ (optional, Auto-Fallback)  |
| Auto Slave ID-Erkennung | ❌                                  | ✅                            |
| Total Increasing Filter | ❌                                  | ✅                            |
| Externe Integrationen   | Begrenzt                            | ✅ (EVCC, Node-RED, Grafana)  |
| Error Tracking          | Basis                               | Advanced                      |

Beide teilen die gleiche Limitierung - nur **EINE Modbus-Verbindung**. Für gleichzeitige Nutzung wird ein Modbus Proxy benötigt.

## Screenshots

![Diagnostic Entities](images/diagnostics.png)  
![Sensor Overview](images/sensors.png)  
![MQTT Device Info](images/mqtt_info.png)

## Konfiguration

- **Modbus Host:** Inverter IP-Adresse (z.B. `192.168.1.100`)
- **Modbus Port:** Standard: `502`
- **Auto-Erkennung Slave ID:** Standard: `true` (probiert automatisch 1, 2, 100)
- **Slave ID (manuell):** Nur genutzt wenn Auto-Erkennung deaktiviert
- **MQTT Broker:** Standard: `core-mosquitto` (leer lassen für Auto-Config)
- **MQTT Port:** Standard: `1883`
- **MQTT Benutzername/Passwort:** Optional (leer lassen für HA MQTT-Zugangsdaten)
- **MQTT Topic:** Standard: `huawei-solar`
- **Log-Level:** `TRACE` | `DEBUG` | `INFO` (empfohlen) | `WARNING` | `ERROR`
- **Status Timeout:** Standard: `180s`
- **Abfrageintervall:** Standard: `30s` (empfohlen: 30-60s)

## Fehlerbehebung

**Mehrere Modbus-Verbindungen** (häufigster Fehler!): Alle anderen Huawei-Integrationen und Monitoring-Tools deaktivieren. Nur EINE Verbindung erlaubt.

**Alle Slave IDs schlagen fehl:** Modbus TCP im Wechselrichter aktivieren, IP-Adresse prüfen, Firewall checken.

**MQTT Fehler:** Broker auf `core-mosquitto` setzen, Credentials leer lassen.

**Logs:** Addon → Huawei Solar Modbus to MQTT → Log-Tab  
**Debug-Modus:** `log_level: DEBUG` setzen

## Aktuelle Updates
Siehe [CHANGELOG.md](huawei_solar_modbus_mqtt/CHANGELOG.md) für detaillierte Release-Notes.

- **v1.14.0:** Lizenz auf AGPL-3.0-only umgestellt (Versionen bis 1.13.0 sind MIT), siehe [NOTICE](NOTICE). Bibliotheks-Update auf huawei-solar 3.1.0
- **v1.13.0:** Abgeleitete Sensoren (Hausverbrauch, Autarkie, Eigenverbrauch, PV-Leistung je String, Batterie-Laden/-Entladen getrennt) und Bridge-Diagnose-Entitäten (Fehler, Zyklusdauer, Uptime, Batch-Modus). Keine zusätzlichen Modbus-Reads
- **v1.12.0:** Start ohne Broker oder Wechselrichter beendet sich nicht mehr: MQTT, Modbus und Slave-ID-Erkennung werden mit Backoff wiederholt (5 s, verdoppelnd, max. 60 s). Broker-Ausfall im Betrieb überspringt den Zyklus statt zu beenden, Status `online` erst nach bestätigtem Publish, sauberes MQTT-Connect-Cleanup, `ModbusConnectionError` wird im Setup abgefangen, sauberes Beenden bei SIGTERM während des Starts
- ✅ **v1.11.0:** Bibliotheks-Upgrade auf huawei-solar 3.0.7 (tModbus-Transport), Python >=3.12, verengtes Exception-Handling auf READ_EXCEPTIONS, `get_error_tracker()`-Accessor, Test-Abdeckung 93,23% → 93,33%, SECURITY.md aktualisiert, Abhängigkeiten geändert
- ✅ **v1.10.4:** Modbus-Verbindungs-Timeout im setup_modbus(), verengte Exception-Handler in run_main_cycle auf explizite RECOVERABLE_EXCEPTIONS, typisierter ErrorType im Error-Tracker


## Lizenz

huABus steht unter der GNU Affero General Public License v3.0 only (AGPL-3.0-only), siehe [LICENSE](LICENSE). Versionen bis einschließlich 1.13.0 wurden unter der MIT-Lizenz veröffentlicht.

- [NOTICE](NOTICE): Copyright, der MIT-Hinweis für Teile aus Marcus Jaschens Arbeit und Hinweise zu Drittkomponenten.
- Der Name "huABus" und das AB-Logo sind von der Lizenz nicht erfasst. Forks und abgeleitete Werke dürfen sie nicht so verwenden, dass der Eindruck entsteht, sie seien das Originalprojekt oder von ihm unterstützt.

## Credits

**Basiert auf:** [mjaschen/huawei-solar-modbus-to-mqtt](https://github.com/mjaschen/huawei-solar-modbus-to-mqtt)  
**Verwendet Library:** [wlcrs/huawei-solar-lib](https://github.com/wlcrs/huawei-solar-lib)  
**Entwickelt von:** [arboeh](https://github.com/arboeh) | **Lizenz:** AGPL-3.0-only (bis 1.13.0: MIT)
