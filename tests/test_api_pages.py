"""Run the API stage generator against a local synchronous and asynchronous contract."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _common import PLUGINS


SCRIPT = PLUGINS / 'corthex' / 'skills' / 'corthex-contract' / 'scripts' / 'api-pages.py'


def response(media, value, description='Report request received', condition=None):
    example = {'value': value}
    if condition is not None:
        example['description'] = condition
    return {'description': description, 'content': {media: {'examples': {'case': example}}}}


def fixture():
    common_errors = {'bad_input': 400, 'sign_in': 401, 'forbidden': 403, 'internal': 500}
    errors = {**common_errors, 'not_found': 404, 'job_exists': 409, 'limit_reached': 409}
    catalog = {code: {'status': status, 'meaning': f'{code} condition', 'message': f'{code} message'}
               for code, status in errors.items()}

    def problem(code, condition=None):
        return response('application/problem+json', {'status': errors[code], 'code': code,
                        'title': catalog[code]['message'], 'traceId': 'trace_demo'}, condition=condition)

    shared = {str(status): problem(code) for code, status in common_errors.items() if status != 500}
    shared['default'] = problem('internal')
    job = {'jobId': 'job_demo', 'statusUrl': '/reports/job_demo'}
    accepted = response('application/json', job)
    accepted['headers'] = {'Callback-Location': {'schema': {'type': 'string', 'format': 'uri'},
                                                 'example': 'https://example.invalid/report-complete'}}
    accepted['content']['application/json']['schema'] = {
        'type': 'object', 'required': ['jobId', 'statusUrl'],
        'properties': {'jobId': {'type': 'string'}, 'statusUrl': {'type': 'string', 'format': 'uri-reference'}},
    }
    create = {'operationId': 'createReport', 'summary': '보고서 생성 요청',
              'x-corthex': {'id': 'API-002', 'spec': ['SPEC-002'], 'scope': '내 보고서', 'status': '검토 중',
                            'async': {'retry': '같은 작업 ID로 세 번까지 다시 전송함.'}},
              'requestBody': {'$ref': '#/components/requestBodies/CreateReport'},
              'responses': {'202': accepted, **shared,
                            '409': problem('job_exists', '같은 보고서를 처리 중임.')},
              'callbacks': {'completed': {'{$response.header.Callback-Location}': {
                  'post': {'summary': '보고서 완료 알림', 'responses': {'204': {'description': '수신함'}}}}}},
              }
    create['responses']['409']['content']['application/problem+json']['examples']['limit'] = {
        'value': {'status': 409, 'code': 'limit_reached', 'title': 'limit_reached message', 'traceId': 'trace_demo'},
        'description': '동시에 처리할 수 있는 작업 수를 넘김.',
    }
    lookup = {'operationId': 'readReport', 'summary': '보고서 상태 조회',
              'x-corthex': {'id': 'API-001', 'spec': ['SPEC-001'], 'scope': '내 보고서', 'status': '초안',
                            'permissions': '보고서 소유자', 'notes': ['완료된 작업의 상태도 조회할 수 있음.']},
              'parameters': [{'name': 'X-Request-ID', 'in': 'header', 'required': True,
                              'schema': {'type': 'string'}, 'example': 'request_demo', 'description': '요청 ID'}],
              'responses': {'200': response('application/json', {'status': 'completed'}),
                            '404': {'$ref': '#/components/responses/NotFound'}, **shared}}
    return {
        'openapi': '3.1.0', 'info': {'title': 'Reports', 'version': '1.0.0'},
        'paths': {'/reports': {'post': create}, '/reports/{jobId}': {
            'parameters': [{'name': 'jobId', 'in': 'path', 'required': True,
                            'schema': {'type': 'string'}, 'description': '조회할 작업 ID'}], 'get': lookup}},
        'security': [{'bearerAuth': []}],
        'components': {
            'securitySchemes': {'bearerAuth': {'type': 'http', 'scheme': 'bearer'}},
            'x-corthex': {'errors': catalog},
            'responses': {'NotFound': problem('not_found', '작업 ID가 없음.')},
            'requestBodies': {'CreateReport': {'required': True, 'content': {'application/json': {
                'schema': {'$ref': '#/components/schemas/NewReport'},
                'example': {'callbackId': 'endpoint_demo', 'options': {'format': 'csv'}},
            }}}},
            'schemas': {'NewReport': {'type': 'object', 'required': ['callbackId'], 'properties': {
                'callbackId': {'type': 'string', 'description': '등록한 완료 알림 대상 ID'},
                'options': {'type': 'object', 'required': ['format'], 'properties': {'format': {'type': 'string'}}},
            }}},
        },
    }


class ApiPagesTest(unittest.TestCase):
    def run_generator(self, document, args=()):
        return subprocess.run([sys.executable, str(SCRIPT), '-', '--language', 'ko', *args],
                              input=json.dumps(document), capture_output=True, text=True, check=False)

    def generate(self, document, args=()):
        result = self.run_generator(document, args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def assert_invalid(self, document, message, args=()):
        result = self.run_generator(document, args)
        self.assertEqual(result.returncode, 2)
        self.assertIn(message, result.stderr)
        self.assertEqual(result.stdout, '')

    def test_old_contracts_keep_their_status_value_under_the_new_contract_label(self):
        for language, old, current in (('en', 'Status', 'Contract status'), ('ko', '상태', '계약 상태')):
            with self.subTest(language=language):
                lookup, create = self.generate(fixture(), ('--language', language))['operations']
                self.assertEqual(lookup['properties'][current], '초안')
                self.assertEqual(create['properties'][current], '검토 중')
                self.assertIn(f'**{current}** · 초안', lookup['content'])
                self.assertNotIn(f'**{old}**', lookup['content'])
                self.assertNotIn('**진행 상태**', lookup['content'])
                self.assertNotIn(old, lookup['properties'])
                self.assertNotIn('Owner', lookup['properties'])

    def test_one_internal_contract_uses_the_same_operation_generator(self):
        document = fixture()
        lookup = document['paths']['/reports/{jobId}']['get']
        lookup['x-corthex'].update(id='IAPI-201', spec='SPEC-001', kind='read',
                                   caller='order-service', provider='stock-service', startedBy='API-101')
        rows = self.generate(document)['operations']
        self.assertEqual(rows[1]['properties']['ID'], 'IAPI-201')
        self.assertEqual(rows[1]['properties']['주 기능 ID'], 'SPEC-001')
        self.assertEqual(rows[1]['properties']['태그'], ['동기 API', '서버 간 API'])
        self.assertIn('**종류** · read', rows[1]['content'])
        self.assertIn('## 202 접수 응답', rows[0]['content'])
        document['paths']['/other/{jobId}'] = document['paths']['/reports/{jobId}']
        self.assert_invalid(document, 'duplicate operation ID: IAPI-201')

    def test_tags_cover_processing_and_internal_service_boundaries_in_both_languages(self):
        document = fixture()
        lookup = document['paths']['/reports/{jobId}']['get']
        create = document['paths']['/reports']['post']
        for internal, prefix, caller, provider in (
            (False, 'IAPI', 'orders', None),
            (False, 'IAPI', 'orders', ' orders '),
            (False, 'IAPI', ' ', 'worker'),
            (False, 'IAPI', ['orders'], 'worker'),
            (True, 'SERVICE-HTTP', 'orders', 'worker'),
        ):
            for index, operation in enumerate((lookup, create), 1):
                operation['x-corthex'].update(id=f'{prefix}-{index:03d}', caller=caller, provider=provider,
                                              startedBy='API-001')
            for language, label, expected, boundary in (
                ('en', 'Tags', ('Synchronous API', 'Asynchronous request'), 'Server-to-server API'),
                ('ko', '태그', ('동기 API', '비동기 요청'), '서버 간 API'),
            ):
                with self.subTest(language=language, prefix=prefix, caller=caller, provider=provider):
                    payload = self.generate(document, ('--language', language))
                    self.assertEqual(set(payload), {'operations', 'error_codes'})
                    self.assertEqual(len(payload['operations']), 2)
                    for operation, tag in zip(payload['operations'], expected):
                        self.assertEqual(operation['properties'][label], [tag] + ([boundary] if internal else []))
                        self.assertNotIn('Parent', operation['properties'])

    def test_existing_spec_lists_keep_their_values_and_team_drafts_still_generate(self):
        document = fixture()
        post = document['paths']['/reports']['post']
        post['description'] = 'Open: choose the owning behaviour'
        post['x-corthex']['spec'] = ['SPEC-002', 'SPEC-002', ' older name ']
        document['paths']['/reports/{jobId}']['get']['x-corthex']['spec'] = 'SPEC-001'
        catalog = document['components']['x-corthex']['errors']
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'project.json'
            enum = Path(temporary) / 'errors.json'
            enum.write_text(json.dumps([{'code': code, 'status': entry['status'], 'message': entry['message']}
                                        for code, entry in catalog.items()]), encoding='utf-8')
            for team in (None, {}, {'team': False}, {'team': 'true'}, {'team': True}):
                with self.subTest(team=team):
                    args = ()
                    if team is not None:
                        path.write_text(json.dumps(team), encoding='utf-8')
                        args = ('--project', str(path))
                    lookup, post_row = self.generate(document, args)['operations']
                    self.assertEqual(post_row['properties']['관련 기능 ID'], 'SPEC-002, SPEC-002,  older name ')
                    self.assertEqual(post_row['properties']['주 기능 ID'], '')
                    self.assertEqual(post_row['properties']['연동 기능 ID'], '')
                    self.assertNotIn('결정 필요', lookup['content'])
                    self.assertEqual('**주 기능** · 결정 필요' in post_row['content'], team == {'team': True})
            args += ('--language', 'en', '--error-enum', str(enum))
            self.assertIn('**Owning SPEC** · decision needed', self.generate(document, args)['operations'][1]['content'])
            enum.write_text('[]', encoding='utf-8')
            self.assert_invalid(document, 'ErrorCode drift', args)

    def test_owned_specs_and_operation_kind_in_both_languages(self):
        document = fixture()
        get = document['paths']['/reports/{jobId}']['get']['x-corthex']
        get.update(spec=' SPEC-001 ', also=['SPEC-003', ' SPEC-002 '], kind='transition')
        for language, labels in (
            ('en', ('Specification IDs', 'Owning SPEC ID', 'Linked SPEC IDs', 'Kind')),
            ('ko', ('관련 기능 ID', '주 기능 ID', '연동 기능 ID', '종류')),
        ):
            with self.subTest(language=language):
                owned, untyped = self.generate(document, ('--language', language))['operations']
                related, owner, linked, kind = labels
                self.assertEqual(list(owned['properties'])[-3:], [related, owner, linked])
                self.assertEqual(owned['properties'][related], 'SPEC-001, SPEC-003, SPEC-002')
                self.assertEqual(owned['properties'][owner], 'SPEC-001')
                self.assertEqual(owned['properties'][linked], 'SPEC-003, SPEC-002')
                summary = owned['content'].split('</callout>')[0]
                self.assertLess(summary.index(f'**{kind}** · transition'), summary.index(f'**{owner}**'))
                self.assertIn(f'**{linked}** · SPEC-003, SPEC-002', summary)
                self.assertNotIn(f'**{kind}**', untyped['content'])

    def test_rejects_bad_new_relationships_and_bad_settings(self):
        for fields in ({}, {'spec': []}, {'spec': [' ']}, {'spec': [7]},
                       {'spec': ['SPEC-001'], 'also': []}, {'spec': ''}, {'spec': 'older-name'},
                       {'spec': 'SPEC-001', 'also': 'SPEC-002'},
                       {'spec': 'SPEC-001', 'also': ['SPEC-002', 'SPEC-002']},
                       {'spec': 'SPEC-001', 'also': [' SPEC-001 ']},
                       {'spec': 'SPEC-001', 'also': ['other']},
                       {'spec': 'SPEC-001', 'kind': 'list'}, {'spec': 'SPEC-001', 'kind': None}):
            with self.subTest(fields=fields):
                document = fixture()
                marker = document['paths']['/reports/{jobId}']['get']['x-corthex']
                del marker['spec']
                marker.update(fields)
                self.assert_invalid(document, 'x-corthex.')
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'project.json'
            args = ('--project', str(path))
            self.assert_invalid(fixture(), 'Project JSON:', args)
            for text in ('[', '[]'):
                path.write_text(text, encoding='utf-8')
                self.assert_invalid(fixture(), 'Project JSON:', args)

    def test_operation_rows_contain_the_ordered_page_and_keep_all_errors(self):
        generated = self.generate(fixture())
        lookup, create = generated['operations']
        self.assertEqual([row['properties']['ID'] for row in (lookup, create)], ['API-001', 'API-002'])
        self.assertEqual(list(lookup['properties'])[:6], ['ID', '이름', '방식', '경로', '계약 상태', '오류'])
        self.assertEqual(list(lookup['properties'])[6], '태그')
        english = self.generate(fixture(), ('--language', 'en'))['operations'][0]['properties']
        self.assertEqual(list(english)[:7], ['ID', 'Name', 'Method', 'Path', 'Contract status', 'Errors', 'Tags'])
        self.assertEqual(lookup['properties']['오류'], '404: 작업 ID가 없음.')
        self.assertEqual(create['properties']['오류'],
                         '409: 같은 보고서를 처리 중임.\n409: 동시에 처리할 수 있는 작업 수를 넘김.')
        body = lookup['content']
        self.assertTrue(body.startswith('<callout icon="ℹ️" color="gray_bg">'))
        for value in ('GET /reports/{jobId}', '보고서 소유자 · bearerAuth', '내 보고서', 'SPEC-001', '초안'):
            self.assertIn(value, body.split('</callout>')[0])
        self.assertEqual([line[3:] for line in body.splitlines() if line.startswith('## ')],
                         ['Request 예시', 'Parameters', 'Response 성공 예시', '오류', '대표 오류', '비고·구현 규칙'])
        self.assertIn('Authorization: Bearer <token>', body)
        self.assertIn('X-Request-ID: request_demo', body)
        self.assertIn('| jobId | path | string | 예 | 조회할 작업 ID |', body)
        self.assertIn('| HTTP | 비즈니스 코드 | 메시지 | 발생 조건 |', body)
        for status in (400, 401, 403, 404, 500):
            self.assertIn(f'| {status} |', body)
        self.assertEqual(body.count('"traceId":'), 1)
        self.assertIn('**Content-Type** · application/problem+json\n\n```json\n{\n  "status": 404,', body)
        self.assertIn('나머지도 같은 형식.', body)
        self.assertTrue(body.endswith('- 완료된 작업의 상태도 조회할 수 있음.\n'))
        self.assertNotIn('예시 데이터', body)

    def test_202_shows_only_receipt_and_links_callback_and_retry_rules(self):
        template = (SCRIPT.parents[1] / 'references' / 'api.md').read_text(encoding='utf-8')
        async_template = template.split('The 202 operation pattern', 1)[1]
        self.assertIn('required: [callbackId]', async_template)
        self.assertIn('{$response.header.Callback-Location}', async_template)
        self.assertNotIn('{$request.body#/', async_template)

        document = fixture()
        post = document['paths']['/reports']['post']
        post['responses']['200'] = response('application/json', {'status': 'completed'})
        post['x-corthex']['notes'] = ['캐시된 보고서는 즉시 반환함.']
        generated = self.generate(document)['operations'][1]
        self.assertEqual(generated['properties']['태그'], ['비동기 요청'])
        body = generated['content']
        self.assertIn('Content-Type: application/json', body)
        self.assertIn('"callbackId": "endpoint_demo"', body)
        self.assertIn('| options.format | body | string | 조건부 |', body)
        self.assertIn('## 202 접수 응답', body)
        self.assertNotIn('HTTP 200', body)
        self.assertIn('캐시된 보고서는 즉시 반환함.', body)
        self.assertIn('"jobId": "job_demo"', body)
        self.assertIn('"statusUrl": "/reports/job_demo"', body)
        self.assertIn('완료 콜백 · completed · POST {\\$response.header.Callback-Location}', body)
        self.assertIn('재시도 · 같은 작업 ID로 세 번까지 다시 전송함.', body)

        del post['callbacks']
        self.assert_invalid(document, '202 response needs an OpenAPI completion callback')
        post['responses']['202'] = response('application/json', {'jobId': 'job_demo'})
        self.assert_invalid(document, '202 JSON example needs a job ID and status lookup URL')

    def test_composed_body_keeps_required_fields_and_labels_alternatives(self):
        document = fixture()
        schemas = document['components']['schemas']
        schemas['ServerMetadata'] = {'type': 'object', 'readOnly': True,
                                     'properties': {'reportId': {'type': 'string'}}}
        schemas['NewReport']['allOf'] = [{'$ref': '#/components/schemas/BaseReport'},
                                         {'required': ['reportFormat']}]
        schemas['BaseReport'] = {'type': 'object', 'required': ['metadata', 'id'], 'properties': {
            'reportFormat': {'type': 'string'},
            'metadata': {'allOf': [{'$ref': '#/components/schemas/ServerMetadata'}]},
            'id': {'type': 'string', 'readOnly': True},
            'callbackSecret': {'type': 'string', 'writeOnly': True},
        }}
        schemas['NewReport']['oneOf'] = [
            {'required': ['month'], 'properties': {'month': {'type': 'string', 'description': '조회 월'}}},
            {'required': ['week'], 'properties': {'week': {'type': 'integer', 'description': '조회 주'}}},
        ]
        schemas['NewReport']['anyOf'] = [{'properties': {'region': {'type': 'string'}}}]
        body = self.generate(document)['operations'][1]['content']
        self.assertIn('| callbackId | body | string | 예 |', body)
        self.assertIn('| reportFormat | body | string | 예 |', body)
        self.assertIn('| month | body | string | 조건부 | oneOf 1 · 조회 월 |', body)
        self.assertIn('| week | body | integer | 조건부 | oneOf 2 · 조회 주 |', body)
        self.assertIn('| region | body | string | 아니요 | anyOf 1 |', body)
        self.assertNotIn('| metadata', body)
        self.assertNotIn('| id | body', body)
        self.assertIn('| callbackSecret | body | string | 아니요 |', body)

    def test_request_uses_an_authenticated_alternative_and_unique_header_names(self):
        document = fixture()
        document['security'] = [{}, {'bearerAuth': [], 'sessionKey': [], 'queryKey': [], 'declaredKey': []}]
        document['components']['securitySchemes']['sessionKey'] = {
            'type': 'apiKey', 'in': 'cookie', 'name': 'demo-session',
        }
        document['components']['securitySchemes'].update({
            'queryKey': {'type': 'apiKey', 'in': 'query', 'name': 'demo+key'},
            'declaredKey': {'type': 'apiKey', 'in': 'query', 'name': 'clientKey'},
        })
        get = document['paths']['/reports/{jobId}']['get']
        get['parameters'].append({'name': 'authorization', 'in': 'header', 'schema': {'type': 'string'}})
        get['parameters'].append({'name': 'clientKey', 'in': 'query', 'schema': {'type': 'string'}})
        body = self.generate(document)['operations'][0]['content']
        self.assertIn('인증 없음 / bearerAuth + sessionKey + queryKey + declaredKey', body)
        self.assertEqual(body.lower().count('authorization:'), 1)
        self.assertIn('Cookie: demo-session=<key>', body)
        self.assertIn('GET /reports/{jobId}?demo%2Bkey=<key>&clientKey=<key>', body)
        self.assertIn('| demo+key | query | string | 조건부 | API 키 |', body)
        self.assertEqual(body.count('| clientKey | query | string | 조건부 | API 키 |'), 1)

        document['security'] = [{'queryKey': []}]
        body = self.generate(document)['operations'][0]['content']
        self.assertIn('| demo+key | query | string | 예 | API 키 |', body)

        document['security'] = [{'unknownScheme': []}]
        self.assert_invalid(document, "POST /reports: missing OpenAPI key 'unknownScheme'")

    def test_missing_enum_export_has_its_own_diagnostic(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'missing-error-enum.json'
            self.assert_invalid(fixture(), 'ErrorCode JSON export:', ('--error-enum', str(path)))

    def test_local_pointer_and_schema_examples_preserve_the_payload_media(self):
        document = fixture()
        post = document['paths']['/reports']['post']
        post['requestBody'] = {'$ref': '#/components/requestBodies/report%20~1~0options'}
        media = {'schema': {'type': ['string', 'null'], 'examples': ['report_demo']}}
        document['components']['requestBodies']['report /~options'] = {'content': {'application/json': media}}
        get = document['paths']['/reports/{jobId}']['get']
        get['responses']['200'] = response('text/csv', 'id,status\njob_demo,completed')
        lookup, create = self.generate(document)['operations']
        self.assertIn('```text\nid,status\njob_demo,completed\n```', lookup['content'])
        self.assertIn('```json\n"report_demo"\n```', create['content'])
        self.assertIn('| \\$ | body | string / null | 아니요 |', create['content'])

        document['openapi'] = '3.0.3'
        media['schema'] = {'type': 'string', 'nullable': True, 'example': 'report_demo'}
        create = self.generate(document)['operations'][1]
        self.assertIn('| \\$ | body | string / null | 아니요 |', create['content'])

    def test_catalog_is_sorted_and_enum_check_compares_both_directions(self):
        document = fixture()
        catalog = document['components']['x-corthex']['errors']
        exported = [{'code': code, 'status': entry['status'], 'message': entry['message']}
                    for code, entry in catalog.items()]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'error-enum.json'
            path.write_text(json.dumps(exported), encoding='utf-8')
            args = ('--error-enum', str(path))
            generated = self.generate(document, args)
            rows = [row['properties'] for row in generated['error_codes']]
            self.assertEqual([row['비즈니스 코드'] for row in rows], sorted(catalog))
            self.assertEqual({row['HTTP'] for row in rows if row['공통 여부'] == '__YES__'}, {400, 401, 403, 500})
            self.assertEqual({row['HTTP'] for row in rows if row['공통 여부'] == '__NO__'}, {404, 409})
            exported[0]['status'] = 422
            exported[1]['message'] += ' '
            del exported[2]
            exported.append({'code': 'extra_code', 'status': 418, 'message': 'Extra error'})
            path.write_text(json.dumps(exported), encoding='utf-8')
            self.assert_invalid(document, 'missing from ErrorCode: forbidden\nmissing from OpenAPI: extra_code\n'
                                          'HTTP or message differs: bad_input\nHTTP or message differs: sign_in', args)

    def test_alternate_error_fields_keep_the_table_and_render_the_authored_json(self):
        document = fixture()
        document['components']['x-corthex']['errorFields'] = {'status': 'http', 'code': 'reasonId'}
        lookup = document['paths']['/reports/{jobId}']['get']
        for code, reply in list(lookup['responses'].items()):
            if code.startswith('2') or '$ref' in reply:
                continue
            original = reply['content']['application/problem+json']['examples']['case']['value']
            lookup['responses'][code] = response('application/json', {'http': original['status'],
                                                                     'reasonId': original['code']})
        document['components']['responses']['NotFound'] = response(
            'application/json', {'http': 404, 'reasonId': 'not_found'}, condition='작업 ID가 없음.')
        del document['paths']['/reports']
        lookup = self.generate(document)['operations'][0]
        self.assertIn('| 404 | not\\_found | not\\_found message | 작업 ID가 없음. |', lookup['content'])
        self.assertIn('"reasonId": "not_found"', lookup['content'])
        self.assertNotIn('"traceId":', lookup['content'])
        self.assertEqual(lookup['properties']['오류'], '404: 작업 ID가 없음.')

    def test_missing_or_mismatched_source_data_blocks_output(self):
        doc = fixture()
        doc['components']['responses']['NotFound']['content']['application/problem+json']['examples']['case']['value']['status'] = 418
        self.assert_invalid(doc, '404 error example disagrees with the catalog HTTP for not_found')
        doc = fixture()
        doc['paths']['/reports']['post']['x-corthex']['id'] = 'API-001'
        self.assert_invalid(doc, 'duplicate operation ID: API-001')
        doc = fixture()
        doc['paths']['/reports']['post']['requestBody']['$ref'] = 'https://example.invalid/report.json'
        self.assert_invalid(doc, 'bundle referenced objects into the local OpenAPI document first')
