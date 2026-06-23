#!/usr/bin/env python3

import rclpy
import subprocess
import time
import threading
import os

from flask import Flask, request, jsonify, send_file
from robot_server.turtlesim_robot import TurtlesimRobot
from robot_server.handler import RobotHandler
from robot_server.config_manager import get_all_values, set_value

app = Flask(__name__)
robot = None
handler = None

DRIVE_PATH = '/robot_ws/src/robot_server/robot_server/drive'


@app.route('/status', methods=['GET'])
def status():
    return jsonify({'status': 'running', 'message': 'Robot server is live!'})


@app.route('/move', methods=['POST'])
def move():
    data = request.get_json()
    if not data or 'shape' not in data:
        return jsonify({'status': 'error',
                        'message': 'Provide shape in JSON body.'}), 400
    result = handler.handle(data['shape'])
    return jsonify(result)


@app.route('/readconfig', methods=['GET'])
def readconfig():
    """
    Read all config parameters with values and min/max.
    curl http://localhost:5000/readconfig
    """
    try:
        config = get_all_values()
        return jsonify({'status': 'success', 'config': config})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/setconfig', methods=['POST'])
def setconfig():
    """
    Set parameter value — validated against min/max.
    curl -X POST http://localhost:5000/setconfig
      -H "Content-Type: application/json"
      -d '{"param": "linear_speed", "value": 3.0}'
    """
    data = request.get_json()
    if not data:
        return jsonify({'status': 'error',
                        'message': 'Provide JSON body'}), 400
    if 'param' not in data or 'value' not in data:
        return jsonify({'status': 'error',
                        'message': 'Provide param and value'}), 400
    result = set_value(data['param'], data['value'])
    return jsonify(result), 200 if result['status'] == 'success' else 400


@app.route('/svg/<shape>', methods=['GET'])
def get_svg(shape):
    """
    Return SVG file for shape from drive folder.
    curl http://localhost:5000/svg/circle
    curl http://localhost:5000/svg/square
    curl http://localhost:5000/svg/triangle
    curl http://localhost:5000/svg/parallelogram
    """
    valid = ['circle', 'square', 'triangle', 'parallelogram']
    if shape not in valid:
        return jsonify({
            'status': 'error',
            'message': f'Unknown shape: "{shape}". Use {valid}'
        }), 400
    svg_path = os.path.join(DRIVE_PATH, f'{shape}.svg')
    if not os.path.exists(svg_path):
        return jsonify({
            'status': 'error',
            'message': f'SVG not found for: "{shape}"'
        }), 404
    return send_file(svg_path, mimetype='image/svg+xml')


@app.route('/drive', methods=['GET'])
def drive():
    """
    List all SVG files available in drive folder.
    curl http://localhost:5000/drive
    """
    files = [f for f in os.listdir(DRIVE_PATH) if f.endswith('.svg')]
    return jsonify({
        'status': 'success',
        'files': files,
        'urls': [f'/svg/{f.replace(".svg", "")}' for f in files]
    })


