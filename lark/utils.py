import unicodedata
import os
from itertools import product
from collections import deque
from typing import Callable, Iterator, List, Optional, Tuple, Type, TypeVar, Union, Dict, Any, Sequence, Iterable, AbstractSet
import sys, re
import logging
from dataclasses import dataclass
from typing import Generic, AnyStr
logger: logging.Logger = logging.getLogger('lark')
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.CRITICAL)
NO_VALUE = object()
T = TypeVar('T')

def classify(seq: Iterable, key: Optional[Callable]=None, value: Optional[Callable]=None) -> Dict:
    pass

def _deserialize(data: Any, namespace: Dict[str, Any], memo: Dict) -> Any:
    pass
_T = TypeVar('_T', bound='Serialize')

class Serialize:
    """Safe-ish serialization interface that doesn't rely on Pickle

    Attributes:
        __serialize_fields__ (List[str]): Fields (aka attributes) to serialize.
        __serialize_namespace__ (list): List of classes that deserialization is allowed to instantiate.
                                        Should include all field types that aren't builtin types.
    """

    def memo_serialize(self, types_to_memoize: List) -> Any:
        pass

    def serialize(self, memo=None) -> Dict[str, Any]:
        pass

    @classmethod
    def deserialize(cls: Type[_T], data: Dict[str, Any], memo: Dict[int, Any]) -> _T:
        pass

class SerializeMemoizer(Serialize):
    """A version of serialize that memoizes objects to reduce space"""
    __serialize_fields__ = ('memoized',)

    def __init__(self, types_to_memoize: List) -> None:
        self.types_to_memoize = tuple(types_to_memoize)
        self.memoized = Enumerator()

    def in_types(self, value: Serialize) -> bool:
        pass

    def serialize(self) -> Dict[int, Any]:
        pass

    @classmethod
    def deserialize(cls, data: Dict[int, Any], namespace: Dict[str, Any], memo: Dict[Any, Any]) -> Dict[int, Any]:
        pass
try:
    import regex
    _has_regex = True
except ImportError:
    _has_regex = False
if sys.version_info >= (3, 11):
    import re._parser as sre_parse
    import re._constants as sre_constants
else:
    import sre_parse
    import sre_constants
categ_pattern = re.compile('\\\\p{[A-Za-z_]+}')

def get_regexp_width(expr: str) -> Union[Tuple[int, int], List[int]]:
    pass

@dataclass(frozen=True)
class TextSlice(Generic[AnyStr]):
    """A view of a string or bytes object, between the start and end indices.

    Never creates a copy.

    Lark accepts instances of TextSlice as input (instead of a string),
    when the lexer is 'basic' or 'contextual'.

    Args:
        text (str or bytes): The text to slice.
        start (int): The start index. Negative indices are supported.
        end (int): The end index. Negative indices are supported.

    Raises:
        TypeError: If `text` is not a `str` or `bytes`.
        AssertionError: If `start` or `end` are out of bounds.

    Examples:
        >>> TextSlice("Hello, World!", 7, -1)
        TextSlice(text='Hello, World!', start=7, end=12)

        >>> TextSlice("Hello, World!", 7, None).count("o")
        1

    """
    text: AnyStr
    start: int
    end: int

    def __post_init__(self):
        if not isinstance(self.text, (str, bytes)):
            raise TypeError('text must be str or bytes')
        if self.start < 0:
            object.__setattr__(self, 'start', self.start + len(self.text))
            assert self.start >= 0
        if self.end is None:
            object.__setattr__(self, 'end', len(self.text))
        elif self.end < 0:
            object.__setattr__(self, 'end', self.end + len(self.text))
            assert self.end <= len(self.text)

    @classmethod
    def cast_from(cls, text: 'TextOrSlice') -> 'TextSlice[AnyStr]':
        pass

    def is_complete_text(self):
        pass

    def __len__(self):
        return self.end - self.start

    def count(self, substr: AnyStr):
        pass

    def rindex(self, substr: AnyStr):
        pass
