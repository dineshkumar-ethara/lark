from copy import deepcopy
from abc import ABC, abstractmethod
from types import ModuleType
from typing import TypeVar, Generic, Type, Tuple, List, Dict, Iterator, Collection, Callable, Optional, FrozenSet, Any, Union, Iterable, IO, TYPE_CHECKING, overload, Sequence, Pattern as REPattern, ClassVar, Set, Mapping
import sys
import token, tokenize
import os
from os import path
from collections import defaultdict
from functools import partial
from argparse import ArgumentParser
import lark
from lark.tools import lalr_argparser, build_lalr, make_warnings_comments
from lark.grammar import Rule
from lark.lexer import TerminalDef
_dir = path.dirname(__file__)
_larkdir = path.join(_dir, path.pardir)
EXTRACT_STANDALONE_FILES = ['tools/standalone.py', 'exceptions.py', 'utils.py', 'tree.py', 'visitors.py', 'grammar.py', 'lexer.py', 'common.py', 'parse_tree_builder.py', 'parsers/lalr_analysis.py', 'parsers/lalr_parser_state.py', 'parsers/lalr_parser.py', 'parsers/lalr_interactive_parser.py', 'parser_frontends.py', 'lark.py', 'indenter.py']

def extract_sections(lines):
    pass

def strip_docstrings(line_gen):
    """ Strip comments and docstrings from a file.
    Based on code from: https://stackoverflow.com/questions/1769332/script-to-remove-python-comments-docstrings
    """
    pass

def gen_standalone(lark_inst, output=None, out=sys.stdout, compress=False):
    pass

def main():
    pass
if __name__ == '__main__':
    main()