from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class Report:
    anomalies: list
    metrics_summary: dict
    period: tuple

class ReportGenerator:
    def __init__(self, config):
        self.max_reports = config.get('max_reports', 100)
        self.reports = []

    def generate(self, anomalies, collector, period_start, period_end):
        history = collector.history
        summary = {}
        for key in ['cpu_percent', 'memory_percent', 'disk_percent']:
            values = [m[key] for m in history if key in m]
            if values:
                summary[key] = {
                    'min': min(values), 'max': max(values),
                    'avg': sum(values) / len(values),
                    'current': values[-1]
                }
        report = Report(
            anomalies=anomalies, metrics_summary=summary,
            period=(period_start, period_end)
        )
        self.reports.append(report)
        if len(self.reports) > self.max_reports:
            self.reports.pop(0)
        return report

    def export(self, path):
        data = [{
            'anomalies': [(a.metric, a.value, a.deviation) for a in r.anomalies],
            'metrics_summary': r.metrics_summary,
            'period': r.period
        } for r in self.reports]
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
