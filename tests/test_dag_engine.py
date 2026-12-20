import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.dag_engine import DAGEngine


def test_valid_dependencies():
    tasks = [
        {"id": "extract"},
        {"id": "transform", "depends_on": ["extract"]}
    ]

    engine = DAGEngine(tasks)

    assert engine.validate() is None


def test_unknown_dependency():
    tasks = [
        {"id": "transform", "depends_on": ["unknown_task"]}
    ]

    engine = DAGEngine(tasks)

    with pytest.raises(ValueError, match="Unknown dependency"):
        engine.validate()


def test_topological_sort():
    tasks = [
        {"id": "load", "depends_on": ["transform"]},
        {"id": "transform", "depends_on": ["extract"]},
        {"id": "extract"}
    ]

    engine = DAGEngine(tasks)

    result = engine.topological_sort()

    assert result.index("extract") < result.index("transform")
    assert result.index("transform") < result.index("load")


def test_cycle_detection():
    tasks = [
        {"id": "task_a", "depends_on": ["task_b"]},
        {"id": "task_b", "depends_on": ["task_a"]}
    ]

    engine = DAGEngine(tasks)

    with pytest.raises(ValueError, match="cycle"):
        engine.topological_sort()


def test_independent_tasks():
    tasks = [
        {"id": "extract"},
        {"id": "validate"},
        {"id": "load", "depends_on": ["extract", "validate"]}
    ]

    engine = DAGEngine(tasks)

    result = engine.topological_sort()

    assert result.index("extract") < result.index("load")
    assert result.index("validate") < result.index("load")