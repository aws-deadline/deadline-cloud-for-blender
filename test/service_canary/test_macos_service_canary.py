# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
"""
macOS service canary: a Blender render through AWS Deadline Cloud on a macOS worker.

The integration tests export a bundle with the submitter and run the adaptor against a local
Blender with `openjd run`, separately. This test chains the whole customer path through the service
instead: the submitter add-on exports the minimal scene's job bundle, the bundle is submitted
unchanged to the canary queue, the GitHub-hosted runner (registered as a worker in that queue's
macOS customer-managed fleet) picks the job up through the worker agent's launchd daemon as the
queue's job user, and the frames come back through job attachments. They must match the
integration tests' reference images.

Run it only on a disposable macOS host: it installs the worker agent with deadline-cloud-test-fixtures'
`LocalMacWorker`, which creates accounts, a sudoers rule and a LaunchDaemon that it does not remove.
`.github/workflows/macos_service_canary.yml` is the intended caller.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import boto3
import pytest
from deadline_test_fixtures import DeadlineWorkerConfiguration, PipInstall
from deadline_test_fixtures.deadline.resources import Farm, Fleet
from deadline_test_fixtures.deadline.worker import LocalMacWorker

from ..integ.helpers.image_comparison import assert_all_images_close
from ..integ.helpers.test_runners import run_blender_submitter_test

pytestmark = pytest.mark.skipif(
    sys.platform != "darwin" or os.environ.get("USE_LOCAL_MAC_WORKER", "").lower() != "true",
    reason="Installs the worker agent onto this host; runs only on a disposable macOS runner.",
)

MINIMAL_TEST = Path(__file__).parent.parent / "integ" / "test_scripts" / "minimal_test"

# The service has up to this long to schedule the job onto this runner's worker and finish it.
# Two frames of the minimal scene render in about a minute on a GitHub-hosted macOS runner; the
# rest covers agent start-up and job attachments transfer.
JOB_TIMEOUT_SECONDS = 30 * 60
POLL_SECONDS = 15
TERMINAL_TASK_RUN_STATUSES = {"SUCCEEDED", "FAILED", "CANCELED", "SUSPENDED", "NOT_COMPATIBLE"}


def _env(name: str) -> str:
    value = os.environ.get(name)
    assert value, f"{name} must be set; see .github/workflows/macos_service_canary.yml"
    return value


@pytest.fixture(scope="module")
def region() -> str:
    return _env("AWS_REGION")


@pytest.fixture(scope="module")
def farm_id() -> str:
    return _env("CANARY_FARM_ID")


@pytest.fixture(scope="module")
def queue_id() -> str:
    return _env("CANARY_QUEUE_ID")


@pytest.fixture(scope="module", autouse=True)
def deadline_config(
    farm_id: str, queue_id: str, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[None]:
    """Point the submitter and the CLI at the canary farm and queue, as a customer's config would.

    A throwaway config file, so the runner's own Deadline Cloud config never applies. Blender and
    `deadline` run as subprocesses and inherit the variable.
    """
    from deadline.client import config

    previous = os.environ.get("DEADLINE_CONFIG_FILE_PATH")
    os.environ["DEADLINE_CONFIG_FILE_PATH"] = str(tmp_path_factory.mktemp("deadline") / "config")
    config.set_setting("defaults.farm_id", farm_id)
    config.set_setting("defaults.queue_id", queue_id)
    config.set_setting("settings.auto_accept", "true")
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("DEADLINE_CONFIG_FILE_PATH", None)
        else:
            os.environ["DEADLINE_CONFIG_FILE_PATH"] = previous


@pytest.fixture(scope="module")
def deadline_client(region: str):
    return boto3.client("deadline", region_name=region)


@pytest.fixture(scope="module")
def worker(farm_id: str, region: str, deadline_client) -> Iterator[LocalMacWorker]:
    farm = Farm(id=farm_id)
    worker = LocalMacWorker(
        configuration=DeadlineWorkerConfiguration(
            farm_id=farm_id,
            fleet=Fleet(id=_env("CANARY_FLEET_ID"), farm=farm, autoscaling=False),
            region=region,
            allow_shutdown=False,
            worker_agent_install=PipInstall(
                requirement_specifiers=[
                    os.environ.get("WORKER_AGENT_REQUIREMENT", "deadline-cloud-worker-agent")
                ]
            ),
            # The agent runs a helper as the job user with its venv's base interpreter, so that
            # interpreter must be readable by every user; the workflow installs one under
            # /Users/Shared rather than using the runner's toolcache Python.
            worker_python=_env("WORKER_PYTHON"),
        ),
        # Deletes the worker on stop, so finished runs don't fill the fleet's maxWorkerCount.
        deadline_client=deadline_client,
    )
    worker.start()
    _record_versions(worker.venv_path)
    try:
        yield worker
    finally:
        worker.stop()


def _record_versions(agent_venv: str) -> None:
    """Record which worker agent and client this run tested, in the log and the run summary.

    The agent and client are unpinned, so each run resolves to whatever PyPI serves that day;
    without this a result can't be tied to the code it exercised.
    """
    agent = subprocess.run(
        [
            "sudo",
            "-n",
            f"{agent_venv}/bin/python",
            "-m",
            "pip",
            "show",
            "deadline-cloud-worker-agent",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    agent_version = next(
        (
            line.split(":", 1)[1].strip()
            for line in agent.splitlines()
            if line.startswith("Version:")
        ),
        "unknown",
    )
    from deadline.client import version as client_version

    lines = [
        f"Worker agent: {agent_version} ({os.environ.get('WORKER_AGENT_REQUIREMENT', 'default')})",
        f"Deadline Cloud client: {client_version}",
        f"Blender: {_env('BLENDER_VERSION')}",
    ]
    print("\n".join(lines))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("\n".join(f"- {line}" for line in lines) + "\n")


def _export_with_submitter(blender: Path, job_bundle_dir: Path, output_dir: Path) -> None:
    """Export the minimal scene's job bundle with the submitter add-on.

    Uses the integration tests' export script, so the bundle carries the same parameters their
    reference images were rendered with: frames 1-2 at 640x480 with Cycles, every renderable view
    layer and camera, and `output_dir` as the output directory.
    """
    result = run_blender_submitter_test(
        blender, MINIMAL_TEST / "_test_blend.py", str(job_bundle_dir), str(output_dir)
    )
    assert result.returncode == 0, "the submitter failed to export a job bundle"
    assert (job_bundle_dir / "template.yaml").is_file(), "the submitter exported no template"


def _submit(farm_id: str, queue_id: str, job_bundle_dir: Path) -> str:
    """Submit the exported bundle unchanged; its parameter_values.yaml carries every value."""
    args = [
        "deadline",
        "bundle",
        "submit",
        str(job_bundle_dir),
        "--farm-id",
        farm_id,
        "--queue-id",
        queue_id,
        "--name",
        "macOS service canary: Blender minimal scene",
        "--yes",
        "--output",
        "json",
    ]
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    assert result.returncode == 0, "deadline bundle submit failed"
    for line in result.stdout.splitlines():
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if message.get("status") == "SUBMITTED" and message.get("jobId"):
            return message["jobId"]
    raise AssertionError("deadline bundle submit printed no job ID")


def _wait_for_job(deadline_client, farm_id: str, queue_id: str, job_id: str) -> str:
    deadline_time = time.monotonic() + JOB_TIMEOUT_SECONDS
    status = "UNKNOWN"
    while time.monotonic() < deadline_time:
        job = deadline_client.get_job(farmId=farm_id, queueId=queue_id, jobId=job_id)
        status = job.get("taskRunStatus", "UNKNOWN")
        if status in TERMINAL_TASK_RUN_STATUSES:
            return status
        time.sleep(POLL_SECONDS)
    deadline_client.update_job(
        farmId=farm_id, queueId=queue_id, jobId=job_id, targetTaskRunStatus="CANCELED"
    )
    return f"TIMED_OUT (last status {status})"


def _print_session_logs(region: str, farm_id: str, queue_id: str, job_id: str) -> None:
    """Print the tail of each session's log so a failure is diagnosable from the workflow run."""
    deadline_client = boto3.client("deadline", region_name=region)
    logs_client = boto3.client("logs", region_name=region)
    for session in deadline_client.list_sessions(farmId=farm_id, queueId=queue_id, jobId=job_id)[
        "sessions"
    ]:
        events = logs_client.get_log_events(
            logGroupName=f"/aws/deadline/{farm_id}/{queue_id}",
            logStreamName=session["sessionId"],
            startFromHead=False,
            limit=200,
        )["events"]
        print(f"===== {session['sessionId']} ({session.get('lifecycleStatus')}) =====")
        for event in events:
            print(event["message"])


