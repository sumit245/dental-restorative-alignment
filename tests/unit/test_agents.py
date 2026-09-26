from pathlib import Path
from typing import Any

import numpy as np

from dentrecon.agents.alpha import AlphaAgent
from dentrecon.agents.base import AgentOutput, BaseAgent
from dentrecon.agents.zeta import Candidate, ResolutionDecision, resolve_conflict
from dentrecon.core.contracts import AgentStatus
from dentrecon.core.provenance import UNKNOWN
from dentrecon.mesh.io import sha256_file


class _Mutator(BaseAgent):
    agent_id = "mutator"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        inputs["upstream"]["x"].append("tampered")
        return AgentOutput(status=AgentStatus.SUCCESS)


def test_agent_cannot_mutate_inputs() -> None:
    upstream = {"x": ["original"]}
    _Mutator().run("c", {"upstream": upstream})
    assert upstream == {"x": ["original"]}


def test_alpha_ingests_and_normalizes(sphere_stl: Path) -> None:
    before = sha256_file(sphere_stl)
    result = AlphaAgent().run(
        "c1", {"scan_files": [str(sphere_stl)], "scanner_metadata": {"units": "mm"}}
    )
    assert result.status is AgentStatus.SUCCESS
    assert sha256_file(sphere_stl) == before
    scan = result.payload["scans"][0]
    assert np.allclose(scan["normalized_mesh"].centroid, 0, atol=1e-6)
    t, inv = np.array(scan["transform"]), np.array(scan["inverse_transform"])
    assert np.allclose(t @ inv, np.eye(4))
    assert result.payload["missing_regions"] == UNKNOWN


def test_alpha_scales_units(sphere_stl: Path) -> None:
    result = AlphaAgent().run(
        "c", {"scan_files": [str(sphere_stl)], "scanner_metadata": {"units": "cm"}}
    )
    mesh = result.payload["scans"][0]["normalized_mesh"]
    assert np.isclose(mesh.extents.max(), 100.0, rtol=0.02)


def test_alpha_unknown_units_warns(sphere_stl: Path) -> None:
    result = AlphaAgent().run("c", {"scan_files": [str(sphere_stl)]})
    assert result.status is AgentStatus.WARNING
    assert result.payload["scans"][0]["provenance"]["units"] == UNKNOWN


def test_alpha_rejects_corrupt(tmp_path: Path, sphere_stl: Path) -> None:
    bad = tmp_path / "bad.ply"
    bad.write_bytes(b"garbage")
    result = AlphaAgent().run("c", {"scan_files": [str(sphere_stl), str(bad)]})
    assert result.status is AgentStatus.REJECTED
    assert "scans" not in result.payload


def test_conflict_resolution_deterministic() -> None:
    clear = resolve_conflict([Candidate("a", "A", 0.97), Candidate("b", "B", 0.80)])
    assert clear.decision is ResolutionDecision.ACCEPT and clear.chosen.agent_id == "a"
    close = resolve_conflict([Candidate("a", "A", 0.91), Candidate("b", "B", 0.90)])
    assert close.decision is ResolutionDecision.HUMAN_REVIEW
