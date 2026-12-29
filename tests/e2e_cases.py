import re
from pathlib import Path

E2E = Path(__file__).resolve().parent / 'fixtures' / 'e2e'


def fixture(folder: str, filename: str) -> Path:
    return E2E / folder / filename


TEST_CASES = [
    (
        fixture('drop_cells', 'test_drop_empty_cells.ipynb'),
        fixture('drop_cells', 'test_drop_empty_cells_dontdrop.ipynb.expected'),
        [],
    ),
    (
        fixture('drop_cells', 'test_drop_empty_cells.ipynb'),
        fixture('drop_cells', 'test_drop_empty_cells.ipynb.expected'),
        ['--drop-empty-cells'],
    ),
    (
        fixture('drop_cells', 'test_drop_tagged_cells.ipynb'),
        fixture('drop_cells', 'test_drop_tagged_cells_dontdrop.ipynb.expected'),
        [],
    ),
    (
        fixture('drop_cells', 'test_drop_tagged_cells.ipynb'),
        fixture('drop_cells', 'test_drop_tagged_cells.ipynb.expected'),
        ['--drop-tagged-cells=test'],
    ),
    (
        fixture('drop_cells', 'test_drop_tagged_cells.ipynb'),
        fixture('drop_cells', 'test_drop_multiple_tagged_cells.ipynb.expected'),
        ['--drop-tagged-cells', 'test test2'],
    ),
    (
        fixture('execution_timing', 'test_execution_timing.ipynb'),
        fixture('execution_timing', 'test_execution_timing.ipynb.expected'),
        [],
    ),
    (
        fixture('max_size', 'test_max_size.ipynb'),
        fixture('max_size', 'test_max_size.ipynb.expected'),
        ['--max-size', '50', '--keep-id'],
    ),
    (
        fixture('max_size', 'test_max_size.ipynb'),
        fixture('max_size', 'test_max_size.ipynb.expected_sequential_id'),
        ['--max-size', '50'],
    ),
    (fixture('metadata', 'test_empty_metadata.ipynb'), fixture('metadata', 'test_empty_metadata.ipynb.expected'), []),
    (fixture('metadata', 'test_metadata.ipynb'), fixture('metadata', 'test_metadata.ipynb.expected'), []),
    (fixture('metadata', 'test metadata.ipynb'), fixture('metadata', 'test_metadata.ipynb.expected'), []),
    (
        fixture('metadata', 'test_metadata.ipynb'),
        fixture('metadata', 'test_metadata_extra_keys.ipynb.expected'),
        ['--extra-keys', 'metadata.kernelspec metadata.language_info'],
    ),
    (
        fixture('metadata', 'test_metadata.ipynb'),
        fixture('metadata', 'test_metadata_keep_count.ipynb.expected'),
        ['--keep-count'],
    ),
    (
        fixture('metadata', 'test_metadata.ipynb'),
        fixture('metadata', 'test_metadata_keep_output.ipynb.expected'),
        ['--keep-output'],
    ),
    (
        fixture('metadata', 'test_metadata.ipynb'),
        fixture('metadata', 'test_metadata_keep_output_keep_count.ipynb.expected'),
        ['--keep-output', '--keep-count'],
    ),
    (
        fixture('metadata', 'test_metadata_notebook.ipynb'),
        fixture('metadata', 'test_metadata_notebook.ipynb.expected'),
        [],
    ),
    (
        fixture('metadata', 'test_keep_metadata_keys.ipynb'),
        fixture('metadata', 'test_keep_metadata_keys.ipynb.expected'),
        ['--keep-metadata-keys', 'cell.metadata.scrolled cell.metadata.collapsed metadata.a'],
    ),
    (
        fixture('metadata', 'test_metadata_period.ipynb'),
        fixture('metadata', 'test_metadata_period.ipynb.expected'),
        [
            '--extra-keys',
            'cell.metadata.application/vnd.databricks.v1+cell metadata.application/vnd.databricks.v1+notebook',
        ],
    ),
    (
        fixture('strip_init', 'test_strip_init_cells.ipynb'),
        fixture('strip_init', 'test_strip_init_cells.ipynb.expected'),
        ['--strip-init-cells'],
    ),
    (fixture('nbformat', 'test_nbformat2.ipynb'), fixture('nbformat', 'test_nbformat2.ipynb.expected'), []),
    (
        fixture('nbformat', 'test_nbformat45.ipynb'),
        fixture('nbformat', 'test_nbformat45.ipynb.expected'),
        ['--keep-id'],
    ),
    (
        fixture('nbformat', 'test_nbformat45.ipynb'),
        fixture('nbformat', 'test_nbformat45.ipynb.expected_sequential_id'),
        [],
    ),
    (
        fixture('nbformat', 'test_missing_nbformat.ipynb'),
        fixture('nbformat', 'test_missing_nbformat.ipynb.expected'),
        [],
    ),
    (fixture('unicode', 'test_unicode.ipynb'), fixture('unicode', 'test_unicode.ipynb.expected'), []),
    (fixture('widgets', 'test_widgets.ipynb'), fixture('widgets', 'test_widgets.ipynb.expected'), []),
    (
        fixture('zeppelin', 'test_zeppelin.zpln'),
        fixture('zeppelin', 'test_zeppelin.zpln.expected'),
        ['--mode', 'zeppelin'],
    ),
    (
        fixture('zeppelin', 'test_zeppelin.zpln'),
        fixture('zeppelin', 'test_zeppelin.zpln.expected'),
        [],
    ),
]

DRY_RUN_CASES = [
    (fixture('metadata', 'test_metadata.ipynb'), [], True),
    (fixture('zeppelin', 'test_zeppelin.zpln'), ['--mode', 'zeppelin'], True),
    (fixture('no_change', 'test_nochange.ipynb'), [], False),
    (fixture('no_change', 'test (nochange).ipynb'), [], False),
]

READ_ONLY_CASES = [
    (fixture('metadata', 'test_metadata.ipynb'), None, ['--verify'], 1),
    (fixture('metadata', 'test_metadata.ipynb'), None, ['--dry-run'], 0),
    (
        fixture('metadata', 'test_metadata.ipynb'),
        fixture('metadata', 'test_metadata.ipynb.expected'),
        ['--textconv'],
        0,
    ),
]

ERR_OUTPUT_CASES = [
    (
        fixture('metadata', 'test_metadata.ipynb'),
        ['Ignoring invalid extra key `invalid`', 'Ignoring invalid extra key `foo.invalid`'],
        ['--extra-keys', 'invalid foo.invalid'],
    ),
    (
        fixture('metadata', 'test_metadata_exception.ipynb'),
        [
            re.compile(
                '.*MetadataError: cell metadata contradicts tags: `keep_output` is false, but `keep_output` in tags'
            )
        ],
        [],
    ),
    (fixture('invalid', 'test_invalid_json.ipynb'), ['No valid notebook detected on stdin'], []),
]
