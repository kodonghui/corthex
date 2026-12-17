#!/usr/bin/env python3
"""Generate API pages and error-code rows from a local OpenAPI JSON document."""

import argparse
import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote


METHODS = ('get', 'put', 'post', 'delete', 'options', 'head', 'patch', 'trace', 'query')
TRACE_ID = re.compile(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]{1,6}')
KINDS = ('create', 'read', 'update', 'delete', 'transition')
COMMON_HTTP = {400, 401, 403, 500}
LABELS = {
    'en': {
        'summary': ('Method and path', 'Permissions', 'Scope', 'Specification IDs', 'Contract status'),
        'headings': ('Request example', 'Parameters', 'Success response', 'Accepted response',
                     'Errors', 'Representative error', 'Notes and implementation rules'),
        'parameters': ('Field', 'Location', 'Type', 'Required', 'Description'),
        'errors': ('HTTP', 'Business code', 'Message', 'Condition'),
        'operation': ('ID', 'Name', 'Method', 'Path', 'Contract status', 'Errors', 'Tags',
                      'Permissions', 'Scope', 'Specification IDs', 'Owning SPEC ID', 'Linked SPEC IDs'),
        'tags': ('Synchronous API', 'Asynchronous request', 'Server-to-server API'),
        'kind': 'Kind', 'owner_pending': 'Owning SPEC', 'decision_needed': 'decision needed',
        'catalog': ('Business code', 'HTTP', 'Message', 'Common'),
        'yes': 'Yes', 'no': 'No', 'conditional': 'Conditional', 'public': 'No authentication', 'no_body': 'No body',
        'api_key': 'API key',
        'same_shape': 'The remaining errors use the same format.',
        'callback': 'Completion callback', 'retry': 'Retry', 'none': 'None',
    },
    'ko': {
        'summary': ('방식·경로', '권한', '범위', '관련 기능 ID', '계약 상태'),
        'headings': ('Request 예시', 'Parameters', 'Response 성공 예시', '202 접수 응답',
                     '오류', '대표 오류', '비고·구현 규칙'),
        'parameters': ('필드', '위치', '타입', '필수', '설명'),
        'errors': ('HTTP', '비즈니스 코드', '메시지', '발생 조건'),
        'operation': ('ID', '이름', '방식', '경로', '계약 상태', '오류', '태그', '권한', '범위',
                      '관련 기능 ID', '주 기능 ID', '연동 기능 ID'),
        'tags': ('동기 API', '비동기 요청', '서버 간 API'),
        'kind': '종류', 'owner_pending': '주 기능', 'decision_needed': '결정 필요',
        'catalog': ('비즈니스 코드', 'HTTP', '메시지', '공통 여부'),
        'yes': '예', 'no': '아니요', 'conditional': '조건부', 'public': '인증 없음', 'no_body': '본문 없음',
        'api_key': 'API 키',
        'same_shape': '나머지도 같은 형식.', 'callback': '완료 콜백', 'retry': '재시도', 'none': '없음',
    },
}
MISSING = object()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError('non-finite JSON number')


def read_json(path, source):
    try:
        data = sys.stdin.buffer.read() if path == '-' else Path(path).read_bytes()
        return json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (OSError, UnicodeError, ValueError) as exc:
        reason = exc.strerror if isinstance(exc, OSError) else str(exc)
        raise ValueError(f'{source}: {reason}') from None


def required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} needs nonempty text')
    return value.strip()


def trace_id(value, field):
    ident = required_text(value, field)
    if not TRACE_ID.fullmatch(ident):
        raise ValueError(f'{field} must be a trace ID')
    return ident


def spec_links(meta):
    spec = meta.get('spec')
    if isinstance(spec, list):
        if 'also' in meta or not spec or not all(isinstance(ident, str) and ident.strip() for ident in spec):
            raise ValueError('x-corthex.spec needs a nonempty list of specification IDs without also')
        return '', [], spec
    owner = trace_id(spec, 'x-corthex.spec')
    also = meta.get('also', [])
    if not isinstance(also, list):
        raise ValueError('x-corthex.also must be a list of trace IDs')
    linked = [trace_id(value, 'x-corthex.also') for value in also]
    if owner in linked or len(linked) != len(set(linked)):
        raise ValueError('x-corthex.also must contain distinct IDs other than the owning SPEC')
    return owner, linked, [owner] + linked


