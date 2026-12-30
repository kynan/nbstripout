import json
import os
import re
import sys
from pathlib import Path
from re import Pattern
from subprocess import PIPE, run

import pytest
from e2e_cases import DRY_RUN_CASES, ERR_OUTPUT_CASES, READ_ONLY_CASES, TEST_CASES

NOTEBOOKS_FOLDER = Path('tests/fixtures/e2e')


def nbstripout_exe():
    return os.environ.get('NBSTRIPOUT_EXE', 'nbstripout')


@pytest.mark.parametrize('input_file, expected_file, args', TEST_CASES)
@pytest.mark.parametrize('verify', (True, False))
def test_end_to_end_stdin(input_file: Path, expected_file: str, args: list[str], verify: bool):
    with open(expected_file) as f:
        expected = f.read()

    with open(input_file) as f:
        input_ = f.read()

    with open(input_file) as f:
        args = [nbstripout_exe()] + args
        if verify:
            args.append('--verify')
        pc = run(args, stdin=f, stdout=PIPE, text=True, check=False)
        output = pc.stdout

    if verify:
        # When using stin, the dry run flag is disregarded.
        assert pc.returncode == (1 if input_ != expected else 0)
    else:
        assert output == expected
        assert pc.returncode == 0


@pytest.mark.parametrize('input_file, expected_file, args', TEST_CASES)
@pytest.mark.parametrize('verify', (True, False))
def test_end_to_end_file(input_file: Path, expected_file: str, args: list[str], tmp_path, verify: bool):
    with open(expected_file) as f:
        expected = f.read()

    p = tmp_path / input_file.name
    with open(input_file) as f:
        p.write_text(f.read())

    with open(input_file) as f:
        input_ = f.read()
    p.write_text(input_)

    args = [nbstripout_exe(), p] + args
    if verify:
        args.append('--verify')
    pc = run(args, stdout=PIPE, text=True, check=False)

    output = pc.stdout.strip()
    if verify:
        if expected != input_:
            assert 'Dry run: would have stripped' in output
            assert pc.returncode == 1

        # Since verify implies --dry-run, we make sure the file is not modified
        with open(p) as f:
            output_ = f.read()

        assert output_ == input_
    else:
        assert pc.returncode == 0
        assert not pc.stdout and p.read_text() == expected


@pytest.mark.parametrize('input_file, extra_args, any_change', DRY_RUN_CASES)
@pytest.mark.parametrize('verify', (True, False))
def test_dry_run_stdin(input_file: Path, extra_args: list[str], any_change: bool, verify: bool):
    expected = 'Dry run: would have stripped input from stdin\n'

    with open(input_file) as f:
        args = [nbstripout_exe(), '--dry-run'] + extra_args
        if verify:
            args.append('--verify')
        pc = run(args, stdin=f, stdout=PIPE, text=True, check=False)
        output = pc.stdout

    assert output == (expected if any_change else '')
    assert pc.returncode == (1 if verify and any_change else 0)


@pytest.mark.parametrize('input_file, extra_args, any_change', DRY_RUN_CASES)
@pytest.mark.parametrize('verify', (True, False))
def test_dry_run_args(input_file: Path, extra_args: list[str], any_change: bool, verify: bool):
    expected_regex = re.compile(f'Dry run: would have stripped {re.escape(str(input_file))}\n')
    args = [
        nbstripout_exe(),
        str(input_file),
        '--dry-run',
    ] + extra_args
    if verify:
        args.append('--verify')
    pc = run(args, stdout=PIPE, text=True, check=False)
    output = pc.stdout

    assert expected_regex.match(output) if any_change else output == ''
    assert pc.returncode == (1 if verify and any_change else 0)


@pytest.mark.parametrize('input_file, expected_errs, extra_args', ERR_OUTPUT_CASES)
def test_make_errors(input_file: Path, expected_errs: list[str | Pattern], extra_args: list[str]):
    with open(input_file) as f:
        pc = run([nbstripout_exe(), '--dry-run'] + extra_args, stdin=f, stderr=PIPE, text=True, check=False)
        err_output = pc.stderr

    for e in expected_errs:
        if isinstance(e, Pattern):
            assert e.search(err_output)
        else:
            assert e in err_output


