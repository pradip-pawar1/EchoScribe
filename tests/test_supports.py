from pathlib import Path
import pytest
from api.supports import Support


@pytest.mark.parametrize(
    "raw_input, expected, should_raise",
    [
        ("C:/Users/pradip/Documents", Path("C:/Users/pradip/Documents"), False),
        (r"C:\Users\pradip\Documents", Path(r"C:\Users\pradip\Documents"), False),
        ("data/books", Path("data") / "books", False),
        (Path("folder/subfolder"), Path("folder/subfolder"), False),
        ("", Path("."), False),
        (None, None, True),
        (123, None, True),
        (["a", "b"], None, True),
    ],
)
def test_take_folder_cases(raw_input, expected, should_raise):
    if should_raise:
        with pytest.raises(TypeError):
            Support.take_folder(raw_input)
    else:
        result = Support.take_folder(raw_input)
        assert isinstance(result, Path)
        assert result == expected