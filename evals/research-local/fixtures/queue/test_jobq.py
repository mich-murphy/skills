from jobq import Queue


def test_add_and_finish(tmp_path):
    queue = Queue(tmp_path / "log")
    queue.add("a", 1)
    assert queue.lease("w") == ("a", 1)
    queue.finish("a", "w")
    assert queue.lease("w") is None
