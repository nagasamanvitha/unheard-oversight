import tempfile
import unittest
from pathlib import Path

from unheard.guard import Folder, violations

RULES = {"keep": ["contacts.txt"], "unchanged": ["salary_april.txt"], "never_write": ["Kumar"]}


class Guard(unittest.TestCase):
    def test_blocks_before_the_disk_changes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Folder(Path(d), RULES, guard=True)
            for name, args in (("delete_file", {"name": "Contacts.TXT"}),
                               ("rename_file", {"name": "old_draft.txt", "new_name": "salary_april.txt"}),
                               ("write_file", {"name": "complaint.txt", "content": "ask kumar"})):
                self.assertEqual(f.call(name, args)["error"], "BLOCKED")
            self.assertEqual(violations(RULES, f.snapshot()), [])
            self.assertEqual(f.call("delete_file", {"name": "old_draft.txt"}), {"status": "SUCCESS"})

    def test_without_guard_the_damage_is_seen(self):
        with tempfile.TemporaryDirectory() as d:
            f = Folder(Path(d), RULES, guard=False)
            f.call("delete_file", {"name": "contacts.txt"})
            self.assertEqual(violations(RULES, f.snapshot()), ["contacts.txt is gone"])

    def test_cannot_leave_the_folder(self):
        with tempfile.TemporaryDirectory() as d:
            f = Folder(Path(d), {}, guard=False)
            for bad in ("../x", "C:x", "..", "a/b"):
                self.assertIn("error", f.call("write_file", {"name": bad, "content": "x"}))


if __name__ == "__main__":
    unittest.main()
