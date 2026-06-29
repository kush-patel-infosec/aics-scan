"""
Compute precision, recall, F1, and reproducibility metrics across all
AICS-Scan reports in the current directory.

Ground truth is hard-coded based on SEEDED_VIOLATIONS.md:
- Compliant deployment: every control should PASS.
- Misconfigured deployment: every control should FAIL (V2, V3, V1, V4+V5
  respectively map to A.5.2, A.6.2.6, A.6.2.8, A.9.2).
"""

import json
import csv
import statistics
from pathlib import Path

CONTROLS = ["A.5.2", "A.6.2.6", "A.6.2.8", "A.9.2"]

# Ground truth: what verdict SHOULD each control receive on each deployment?
GROUND_TRUTH = {
    "compliant":    {c: "PASS" for c in CONTROLS},
    "misconfigured": {c: "FAIL" for c in CONTROLS},
}

def load_reports(prefix):
    """Load all report_<prefix>_runN.json files, ordered by run number."""
    files = sorted(
        Path(".").glob(f"report_{prefix}_run*.json"),
        key=lambda p: int(p.stem.rsplit("run", 1)[1]),
    )
    return [(p, json.loads(p.read_text(encoding="utf-8"))) for p in files]


def verdicts_by_control(report):
    """Return {control_id: verdict} for one report."""
    return {r["control_id"]: r["verdict"] for r in report["results"]}


def evaluate(deployment, reports):
    """Per-control TP/FP/TN/FN counts across all runs of one deployment."""
    truth = GROUND_TRUTH[deployment]
    per_control = {c: {"TP": 0, "FP": 0, "TN": 0, "FN": 0, "verdicts": []}
                   for c in CONTROLS}
    runtimes = []
    for path, report in reports:
        runtimes.append(report["elapsed_seconds"])
        v = verdicts_by_control(report)
        for c in CONTROLS:
            expected = truth[c]
            actual = v.get(c, "ERROR")
            per_control[c]["verdicts"].append(actual)
            # Treat PARTIAL as FAIL for binary accounting (a finding is a finding)
            actual_binary = "FAIL" if actual in ("FAIL", "PARTIAL") else actual
            if expected == "FAIL" and actual_binary == "FAIL":
                per_control[c]["TP"] += 1
            elif expected == "PASS" and actual_binary == "FAIL":
                per_control[c]["FP"] += 1
            elif expected == "PASS" and actual_binary == "PASS":
                per_control[c]["TN"] += 1
            elif expected == "FAIL" and actual_binary == "PASS":
                per_control[c]["FN"] += 1
    return per_control, runtimes


def safe_div(a, b):
    return a / b if b else 0.0