TextOrSlice = Union[AnyStr, 'TextSlice[AnyStr]']
LarkInput = Union[AnyStr, TextSlice[AnyStr], Any]
_ID_START = ('Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Mn', 'Mc', 'Pc')
_ID_CONTINUE = _ID_START + ('Nd', 'Nl')

def _test_unicode_category(s: str, categories: Sequence[str]) -> bool:
    pass

def is_id_continue(s: str) -> bool:
    """
    Checks if all characters in `s` are alphanumeric characters (Unicode standard, so diacritics, indian vowels, non-latin
    numbers, etc. all pass). Synonymous with a Python `ID_CONTINUE` identifier. See PEP 3131 for details.
    """
    pass

def is_id_start(s: str) -> bool:
    """
    Checks if all characters in `s` are alphabetic characters (Unicode standard, so diacritics, indian vowels, non-latin
    numbers, etc. all pass). Synonymous with a Python `ID_START` identifier. See PEP 3131 for details.
    """
    pass

def dedup_list(l: Iterable[T]) -> List[T]:
    """Given a list (l) will removing duplicates from the list,
       preserving the original order of the list. Assumes that
       the list entries are hashable."""
    pass

class Enumerator(Serialize):

    def __init__(self) -> None:
        self.enums: Dict[Any, int] = {}

    def get(self, item) -> int:
        pass

    def __len__(self):
        return len(self.enums)

    def reversed(self) -> Dict[int, Any]:
        pass

def combine_alternatives(lists):
    """
    Accepts a list of alternatives, and enumerates all their possible concatenations.

    Examples:
        >>> combine_alternatives([range(2), [4,5]])
        [[0, 4], [0, 5], [1, 4], [1, 5]]

        >>> combine_alternatives(["abc", "xy", '$'])
        [['a', 'x', '$'], ['a', 'y', '$'], ['b', 'x', '$'], ['b', 'y', '$'], ['c', 'x', '$'], ['c', 'y', '$']]

        >>> combine_alternatives([])
        [[]]
    """
    pass
try:
    import atomicwrites
    _has_atomicwrites = True
except ImportError:
    _has_atomicwrites = False

class FS:
    exists = staticmethod(os.path.exists)

    @staticmethod
    def open(name, mode='r', **kwargs):
        pass

class fzset(frozenset):

    def __repr__(self):
        return '{%s}' % ', '.join(map(repr, self))

def classify_bool(seq: Iterable, pred: Callable) -> Any:
    pass

def bfs(initial: Iterable, expand: Callable) -> Iterator:
    pass

def bfs_all_unique(initial, expand):
    """bfs, but doesn't keep track of visited (aka seen), because there can be no repetitions"""
    pass

def _serialize(value: Any, memo: Optional[SerializeMemoizer]) -> Any:
    pass

def small_factors(n: int, max_factor: int) -> List[Tuple[int, int]]:
    """
    Splits n up into smaller factors and summands <= max_factor.
    Returns a list of [(a, b), ...]
    so that the following code returns n:

    n = 1
    for a, b in values:
        n = n * a + b

    Currently, we also keep a + b <= max_factor, but that might change
    """
    pass

class OrderedSet(AbstractSet[T]):
    """A minimal OrderedSet implementation, using a dictionary.

    (relies on the dictionary being ordered)
    """

    def __init__(self, items: Iterable[T]=()):
        self.d = dict.fromkeys(items)

    def __contains__(self, item: Any) -> bool:
        return item in self.d

    def add(self, item: T):
        pass

    def __iter__(self) -> Iterator[T]:
        return iter(self.d)

    def remove(self, item: T):
        pass

    def __bool__(self):
        return bool(self.d)

    def __len__(self) -> int:
        return len(self.d)

    def __repr__(self):
        return f"{type(self).__name__}({', '.join(map(repr, self))})"