"""Operator UI coverage for the internal-task health summary."""
import subprocess
from pathlib import Path


def test_internal_task_summary_refresh_behavior():
    subprocess.run(["node", "tests/js/task_summary.cjs"], check=True)


def test_internal_task_summary_markup_and_refresh_wiring():
    html = Path("app/operator_ui/index.html").read_text()
    js = Path("app/operator_ui/app.js").read_text()

    for element_id in (
        "task-summary",
        "task-summary-status",
        "task-summary-retry",
        "task-summary-updated",
        "task-summary-queued",
        "task-summary-running",
        "task-summary-succeeded",
        "task-summary-failed",
        "task-summary-overdue",
        "task-summary-expired",
    ):
        assert f'id="{element_id}"' in html

    assert 'id="task-summary-status" class="small" role="status" aria-live="polite"' in html
    assert '<time id="task-summary-updated" datetime="">' in html
    assert 'id="task-summary-retry" type="button"' in html
    assert '"/internal-tasks/summary"' in js
    assert '$("task-summary-retry").addEventListener' in js
    assert '$("tasks-refresh").addEventListener' in js
    assert 'refreshTaskSummary().catch(() => {});' in js
    assert 'resetTaskSummary();' in js