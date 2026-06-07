from dataclasses import dataclass

@dataclass
class Anomaly:
    metric: str
    value: float
    baseline: float
    deviation: float
    timestamp: float

class Detector:
    def __init__(self, config):
        self.threshold = config.get('anomaly_threshold', 2.0)
        self.tolerance = config.get('tolerance_seconds', 60)
        self.cooldown = {}

    def check(self, metric, collector):
        ts = metric['timestamp']
        results = []
        for key in ['cpu_percent', 'memory_percent', 'disk_percent']:
            if key not in metric:
                continue
            bl = collector.baseline(key)
            val = metric[key]
            dev = val - bl
            if abs(dev) > self.threshold:
                cooldown_key = f"{key}_{int(val)}"
                if cooldown_key in self.cooldown:
                    if ts - self.cooldown[cooldown_key] < self.tolerance:
                        continue
                self.cooldown[cooldown_key] = ts
                results.append(Anomaly(
                    metric=key, value=val, baseline=bl,
                    deviation=dev, timestamp=ts
                ))
        return results

    def check_trend_anomaly(self, trend, key, collector):
        return abs(trend) > 0.5
