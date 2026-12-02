"""Audit the paired size experiment and compare it to archived fixed totals."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .analyze import interval
from .extension_audit import audit_fixture
from .independent import require


TOPOLOGIES = ('chain', 'star')
SIZES = ('equal', 'heterogeneous')
COMPARATORS = ('scalar', 'ancestor')
METRICS = ('unrelated_burden', 'mean_burden', 'gini', 'confirmation_incidence',
           'first_fee_sat', 'first_fee_capture', 'first_utilization', 'optimality_gap')


def load_json(path):
    return json.loads(path.read_text())


def fixture_signature(data):
    return [(tx['label'], tx['vsize'], tx['weight'], tx['fee_sat'],
             tx['arrival_seconds'], tx['arrival_index']) for tx in data['transactions']]


def rate_signature(data):
    return [(label, Fraction(fee, size), arrival, index)
            for label, size, _, fee, arrival, index in fixture_signature(data)]


def validate_fixed_rate_pair(equal, heterogeneous, archived=None):
    require(rate_signature(equal) == rate_signature(heterogeneous), 'fixed rate changed by size')
    require(equal['graph'] == heterogeneous['graph'], 'graph changed by size')
    if archived is not None:
        require(heterogeneous['graph'] == archived['graph'], 'archived graph differs')
        equal_rows = fixture_signature(equal)
        for new, old, base in zip(fixture_signature(heterogeneous), fixture_signature(archived), equal_rows):
            require(new[:3] == old[:3] and new[4:] == old[4:], 'archived size or arrival differs')
            require(old[3] == base[3], 'archived fee does not match equal-size fee')


def summarize(values):
    result = interval(values)
    for key in ('mean', 'low', 'high'):
        if abs(result[key]) < 1e-12:
            result[key] = 0.0
    return result


def analyze_contrasts(cells, seeds):
    contrasts = []
    core_cells = []
    for topology in TOPOLOGIES:
        for size in SIZES:
            rows = [cells[topology, size, seed]['cluster'] for seed in seeds]
            metrics = {m: summarize([row[m] for row in rows]) for m in METRICS}
            metrics['dependency_premium_sat_vb'] = {
                str(label): summarize([row['dependency_premium_sat_vb'][str(label)] for row in rows])
                for label in range(12)
            }
            metrics['confirmations_per_block'] = [
                summarize([count_at(row, step) for row in rows]) for step in range(8)
            ]
            core_cells.append(dict(topology=topology, size=size, metrics=metrics))
        for comparator in COMPARATORS:
            for comparison, minuend, subtrahend in (
                ('equal_fixed_rate', 'equal', None),
                ('heterogeneous_fixed_rate', 'heterogeneous', None),
                ('size_effect_fixed_rate', 'heterogeneous', 'equal'),
                ('heterogeneous_fixed_total_common', 'archived', None),
                ('fixed_rate_minus_fixed_total_common', 'heterogeneous', 'archived'),
            ):
                sample = seeds[:10] if 'archived' in (minuend, subtrahend) else seeds

                def paired_differences(extract):
                    def contrast(treatment, seed):
                        cell = cells[topology, treatment, seed]
                        return extract(cell['cluster']) - extract(cell[comparator])

                    return [contrast(minuend, seed) - (contrast(subtrahend, seed) if subtrahend else 0)
                            for seed in sample]

                metrics = {m: summarize(paired_differences(lambda row: row[m])) for m in METRICS}
                metrics['confirmations_per_block'] = [
                    summarize(paired_differences(lambda row: count_at(row, step))) for step in range(8)
                ]
                contrasts.append(dict(topology=topology, comparator=comparator,
                                      comparison=comparison, metrics=metrics))
    return contrasts, core_cells


def count_at(row, step):
    counts = row['confirmations_per_block']
    return counts[step] if step < len(counts) else 0


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--archived', type=Path, required=True)
    parser.add_argument('--replay', type=Path, required=True, help='official replay verification.json')
    args = parser.parse_args()
    design = load_json(args.directory / 'design.json')
    execution = load_json(args.directory / 'execution.json')
    replay = load_json(args.replay)
    expected = {(job['topology'], job['size_mode'], job['seed']) for job in design['jobs']}
    seeds = sorted({seed for _, _, seed in expected})
    require(len(seeds) in (10, 40) and seeds == list(range(len(seeds))), 'unexpected seed inventory')
    require(expected == {(topology, size, seed) for topology in TOPOLOGIES for size in SIZES for seed in seeds},
            'unexpected design cells')
    require(len(expected) == len(design['jobs']), 'duplicate design jobs')
    require(execution['status'] == 'completed' and execution['fixtures'] == len(expected) and
            execution['trajectories'] == 3 * len(expected), 'source execution incomplete')
    files = sorted((args.directory / 'fixtures').glob('*.json'))
    require(replay['status'] == 'passed' and replay['fixtures'] == len(expected) and
            replay['raw_transaction_acceptances'] == 12 * len(expected) and
            replay['all_candidate_orders_match'] and replay['initial_mempool_snapshots'] == len(expected) and
            sorted(case['fixture'] for case in replay['cases']) == sorted(path.name for path in files),
            'official replay incomplete')
    inventory, archive_inventory, fixtures, cells = {}, {}, {}, {}
    for path in files:
        data = load_json(path)
        key = data['topology'], data['size_mode'], data['seed']
        require(key in expected and key not in fixtures, 'unexpected fixture')
        require(data['family'] == 'fixed_rate_size' and data['fee_mode'] == 'fixed_rate' and
                data['capacity'] == 4 and data['arrival_mode'] == 'simultaneous', 'wrong experimental condition')
        fixtures[key] = data
        cells[key] = {row['policy']: row for row in audit_fixture(data)}
        inventory[path.name] = sha256(path.read_bytes()).hexdigest()
    require(set(fixtures) == expected, 'source fixtures incomplete')
    for seed in seeds:
        for size in SIZES:
            require(fixture_signature(fixtures['chain', size, seed]) ==
                    fixture_signature(fixtures['star', size, seed]), 'cross-topology matching failed')
        for topology in TOPOLOGIES:
            archived = None
            if seed < 10:
                path = args.archived / 'fixtures' / f'robustness_cap4_heterogeneous_simultaneous_seed{seed:03d}_{topology}.json'
                archived = load_json(path)
                require(archived['seed'] == seed and archived['topology'] == topology and
                        archived['size_mode'] == 'heterogeneous' and archived['arrival_mode'] == 'simultaneous' and
                        archived['capacity'] == 4 and archived.get('fee_mode', 'fixed_total') == 'fixed_total',
                        'wrong archived condition')
                archive_inventory[path.name] = sha256(path.read_bytes()).hexdigest()
                cells[topology, 'archived', seed] = {row['policy']: row for row in audit_fixture(archived)}
            validate_fixed_rate_pair(fixtures[topology, 'equal', seed],
                                     fixtures[topology, 'heterogeneous', seed], archived)

    contrasts, core_cells = analyze_contrasts(cells, seeds)
    rows = [row for cell in cells.values() for row in cell.values()]
    audit_source = Path(__file__).parent
    audit_sources = ('fixed_rate_audit.py', 'extension_audit.py', 'analyze.py', 'audit.py',
                     'independent.py', 'reference_selectors.py')
    report = dict(status='passed', fixtures=len(fixtures), new_trajectories=3 * len(fixtures),
                  signed_transactions=12 * len(fixtures), seeds=len(seeds), seed_ids=seeds, archived_seeds=10,
                  matching_groups=2 * len(seeds), initial_milp_checks=len(fixtures),
                  official_replay_sha256=sha256(args.replay.read_bytes()).hexdigest(),
                  audit_code_sha256={name: sha256((audit_source / name).read_bytes()).hexdigest()
                                     for name in audit_sources},
                  repeated_unit='paired fee seed; 10,000 percentile bootstrap resamples',
                  contrasts=contrasts, core_cells=core_cells, artifact_sha256=inventory,
                  archived_fixed_total_sha256=archive_inventory)
    output = args.directory / 'analysis'
    output.mkdir(exist_ok=True)
    for name, data in [('verification', report), ('recomputed', rows)]:
        (output / f'{name}.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'fixtures', 'new_trajectories',
                                                'signed_transactions', 'seeds', 'initial_milp_checks')}))


if __name__ == '__main__':
    main()