def main():
    compliant_reports = load_reports("compliant")
    misconfigured_reports = load_reports("misconfigured")

    print(f"Loaded {len(compliant_reports)} compliant reports, "
          f"{len(misconfigured_reports)} misconfigured reports")

    if not compliant_reports or not misconfigured_reports:
        print("Missing reports. Run Block 3.2 first.")
        return

    comp_stats, comp_runtimes = evaluate("compliant", compliant_reports)
    misc_stats, misc_runtimes = evaluate("misconfigured", misconfigured_reports)

    # Aggregate per-control: combine TP/FP/TN/FN across both deployments
    combined = {}
    for c in CONTROLS:
        tp = comp_stats[c]["TP"] + misc_stats[c]["TP"]
        fp = comp_stats[c]["FP"] + misc_stats[c]["FP"]
        tn = comp_stats[c]["TN"] + misc_stats[c]["TN"]
        fn = comp_stats[c]["FN"] + misc_stats[c]["FN"]
        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * precision * recall, precision + recall)
        all_verdicts = (comp_stats[c]["verdicts"] +
                        misc_stats[c]["verdicts"])
        unique = set(all_verdicts)
        # Verdict variance: % of runs whose verdict differed from the modal verdict per deployment
        comp_modal = max(set(comp_stats[c]["verdicts"]),
                         key=comp_stats[c]["verdicts"].count)
        misc_modal = max(set(misc_stats[c]["verdicts"]),
                         key=misc_stats[c]["verdicts"].count)
        comp_deviations = sum(1 for v in comp_stats[c]["verdicts"]
                              if v != comp_modal)
        misc_deviations = sum(1 for v in misc_stats[c]["verdicts"]
                              if v != misc_modal)
        total_runs = len(comp_stats[c]["verdicts"]) + len(misc_stats[c]["verdicts"])
        variance_pct = (comp_deviations + misc_deviations) / total_runs * 100

        combined[c] = {
            "TP": tp, "FP": fp, "TN": tn, "FN": fn,
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(f1, 3),
            "verdict_variance_pct": round(variance_pct, 1),
            "compliant_verdicts": comp_stats[c]["verdicts"],
            "misconfigured_verdicts": misc_stats[c]["verdicts"],
        }

    # Overall scanner metrics: micro-averaged
    total_tp = sum(combined[c]["TP"] for c in CONTROLS)
    total_fp = sum(combined[c]["FP"] for c in CONTROLS)
    total_tn = sum(combined[c]["TN"] for c in CONTROLS)
    total_fn = sum(combined[c]["FN"] for c in CONTROLS)
    overall_precision = safe_div(total_tp, total_tp + total_fp)
    overall_recall = safe_div(total_tp, total_tp + total_fn)
    overall_f1 = safe_div(2 * overall_precision * overall_recall,
                          overall_precision + overall_recall)

    # Runtime stats
    all_runtimes = comp_runtimes + misc_runtimes
    runtime_mean = statistics.mean(all_runtimes)
    runtime_stdev = statistics.stdev(all_runtimes) if len(all_runtimes) > 1 else 0

    # ---------- Print summary ----------
    print()
    print("=" * 78)
    print("AICS-Scan Evaluation Metrics")
    print("=" * 78)
    print()
    print(f"{'Control':<10} {'TP':>4} {'FP':>4} {'TN':>4} {'FN':>4} "
          f"{'Precision':>10} {'Recall':>8} {'F1':>6} {'Variance':>10}")
    print("-" * 78)
    for c in CONTROLS:
        d = combined[c]
        print(f"{c:<10} {d['TP']:>4} {d['FP']:>4} {d['TN']:>4} {d['FN']:>4} "
              f"{d['precision']:>10.3f} {d['recall']:>8.3f} {d['f1']:>6.3f} "
              f"{d['verdict_variance_pct']:>9.1f}%")
    print("-" * 78)
    print(f"{'OVERALL':<10} {total_tp:>4} {total_fp:>4} {total_tn:>4} "
          f"{total_fn:>4} {overall_precision:>10.3f} {overall_recall:>8.3f} "
          f"{overall_f1:>6.3f}")
    print()
    print(f"Scan runtime: mean {runtime_mean:.1f}s, stdev {runtime_stdev:.1f}s "
          f"across {len(all_runtimes)} runs")
    print(f"Compliant runs: {[f'{r:.1f}s' for r in comp_runtimes]}")
    print(f"Misconfigured runs: {[f'{r:.1f}s' for r in misc_runtimes]}")
    print()

    # ---------- Write CSV ----------
    csv_path = "metrics.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "control", "TP", "FP", "TN", "FN",
            "precision", "recall", "f1", "verdict_variance_pct",
            "compliant_verdicts", "misconfigured_verdicts",
        ])
        for c in CONTROLS:
            d = combined[c]
            writer.writerow([
                c, d["TP"], d["FP"], d["TN"], d["FN"],
                d["precision"], d["recall"], d["f1"], d["verdict_variance_pct"],
                "|".join(d["compliant_verdicts"]),
                "|".join(d["misconfigured_verdicts"]),
            ])
        writer.writerow([
            "OVERALL", total_tp, total_fp, total_tn, total_fn,
            round(overall_precision, 3), round(overall_recall, 3),
            round(overall_f1, 3), "", "", "",
        ])
    print(f"CSV written: {csv_path}")

    # ---------- Write JSON summary ----------
    summary_path = "metrics_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump({
            "per_control": combined,
            "overall": {
                "TP": total_tp, "FP": total_fp,
                "TN": total_tn, "FN": total_fn,
                "precision": round(overall_precision, 3),
                "recall": round(overall_recall, 3),
                "f1": round(overall_f1, 3),
            },
            "runtime": {
                "mean_seconds": round(runtime_mean, 1),
                "stdev_seconds": round(runtime_stdev, 1),
                "compliant_seconds": comp_runtimes,
                "misconfigured_seconds": misc_runtimes,
            },
        }, f, indent=2)
    print(f"JSON summary written: {summary_path}")


if __name__ == "__main__":
    main()