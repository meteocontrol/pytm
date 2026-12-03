"""Regression tests for trust boundaries created more than once with the same name."""

import pytest

from pytm import TM, Boundary, Dataflow, Server


@pytest.fixture(autouse=True)
def reset_tm():
    TM.reset()
    yield
    TM.reset()


def test_same_name_boundary_is_registered_once():
    Boundary("Shared")
    Boundary("Shared")

    assert [b.name for b in TM._boundaries] == ["Shared"]


@pytest.mark.parametrize("ignore_unused", [False, True])
def test_dfd_draws_one_cluster_containing_elements_of_same_named_boundaries(
    ignore_unused,
):
    tm = TM("model", "description", ignoreUnused=ignore_unused)
    api = Server("Api", inBoundary=Boundary("Shared"))
    db = Server("Db", inBoundary=Boundary("Shared"))
    Dataflow(api, db, "query")
    tm.check()

    dfd = tm.dfd()

    assert dfd.count("subgraph cluster_") == 1
    cluster = dfd.split("subgraph cluster_", 1)[1].split("\n    }\n", 1)[0]
    assert api._uniq_name() in cluster
    assert db._uniq_name() in cluster
