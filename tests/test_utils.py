import nbformat
import pytest

from nbstripout._utils import pop_recursive, strip_output


def make_dict():
    return {'a': {'b': 1, 'c': 2, 'd.e': 3, 'f': {'g': 4}}}


def make_data(default=None):
    return [
        ('a.c', 2, {'a': {'b': 1, 'd.e': 3, 'f': {'g': 4}}}),
        ('a.d.e', 3, {'a': {'b': 1, 'c': 2, 'f': {'g': 4}}}),
        ('a.f', {'g': 4}, {'a': {'b': 1, 'c': 2, 'd.e': 3}}),
        ('a.f.g', 4, {'a': {'b': 1, 'c': 2, 'd.e': 3, 'f': {}}}),
        ('a', {'b': 1, 'c': 2, 'd.e': 3, 'f': {'g': 4}}, {}),
        ('notfound', default, make_dict()),
        ('a.notfound', default, make_dict()),
        ('a.b.notfound', default, make_dict()),
    ]


@pytest.fixture
def d():
    return make_dict()


@pytest.mark.parametrize(('key', 'res', 'remainder'), make_data())
def test_pop_recursive(d, key, res, remainder):
    assert pop_recursive(d, key) == res
    assert d == remainder


@pytest.mark.parametrize(('key', 'res', 'remainder'), make_data(default=0))
def test_pop_recursive_default(d, key, res, remainder):
    assert pop_recursive(d, key, default=0) == res
    assert d == remainder


@pytest.mark.parametrize('version', [nbformat.v2, nbformat.v3])
def test_drop_empty_cells_keeps_legacy_code(version):
    code = version.new_code_cell(input='print(42)')
    markdown = version.new_text_cell('markdown', source='Example')
    cells = [code, version.new_code_cell(input='  '), markdown, version.new_text_cell('markdown', source='')]
    notebook = version.new_notebook(worksheets=[version.new_worksheet(cells=cells)])

    strip_output(notebook, keep_output=False, keep_count=False, keep_id=False, drop_empty_cells=True)

    assert notebook.worksheets[0].cells == [code, markdown]
