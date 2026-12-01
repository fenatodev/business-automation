import os
import subprocess
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts" / "continuous-dev-loop.sh"


def _run_git(*args: str, cwd: Path | None = None) -> None:
    subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    )


@pytest.mark.parametrize(
    "agent_output",
    [
        "completed without a terminal status",
        "PR_READY is mentioned in prose, not as the terminal status",
    ],
)
def test_loop_does_not_merge_without_terminal_success_status(
    tmp_path: Path, agent_output: str
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    _run_git("init", "--initial-branch=main", str(repo))
    _run_git("config", "user.name", "Test User", cwd=repo)
    _run_git("config", "user.email", "test@example.invalid", cwd=repo)
    (repo / "README.md").write_text("synthetic test repository\n")
    _run_git("add", "README.md", cwd=repo)
    _run_git("commit", "-m", "test fixture", cwd=repo)

    origin = tmp_path / "origin.git"
    _run_git("init", "--bare", str(origin))
    _run_git("remote", "add", "origin", str(origin), cwd=repo)
    _run_git("push", "-u", "origin", "main", cwd=repo)

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    agent_done = tmp_path / "agent-done"
    gh_log = tmp_path / "gh.log"
    agent = bin_dir / "agent"
    agent.write_text(
        "#!/usr/bin/env bash\n"
        "touch \"$AGENT_DONE\"\n"
        "printf '%s\\n' \"$AGENT_OUTPUT\"\n"
    )
    agent.chmod(0o755)

    gh = bin_dir / "gh"
    gh.write_text(
        "#!/usr/bin/env bash\n"
        "set -eu\n"
        "printf '%s\\n' \"$*\" >> \"$GH_LOG\"\n"
        "if [[ \"$1 $2\" == 'pr list' ]]; then\n"
        "  if [[ -f \"$AGENT_DONE\" ]]; then\n"
        "    printf '%s\\n' '{\"number\":777,\"title\":\"synthetic\",\"headRefName\":\"wp/synthetic\",\"headRefOid\":\"abc123\"}'\n"
        "  else\n"
        "    printf '\\n'\n"
        "  fi\n"
        "elif [[ \"$1 $2\" == 'pr diff' ]]; then\n"
        "  printf '%s\\n' 'README.md'\n"
        "elif [[ \"$1 $2\" == 'pr view' ]]; then\n"
        "  case \"$*\" in\n"
        "    *statusCheckRollup*) printf '%s\\n' "
        "'{\"statusCheckRollup\":[{\"status\":\"COMPLETED\",\"conclusion\":\"SUCCESS\"}]}' ;;\n"
        "    *reviewDecision*) printf '\\n' ;;\n"
        "    *mergeStateStatus*) printf '%s\\n' 'CLEAN' ;;\n"
        "    *headRefOid*) printf '%s\\n' 'abc123' ;;\n"
        "    *state*) printf '%s\\n' 'MERGED' ;;\n"
        "    *title*) printf '%s\\n' 'synthetic' ;;\n"
        "    *) printf '%s\\n' '{}' ;;\n"
        "  esac\n"
        "elif [[ \"$1 $2\" == 'pr merge' ]]; then\n"
        "  printf '%s\\n' 'merge called'\n"
        "else\n"
        "  printf 'unexpected gh invocation: %s\\n' \"$*\" >&2\n"
        "  exit 2\n"
        "fi\n"
    )
    gh.chmod(0o755)

    task_file = tmp_path / "task.md"
    task_file.write_text("synthetic task\n")
    env = os.environ.copy()
    env.update(
        {
            "AGENT_DONE": str(agent_done),
            "AGENT_OUTPUT": agent_output,
            "BA_AGENT_BIN": str(agent),
            "BA_AGENT_KIND": "stdin",
            "BA_CONTINUOUS_WORKTREE": str(repo),
            "BA_CONTINUOUS_TASK_FILE": str(task_file),
            "BA_CONTINUOUS_LOG_DIR": str(tmp_path / "logs"),
            "BA_CONTINUOUS_STOP_FILE": str(tmp_path / "stop"),
            "BA_GH_BIN": str(gh),
            "GH_LOG": str(gh_log),
        }
    )

    result = subprocess.run(
        [str(SCRIPT), "--once"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 10, result.stdout + result.stderr
    assert "missing or invalid status" in result.stdout
    assert "pr merge" not in gh_log.read_text()
