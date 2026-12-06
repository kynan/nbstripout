import re
from copy import deepcopy
from pathlib import Path

import nbformat
import pytest

from nbstripout import MetadataError, strip_output

OUTPUT_FIXTURES = Path(__file__).resolve().parent / 'fixtures' / 'output'


@pytest.fixture
def orig_nb():
    fname = 'test_keep_output_tags.ipynb'
    return nbformat.read(OUTPUT_FIXTURES / fname, nbformat.NO_CONVERT)


@pytest.fixture
def nb_with_exception():
    fname = 'test_keep_output_tags_exception.ipynb'
    return nbformat.read(OUTPUT_FIXTURES / fname, nbformat.NO_CONVERT)


def test_cells(orig_nb):
    nb_stripped = deepcopy(orig_nb)
    nb_stripped = strip_output(nb_stripped, keep_output=None, keep_count=None, keep_id=None)
    for i, cell in enumerate(nb_stripped.cells):
        if cell.cell_type == 'code' and cell.source:
            match = re.match(r'\s*#\s*(output|no_output)', cell.source)
            if match:
                # original cell should have had output.
                # If not, there's a problem with the test fixture
                assert orig_nb.cells[i].outputs

                if match.group(1) == 'output':
                    assert len(cell.outputs) > 0
                else:
                    assert len(cell.outputs) == 0


def test_exception(nb_with_exception):
    with pytest.raises(MetadataError):
        strip_output(nb_with_exception, keep_output=None, keep_count=None, keep_id=None)
