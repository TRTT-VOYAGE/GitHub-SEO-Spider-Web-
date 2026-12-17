import unittest
from tools.sync_readme_connection import START, END, connection_block, update_readme

class ReadmeConnectionTests(unittest.TestCase):
    def test_add_and_preserve(self):
        original="# Project\n\nExisting content.\n"
        updated, changed=update_readme(original,"TRTT-VOYAGE/example","Example project")
        self.assertTrue(changed)
        self.assertTrue(updated.startswith(original))
        self.assertEqual(updated.count(START),1)
        self.assertEqual(updated.count(END),1)
        self.assertIn("Example project",updated)
    def test_idempotent(self):
        first,_=update_readme("# Project\n","TRTT-VOYAGE/example")
        second,changed=update_readme(first,"TRTT-VOYAGE/example")
        self.assertFalse(changed)
        self.assertEqual(first,second)
    def test_only_managed_block_changes(self):
        original="Before\n"+START+"\nold\n"+END+"\nAfter\n"
        updated,changed=update_readme(original,"TRTT-VOYAGE/example")
        self.assertTrue(changed)
        self.assertTrue(updated.startswith("Before\n"))
        self.assertTrue(updated.endswith("\nAfter\n"))
    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            connection_block("https://github.com/TRTT-VOYAGE/example")
        with self.assertRaises(ValueError):
            update_readme(START+"\n"+END+"\n"+START,"TRTT-VOYAGE/example")

if __name__=="__main__":
    unittest.main()
