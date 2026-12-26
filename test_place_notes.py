import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from place_notes import place_note
class Tests(unittest.TestCase):
    def test_create_reuse_casefold(self):
        with tempfile.TemporaryDirectory() as d:
            p,a=place_note(d,"Report.txt",b"x"); q,b=place_note(d,"report.TXT",b"x")
            self.assertEqual((p.name,a),("Report.txt","created")); self.assertEqual((q.name,b),("Report.txt","reused"))
    def test_suffix_and_content_preservation(self):
        with tempfile.TemporaryDirectory() as d:
            place_note(d,"Report.txt",b"x"); p,a=place_note(d,"Report.txt",b"y")
            self.assertEqual((p.name,a),("Report (1).txt","renamed"))
    def test_clean_and_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p,_=place_note(d," maths/homework.txt ",b"x"); q,_=place_note(d," \t ",b"y")
            self.assertEqual(p.name,"mathshomework.txt"); self.assertEqual(q.name,"Untitled.txt")
    def test_last_extension_and_dotfile(self):
        with tempfile.TemporaryDirectory() as d:
            place_note(d,"backup.tar.gz",b"x"); p,_=place_note(d,"backup.tar.gz",b"y")
            place_note(d,".notes",b"x"); q,_=place_note(d,".notes",b"y")
            self.assertEqual(p.name,"backup.tar (1).gz"); self.assertEqual(q.name,".notes (1)")
    def test_length_and_no_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p,_=place_note(d,"A"*120+".txt",b"x"); q,_=place_note(d,"notes/../../etc/passwd.txt",b"y")
            self.assertEqual(len(p.name),100); self.assertEqual(q.parent,Path(d))
    def test_temp_cleaned_when_replace_fails(self):
        with tempfile.TemporaryDirectory() as d:
            with patch("place_notes.os.replace",side_effect=OSError("simulated")):
                with self.assertRaises(OSError): place_note(d,"note.txt",b"x")
            self.assertEqual(list(Path(d).iterdir()),[])
if __name__=="__main__": unittest.main()