def test_nochange_notebook_unchanged():
    ipynb_file = NOTEBOOKS_FOLDER / 'no_change' / 'test_nochange.ipynb'
    ipynb_mtime_before = ipynb_file.stat().st_mtime_ns

    run([nbstripout_exe(), ipynb_file], check=False)
    ipynb_mtime_after = ipynb_file.stat().st_mtime_ns

    assert ipynb_mtime_after == ipynb_mtime_before

    zpln_file = NOTEBOOKS_FOLDER / 'zeppelin' / 'test_zeppelin.zpln.expected'
    zpln_mtime_before = zpln_file.stat().st_mtime_ns

    run([nbstripout_exe(), '--force', '--mode', 'zeppelin', zpln_file], check=False)
    zpln_mtime_after = zpln_file.stat().st_mtime_ns

    assert zpln_mtime_after == zpln_mtime_before


def test_zeppelin_keeps_unicode(tmp_path: Path):
    notebook = tmp_path / 'unicode.zpln'
    notebook.write_text(
        '{"paragraphs": [{"text": "%md café 日本語", "results": {"code": "SUCCESS"}}]}', encoding='utf-8'
    )

    run([nbstripout_exe(), '--mode', 'zeppelin', notebook], check=True)

    contents = notebook.read_text(encoding='utf-8')
    assert '"text": "%md café 日本語"' in contents
    assert 'SUCCESS' not in contents


@pytest.mark.parametrize('input_file, expected_file, args, returncode', READ_ONLY_CASES)
def test_read_only_notebook(
    input_file: Path, expected_file: Path | None, args: list[str], returncode: int, tmp_path: Path
):
    notebook = tmp_path / input_file.name
    contents = input_file.read_bytes()
    notebook.write_bytes(contents)
    mode = notebook.stat().st_mode
    notebook.chmod(mode & ~0o222)
    try:
        if os.access(notebook, os.W_OK):
            pytest.skip('The current user can still write to the notebook')
        pc = run([nbstripout_exe(), notebook] + args, stdout=PIPE, encoding='utf-8', check=False)
    finally:
        notebook.chmod(mode)

    expected = (
        expected_file.read_text(encoding='utf-8') if expected_file else f'Dry run: would have stripped {notebook}\n'
    )
    assert pc.returncode == returncode
    assert pc.stdout == expected
    assert notebook.read_bytes() == contents


@pytest.mark.parametrize(
    'cell',
    [
        pytest.param({'source': ['print(1)']}, id='code cell without outputs'),
        pytest.param({'source': ['"\ud83d"'], 'outputs': []}, id='lone surrogate'),
    ],
)
def test_notebook_kept_if_writing_fails(cell: dict, tmp_path: Path):
    cell = {'cell_type': 'code', 'execution_count': 1, 'metadata': {}, **cell}
    notebook = tmp_path / 'notebook.ipynb'
    notebook.write_text(json.dumps({'cells': [cell], 'metadata': {}, 'nbformat': 4, 'nbformat_minor': 4}))
    contents = notebook.read_bytes()

    pc = run([nbstripout_exe(), notebook], stderr=PIPE, encoding='utf-8', check=False)

    assert pc.returncode == 1
    assert 'Could not strip' in pc.stderr
    assert notebook.read_bytes() == contents


def test_newline_behavior(tmp_path: Path):
    input_content = (
        (NOTEBOOKS_FOLDER / 'drop_cells' / 'test_drop_empty_cells.ipynb').read_bytes().replace(b'\n', b'\r\n')
    )

    to_os_eol = tmp_path / 'should-have-os-eol.ipynb'
    to_os_eol.write_bytes(input_content)

    run([nbstripout_exe(), to_os_eol], check=False)
    if sys.platform == 'win32':
        assert b'\r\n' in to_os_eol.read_bytes()
    else:
        assert b'\r\n' not in to_os_eol.read_bytes()

    pc = run([nbstripout_exe(), '--textconv', to_os_eol], stdout=PIPE, check=False)
    if sys.platform == 'win32':
        assert b'\r\n' in pc.stdout
    else:
        assert b'\r\n' not in pc.stdout

    to_lf_eol = tmp_path / 'should-have-lf-eol.ipynb'
    to_lf_eol.write_bytes(input_content)

    run([nbstripout_exe(), '--unix-newlines', to_lf_eol], check=False)
    assert b'\r\n' not in to_lf_eol.read_bytes()

    pc = run([nbstripout_exe(), '--unix-newlines', '--textconv', to_lf_eol], stdout=PIPE, check=False)
    assert b'\r\n' not in pc.stdout
