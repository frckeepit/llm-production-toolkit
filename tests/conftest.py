"""Shared test fixtures."""

import pytest


@pytest.fixture
def sample_source():
    return (
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France. "
        "It was constructed from 1887 to 1889 as the centerpiece of the 1889 World's Fair. "
        "The tower is 330 metres tall and was the tallest man-made structure in the world "
        "until the Chrysler Building was completed in 1930."
    )


@pytest.fixture
def sample_grounded_output():
    return (
        "The Eiffel Tower is located in Paris, France. "
        "It was built between 1887 and 1889 for the World's Fair."
    )


@pytest.fixture
def sample_hallucinated_output():
    return (
        "The Eiffel Tower is located in Berlin, Germany. "
        "It was built in 1820 by Emperor Napoleon."
    )