def one_line(value):
    return ' '.join(value.split())


def inline(value):
    text = escape(one_line(str(value)), quote=False)
    return re.sub(r'([\\`*_~\[\]|$])', r'\\\1', text)


def fence(language, content):
    backticks = '`' * max(3, 1 + max((len(run) for run in re.findall(r'`+', content)), default=0))
    return f'{backticks}{language}\n{content}\n{backticks}'


def table(headings, rows):
    def line(cells):
        return '| ' + ' | '.join(map(inline, cells)) + ' |'

    return '\n'.join([line(headings), line(['---'] * len(headings))] + [line(row) for row in rows])


def required_label(needed, enclosing_required=True):
    if not needed:
        return 'no'
    return 'yes' if enclosing_required else 'conditional'


def error_catalog(components):
    entries = components.get('x-corthex', {}).get('errors', {})
    catalog = {}
    for code, entry in sorted(entries.items()):
        required_text(code, 'error code')
        status = entry.get('status')
        if type(status) is not int or not 400 <= status <= 599:
            raise ValueError(f'{code} must have an HTTP error status (400–599)')
        required_text(entry.get('message'), f'{code} message')
        catalog[code] = (status, entry['message'],
                         required_text(entry.get('meaning'), f'{code} meaning'))
    return catalog


def check_error_enum(catalog, exported):
    """Compare public values emitted by the running backend's actual ErrorCode enum."""
    actual = {}
    if not isinstance(exported, list):
        raise ValueError('the ErrorCode export must be an array of code, status and message objects')
    for row in exported:
        code = required_text(row.get('code'), 'ErrorCode code')
        status = row.get('status')
        message = row.get('message')
        if code in actual or type(status) is not int or not isinstance(message, str):
            raise ValueError(f'invalid or duplicate ErrorCode entry: {code}')
        actual[code] = (status, message)
    differences = [f'missing from ErrorCode: {code}' for code in sorted(catalog.keys() - actual.keys())]
    differences += [f'missing from OpenAPI: {code}' for code in sorted(actual.keys() - catalog.keys())]
    differences += [f'HTTP or message differs: {code}' for code in sorted(actual.keys() & catalog.keys())
                    if actual[code] != catalog[code][:2]]
    if differences:
        raise ValueError('ErrorCode drift\n' + '\n'.join(differences))


