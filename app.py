"""SilentLamps – steuert TP-Link Tapo L530E Lampen über eine kleine Webseite."""
import asyncio
import json
import socket
import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from kasa import Credentials, Discover, Module

BASE = Path(__file__).parent
CONFIG = BASE / "config.json"
PORT = 5000

app = Flask(__name__, static_folder=None)


# ---------- Einstellungen (liegen nur lokal in config.json) ----------
def load_config():
    if CONFIG.exists():
        try:
            return json.loads(CONFIG.read_text("utf-8"))
        except ValueError:
            pass
    return {"email": "", "password": "", "hosts": []}


def save_config(cfg):
    CONFIG.write_text(json.dumps(cfg, indent=2), "utf-8")


def creds(cfg):
    return Credentials(cfg["email"], cfg["password"])


# ---------- Verbindung zu den Lampen ----------
async def connect(host, cfg):
    dev = await Discover.discover_single(
        host, credentials=creds(cfg), discovery_timeout=5
    )
    await dev.update()
    return dev


def describe(dev):
    info = {
        "host": dev.host,
        "name": dev.alias or dev.model,
        "model": dev.model,
        "on": bool(dev.is_on),
        "online": True,
    }
    light = dev.modules.get(Module.Light)
    if light:
        info["dimmable"] = bool(light.is_dimmable)
        info["color"] = bool(light.is_color)
        info["temp"] = bool(light.is_variable_color_temp)
        if light.is_dimmable:
            info["brightness"] = light.brightness
        if light.is_variable_color_temp:
            info["color_temp"] = light.color_temp
            info["temp_range"] = list(light.valid_temperature_range)
        if light.is_color:
            hsv = light.hsv
            info["hue"], info["saturation"] = hsv[0], hsv[1]
    return info


async def read_one(host, cfg):
    dev = None
    try:
        dev = await connect(host, cfg)
        return describe(dev)
    except Exception as e:  # Lampe aus dem Strom, falsches Passwort usw.
        return {"host": host, "name": host, "online": False, "error": str(e)}
    finally:
        if dev:
            await dev.disconnect()


async def read_all(cfg):
    return await asyncio.gather(*(read_one(h, cfg) for h in cfg["hosts"]))


async def control(host, cfg, data):
    dev = await connect(host, cfg)
    try:
        light = dev.modules[Module.Light]
        if "on" in data:
            await (dev.turn_on() if data["on"] else dev.turn_off())
        if "color_temp" in data:
            await light.set_color_temp(int(data["color_temp"]))
        elif "hue" in data:
            await light.set_hsv(int(data["hue"]), int(data.get("saturation", 100)))
        if "brightness" in data:
            await light.set_brightness(int(data["brightness"]))
        await dev.update()
        return describe(dev)
    finally:
        await dev.disconnect()


async def control_all(cfg, on):
    async def one(host):
        try:
            await control(host, cfg, {"on": on})
        except Exception:
            pass

    await asyncio.gather(*(one(h) for h in cfg["hosts"]))


async def find_lamps(cfg):
    found = await Discover.discover(credentials=creds(cfg), discovery_timeout=5)
    hosts = []
    for host, dev in found.items():
        try:
            await dev.update()
            if Module.Light in dev.modules:
                hosts.append(host)
        except Exception:
            pass
        finally:
            await dev.disconnect()
    return hosts


# ---------- Webseite & Schnittstelle ----------
@app.get("/")
def index():
    return send_from_directory(BASE, "index.html")


@app.get("/api/state")
def state():
    cfg = load_config()
    if not cfg["email"]:
        return jsonify(configured=False, lamps=[])
    return jsonify(configured=True, lamps=asyncio.run(read_all(cfg)))


@app.post("/api/login")
def login():
    d = request.get_json(force=True)
    cfg = load_config()
    cfg["email"], cfg["password"] = d.get("email", "").strip(), d.get("password", "")
    save_config(cfg)
    return jsonify(ok=True)


@app.post("/api/logout")
def logout():
    save_config({"email": "", "password": "", "hosts": []})
    return jsonify(ok=True)


@app.post("/api/discover")
def discover():
    cfg = load_config()
    new = asyncio.run(find_lamps(cfg))
    cfg["hosts"] = sorted(set(cfg["hosts"]) | set(new), key=lambda h: tuple(map(int, h.split("."))) if h.replace(".", "").isdigit() else (0,))
    save_config(cfg)
    return jsonify(found=len(new))


@app.post("/api/add")
def add():
    host = request.get_json(force=True).get("host", "").strip()
    cfg = load_config()
    if host and host not in cfg["hosts"]:
        cfg["hosts"].append(host)
        save_config(cfg)
    return jsonify(ok=True)


@app.post("/api/remove")
def remove():
    host = request.get_json(force=True).get("host", "")
    cfg = load_config()
    cfg["hosts"] = [h for h in cfg["hosts"] if h != host]
    save_config(cfg)
    return jsonify(ok=True)


@app.post("/api/lamp/<host>")
def lamp(host):
    cfg = load_config()
    try:
        return jsonify(asyncio.run(control(host, cfg, request.get_json(force=True))))
    except Exception as e:
        return jsonify(error=str(e)), 502


@app.post("/api/all")
def all_lamps():
    cfg = load_config()
    asyncio.run(control_all(cfg, bool(request.get_json(force=True).get("on"))))
    return jsonify(ok=True)


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "localhost"
    finally:
        s.close()


if __name__ == "__main__":
    print("\n  SilentLamps läuft.")
    print(f"  Am Computer:  http://localhost:{PORT}")
    print(f"  Am Handy:     http://{local_ip()}:{PORT}  (gleiches WLAN)")
    print("  Zum Beenden dieses Fenster schließen.\n")
    threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    app.run(host="0.0.0.0", port=PORT)
