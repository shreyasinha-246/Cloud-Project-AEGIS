from flask import Flask, jsonify, render_template, request
import psutil
from datetime import datetime
from database import (
    init_db, save_reading, save_alert, get_recent_readings,
    get_recent_alerts, get_settings, update_settings
)
from monitor import collect_metrics

app = Flask(__name__)
last_alert_state = set()

@app.route("/")
def dashboard():
    return render_template("index.html")

@app.route("/api/metrics")
def api_metrics():
    global last_alert_state
    metrics = collect_metrics()
    settings = get_settings()

    active_alerts = set()
    checks = [
        ("CPU", metrics["cpu"], settings["cpu_threshold"]),
        ("RAM", metrics["ram"], settings["ram_threshold"]),
        ("Disk", metrics["disk"], settings["disk_threshold"]),
    ]
    for name, value, limit in checks:
        if value >= limit:
            active_alerts.add(name)
            message = f"High {name} usage: {value:.1f}% (limit: {limit}%)"
            if name not in last_alert_state:
                save_alert(name, value, limit, message)

    if not active_alerts and last_alert_state:
        save_alert("SYSTEM", 0, 0, "System status returned to normal.")

    last_alert_state = active_alerts
    metrics["status"] = "WARNING" if active_alerts else "NORMAL"
    metrics["active_alerts"] = sorted(active_alerts)
    metrics["timestamp"] = datetime.now().astimezone().isoformat(timespec="seconds")
    save_reading(metrics)
    return jsonify({"metrics": metrics, "settings": settings})

@app.route("/api/history")
def api_history():
    return jsonify(get_recent_readings(40))

@app.route("/api/alerts")
def api_alerts():
    return jsonify(get_recent_alerts(30))

@app.route("/api/settings", methods=["GET", "POST"])
def api_settings():
    if request.method == "GET":
        return jsonify(get_settings())

    data = request.get_json(silent=True) or {}
    try:
        values = {
            "cpu_threshold": int(data["cpu_threshold"]),
            "ram_threshold": int(data["ram_threshold"]),
            "disk_threshold": int(data["disk_threshold"]),
        }
        if any(v < 1 or v > 100 for v in values.values()):
            raise ValueError("Thresholds must be between 1 and 100.")
        update_settings(values)
        return jsonify({"ok": True, "settings": get_settings()})
    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

if __name__ == "__main__":
    init_db()
    # Prime CPU/network counters so the first reading is meaningful.
    psutil.cpu_percent(interval=None)
    app.run(host="127.0.0.1", port=5000, debug=False)
