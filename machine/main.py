import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

def load_config():
    d = os.path.dirname(__file__)
    path = os.path.join(d, '..', 'config.toml')
    try:
        import tomllib
        with open(path, 'rb') as f:
            return tomllib.load(f)
    except ImportError:
        try:
            import tomli
            with open(path, 'rb') as f:
                return tomli.load(f)
        except ImportError:
            import json
            jpath = path.replace('.toml', '.json')
            if os.path.exists(jpath):
                with open(jpath) as f:
                    return json.load(f)
            return {}

def main():
    raw = load_config()
    from metrics import MetricsCollector
    from detect import Detector
    from report import ReportGenerator

    print("=== Empedocles: System Health Oracle ===")
    print("Watching for elemental imbalances...")

    collector = MetricsCollector(raw)
    detector = Detector(raw)
    reporter = ReportGenerator(raw)

    from physis_machine import PhysisClient
    physis = PhysisClient.from_config(raw)

    cycles = raw.get('empedocles', {}).get('cycles', 5)
    interval = raw.get('empedocles', {}).get('poll_interval', 1)
    all_anomalies = []
    start = time.time()

    for i in range(cycles):
        metric = collector.collect()
        anomalies = detector.check(metric, collector)
        if anomalies:
            for a in anomalies:
                print(f"ANOMALY [{a.metric}]: {a.value:.1f} (baseline {a.baseline:.1f})")
                # Brain: register the anomaly primitive into the shared graph.
                physis.register(f"{a.metric}: anomaly {a.value:.1f} (baseline {a.baseline:.1f})")
            all_anomalies.extend(anomalies)
        else:
            cpu = metric.get('cpu_percent', 0)
            mem = metric.get('memory_percent', 0)
            print(f"Cycle {i+1}/{cycles}: {cpu:.1f}% CPU, {mem:.1f}% MEM")
        time.sleep(interval)

    end = time.time()
    report = reporter.generate(all_anomalies, collector, start, end)
    print(f"\nReport: {len(all_anomalies)} anomalies in {cycles} cycles")
    for key, summary in report.metrics_summary.items():
        print(f"  {key}: avg={summary['avg']:.1f} min={summary['min']:.1f} max={summary['max']:.1f}")

    out = os.path.join(os.path.dirname(__file__), 'report.json')
    reporter.export(out)
    print(f"Exported to {out}")

    # Brain: recall related forms across ALL machines.
    for ech in physis.recall("anomaly imbalance", max_results=3):
        print(f"  physis echo {ech.get('score', 0):.2f}: {ech.get('label', '')}")

if __name__ == '__main__':
    main()
