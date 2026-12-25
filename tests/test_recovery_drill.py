from copy import deepcopy

import pytest

from scripts.recovery_drill import compare, files


@pytest.mark.parametrize("field", ["tables", "sequences", "media"])
def test_recovery_rejects_drift(field):
    saved = {"tables": {"orders": [3, "original"]}, "sequences": {"orders_id_seq": [4, True]},
             "media": {"owner/a": "original"}}
    copy = deepcopy(saved)
    compare(copy, saved)
    copy[field].clear()
    with pytest.raises(RuntimeError, match=field):
        compare(copy, saved)


@pytest.mark.parametrize("change", ["changed", "missing", "extra", "renamed"])
def test_recovery_private_tree(tmp_path, change):
    root = tmp_path / "private"
    with pytest.raises(RuntimeError, match="root"):
        files(root)
    root.mkdir()
    (root / "other").mkdir()
    path = root / "proof"
    path.write_bytes(b"sample")
    (root / "other" / "proof").write_bytes(b"second")
    saved = {"tables": {}, "sequences": {}, "media": files(root)}
    assert set(saved["media"]) == {"proof", "other/proof"}
    if change == "changed":
        path.write_bytes(b"change")
    elif change == "missing":
        path.unlink()
    elif change == "extra":
        (root / "extra").write_bytes(b"sample")
    else:
        path.rename(root / "moved")
    with pytest.raises(RuntimeError, match="media"):
        compare({**saved, "media": files(root)}, saved)
