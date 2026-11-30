import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'plugins/corthex/skills/corthex/scripts/style-check.py'
spec = importlib.util.spec_from_file_location('style_check', SCRIPT)
style = importlib.util.module_from_spec(spec)
spec.loader.exec_module(style)


class StyleCheckTests(unittest.TestCase):
    def test_count_special_spans(self):
        self.assertEqual(style.count_eojeol('파일 `a b` (가 나) 10 kg 저장하세요.'), 5)
        self.assertEqual(style.count_eojeol('`a b`를 (가 나)에서 10 파일 저장하세요.'), 5)

    def test_thresholds_and_warning_only(self):
        sentence = ' '.join(['파일'] * 17) + '.'
        self.assertEqual(style.check(sentence, 'procedure')[0][1], 'length')
        self.assertEqual(style.check(sentence, 'narrative'), [])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'input.md'
            path.write_text(sentence, encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn('1 warning(s)', result.stdout)

    def test_code_and_parentheses_do_not_split_sentences(self):
        text = "파일 `one. two` (하나. 둘)을 저장하세요."
        self.assertEqual(style.check(text, 'procedure'), [])

    def test_heuristics_and_markdown(self):
        text = '파일을 열고 저장하세요. 파일에 의해 처리되어진 결과.\n\n' + ' '.join(['문장입니다.'] * 7) + '\n\n```\n' + ' '.join(['파일'] * 30) + '.\n```'
        kinds = [warning[1] for warning in style.check(text, 'procedure')]
        self.assertIn('connected-instructions', kinds)
        self.assertIn('passive', kinds)
        self.assertIn('paragraph', kinds)
        self.assertNotIn('length', kinds)


if __name__ == '__main__':
    unittest.main()
