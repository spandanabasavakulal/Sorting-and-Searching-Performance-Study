import pytest
from algorithms.sorting import SORTS

@pytest.mark.parametrize("sorter", SORTS.values())
@pytest.mark.parametrize("values", [[],[1],[1,2,3],[3,2,1],[2,1,2,-1,0],list(range(300,0,-1))])
def test_sorts(sorter, values):
    expected=sorted(values)
    result=sorter(values.copy())
    assert result == expected

@pytest.mark.parametrize("sorter", [SORTS["Merge Sort"], SORTS["Quick Sort"], SORTS["Heap Sort"]])
def test_nlogn_sorts_handle_large_reverse_input(sorter):
    values=list(range(100000,0,-1))
    assert sorter(values) == list(range(1,100001))
