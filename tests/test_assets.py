"""News illustration assets (ASSET_SPEC §2.3-§2.5): development vs release validation, and the guarantee that
missing illustrations never affect gameplay. Standard library only."""
import shutil, sys, tempfile, unittest
from pathlib import Path

from helpers import ROOT, new_game, go_to_day
from industrial_merchant import NewsPresentation

sys.path.insert(0, str(ROOT / "scripts/validate"))
import validate_assets as va  # noqa: E402

def tracker_rows():
    import csv
    with (ROOT / va.TRACKER).open(newline="") as fh:
        return list(csv.DictReader(fh))


# Images the tracker marks as not yet imported (news-054..060 until 2026-12-10). Derived, so completing the set
# later needs no test edit.
PENDING = [r["image_asset_filename"] for r in tracker_rows() if not r["imported_on"]]


def failed(rep):
    return {r["check"] for r in rep["results"] if not r["passed"]}


class TempAssetRoot:
    """Minimal repo copy (news data, manifests, prompts, tracker) with the PNGs symlinked; tests may edit it."""

    def __enter__(self):
        self.root = Path(tempfile.mkdtemp(prefix="im-assets-"))
        for sub in ("data/news", "data/manifests", "prompts/midjourney"):
            shutil.copytree(ROOT / sub, self.root / sub)
        self.adir = self.root / va.ASSET_DIR
        self.adir.mkdir(parents=True)
        for p in (ROOT / va.ASSET_DIR).glob("*.png"):
            (self.adir / p.name).symlink_to(p)
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.root, ignore_errors=True)


class TestAssetValidation(unittest.TestCase):
    def test_development_state_passes_and_reports_pending_accurately(self):
        rep = va.validate()
        self.assertTrue(rep["ok"], failed(rep))
        self.assertEqual(rep["pending"], PENDING)
        self.assertEqual(rep["present"] + len(PENDING), 60)

    def test_release_requires_all_sixty(self):
        rep = va.validate(release=True)
        if PENDING:
            self.assertFalse(rep["ok"])
            self.assertEqual(failed(rep), {"RELEASE: all 60 illustrations present", "RELEASE: all 60 illustrations validated in the tracker"})
        else:
            self.assertTrue(rep["ok"], failed(rep))

    def test_release_fails_when_any_image_is_missing(self):
        with TempAssetRoot() as t:
            (t.adir / "news-001.png").unlink()
            self.assertIn("RELEASE: all 60 illustrations present", failed(va.validate(t.root, release=True)))

    def test_fake_file_under_a_pending_name_is_rejected(self):
        with TempAssetRoot() as t:
            name = PENDING[0] if PENDING else "news-060.png"
            if not PENDING:
                (t.adir / name).unlink()
                rows = tracker_rows()
                for r in rows:
                    if r["image_asset_filename"] == name:
                        r["imported_on"] = r["validated_on"] = ""
                        r["expected_on"] = "2026-12-10"
                import csv
                with (t.root / va.TRACKER).open("w", newline="") as fh:
                    w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
            shutil.copy(t.adir / "news-001.png", t.adir / name)                 # stand-in under a missing name
            rep = va.validate(t.root)
            self.assertFalse(rep["ok"])
            self.assertIn("no image is used for more than one episode", failed(rep))
            self.assertIn("tracker stages (generated / imported / validated / UI) agree with assets on disk", failed(rep))

    def test_corrupted_unexpected_and_missing_imported_files_are_rejected(self):
        with TempAssetRoot() as t:
            data = (t.adir / "news-002.png").read_bytes()
            (t.adir / "news-002.png").unlink()
            (t.adir / "news-002.png").write_bytes(data[: len(data) // 2])        # truncated
            (t.adir / "news-17.png").write_bytes(b"x")                          # non-canonical name
            (t.adir / "news-003.png").unlink()                                  # imported per tracker, now gone
            f = failed(va.validate(t.root))
            self.assertIn("every present image is a readable, uncorrupted PNG", f)
            self.assertIn("assets/news/ holds only canonical episode filenames", f)
            self.assertIn("tracker stages (generated / imported / validated / UI) agree with assets on disk", f)

    def test_no_image_marked_ui_integrated_while_no_ui_exists(self):
        self.assertEqual({r["ui_integrated"] for r in tracker_rows()}, {"no"})


class TestMissingImagesNeverAffectGameplay(unittest.TestCase):
    def test_full_game_to_day_60_resolves_canonical_paths_including_pending(self):
        expected = {e["image"] for e in new_game().content.episodes.values()}
        for seed in (1, 7, 42):
            g = new_game(seed)
            ui = NewsPresentation(g)
            seen = []
            go_to_day(g, 60)
            for d in range(1, 61):
                path = ui.image_for_day(d)["image_path"]
                self.assertRegex(path, r"^assets/news/news-\d{3}\.png$")
                seen.append(path.rsplit("/", 1)[1])
            self.assertEqual(len(set(seen)), 60)                 # every day keeps its own episode image, no substitution
            self.assertEqual(set(seen), expected)
            self.assertTrue(set(PENDING) <= set(seen))
            self.assertTrue(g.end_day().ok)                      # Day 60 completes and the final report is produced


if __name__ == "__main__":
    unittest.main()
