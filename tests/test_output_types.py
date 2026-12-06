from copy import deepcopy
from pathlib import Path

import nbformat
import pytest

from nbstripout import NotebookContainsError, strip_output

OUTPUT_FIXTURES = Path(__file__).resolve().parent / 'fixtures' / 'output'


@pytest.fixture
def orig_nb():
    # Grab the original notebook
    fname = 'test_output_types.ipynb'
    return nbformat.read(OUTPUT_FIXTURES / fname, nbformat.NO_CONVERT)


def test_drop_errors(orig_nb):
    """
    Confirm that --drop-output-types works as expected,
    when asking just to drop `error` outputs.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb), keep_output=True, keep_count=False, keep_id=False, drop_output_types={'error'}
    )

    # No outputs in the markdown
    assert not hasattr(nb_stripped.cells[0], 'outputs')

    # Original cell should have 3 outputs, with the last being error
    assert len(orig_nb.cells[1].outputs) == 3
    assert orig_nb.cells[1].outputs[2]['output_type'] == 'error'

    # Second cell should have a stdout stream, stderr stream and an error
    stripped_output_1 = nb_stripped.cells[1].outputs[0]
    stripped_output_2 = nb_stripped.cells[1].outputs[1]
    assert len(nb_stripped.cells[1].outputs) == 2
    assert stripped_output_1['output_type'] == 'stream'
    assert stripped_output_2['output_type'] == 'stream'
    assert stripped_output_1['name'] == 'stdout'
    assert stripped_output_2['name'] == 'stderr'

    # Third cell should have an execution output
    assert len(nb_stripped.cells[2].outputs) == 1
    assert nb_stripped.cells[2].outputs[0]['output_type'] == 'execute_result'


def test_keep_output(orig_nb):
    """
    Confirm that --keep-output-types works as expected,
    dropping all but `execute_result` outputs from the notebook.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb), keep_output=True, keep_count=False, keep_id=False, keep_output_types={'execute_result'}
    )

    # No outputs in the markdown
    assert not hasattr(nb_stripped.cells[0], 'outputs')

    # Original cell should have 3 outputs, with the last being error
    assert len(orig_nb.cells[1].outputs) == 3
    assert orig_nb.cells[1].outputs[2]['output_type'] == 'error'

    # All outputs should be stripped in the second cell
    assert len(nb_stripped.cells[1].outputs) == 0

    # Third cell should have an execution output
    assert len(nb_stripped.cells[2].outputs) == 1


def test_output_format_tags(orig_nb):
    """
    Confirm that both <output_type>:<name> and <output_type> formats work.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb),
        keep_output=False,
        keep_count=False,
        keep_id=False,
        keep_output_types={'stream:stdout', 'execute_result'},
    )

    # No outputs in the markdown
    assert not hasattr(nb_stripped.cells[0], 'outputs')

    # Stripping all but stdout should leave only the print statement
    assert len(orig_nb.cells[1].outputs) == 3
    assert len(nb_stripped.cells[1].outputs) == 1

    # Third cell should have only the execute_result
    assert len(nb_stripped.cells[2].outputs) == 1


def test_strip_error_ignore(orig_nb):
    """
    Confirm that `strip_error='ignore'` applies normal output stripping, including to error outputs.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb),
        keep_output=False,
        keep_count=False,
        keep_id=False,
        strip_error='ignore',
    )

    # No outputs in the markdown
    assert not hasattr(nb_stripped.cells[0], 'outputs')

    # making sure that the error output is not kept
    assert nb_stripped.cells[1].outputs == []


def test_strip_error_strip(orig_nb):
    """
    Confirm that `strip_error='strip'` removes error outputs.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb),
        keep_output=False,
        keep_count=False,
        keep_id=False,
        strip_error='strip',
    )

    # the error output should be stripped
    assert nb_stripped.cells[1].outputs == []

    # Check that all other outputs are either empty or None
    assert all(cell.get('outputs') in (None, []) for cell in nb_stripped.cells)


def test_strip_error_true(orig_nb):
    """
    Confirm that `strip_error='error'` raises with the notebook error and leaves outputs unchanged.
    """

    nb_copy = deepcopy(orig_nb)

    # outputs must be present before
    outputs_before = [deepcopy(cell.get('outputs')) for cell in nb_copy.cells]

    with pytest.raises(NotebookContainsError, match="No module named 'notalibrary'"):
        strip_output(
            nb_copy,
            keep_output=False,
            keep_count=False,
            keep_id=False,
            strip_error='error',
        )
    # the same output must be present after, since it failed
    assert [cell.get('outputs') for cell in nb_copy.cells] == outputs_before


def test_strip_error_precedence_over_keep_output(orig_nb):
    """
    Confirm that `strip_error='strip'` works alongside `keep_output=True` to preserve non-error outputs.
    """
    nb_stripped = strip_output(
        deepcopy(orig_nb),
        keep_output=True,
        keep_count=False,
        keep_id=False,
        strip_error='strip',
    )

    # keep output is true so we must have the streams at least.
    output_types = [o.get('output_type') for o in nb_stripped.cells[1].outputs]
    assert 'stream' in output_types
    assert len(nb_stripped.cells[1].outputs) == 2

    # the last elements shall not be empty
    assert nb_stripped.cells[2].outputs != []
    assert nb_stripped.cells[3].outputs != []
