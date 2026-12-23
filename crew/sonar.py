"""Read-only SonarQube Cloud polling via the public API (no token)."""
import json
import urllib.request

BASE = "https://sonarcloud.io/api"
PROJECT = "forestsea061_nightshift-tech-debt-crew"


def _get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "nightshift-crew"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def snapshot():
    """Return measures, open-issue count and quality-gate status."""
    measures = _get(
        f"/measures/component?component={PROJECT}"
        "&metricKeys=ncloc,bugs,vulnerabilities,code_smells"
    )
    issues = _get(f"/issues/search?componentKeys={PROJECT}&ps=5")
    gate = _get(f"/qualitygates/project_status?projectKey={PROJECT}")
    return {
        "measures": {m["metric"]: m.get("value") for m in measures["component"]["measures"]},
        "open_issues_total": issues.get("total"),
        "quality_gate_status": gate.get("projectStatus", {}).get("status"),
        "project_url": f"https://sonarcloud.io/project/overview?id={PROJECT}",
    }
