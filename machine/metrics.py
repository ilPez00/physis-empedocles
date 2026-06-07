import time
import psutil
import json

class MetricsCollector:
    def __init__(self, config):
        self.interval = config.get('poll_interval', 5)
        self.history = []
        self.max_history = config.get('max_history', 1000)

    def collect(self):
        metric = {
            'timestamp': time.time(),
            'cpu_percent': psutil.cpu_percent(interval=0.1),
            'memory_percent': psutil.virtual_memory().percent,
            'load_avg': psutil.getloadavg()[0],
        }
        temps = getattr(psutil, 'sensors_temperatures', lambda: {})()
        if temps:
            for name, entries in temps.items():
                if entries:
                    metric[f'temp_{name}'] = entries[0].current
        disk = psutil.disk_usage('/')
        metric['disk_percent'] = disk.percent
        self.history.append(metric)
        if len(self.history) > self.max_history:
            self.history.pop(0)
        return metric

    def get_trend(self, key='cpu_percent', window=10):
        if len(self.history) < 2:
            return 0.0
        recent = [m[key] for m in self.history[-window:]]
        return (recent[-1] - recent[0]) / len(recent) if recent else 0.0

    def baseline(self, key='cpu_percent', window=50):
        recent = [m[key] for m in self.history[-window:]]
        if not recent:
            return 0.0
        return sum(recent) / len(recent)
