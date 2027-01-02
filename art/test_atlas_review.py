"""Exercise a full audit, repeat runs, dropped schedules and bad inputs offline."""

from datetime import date, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import Mock, patch

import atlas_review as review


class ReviewTests(TestCase):
    def test_snapshot(self):
        today = date(2026, 12, 29)
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            report = out / "summary.json"
            item = {"name": "test", "full_name": "Myles-Li/test"}
            (out / "catalog.json").write_text(json.dumps([item]), encoding="utf8")
            for lang in ("", ".zh"):
                (out / f"README{lang}.md").write_text(
                    "[test](https://github.com/Myles-Li/test)", encoding="utf8")
            for caption in ("", "-zh"):
                for kind in ("", "-mobile", "-horizon"):
                    (out / f"libra{kind}{caption}.svg").write_text(
                        '<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf8")
            for name in ("libra-ja.svg", "libra-horizon-ja.svg"):
                (out / name).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf8")

            def lookup(_):
                return dict(checked_on=today.isoformat(), eligible_public_projects=4, status="ok")

            self.assertTrue(review.refresh(out, report, today, lookup))
            old = report.read_bytes()
            self.assertEqual(json.loads(old)["verified_charts"], 8)
            self.assertEqual(json.loads(old)["atlas_projects"], 1)
            previous = json.loads(old)
            del previous["directories"][review.sky.CS]
            report.write_text(json.dumps(previous), encoding="utf8")
            self.assertTrue(review.due(report, today))
            self.assertTrue(review.refresh(out, report, today, lookup))
            self.assertEqual(report.read_bytes(), old)
            for days in [0, 10, 27]:
                self.assertFalse(review.refresh(out, report, today + timedelta(days=days),
                                                Mock(side_effect=AssertionError)))
            later = today + timedelta(days=28)
            self.assertTrue(review.due(report, later))
            with self.assertRaises(TimeoutError):
                review.refresh(out, report, later, Mock(side_effect=TimeoutError))
            self.assertEqual(report.read_bytes(), old)
            with patch("builtins.print") as note:
                self.assertTrue(review.refresh(out, report, today + timedelta(days=36), lookup))
                self.assertIn("::warning::", note.call_args_list[0].args[0])
            result = json.loads(report.read_bytes())
            self.assertEqual({r["status"] for r in result["directories"].values()}, {"stale"})
            (out / "README.zh.md").write_text("", encoding="utf8")
            with self.assertRaises(ValueError):
                review.verify(out, today, lookup)


if __name__ == "__main__":
    main()