class OpenAPI:
    def __init__(self, document, team=False):
        self.document = document
        self.team = team
        self.components = document.get('components', {})
        self.catalog = error_catalog(self.components)
        fields = self.components.get('x-corthex', {}).get('errorFields', {})
        self.error_status = required_text(fields.get('status', 'status'), 'errorFields.status')
        self.error_code = required_text(fields.get('code', 'code'), 'errorFields.code')
        if self.error_status == self.error_code:
            raise ValueError('errorFields must name distinct status and code properties')

    def resolve(self, value):
        """Resolve local JSON Pointers. Return their trail for walking recursive schemas."""
        trail = set()
        while isinstance(value, dict) and '$ref' in value:
            ref = value['$ref']
            if not isinstance(ref, str) or not ref.startswith('#/'):
                raise ValueError('bundle referenced objects into the local OpenAPI document first')
            if ref in trail:
                raise ValueError('circular OpenAPI reference')
            trail.add(ref)
            target = self.document
            try:
                for part in unquote(ref[2:]).split('/'):
                    key = part.replace('~1', '/').replace('~0', '~')
                    target = target[int(key)] if isinstance(target, list) else target[key]
            except (KeyError, IndexError, TypeError, ValueError):
                raise ValueError('unresolved local OpenAPI reference') from None
            siblings = {key: val for key, val in value.items() if key != '$ref'}
            value = dict(target, **siblings) if siblings and isinstance(target, dict) else target
        return value, trail

    def object(self, value):
        resolved, _ = self.resolve(value)
        if not isinstance(resolved, dict):
            raise ValueError('expected an OpenAPI object')
        return resolved

    def examples(self, obj, include_schema=True):
        examples = [self.object(example) for example in obj.get('examples', {}).values()]
        if 'example' in obj:
            yield obj['example'], ''
        for example in examples:
            if 'value' not in example:
                raise ValueError('use embedded OpenAPI examples with a value')
            yield example['value'], example.get('description') or example.get('summary') or ''
        if include_schema and 'example' not in obj and not examples:
            schema, _ = self.resolve(obj.get('schema', {}))
            if isinstance(schema, dict):
                if 'example' in schema:
                    yield schema['example'], ''
                else:
                    for value in schema.get('examples', []):
                        yield value, ''

    def schema_parts(self, schema, seen):
        """Yield the conjuncts of a schema and the references already on each path."""
        schema, trail = self.resolve(schema)
        if not isinstance(schema, dict) or trail & seen:
            return
        seen = seen | trail
        yield schema, seen
        for part in schema.get('allOf', []):
            yield from self.schema_parts(part, seen)

    def schema_type(self, schema):
        schema, _ = self.resolve(schema)
        if not isinstance(schema, dict):
            return 'any' if schema else 'never'
        parts = [part for part, _ in self.schema_parts(schema, frozenset())]
        kind = next((part['type'] for part in parts if 'type' in part), None)
        if kind:
            kinds = kind if isinstance(kind, list) else [kind]
            if 'null' not in kinds and any(part.get('nullable') is True for part in parts):
                kinds = kinds + ['null']
            return ' / '.join(kinds)
        return 'object' if any('properties' in part for part in parts) else '—'

    def body_fields(self, schema, enclosing_required, prefix='', seen=frozenset(), variant=''):
        parts = list(self.schema_parts(schema, seen))
        fields = {}
        required = set()
        for part, ancestry in parts:
            required.update(part.get('required', []))
            for name, prop in part.get('properties', {}).items():
                fields.setdefault(name, []).append((prop, ancestry))
        for name, definitions in fields.items():
            field = f'{prefix}.{name}' if prefix else name
            props, ancestors = zip(*definitions)
            prop = props[0] if len(props) == 1 else {'allOf': props}
            ancestry = frozenset.intersection(*ancestors)
            prop_parts = [part for part, _ in self.schema_parts(prop, frozenset())]
            if any(part.get('readOnly') is True for part in prop_parts):
                continue
            desc = next((part['description'] for part in prop_parts if part.get('description')), '')
            desc = ' · '.join(part for part in (variant, desc) if part)
            mandatory = name in required
            yield field, 'body', self.schema_type(prop), required_label(mandatory, enclosing_required), desc
            yield from self.body_fields(prop, mandatory and enclosing_required, field, ancestry, variant)
        for part, ancestry in parts:
            if 'items' in part:
                yield from self.body_fields(part['items'], False, prefix + '[]', ancestry, variant)
            for keyword in ('oneOf', 'anyOf'):
                for index, option in enumerate(part.get(keyword, []), start=1):
                    branch = f'{variant} / {keyword} {index}' if variant else f'{keyword} {index}'
                    yield from self.body_fields(option, False, prefix, ancestry, branch)

    def media(self, content, preferred='application/json'):
        name = next((item for item in (preferred, 'application/json') if item in content), None)
        if name is None:
            name = next((item for item in content if is_json(item)), next(iter(content), None))
        return (name, self.object(content[name])) if name else (None, {})

    def parameters(self, path_item, operation):
        result = {}
        for value in path_item.get('parameters', []) + operation.get('parameters', []):
            param = self.object(value)
            name = param['name'].lower() if param['in'] == 'header' else param['name']
            result[param['in'], name] = param
        return result.values()

    def security(self, operation, labels):
        requirements = operation.get('security', self.document.get('security', []))
        if not requirements:
            return labels['public'], {}, {}
        names = [' + '.join(f'{name} ({", ".join(scopes)})' if scopes else name
                            for name, scopes in requirement.items()) or labels['public']
                 for requirement in requirements]
        headers = {}
        cookies = []
        query_keys = {}
        for name in next((requirement for requirement in requirements if requirement), {}):
            scheme = self.object(self.components.get('securitySchemes', {})[name])
            http_scheme = scheme.get('scheme', '').lower()
            if scheme.get('type') in ('oauth2', 'openIdConnect') or http_scheme == 'bearer':
                headers['Authorization'] = 'Bearer <token>'
            elif http_scheme == 'basic':
                headers['Authorization'] = 'Basic <credentials>'
            elif scheme.get('type') == 'apiKey':
                key = scheme['name']
                where = scheme['in']
                if where == 'header':
                    headers[key] = '<key>'
                elif where == 'cookie':
                    cookies.append(f'{key}=<key>')
                elif where == 'query':
                    query_keys[key] = 'yes' if all(name in group for group in requirements) else 'conditional'
        if cookies:
            headers['Cookie'] = '; '.join(cookies)
        return ' / '.join(names), headers, query_keys

    def request(self, method, path, path_item, operation, headers, query_keys, labels):
        rows = []
        headers = {name.lower(): (name, value) for name, value in headers.items()}
        documented_keys = set()
        for param in self.parameters(path_item, operation):
            loc, name = param['in'], param['name']
            media, media_obj = self.media(param.get('content', {}))
            schema = media_obj.get('schema', {}) if media else param.get('schema', {})
            needed = required_label(loc == 'path' or param.get('required'))
            description = param.get('description', '')
            if loc == 'query' and name in query_keys:
                documented_keys.add(name)
                needed = 'yes' if needed == 'yes' else query_keys[name]
                description = description or labels['api_key']
            rows.append((name, loc, self.schema_type(schema), needed, description))
            if loc == 'header':
                example, _ = next(self.examples(media_obj if media else param), (MISSING, ''))
                value = f'<{name}>' if example is MISSING else (example if isinstance(example, str)
                                                                else json.dumps(example, ensure_ascii=False))
                headers.setdefault(name.lower(), (name, one_line(value)))
        rows.extend((key, 'query', 'string', needed, labels['api_key']) for key, needed in query_keys.items()
                    if key not in documented_keys)
        body = self.object(operation.get('requestBody', {}))
        media, content = self.media(body.get('content', {}))
        message = f'{method} {path}'
        if query_keys:
            message += '?' + '&'.join(f'{quote(key, safe="")}=<key>' for key in query_keys)
        example = None
        if media:
            headers['content-type'] = ('Content-Type', media)
            value = self.first_example(content, 'request body')
            example = render_example(media, value)
            schema = content.get('schema', {})
            fields = list(self.body_fields(schema, body.get('required', False)))
            if not fields or not body.get('required'):
                rows.append(('$', 'body', self.schema_type(schema), required_label(body.get('required')),
                             body.get('description', '')))
            rows.extend(fields)
        message += ''.join(f'\n{name}: {value}' for name, value in headers.values())
        return fence('http', message), example, rows

    def errors(self, responses):
        errors = []
        for status, response in responses.items():
            if status != 'default' and not re.fullmatch(r'[45](?:[0-9]{2}|XX)', status):
                continue
            content = response.get('content', {})
            media_types = sorted((media for media in content if is_json(media)),
                                 key=lambda media: media != 'application/problem+json')
            examples = [(media, value, condition) for media in media_types
                        for value, condition in self.examples(self.object(content[media]), include_schema=False)]
            if not examples:
                raise ValueError(f'{status} needs an embedded error JSON example')
            for media, value, condition in examples:
                code = value.get(self.error_code) if isinstance(value, dict) else None
                if not isinstance(code, str) or code not in self.catalog:
                    raise ValueError(f'{status} error example has an unregistered business code')
                http, message, meaning = self.catalog[code]
                covers_status = status in (str(http), 'default', f'{http // 100}XX')
                example_status = value.get(self.error_status)
                if type(example_status) is not int or example_status != http or not covers_status:
                    raise ValueError(f'{status} error example disagrees with the catalog HTTP for {code}')
                errors.append(((http, code, message, one_line(condition or meaning)), media, value))
        return sorted(errors, key=lambda error: error[0][:2])

    def first_example(self, content, field):
        value, _ = next(self.examples(content), (MISSING, ''))
        if value is MISSING:
            raise ValueError(f'{field} needs an embedded OpenAPI example')
        return value

    def successes(self, responses, async_rules, labels):
        statuses = ['202'] if '202' in responses else sorted(status for status in responses
                                                            if re.fullmatch(r'2(?:[0-9]{2}|XX)', status))
        if not statuses:
            raise ValueError('operation needs a documented success response')
        for status in statuses:
            response = responses[status]
            media, content = self.media(response.get('content', {}))
            yield f'**HTTP {status}** · {inline(response.get("description", ""))}' + (f' · {inline(media)}' if media else '')
            value = self.first_example(content, status + ' response') if media else MISSING
            if status == '202':
                job = required_text(async_rules.get('jobIdField', 'jobId'), 'job ID field')
                url = required_text(async_rules.get('statusUrlField', 'statusUrl'), 'lookup URL field')
                if (not media or not is_json(media) or not isinstance(value, dict) or job == url
                        or type(value.get(job)) not in (int, str) or not str(value[job]).strip()
                        or not isinstance(value.get(url), str) or not value[url].strip()):
                    raise ValueError('202 JSON example needs a job ID and status lookup URL')
            yield render_example(media, value) if media else labels['no_body']

    def callbacks(self, operation):
        for name, candidate in operation.get('callbacks', {}).items():
            for expression, path_item in self.object(candidate).items():
                if expression.startswith('x-'):
                    continue
                for method, callback in self.object(path_item).items():
                    if method in METHODS:
                        desc = callback.get('summary') or callback.get('description')
                        yield f'{name} · {method.upper()} {expression}' + (f' · {desc}' if desc else '')

    def page(self, method, path, path_item, operation, labels):
        meta = operation.get('x-corthex', {})
        ident = trace_id(meta.get('id'), 'x-corthex.id')
        owner, linked, related = spec_links(meta)
        kind = meta.get('kind')
        if 'kind' in meta and kind not in KINDS:
            raise ValueError('x-corthex.kind is invalid')
        scope = required_text(meta.get('scope'), 'x-corthex.scope')
        status = required_text(meta.get('status'), 'x-corthex.status')
        permissions, headers, query_keys = self.security(operation, labels)
        if meta.get('permissions'):
            permissions = required_text(meta['permissions'], 'x-corthex.permissions') + ' · ' + permissions
        related_ids, linked_ids = ', '.join(related), ', '.join(linked)
        method_label, permission_label, scope_label, related_label, status_label = labels['summary']
        method_path = f'{method} {path}'
        summary = [(method_label, method_path), (permission_label, permissions), (scope_label, scope)]
        if kind:
            summary.append((labels['kind'], kind))
        if owner:
            owner_label, linked_label = labels['operation'][-2:]
            summary.extend([(owner_label, owner), (linked_label, linked_ids or labels['none'])])
        else:
            summary.append((related_label, related_ids))
            if self.team:
                summary.append((labels['owner_pending'], labels['decision_needed']))
        summary.append((status_label, status))
        summary_lines = [f'**{label}** · {inline(value)}' for label, value in summary]
        request, body, parameters = self.request(method, path, path_item, operation, headers, query_keys, labels)
        responses = {code: self.object(value) for code, value in operation.get('responses', {}).items()}
        async_rules = meta.get('async', {})
        asynchronous = '202' in responses
        if async_rules and not asynchronous:
            raise ValueError('x-corthex.async needs a 202 response')
        (request_heading, parameter_heading, success_heading, accepted_heading,
         errors_heading, representative, notes_heading) = labels['headings']
        parameter_rows = [(field, loc, kind, labels[needed], desc)
                          for field, loc, kind, needed, desc in parameters]
        sections = [f'<callout icon="ℹ️" color="gray_bg">\n' + '\\\n'.join(summary_lines) + '\n</callout>',
                    '## ' + request_heading, request, body if body is not None else labels['no_body'],
                    '## ' + parameter_heading, table(labels['parameters'], parameter_rows) if parameters else labels['none'],
                    '## ' + (accepted_heading if asynchronous else success_heading)]
        sections.extend(self.successes(responses, async_rules, labels))
        errors = self.errors(responses)
        error_rows = list(dict.fromkeys(row for row, _, _ in errors))
        sections.extend(['## ' + errors_heading, table(labels['errors'], error_rows) if error_rows else labels['none']])
        local_errors = [row for row in error_rows if row[0] not in COMMON_HTTP]
        if errors:
            _, media, value = next((error for error in errors if error[0][0] not in COMMON_HTTP), errors[0])
            sections.extend(['## ' + representative, f'**Content-Type** · {inline(media)}',
                             render_example(media, value), labels['same_shape']])
        notes = meta.get('notes', [])
        if not isinstance(notes, list):
            raise ValueError('x-corthex.notes must be a list of implementation rules')
        notes = [required_text(note, 'implementation rule') for note in notes]
        if asynchronous:
            callbacks = list(self.callbacks(operation))
            if not callbacks:
                raise ValueError('202 response needs an OpenAPI completion callback')
            retry = required_text(async_rules.get('retry'), 'x-corthex.async.retry')
            notes += [f'{labels["callback"]} · {callback}' for callback in callbacks]
            notes.append(f'{labels["retry"]} · {retry}')
        sections += ['## ' + notes_heading, '\n'.join(f'- {inline(note)}' for note in notes) or labels['none']]
        error_property = '\n'.join(dict.fromkeys(f'{http}: {condition}' for http, _, _, condition in local_errors))
        name = operation.get('summary') or method_path
        sync_tag, async_tag, server_tag = labels['tags']
        tags = [async_tag if asynchronous else sync_tag]
        caller, provider = meta.get('caller'), meta.get('provider')
        if isinstance(caller, str) and isinstance(provider, str):
            caller, provider = caller.strip(), provider.strip()
            if caller and provider and caller != provider:
                tags.append(server_tag)
        values = (ident, name, method, path, status, error_property, tags, permissions, scope,
                  related_ids, owner, linked_ids)
        return {'properties': dict(zip(labels['operation'], values)), 'content': '\n\n'.join(sections) + '\n'}

    def pages(self, labels):
        operations = {}
        for path, candidate in self.document.get('paths', {}).items():
            if not path.startswith('/'):
                continue
            path_item = self.object(candidate)
            for method, operation in path_item.items():
                if method not in METHODS:
                    continue
                try:
                    row = self.page(method.upper(), path, path_item, self.object(operation), labels)
                    ident = row['properties']['ID']
                    if ident in operations:
                        raise ValueError(f'duplicate operation ID: {ident}')
                    operations[ident] = row
                except ValueError as exc:
                    raise ValueError(f'{method.upper()} {path}: {exc}') from None
                except KeyError as exc:
                    raise ValueError(f'{method.upper()} {path}: missing OpenAPI key {exc}') from None
                except (TypeError, AttributeError, RecursionError):
                    raise ValueError(f'{method.upper()} {path}: invalid OpenAPI object') from None
        error_codes = []
        for code, (http, message, _) in self.catalog.items():
            checkbox = '__YES__' if http in COMMON_HTTP else '__NO__'
            error_codes.append({'properties': dict(zip(labels['catalog'], (code, http, message, checkbox)))})
        return {'operations': [operations[key] for key in sorted(operations)], 'error_codes': error_codes}


