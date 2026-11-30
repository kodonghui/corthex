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
        self.assertEqual(style.count_eojeol('10 초가 지나면 3 개를 선택하세요.'), 4)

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

    def test_wrapped_list_and_source_line(self):
        text = '짧아요.\n1. ' + ' '.join(['파일'] * 10) + '\n   ' + ' '.join(['파일'] * 7) + ' 저장하세요.'
        self.assertIn((2, 'length', '18'), style.check(text, 'procedure'))

    def test_fences_indented_code_and_bom(self):
        code = ' '.join(['파일'] * 30) + '.'
        text = '~~~\n```\n' + code + '\n~~~\n    ' + code + '\n짧아요.'
        self.assertEqual(style.check(text, 'procedure'), [])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'input.md'
            path.write_bytes(('\ufeff```\n' + code + '\n```\n짧아요.').encode('utf-8'))
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', str(path)], capture_output=True, text=True)
            self.assertIn('0 warning(s)', result.stdout)

    def test_connected_instructions_are_advisory(self):
        for sentence in ('창을 닫고 다시 여세요.', '파일을 열며 저장하세요.', '파일을 열고 실행해 주세요.', '파일을 저장한 후 창을 닫으세요.', '설정을 열어서 값을 바꾸세요.', '문서를 보고 수정하세요.'):
            self.assertIn('connected-instructions', [item[1] for item in style.check(sentence, 'procedure')])
        for sentence in ('참고 문서를 확인하세요.', '최고 설정을 선택하세요.', '경고 메시지를 확인하세요.', '`yes`라고 입력하세요.', '실패했다고 기록하세요.', '재고 수량을 확인하세요.'):
            self.assertNotIn('connected-instructions', [item[1] for item in style.check(sentence, 'procedure')])

    def test_nested_fence_and_blockquote(self):
        code = ' '.join(['파일'] * 30) + '.'
        text = '- 단계\n    ```bash\n    ```python\n    ' + code + '\n    ```\n\n> ' + code
        warnings = style.check(text, 'procedure')
        self.assertEqual([(item[0], item[1]) for item in warnings], [(7, 'length')])

    def test_wrapped_quote_and_list_paragraphs(self):
        part = ' '.join(['파일'] * 10)
        text = '> ' + part + '\n> ' + part + ' 저장하세요.\n\n1. 실행하세요.\n\n    ' + part + ' ' + part + ' 확인하세요.'
        warnings = [item for item in style.check(text, 'procedure') if item[1] == 'length']
        self.assertEqual([item[0] for item in warnings], [1, 6])

    def test_quote_code_english_prose_and_units(self):
        code = ' '.join(['파일'] * 30) + '.'
        text = '> ```\n> ' + code + '\n> ```\n\n' + ' '.join(['Sentence.'] * 7)
        self.assertEqual(style.check(text, 'procedure'), [])
        self.assertEqual(style.count_eojeol('5 번 3 회 3 개씩 10 분의'), 4)
        self.assertEqual(style.count_eojeol('``a ` b`` 실행하세요.'), 2)

    def test_safe_invocation_is_documented(self):
        reference = (SCRIPT.parent.parent / 'references' / 'writing.md').read_text(encoding='utf-8')
        self.assertIn("python3 '<absolute corthex skill directory>/scripts/style-check.py' --mode procedure -- '<file>'", reference)

    def test_fence_comments_container_and_indented_prose(self):
        long_text = ' '.join(['파일'] * 20) + ' 저장하세요.'
        text = '```html\n<!-- open\n```\n' + long_text + '\n\n> ```\n> code\n\n' + long_text
        warnings = [item for item in style.check(text, 'procedure') if item[1] == 'length']
        self.assertEqual([item[0] for item in warnings], [4, 9])
        text = ' '.join(['파일'] * 10) + '\n    ' + ' '.join(['파일'] * 10) + ' 저장하세요.'
        self.assertEqual(style.check(text, 'procedure')[0][1], 'length')

    def test_preserves_warning_text_and_splits_quoted_sentences(self):
        text = '`a.b` 파일을 열고 저장하세요.'
        warnings = style.check(text, 'procedure')
        self.assertEqual(warnings[0][2], text)
        self.assertIn('paragraph', [item[1] for item in style.check(' '.join(['"창을 닫으세요."'] * 7), 'procedure')])

    def test_setext_heading_and_separator_are_skipped(self):
        text = ' '.join(['제목'] * 25) + '\n---\n* * *\n짧아요.'
        self.assertEqual(style.check(text, 'procedure'), [])

    def test_connective_punctuation(self):
        for sentence in ('창을 닫고, 다시 여세요.', '명령을 실행하고 결과를 확인하세요:', '"파일을 열고 저장하세요."'):
            self.assertIn('connected-instructions', [item[1] for item in style.check(sentence, 'procedure')])

    def test_stdin_and_continue_after_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'later.md'
            path.write_text('짧아요.', encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', str(path.parent / 'missing'), str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn(str(path) + ': 0 warning(s)', result.stdout)
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', '-'], input=(' '.join(['파일'] * 17) + '.').encode('utf-8'), capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn(b'length: 17', result.stdout)

    def test_unclosed_frontmatter_and_tab_fence_do_not_hide_prose(self):
        long_text = ' '.join(['파일'] * 20) + '.'
        for text in ('---\n' + long_text, '\t```\n\n' + long_text):
            self.assertIn('length', [item[1] for item in style.check(text, 'procedure')])

    def test_purpose_and_sequential_connectives(self):
        for sentence in ('테스트를 위해서 서버를 실행하세요.', '서버가 실행되고 있는지 확인하세요.'):
            self.assertNotIn('connected-instructions', [item[1] for item in style.check(sentence, 'procedure')])
        for sentence in ('파일을 저장한 후에 창을 닫으세요.', '창을 닫은 뒤 다시 여세요.'):
            self.assertIn('connected-instructions', [item[1] for item in style.check(sentence, 'procedure')])

    def test_source_boundaries_do_not_hide_steps(self):
        long_text = ' '.join(['파일'] * 20) + ' 저장하세요.'
        for text in ('```npm test``` 명령.\n' + long_text,
                     '1. ' + long_text + '\n---',
                     '<!-- note --> ' + long_text,
                     '---\n' + long_text + '\n\n---'):
            self.assertIn('length', [item[1] for item in style.check(text, 'procedure')])
        self.assertIn('paragraph', [item[1] for item in style.check(' '.join(['**서버를 끄세요.**'] * 7), 'procedure')])

    def test_utf8_bom_on_stdin_with_legacy_locale(self):
        import os
        env = dict(os.environ, PYTHONIOENCODING='ascii')
        input_bytes = ('\ufeff' + ' '.join(['파일'] * 17) + '.').encode('utf-8')
        result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', '-'], input=input_bytes, capture_output=True, env=env)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b'length: 17', result.stdout)

    def test_multiline_comment_closing_line_keeps_prose(self):
        text = '<!--\ncomment\n--> ' + ' '.join(['파일'] * 20) + '.'
        self.assertEqual(style.check(text, 'procedure')[0][1], 'length')
        text = '<!--\n    comment\n    -->\n' + ' '.join(['파일'] * 20) + '.'
        self.assertEqual(style.check(text, 'procedure')[0][1], 'length')
        text = '<!--\n    --> ' + ' '.join(['파일'] * 20) + '.'
        self.assertEqual(style.check(text, 'procedure')[0][1], 'length')

    def test_long_non_instruction_finishes(self):
        for text in ('세요(' * 5000, '읽고 ' * 5000 + '.', '읽고 ' * 5000 + '하세요.'):
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', '-'], input=text.encode('utf-8'), capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0)
            self.assertIn(b'warning(s)', result.stdout)

    def test_connective_requires_text_between_actions(self):
        self.assertNotIn('connected-instructions', [item[1] for item in style.check('읽고  세요.', 'procedure')])

    def test_double_passive_conjugations(self):
        for sentence in ('파일이 처리되어졌다.', '값이 저장되어져야 합니다.'):
            self.assertIn('passive', [item[1] for item in style.check(sentence, 'procedure')])

    def test_indented_comments_and_fenced_containers_keep_later_prose(self):
        long_text = ' '.join(['파일'] * 20) + '.'
        for prefix in ('    <!-- header\n\n', '```markdown\n> ```\n```\n', '- 항목\n  ```\n  code\n'):
            self.assertIn('length', [item[1] for item in style.check(prefix + long_text, 'procedure')])

    def test_inline_code_does_not_trigger_form_warnings(self):
        for text in ('`에 의해` 표현을 고치세요.', '`닫고 여세요`를 입력하세요.'):
            self.assertEqual(style.check(text, 'procedure'), [])

    def test_leading_rule_and_label_do_not_hide_prose(self):
        text = '---\n참고: 단계 안내\n' + ' '.join(['파일'] * 20) + '.\n\n---'
        self.assertEqual(style.check(text, 'procedure')[0][1], 'length')

    def test_indented_code_after_quote_is_not_prose(self):
        text = '> 인용\n>\n    ' + ' '.join(['파일'] * 20) + '.'
        self.assertEqual(style.check(text, 'procedure'), [])
        text = '설명.\n\n    > 예시 출력\n    ' + ' '.join(['파일'] * 20) + '.'
        self.assertEqual(style.check(text, 'procedure'), [])

    def test_output_with_legacy_pipe_encoding(self):
        import os
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'input.md'
            path.write_text('파일에 의해 처리돼요.', encoding='utf-8')
            env = dict(os.environ, PYTHONIOENCODING='ascii')
            result = subprocess.run([sys.executable, str(SCRIPT), '--mode', 'procedure', '--', str(path)], capture_output=True, env=env)
            self.assertEqual(result.returncode, 0)
            self.assertIn('파일에 의해'.encode('utf-8'), result.stdout)

    def test_heuristics_and_markdown(self):
        text = '파일을 열고 저장하세요. 파일에 의해 처리되어진 결과.\n\n' + ' '.join(['문장입니다.'] * 7) + '\n\n```\n' + ' '.join(['파일'] * 30) + '.\n```'
        kinds = [warning[1] for warning in style.check(text, 'procedure')]
        self.assertIn('connected-instructions', kinds)
        self.assertIn('passive', kinds)
        self.assertIn('paragraph', kinds)
        self.assertNotIn('length', kinds)


if __name__ == '__main__':
    unittest.main()
