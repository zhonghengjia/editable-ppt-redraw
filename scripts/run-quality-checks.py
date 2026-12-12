#!/usr/bin/env python3
"""Run applicable local audits without certifying unperformed visual review."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), SCRIPTS / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_checks(artifact, manifest_path=None, layout_path=None, expected_path=None, profile=None,
               render_evidence=None, node=None, office_evidence=None, clearance_review=None,
               native_plan=None, native_reference=None):
    artifact = Path(artifact)
    checks = []
    manifest = {}

    def record(name, status, detail=None, required=True):
        checks.append({'check': name, 'status': status, 'required_for_automation': required,
                       'detail': detail})

    def audited(name, action, required=True):
        try:
            report = action()
            failed = (report.get('valid') is False or report.get('ok') is False or
                      bool(report.get('issues') or report.get('errors') or report.get('risks')) or
                      bool(report.get('totals', {}).get('blocking_risks')))
            state = 'FAIL' if failed else ('NOT_VERIFIED' if report.get('unverified') else 'PASS')
            record(name, state, report, required)
            return report
        except Exception as exc:
            # A failed prerequisite stays visible; never silently skip the audit.
            record(name, 'NOT_VERIFIED', {'exception': type(exc).__name__, 'reason': str(exc)}, required)
            return None

    digest = None
    try:
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        record('artifact_read', 'PASS', {'bytes': artifact.stat().st_size, 'sha256': digest})
    except OSError as exc:
        record('artifact_read', 'FAIL', str(exc))

    if manifest_path:
        try:
            manifest_path = Path(manifest_path)
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            if not isinstance(manifest, dict):
                raise ValueError('manifest must be an object')
            audited('manifest', lambda: load('validate-visual-manifest').validate_manifest(manifest))
        except (OSError, ValueError) as exc:
            manifest = {}
            record('manifest', 'FAIL', str(exc))
    selected = profile or manifest.get('execution_profile', 'standard')
    if selected not in ('fast', 'standard', 'dense'):
        record('execution_profile', 'FAIL', 'unsupported execution profile')
    if not manifest_path:
        record('manifest', 'NOT_VERIFIED' if selected == 'dense' else 'NOT_APPLICABLE',
               'dense requires a manifest; other profiles may use working notes', selected == 'dense')

    pptx = artifact.suffix.lower() == '.pptx'
    if (native_plan or native_reference) and (not pptx or not native_plan):
        record('native_plan','FAIL','native plan requires a PPTX and a plan file')
    scene = None
    if pptx:
        package = load('audit-pptx-editability')
        if native_plan:
            audited('native_plan',lambda: load('native_revision').review(
                artifact, native_plan, package.slide_parts_in_order, native_reference))
        audited('editability', lambda: package.audit_pptx(
            artifact, .8, source_inventory=manifest.get('source_inventory', []),
            component_manifest=manifest, manifest_path=manifest_path))
        if manifest.get('construction') and any(
                isinstance(i, dict) and i.get('construction') and 'output_id' in i
                for i in manifest.get('source_inventory', [])):
            scene = load('scene_readback')
            audited('authored_scene', lambda: scene.audit(artifact, manifest, package.slide_parts_in_order))
    else:
        module = load('audit-editable-source')
        fmt = module.detect_format(artifact, None)
        if fmt in module.SUPPORTED:
            audited('editable_source', lambda: getattr(module, 'audit_' + fmt)(artifact))
            if fmt in ('mermaid', 'graphviz'):
                record('native_parser', 'NOT_VERIFIED', 'lexical inspection is not a native Mermaid/Graphviz parse')
        else:
            record('editable_source', 'NOT_VERIFIED', 'no supported auditor for this file type')

    if manifest.get('editing_policy') == 'hybrid':
        if not pptx:
            record('component_assets', 'NOT_VERIFIED', 'PPTX component package audit is not implemented for this format')
        record('component_visual_review', 'NOT_VERIFIED',
               'Review each asset/instance against its comparison contract, invariants, light/dark/actual backgrounds and final-size render; no machine sign-off is inferred.', False)

    # One validated envelope is reused by the layout adapter, clearance and HTML.
    # Explicit --layout remains authoritative: invalid supplied layouts are not
    # silently replaced with another evidence source.
    office_module = load('office_evidence') if pptx and office_evidence else None
    office_snapshot = office_module.read(artifact, office_evidence, digest) if office_module else None
    inventory = manifest.get('source_inventory', [])
    if pptx and isinstance(inventory,list):
        unresolved=[i.get('id') for i in inventory if isinstance(i,dict) and 'surface_editing' in i
                    and (not scene or not i.get('construction') or 'output_id' not in i)]
        if unresolved:
            record('surface_editing','NOT_VERIFIED',{'unresolved_units':unresolved})
    isolation = [item for item in inventory if isinstance(item, dict) and 'isolated_checks' in item] if isinstance(inventory, list) else []
    if pptx and isolation:
        audited('isolated_units', lambda: load('isolated_units').audit(isolation, office_snapshot))
    if office_snapshot is not None and isinstance(inventory, list):
        authored_text = [item for item in inventory
                         if isinstance(item, dict) and isinstance(item.get('construction'), dict)
                         and item['construction'].get('kind') == 'text']
        if authored_text:
            audited('office_text_layout', lambda: office_module.text_layout(office_snapshot, authored_text),
                    required=False)
            # An observed defect matters even if unsupported text elsewhere
            # prevents a complete Office layout measurement.
            checks[-1]['required_for_automation'] = checks[-1]['status'] == 'FAIL'
    authored_tables = [item for item in (inventory if isinstance(inventory, list) else [])
                       if isinstance(item, dict) and isinstance(item.get('construction'), dict)
                       and item['construction'].get('kind') == 'table']
    if pptx and authored_tables:
        if office_snapshot is None:
            record('office_table_layout', 'NOT_VERIFIED', 'PowerPoint track measurements not supplied', False)
        else:
            audited('office_table_layout', lambda: office_module.table_layout(
                office_snapshot, authored_tables, manifest['canvas']))
    layouts = None
    layout_source = None
    if layout_path:
        try:
            paths = load('audit-diagram-grammar').layout_files(Path(layout_path))
            layouts = [json.loads(path.read_text(encoding='utf-8')) for path in paths]
            if not layouts or any(not isinstance(d, dict) for d in layouts):
                raise ValueError('no layout objects')
            if any(d.get('artifact_sha256') != digest for d in layouts):
                record('layout_provenance', 'NOT_VERIFIED', 'each reopened layout must record matching artifact_sha256')
                layouts = None
            else:
                record('layout_provenance', 'PASS', {'documents': len(layouts)})
                layout_source = 'provided_layout'
        except (OSError, ValueError) as exc:
            record('layout_read', 'FAIL', str(exc))
            layouts = None
    elif office_snapshot is not None and 'diagram_grammar' in manifest:
        adapted = office_module.layouts(office_snapshot, manifest.get('canvas'))
        scoped = office_module.grammar_scope(adapted, manifest['diagram_grammar'])
        detail = {'source': 'validated_office_evidence', 'documents': len(adapted['documents']),
                  'adapter_status': adapted['status'], 'contract_scope_status': scoped['status'],
                  'unverified': scoped['unverified'], 'unselected_limitations': scoped['unselected_limitations'],
                  'claim_boundary': 'Office extents and final-package types/native bindings; no inferred routes, ports or glyph masks.'}
        if scoped['status'] == 'BOUND':
            layouts = scoped['documents']
            layout_source = 'office_evidence'
            record('layout_provenance', 'PASS', detail)
        else:
            record('layout_provenance', 'NOT_VERIFIED', detail)

    if 'diagram_grammar' in manifest:
        if layouts is None:
            record('diagram_grammar', 'NOT_VERIFIED', 'reopened layout required')
        else:
            audited('diagram_grammar', lambda: load('audit-diagram-grammar').audit_grammar(manifest, layouts))
    else:
        record('diagram_grammar', 'NOT_APPLICABLE', 'no declared grammar; visual review still checks diagram family', False)

    if 'typography_hierarchy' in manifest:
        module = load('audit-typography-hierarchy')
        if pptx:
            audited('typography', lambda: module.audit_typography(manifest, [{'elements': module.collect_pptx_elements(artifact)[0]}]))
        elif layouts is not None:
            audited('typography', lambda: module.audit_typography(manifest, layouts))
        else:
            record('typography', 'NOT_VERIFIED', 'resolved per-run layout required')
    else:
        record('typography', 'NOT_APPLICABLE', 'no declared hierarchy', False)

    if 'curve_fidelity' in manifest:
        if pptx:
            audited('curves', lambda: load('audit-curve-fidelity').audit_curve_fidelity(manifest, manifest_path, artifact))
        else:
            record('curves', 'NOT_VERIFIED', 'native curve auditor supports PPTX only')
    else:
        record('curves', 'NOT_APPLICABLE', 'no declared curves', False)

    appearance_needed = ('appearance_fidelity' in manifest or manifest.get('editing_policy') == 'hybrid'
                         or (isinstance(inventory, list) and any(isinstance(i, dict) and i.get('appearance_sensitive') is True for i in inventory)))
    if appearance_needed:
        audited('appearance_fidelity', lambda: load('appearance_fidelity').audit(
            artifact, manifest, manifest_path, render_evidence))
    else:
        record('appearance_fidelity', 'NOT_APPLICABLE', 'no declared appearance-sensitive items; source inventory and manual review still required', False)
    sensitive = isinstance(inventory, list) and any(isinstance(item, dict) and (item.get('fidelity_sensitive') is True or item.get('structure_sensitive') is True)
                                                   for item in inventory)
    if 'regional_fidelity' in manifest or sensitive:
        audited('regional_fidelity', lambda: load('component_fidelity').audit_fidelity(
            artifact, manifest, manifest_path, render_evidence, node))
    else:
        record('regional_fidelity', 'NOT_APPLICABLE', 'no declared regions; manual source inventory remains required', False)

    if 'surface_relations' in manifest or (isinstance(inventory, list) and any(isinstance(i, dict) and i.get('surface_detail') is True for i in inventory)):
        audited('surface_relations', lambda: load('surface_relations').audit(artifact, manifest, manifest_path))
    else:
        record('surface_relations', 'NOT_APPLICABLE', 'no declared surface details; manual source coverage still required', False)

    if 'text_clearance' in manifest:
        module = load('text_clearance')
        clearance = audited('text_clearance', lambda: module.audit(artifact, manifest, office_evidence, office_snapshot))
        if clearance_review:
            try:
                if clearance is None:raise ValueError('clearance prerequisite did not run')
                review = module.write_review(clearance,artifact,manifest,office_evidence,clearance_review,office_snapshot)
                record('clearance_review', 'PASS', {'path':review}, False)
            except (OSError,ValueError,KeyError,TypeError) as exc:
                record('clearance_review', 'NOT_VERIFIED', str(exc), False)
    elif pptx and selected == 'dense' and isinstance(inventory, list) and any(isinstance(i,dict) and i.get('role') == 'text' for i in inventory):
        record('text_clearance', 'NOT_VERIFIED', 'dense text-bearing PPTX requires label/obstacle clearance contract')
    else:
        record('text_clearance', 'NOT_APPLICABLE', 'no declared clearance; visible text still requires render review', False)

    native = None
    if pptx:
        def connections():
            expected = json.loads(Path(expected_path).read_text(encoding='utf-8')) if expected_path else []
            if scene:
                for link in scene.links(inventory):
                    if link not in expected:
                        expected.append(link)
            return load('audit-pptx-connections').audit(artifact, bool(expected_path), expected)
        native = audited('native_connections', connections)
        if native and native.get('geometry_unverified'):
            record('native_connection_geometry', 'NOT_VERIFIED', native['geometry_unverified'])
    elif expected_path:
        record('native_connections', 'NOT_VERIFIED', 'expected-connections applies to PPTX only')
    grammar = manifest.get('diagram_grammar')
    routing = grammar.get('routing') if isinstance(grammar, dict) else None
    if routing == 'orthogonal' and not (native and native.get('geometry_complete')):
        if layouts is None:
            record('orthogonal_routes', 'NOT_VERIFIED', 'reopened routed layout required')
        elif layout_source == 'office_evidence':
            record('orthogonal_routes', 'NOT_VERIFIED',
                   'Office extents/bindings do not provide explicit routed segments. Native connector geometry remains in native_connections; supply a reopened routed layout for unsupported routes.')
        else:
            def routes():
                module = load('audit-orthogonal-flow-lines')
                issues, matches = [], 0
                for path in module.layout_files(Path(layout_path)):
                    count, found, _, _, _ = module.audit_file(path, re.compile(module.DEFAULT_INCLUDE), None, .05, 1.)
                    matches += count
                    issues.extend(found)
                return {'valid': matches > 0 and not issues, 'issues': issues, 'matches': matches}
            audited('orthogonal_routes', routes)

    manual = ['full composition and detail comparison', 'rendered font/glyph bounds', 'missing visible items and icons', 'host-surface attachment, edge termination and visible occlusion for each declared relation']
    if manifest.get('semantic_constraints') or manifest.get('negative_constraints'):
        manual.append('manifest semantic/negative constraints not implemented by specialized auditors')
    record('manual_visual_review', 'NOT_VERIFIED', manual, False)
    automation_passed = all(c['status'] in ('PASS', 'NOT_APPLICABLE') for c in checks if c['required_for_automation'])
    return {'schema_version': 1, 'artifact': str(artifact.resolve()), 'artifact_sha256': digest,
            'execution_profile': selected, 'checks': checks, 'automation_passed': automation_passed,
            'delivery_ready': None,
            'claim_boundary': 'Only declared, applicable machine checks. Delivery requires separate source-grounded visual review; no visual sign-off is inferred.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact', type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--layout', type=Path)
    parser.add_argument('--expected-connections', type=Path)
    parser.add_argument('--native-plan', type=Path, help='Reviewed axis or native drawing constraints')
    parser.add_argument('--native-reference', type=Path, help='Reviewed original for selected drawing properties')
    parser.add_argument('--profile', choices=('fast', 'standard', 'dense'))
    parser.add_argument('--render-evidence', type=Path)
    parser.add_argument('--node', help='Existing Node.js runtime for local component checks')
    parser.add_argument('--office-evidence', type=Path, help='Fresh verify_powerpoint.ps1 evidence; diagnostic only')
    parser.add_argument('--clearance-review', type=Path, help='Create a new self-contained HTML clearance review')
    parser.add_argument('--json', type=Path)
    parser.add_argument('--fail-on-risk', action='store_true')
    args = parser.parse_args()
    report = run_checks(args.artifact, args.manifest, args.layout, args.expected_connections, args.profile,
                        args.render_evidence, args.node, args.office_evidence, args.clearance_review,
                        args.native_plan, args.native_reference)
    if args.json:
        if args.json.resolve() in {p.resolve() for p in (args.artifact, args.manifest, args.layout, args.expected_connections, args.render_evidence, args.office_evidence, args.clearance_review, args.native_plan, args.native_reference) if p}:
            parser.error('report must not overwrite an input')
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for check in report['checks']:
        print(f"{check['check']}: {check['status']}")
    print(f"automation_passed={report['automation_passed']}; visual review remains separate")
    return int(args.fail_on_risk and not report['automation_passed'])


if __name__ == '__main__':
    sys.exit(main())