def is_json(media):
    name = media.split(';', 1)[0].strip().lower()
    return name == 'application/json' or name.endswith('+json')


def render_example(media, value):
    if not is_json(media) and isinstance(value, str):
        return fence('text', value)
    return fence('json', json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('openapi', help='UTF-8 OpenAPI JSON file, or - for stdin')
    parser.add_argument('--language', choices=LABELS, default='en', help='page labels and property names')
    parser.add_argument('--project', type=Path, help='project settings JSON for team draft labels')
    parser.add_argument('--error-enum', type=Path, help='JSON export of the backend ErrorCode enum')
    args = parser.parse_args()
    try:
        document = read_json(args.openapi, 'OpenAPI JSON (serialize YAML to JSON first)')
        if not isinstance(document, dict) or not str(document.get('openapi', '')).startswith('3.'):
            raise ValueError('expected an OpenAPI 3 document')
        settings = read_json(args.project, 'Project JSON') if args.project is not None else {}
        if not isinstance(settings, dict):
            raise ValueError('Project JSON: expected an object')
        source = OpenAPI(document, team=settings.get('team') is True)
        if args.error_enum:
            check_error_enum(source.catalog, read_json(args.error_enum, 'ErrorCode JSON export'))
        pages = source.pages(LABELS[args.language])
        print(json.dumps(pages, indent=2))  # ASCII JSON is portable even on non-UTF-8 consoles.
    except (KeyError, AttributeError, TypeError, RecursionError):
        parser.exit(2, 'Invalid OpenAPI or ErrorCode object. Check the API reference for the input fields.\n')
    except ValueError as exc:
        parser.exit(2, f'{exc}\n')


if __name__ == '__main__':
    main()