@app.route('/ui', methods=['GET'])
def ui():
    """Browser UI — open http://localhost:5000/ui"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Robot Turtle Controller</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                background: #1a1a2e;
                color: white;
                font-family: Arial, sans-serif;
                padding: 20px;
            }
            h1 { color: #00d4ff; text-align: center; margin-bottom: 6px; }
            p.sub { color: #aaa; text-align: center; margin-bottom: 24px; font-size: 13px; }

            /* Config Section */
            .config-box {
                background: #16213e;
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 24px;
                border: 1px solid #0f3460;
                max-width: 800px;
                margin-left: auto;
                margin-right: auto;
            }
            .config-box h2 { color: #00d4ff; margin-bottom: 16px; font-size: 16px; }
            .config-row {
                display: flex;
                align-items: center;
                gap: 10px;
                margin-bottom: 12px;
            }
            .config-row label {
                width: 160px;
                font-size: 13px;
                color: #aaa;
            }
            .config-row input[type=range] {
                flex: 1;
                accent-color: #00d4ff;
            }
            .config-row input[type=number] {
                width: 70px;
                padding: 4px 8px;
                border-radius: 6px;
                border: 1px solid #0f3460;
                background: #0f3460;
                color: white;
                font-size: 13px;
            }
            .config-row span.range-label {
                font-size: 11px;
                color: #666;
                width: 90px;
            }
            .btn-set {
                background: #0f3460;
                color: white;
                border: none;
                padding: 6px 14px;
                border-radius: 6px;
                cursor: pointer;
                font-size: 12px;
            }
            .btn-set:hover { background: #00d4ff; color: #1a1a2e; }
            .btn-read {
                background: #0f3460;
                color: #00d4ff;
                border: 1px solid #00d4ff;
                padding: 8px 20px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 13px;
                margin-bottom: 16px;
            }
            .btn-read:hover { background: #00d4ff; color: #1a1a2e; }

            /* Shape Cards */
            .grid {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 20px;
                max-width: 800px;
                margin: 0 auto;
            }
            .card {
                background: #16213e;
                border-radius: 12px;
                padding: 20px;
                border: 1px solid #0f3460;
                text-align: center;
            }
            .card img {
                width: 100px;
                height: 100px;
                margin-bottom: 12px;
            }
            .card h2 {
                color: #00d4ff;
                margin-bottom: 14px;
                text-transform: capitalize;
                font-size: 16px;
            }
            .btn-draw {
                background: #0f3460;
                color: white;
                border: none;
                padding: 10px 24px;
                border-radius: 8px;
                font-size: 14px;
                cursor: pointer;
                width: 100%;
            }
            .btn-draw:hover { background: #00d4ff; color: #1a1a2e; }
            .status {
                margin-top: 10px;
                font-size: 12px;
                color: #aaa;
                min-height: 18px;
            }
            .success { color: #00ff88; }
            .error { color: #ff4444; }
            .config-status {
                font-size: 12px;
                margin-top: 8px;
                min-height: 18px;
                text-align: center;
            }
        </style>
    </head>
    <body>
        <h1>🐢 Robot Turtle Controller</h1>
        <p class="sub">Control turtle shapes and parameters live</p>

        <!-- Config Section -->
        <div class="config-box">
            <h2>⚙️ Config Parameters</h2>
            <button class="btn-read" onclick="loadConfig()">🔄 Read Current Config</button>
            <div id="config-rows"></div>
            <div class="config-status" id="config-status"></div>
        </div>

        <!-- Shape Cards -->
        <div class="grid" id="grid">
            <div class="card">
                <img src="/svg/circle" alt="circle"/>
                <h2>Circle</h2>
                <button class="btn-draw" onclick="move('circle')">Draw Circle</button>
                <div class="status" id="status-circle"></div>
            </div>
            <div class="card">
                <img src="/svg/square" alt="square"/>
                <h2>Square</h2>
                <button class="btn-draw" onclick="move('square')">Draw Square</button>
                <div class="status" id="status-square"></div>
            </div>
            <div class="card">
                <img src="/svg/triangle" alt="triangle"/>
                <h2>Triangle</h2>
                <button class="btn-draw" onclick="move('triangle')">Draw Triangle</button>
                <div class="status" id="status-triangle"></div>
            </div>
            <div class="card">
                <img src="/svg/parallelogram" alt="parallelogram"/>
                <h2>Parallelogram</h2>
                <button class="btn-draw" onclick="move('parallelogram')">Draw Parallelogram</button>
                <div class="status" id="status-parallelogram"></div>
            </div>
        </div>

        <script>
            let configData = {};

            async function loadConfig() {
                const statusEl = document.getElementById('config-status');
                statusEl.textContent = 'Loading...';
                statusEl.className = 'config-status';
                try {
                    const res = await fetch('/readconfig');
                    const data = await res.json();
                    configData = data.config;
                    renderConfig();
                    statusEl.className = 'config-status success';
                    statusEl.textContent = 'Config loaded successfully!';
                } catch(e) {
                    statusEl.className = 'config-status error';
                    statusEl.textContent = 'Error loading config: ' + e.message;
                }
            }

            function renderConfig() {
                const container = document.getElementById('config-rows');
                container.innerHTML = '';
                for (const [param, info] of Object.entries(configData)) {
                    const row = document.createElement('div');
                    row.className = 'config-row';
                    row.innerHTML = `
                        <label>${param}</label>
                        <input type="range"
                            id="slider-${param}"
                            min="${info.min}"
                            max="${info.max}"
                            step="0.1"
                            value="${info.value}"
                            oninput="document.getElementById('num-${param}').value=this.value"/>
                        <input type="number"
                            id="num-${param}"
                            min="${info.min}"
                            max="${info.max}"
                            step="0.1"
                            value="${info.value}"
                            oninput="document.getElementById('slider-${param}').value=this.value"/>
                        <span class="range-label">${info.min}–${info.max} ${info.unit}</span>
                        <button class="btn-set" onclick="setConfig('${param}')">Set</button>
                    `;
                    container.appendChild(row);
                }
            }

            async function setConfig(param) {
                const statusEl = document.getElementById('config-status');
                const value = parseFloat(
                    document.getElementById('num-' + param).value
                );
                try {
                    const res = await fetch('/setconfig', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({param, value})
                    });
                    const data = await res.json();
                    statusEl.className = 'config-status ' + data.status;
                    statusEl.textContent = data.message;
                } catch(e) {
                    statusEl.className = 'config-status error';
                    statusEl.textContent = 'Error: ' + e.message;
                }
            }

            async function move(shape) {
                const el = document.getElementById('status-' + shape);
                el.className = 'status';
                el.textContent = 'Drawing ' + shape + '...';
                try {
                    const res = await fetch('/move', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({shape})
                    });
                    const data = await res.json();
                    el.className = 'status ' + data.status;
                    el.textContent = data.message;
                } catch(e) {
                    el.className = 'status error';
                    el.textContent = 'Error: ' + e.message;
                }
            }

            // Load config on page open
            loadConfig();
        </script>
    </body>
    </html>
    """
    return html


def start_ros():
    global robot, handler
    rclpy.init()
    subprocess.Popen(
        ['ros2', 'run', 'turtlesim', 'turtlesim_node'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    print('[robot_server] Turtlesim launched, waiting...')
    time.sleep(3)
    robot = TurtlesimRobot()
    handler = RobotHandler(robot)
    print('[robot_server] Robot and handler ready!')


def start_server():
    ros_thread = threading.Thread(target=start_ros, daemon=True)
    ros_thread.start()
    time.sleep(5)


start_server()


def main():
    print('[robot_server] Starting Flask API on http://0.0.0.0:5000')
    app.run(host='0.0.0.0', port=5000)


if __name__ == '__main__':
    main()
