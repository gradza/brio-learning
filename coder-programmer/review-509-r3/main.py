"""Registry model + rollback otomatis dua skenario (stdlib).

Registry JSON ditulis ke registry.json; audit log ke audit_log.json.
Indikator per batch: rata-rata fitur utama dan error rate, dibandingkan
baseline v1. Rollback bila error > 0,20 pada 2 batch berturut-turut.
"""
import json
from pathlib import Path

BASELINE = {"mean_feature": 0.50, "error_rate": 0.05}
ERROR_LIMIT = 0.20


def fresh_registry():
    return {"active_version": "v2",
            "models": {"v1": {"train_data": "data-2026-11", "val_accuracy": 0.91, "status": "standby"},
                       "v2": {"train_data": "data-2026-12", "val_accuracy": 0.93, "status": "active"}}}


def run_scenario(name, batches):
    registry = fresh_registry()
    audit, streak = [], 0
    for i, batch in enumerate(batches, 1):
        streak = streak + 1 if batch["error_rate"] > ERROR_LIMIT else 0
        rolled = False
        if registry["active_version"] == "v2" and streak >= 2:
            registry["active_version"] = "v1"
            registry["models"]["v2"]["status"] = "rolled_back"
            registry["models"]["v1"]["status"] = "active"
            rolled = True
            audit.append({"scenario": name, "batch": i,
                          "time": f"2026-12-26T23:{i:02d}:00+07:00",
                          "trigger": batch,
                          "reason": f"error {batch['error_rate']} > {ERROR_LIMIT} "
                                    f"2 batch berturut-turut; baseline v1 error "
                                    f"{BASELINE['error_rate']}"})
        print(f"[{name}] batch {i}: mean_feature={batch['mean_feature']} "
              f"error={batch['error_rate']} aktif={registry['active_version']}"
              f"{' ROLLBACK' if rolled else ''}")
    return registry, audit


def main() -> None:
    normal = [{"mean_feature": 0.51, "error_rate": 0.05},
              {"mean_feature": 0.49, "error_rate": 0.06},
              {"mean_feature": 0.50, "error_rate": 0.05}]
    shifted = [{"mean_feature": 0.52, "error_rate": 0.07},
               {"mean_feature": 0.78, "error_rate": 0.31},
               {"mean_feature": 0.81, "error_rate": 0.34}]
    reg_ok, audit_ok = run_scenario("normal", normal)
    assert reg_ok["active_version"] == "v2" and audit_ok == []
    reg_bad, audit_bad = run_scenario("bergeser", shifted)
    assert reg_bad["active_version"] == "v1" and len(audit_bad) == 1
    assert audit_bad[0]["batch"] == 3 and "2 batch" in audit_bad[0]["reason"]
    here = Path(__file__).parent
    (here / "registry.json").write_text(json.dumps(reg_bad, indent=2), encoding="utf-8")
    (here / "audit_log.json").write_text(json.dumps(audit_bad, indent=2), encoding="utf-8")
    print("OK 509-r3: normal aman, bergeser rollback + audit log — assert lulus")


if __name__ == "__main__":
    main()
