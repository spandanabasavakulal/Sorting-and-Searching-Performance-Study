import pytest
from algorithms.searching import SEARCHES

@pytest.mark.parametrize("searcher", SEARCHES.values())
@pytest.mark.parametrize("values,target,found", [([],1,False),([1],1,True),([1],2,False),([-3,-1,0,2,2,8],2,True),([-3,-1,0,2,2,8],4,False)])
def test_searches(searcher, values, target, found):
    result=searcher(values,target)
    assert (result >= 0) == found
    if result >= 0: assert values[result] == target
