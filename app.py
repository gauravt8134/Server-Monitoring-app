from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import psutil
import time
import threading
import datetime
import platform
import socket

app = Flask(__name__)
app.config['SECRET_KEY'] = 'server-monitor-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Alert thresholds
ALERT_THRESHOLDS = {
    'cpu': 85,
    'memory': 90,
    'disk': 90
}

alerts = []

def get_system_info():
    return {
        'hostname': socket.gethostname(),
        'os': platform.system() + ' ' + platform.release(),
        'python': platform.python_version(),
        'arch': platform.machine(),
        'boot_time': datetime.datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S'),
        'uptime': str(datetime.timedelta(seconds=int(time.time() - psutil.boot_time())))
    }

def get_cpu_info():
    freq = psutil.cpu_freq()
    return {
        'percent': psutil.cpu_percent(interval=0.5),
        'per_core': psutil.cpu_percent(percpu=True),
        'count_logical': psutil.cpu_count(logical=True),
        'count_physical': psutil.cpu_count(logical=False),
        'freq_current': round(freq.current, 1) if freq else 0,
        'freq_max': round(freq.max, 1) if freq else 0,
    }

def get_memory_info():
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        'total': round(vm.total / (1024**3), 2),
        'used': round(vm.used / (1024**3), 2),
        'free': round(vm.available / (1024**3), 2),
        'percent': vm.percent,
        'swap_total': round(swap.total / (1024**3), 2),
        'swap_used': round(swap.used / (1024**3), 2),
        'swap_percent': swap.percent
    }

def get_disk_info():
    disks = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disks.append({
                'device': partition.device,
                'mountpoint': partition.mountpoint,
                'fstype': partition.fstype,
                'total': round(usage.total / (1024**3), 2),
                'used': round(usage.used / (1024**3), 2),
                'free': round(usage.free / (1024**3), 2),
                'percent': usage.percent
            })
        except PermissionError:
            continue
    return disks

def get_network_info():
    net_io = psutil.net_io_counters()
    interfaces = []
    for name, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == 2:  # AF_INET (IPv4)
                interfaces.append({'name': name, 'ip': addr.address})
                break
    return {
        'bytes_sent': round(net_io.bytes_sent / (1024**2), 2),
        'bytes_recv': round(net_io.bytes_recv / (1024**2), 2),
        'packets_sent': net_io.packets_sent,
        'packets_recv': net_io.packets_recv,
        'interfaces': interfaces[:5]
    }

def get_top_processes():
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            info = p.info
            if info['cpu_percent'] is not None:
                procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x.get('cpu_percent', 0) or 0, reverse=True)
    return procs[:8]

def get_docker_containers():
    try:
        import docker
        client = docker.from_env()
        containers = []
        for c in client.containers.list(all=True):
            containers.append({
                'name': c.name,
                'image': c.image.tags[0] if c.image.tags else 'unknown',
                'status': c.status,
                'id': c.short_id
            })
        return containers
    except Exception:
        return []

def check_alerts(cpu, memory, disk_percent):
    global alerts
    new_alerts = []
    now = datetime.datetime.now().strftime('%H:%M:%S')
    if cpu > ALERT_THRESHOLDS['cpu']:
        new_alerts.append({'type': 'warning', 'msg': f'High CPU usage: {cpu}%', 'time': now})
    if memory > ALERT_THRESHOLDS['memory']:
        new_alerts.append({'type': 'critical', 'msg': f'High Memory usage: {memory}%', 'time': now})
    if disk_percent > ALERT_THRESHOLDS['disk']:
        new_alerts.append({'type': 'critical', 'msg': f'High Disk usage: {disk_percent}%', 'time': now})
    if new_alerts:
        alerts = (new_alerts + alerts)[:20]  # keep last 20
    return new_alerts

def background_emit():
    """Push live stats to all connected clients every 2 seconds."""
    while True:
        time.sleep(2)
        try:
            cpu = get_cpu_info()
            mem = get_memory_info()
            disks = get_disk_info()
            net = get_network_info()
            procs = get_top_processes()
            containers = get_docker_containers()
            disk_max = max((d['percent'] for d in disks), default=0)
            new_alerts = check_alerts(cpu['percent'], mem['percent'], disk_max)

            socketio.emit('stats_update', {
                'cpu': cpu,
                'memory': mem,
                'disk': disks,
                'network': net,
                'processes': procs,
                'containers': containers,
                'alerts': alerts,
                'new_alerts': new_alerts,
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
            })
        except Exception as e:
            print(f"Error emitting stats: {e}")

@app.route('/')
def index():
    system_info = get_system_info()
    return render_template('index.html', system=system_info)

@app.route('/api/stats')
def api_stats():
    cpu = get_cpu_info()
    mem = get_memory_info()
    disks = get_disk_info()
    net = get_network_info()
    procs = get_top_processes()
    containers = get_docker_containers()
    return jsonify({
        'cpu': cpu, 'memory': mem, 'disk': disks,
        'network': net, 'processes': procs, 'containers': containers,
        'alerts': alerts,
        'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
    })

@socketio.on('connect')
def handle_connect():
    print('Client connected')

if __name__ == '__main__':
    t = threading.Thread(target=background_emit, daemon=True)
    t.start()
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