def test_blender_renders_on_a_macos_worker(
    worker: LocalMacWorker,
    deadline_client,
    farm_id: str,
    queue_id: str,
    region: str,
    tmp_path: Path,
) -> None:
    blender_version = _env("BLENDER_VERSION")
    major_minor = ".".join(blender_version.split(".")[:2])
    blender = Path(f"/Applications/Blender-{blender_version}.app/Contents/MacOS/Blender")
    job_bundle_dir = tmp_path / "job_bundle"
    output_dir = tmp_path / "output"
    job_bundle_dir.mkdir()
    output_dir.mkdir()

    _export_with_submitter(blender, job_bundle_dir, output_dir)
    job_id = _submit(farm_id, queue_id, job_bundle_dir)
    status = _wait_for_job(deadline_client, farm_id, queue_id, job_id)
    if status != "SUCCEEDED":
        _print_session_logs(region, farm_id, queue_id, job_id)
    assert status == "SUCCEEDED", f"Job {job_id} ended {status}"

    subprocess.run(
        [
            "deadline",
            "job",
            "download-output",
            "--farm-id",
            farm_id,
            "--queue-id",
            queue_id,
            "--job-id",
            job_id,
            "--yes",
        ],
        check=True,
    )
    assert_all_images_close(
        expected_image_directory=MINIMAL_TEST / "expected_images" / major_minor,
        actual_image_directory=output_dir,
    )
