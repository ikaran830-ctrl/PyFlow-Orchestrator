import pytest
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.workflow_loader import WorkflowLoader


def test_load_valid_workflow(tmp_path):
    workflow_file = tmp_path / "workflow.yaml"

    workflow_file.write_text(
        """
name: test_workflow
tasks:
  - id: extract
  - id: transform
    depends_on:
      - extract
"""
    )

    loader = WorkflowLoader(workflow_file)
    workflow = loader.load()

    assert workflow["name"] == "test_workflow"
    assert len(workflow["tasks"]) == 2


def test_load_invalid_yaml(tmp_path):
    workflow_file = tmp_path / "invalid.yaml"

    workflow_file.write_text("name: [invalid yaml")

    loader = WorkflowLoader(workflow_file)

    with pytest.raises(yaml.YAMLError):
        loader.load()


def test_file_not_found():
    loader = WorkflowLoader("missing_workflow.yaml")

    with pytest.raises(FileNotFoundError):
        loader.load()