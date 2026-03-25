"""Parses and compiles Lark grammars into an internal representation.
"""
import hashlib
import os.path
import sys
from collections import namedtuple
from copy import copy, deepcopy
import pkgutil
from ast import literal_eval
from contextlib import suppress
from typing import List, Tuple, Union, Callable, Dict, Optional, Sequence, Generator
from .utils import bfs, logger, classify_bool, is_id_continue, is_id_start, bfs_all_unique, small_factors, OrderedSet, Serialize
from .lexer import Token, TerminalDef, PatternStr, PatternRE, Pattern
from .parse_tree_builder import ParseTreeBuilder
from .parser_frontends import ParsingFrontend
from .common import LexerConf, ParserConf
from .grammar import RuleOptions, Rule, Terminal, NonTerminal, Symbol, TOKEN_DEFAULT_PRIORITY
from .utils import classify, dedup_list
from .exceptions import GrammarError, UnexpectedCharacters, UnexpectedToken, ParseError, UnexpectedInput
from .tree import Tree, SlottedTree as ST
from .visitors import Transformer, Visitor, v_args, Transformer_InPlace, Transformer_NonRecursive
inline_args = v_args(inline=True)
IMPORT_PATHS = ['grammars']
EXT = '.lark'
_RE_FLAGS = 'imslux'
_EMPTY = Symbol('__empty__')
_TERMINAL_NAMES = {'.': 'DOT', ',': 'COMMA', ':': 'COLON', ';': 'SEMICOLON', '+': 'PLUS', '-': 'MINUS', '*': 'STAR', '/': 'SLASH', '\\': 'BACKSLASH', '|': 'VBAR', '?': 'QMARK', '!': 'BANG', '@': 'AT', '#': 'HASH', '$': 'DOLLAR', '%': 'PERCENT', '^': 'CIRCUMFLEX', '&': 'AMPERSAND', '_': 'UNDERSCORE', '<': 'LESSTHAN', '>': 'MORETHAN', '=': 'EQUAL', '"': 'DBLQUOTE', "'": 'QUOTE', '`': 'BACKQUOTE', '~': 'TILDE', '(': 'LPAR', ')': 'RPAR', '{': 'LBRACE', '}': 'RBRACE', '[': 'LSQB', ']': 'RSQB', '\n': 'NEWLINE', '\r\n': 'CRLF', '\t': 'TAB', ' ': 'SPACE'}
TERMINALS = {'_LPAR': '\\(', '_RPAR': '\\)', '_LBRA': '\\[', '_RBRA': '\\]', '_LBRACE': '\\{', '_RBRACE': '\\}', 'OP': '[+*]|[?](?![a-z_])', '_COLON': ':', '_COMMA': ',', '_OR': '\\|', '_DOT': '\\.(?!\\.)', '_DOTDOT': '\\.\\.', 'TILDE': '~', 'RULE_MODIFIERS': '(!|![?]?|[?]!?)(?=[_a-z])', 'RULE': '_?[a-z][_a-z0-9]*', 'TERMINAL': '_?[A-Z][_A-Z0-9]*', 'STRING': '"(\\\\"|\\\\\\\\|[^"\\n])*?"i?', 'REGEXP': '/(?!/)(\\\\/|\\\\\\\\|[^/])*?/[%s]*' % _RE_FLAGS, '_NL': '(\\r?\\n)+\\s*', '_NL_OR': '(\\r?\\n)+\\s*\\|', 'WS': '[ \\t]+', 'COMMENT': '\\s*//[^\\n]*|\\s*#[^\\n]*', 'BACKSLASH': '\\\\[ ]*\\n', '_TO': '->', '_IGNORE': '%ignore', '_OVERRIDE': '%override', '_DECLARE': '%declare', '_EXTEND': '%extend', '_IMPORT': '%import', 'NUMBER': '[+-]?\\d+'}
RULES = {'start': ['_list'], '_list': ['_item', '_list _item'], '_item': ['rule', 'term', 'ignore', 'import', 'declare', 'override', 'extend', '_NL'], 'rule': ['rule_modifiers RULE template_params priority _COLON expansions _NL'], 'rule_modifiers': ['RULE_MODIFIERS', ''], 'priority': ['_DOT NUMBER', ''], 'template_params': ['_LBRACE _template_params _RBRACE', ''], '_template_params': ['RULE', '_template_params _COMMA RULE'], 'expansions': ['_expansions'], '_expansions': ['alias', '_expansions _OR alias', '_expansions _NL_OR alias'], '?alias': ['expansion _TO nonterminal', 'expansion'], 'expansion': ['_expansion'], '_expansion': ['', '_expansion expr'], '?expr': ['atom', 'atom OP', 'atom TILDE NUMBER', 'atom TILDE NUMBER _DOTDOT NUMBER'], '?atom': ['_LPAR expansions _RPAR', 'maybe', 'value'], 'value': ['terminal', 'nonterminal', 'literal', 'range', 'template_usage'], 'terminal': ['TERMINAL'], 'nonterminal': ['RULE'], '?name': ['RULE', 'TERMINAL'], '?symbol': ['terminal', 'nonterminal'], 'maybe': ['_LBRA expansions _RBRA'], 'range': ['STRING _DOTDOT STRING'], 'template_usage': ['nonterminal _LBRACE _template_args _RBRACE'], '_template_args': ['value', '_template_args _COMMA value'], 'term': ['TERMINAL _COLON expansions _NL', 'TERMINAL _DOT NUMBER _COLON expansions _NL'], 'override': ['_OVERRIDE rule', '_OVERRIDE term'], 'extend': ['_EXTEND rule', '_EXTEND term'], 'ignore': ['_IGNORE expansions _NL'], 'declare': ['_DECLARE _declare_args _NL'], 'import': ['_IMPORT _import_path _NL', '_IMPORT _import_path _LPAR name_list _RPAR _NL', '_IMPORT _import_path _TO name _NL'], '_import_path': ['import_lib', 'import_rel'], 'import_lib': ['_import_args'], 'import_rel': ['_DOT _import_args'], '_import_args': ['name', '_import_args _DOT name'], 'name_list': ['_name_list'], '_name_list': ['name', '_name_list _COMMA name'], '_declare_args': ['symbol', '_declare_args symbol'], 'literal': ['REGEXP', 'STRING']}
SMALL_FACTOR_THRESHOLD = 5
REPEAT_BREAK_THRESHOLD = 50

class FindRuleSize(Transformer):

    def __init__(self, keep_all_tokens: bool):
        self.keep_all_tokens = keep_all_tokens

    def _will_not_get_removed(self, sym: Symbol) -> bool:
        pass

    def _args_as_int(self, args: List[Union[int, Symbol]]) -> Generator[int, None, None]:
        pass

    def expansion(self, args) -> int:
        pass

    def expansions(self, args) -> int:
        pass

@inline_args
class EBNF_to_BNF(Transformer_InPlace):

    def __init__(self):
        self.new_rules = []
        self.rules_cache = {}
        self.prefix = 'anon'
        self.i = 0
        self.rule_options = None

    def _name_rule(self, inner: str):
        pass

    def _add_rule(self, key, name, expansions):
        pass

    def _add_recurse_rule(self, type_: str, expr: Tree):
        pass

    def _add_repeat_rule(self, a, b, target, atom):
        """Generate a rule that repeats target ``a`` times, and repeats atom ``b`` times.

        When called recursively (into target), it repeats atom for x(n) times, where:
            x(0) = 1
            x(n) = a(n) * x(n-1) + b

        Example rule when a=3, b=4:

            new_rule: target target target atom atom atom atom

        """
        pass

    def _add_repeat_opt_rule(self, a, b, target, target_opt, atom):
        """Creates a rule that matches atom 0 to (a*n+b)-1 times.

        When target matches n times atom, and target_opt 0 to n-1 times target_opt,

        First we generate target * i followed by target_opt, for i from 0 to a-1
        These match 0 to n*a - 1 times atom

        Then we generate target * a followed by atom * i, for i from 0 to b-1
        These match n*a to n*a + b-1 times atom

        The created rule will not have any shift/reduce conflicts so that it can be used with lalr

        Example rule when a=3, b=4:

            new_rule: target_opt
                    | target target_opt
                    | target target target_opt

                    | target target target
                    | target target target atom
                    | target target target atom atom
                    | target target target atom atom atom

        """
        pass

    def _generate_repeats(self, rule: Tree, mn: int, mx: int):
        """Generates a rule tree that repeats ``rule`` exactly between ``mn`` to ``mx`` times.
        """
        pass

    def expr(self, rule: Tree, op: Token, *args):
        pass

    def maybe(self, rule: Tree):
        pass

class SimplifyRule_Visitor(Visitor):

    @staticmethod
    def _flatten(tree: Tree):
        pass

    def expansion(self, tree: Tree):
        pass

    def alias(self, tree):
        pass

    def expansions(self, tree: Tree):
        pass

class RuleTreeToText(Transformer):

    def expansions(self, x):
        pass

    def expansion(self, symbols):
        pass

    def alias(self, x):
        pass

class PrepareAnonTerminals(Transformer_InPlace):
    """Create a unique list of anonymous terminals. Attempt to give meaningful names to them when we add them"""

    def __init__(self, terminals):
        self.terminals = terminals
        self.term_set = {td.name for td in self.terminals}
        self.term_reverse = {td.pattern: td for td in terminals}
        self.i = 0
        self.rule_options = None

    @inline_args
    def pattern(self, p):
        pass

class _ReplaceSymbols(Transformer_InPlace):
    """Helper for ApplyTemplates"""

    def __init__(self):
        self.names = {}

    def value(self, c):
        pass

    def template_usage(self, c):
        pass

class ApplyTemplates(Transformer_InPlace):
    """Apply the templates, creating new rules that represent the used templates"""

    def __init__(self, rule_defs):
        self.rule_defs = rule_defs
        self.replacer = _ReplaceSymbols()
        self.created_templates = set()

    def template_usage(self, c):
        pass

def _rfind(s, choices):
    pass

def eval_escaping(s):
    pass

def _literal_to_pattern(literal):
    pass

@inline_args
class PrepareLiterals(Transformer_InPlace):

    def literal(self, literal):
        pass

    def range(self, start, end):
        pass

def _make_joined_pattern(regexp, flags_set) -> PatternRE:
    pass

class TerminalTreeToPattern(Transformer_NonRecursive):

    def pattern(self, ps):
        pass

    def expansion(self, items: List[Pattern]) -> Pattern:
        pass

    def expansions(self, exps: List[Pattern]) -> Pattern:
        pass

    def expr(self, args) -> Pattern:
        pass

    def maybe(self, expr):
        pass

    def alias(self, t):
        pass

    def value(self, v):
        pass

class ValidateSymbols(Transformer_InPlace):

    def value(self, v):
        pass

def nr_deepcopy_tree(t):
    """Deepcopy tree `t` without recursion"""
    pass

class Grammar(Serialize):
    term_defs: List[Tuple[str, Tuple[Tree, int]]]
    rule_defs: List[Tuple[str, Tuple[str, ...], Tree, RuleOptions]]
    ignore: List[str]

    def __init__(self, rule_defs: List[Tuple[str, Tuple[str, ...], Tree, RuleOptions]], term_defs: List[Tuple[str, Tuple[Tree, int]]], ignore: List[str]) -> None:
        self.term_defs = term_defs
        self.rule_defs = rule_defs
        self.ignore = ignore
    __serialize_fields__ = ('term_defs', 'rule_defs', 'ignore')

    def compile(self, start, terminals_to_keep) -> Tuple[List[TerminalDef], List[Rule], List[str]]:
        pass
PackageResource = namedtuple('PackageResource', 'pkg_name path')

class FromPackageLoader:
    """
    Provides a simple way of creating custom import loaders that load from packages via ``pkgutil.get_data`` instead of using `open`.
    This allows them to be compatible even from within zip files.

    Relative imports are handled, so you can just freely use them.

    pkg_name: The name of the package. You can probably provide `__name__` most of the time
    search_paths: All the path that will be search on absolute imports.
    """
    pkg_name: str
    search_paths: Sequence[str]

    def __init__(self, pkg_name: str, search_paths: Sequence[str]=('',)) -> None:
        self.pkg_name = pkg_name
        self.search_paths = search_paths

    def __repr__(self):
        return '%s(%r, %r)' % (type(self).__name__, self.pkg_name, self.search_paths)

    def __call__(self, base_path: Union[None, str, PackageResource], grammar_path: str) -> Tuple[PackageResource, str]:
        if base_path is None:
            to_try = self.search_paths
        else:
            if not isinstance(base_path, PackageResource) or base_path.pkg_name != self.pkg_name:
                raise IOError()
            to_try = [base_path.path]
        err = None
        for path in to_try:
            full_path = os.path.join(path, grammar_path)
            try:
                text: Optional[bytes] = pkgutil.get_data(self.pkg_name, full_path)
            except IOError as e:
                err = e
                continue
            else:
                return (PackageResource(self.pkg_name, full_path), text.decode() if text else '')
        raise IOError('Cannot find grammar in given paths') from err
stdlib_loader = FromPackageLoader('lark', IMPORT_PATHS)

def resolve_term_references(term_dict):
    pass

def symbol_from_strcase(s):
    pass

@inline_args
class PrepareGrammar(Transformer_InPlace):

    def terminal(self, name):
        pass

    def nonterminal(self, name):
        pass

def _find_used_symbols(tree):
    pass

def _get_parser():
    pass
GRAMMAR_ERRORS = [('Incorrect type of value', ['a: 1\n']), ('Unclosed parenthesis', ['a: (\n']), ('Unmatched closing parenthesis', ['a: )\n', 'a: [)\n', 'a: (]\n']), ('Expecting rule or terminal definition (missing colon)', ['a\n', 'A\n', 'a->\n', 'A->\n', 'a A\n']), ('Illegal name for rules or terminals', ['Aa:\n']), ('Alias expects lowercase name', ['a: -> "a"\n']), ('Unexpected colon', ['a::\n', 'a: b:\n', 'a: B:\n', 'a: "a":\n']), ('Misplaced operator', ['a: b??', 'a: b(?)', 'a:+\n', 'a:?\n', 'a:*\n', 'a:|*\n']), ('Expecting option ("|") or a new rule or terminal definition', ['a:a\n()\n']), ('Terminal names cannot contain dots', ['A.B\n']), ('Expecting rule or terminal definition', ['"a"\n']), ('%import expects a name', ['%import "a"\n']), ('%ignore expects a value', ['%ignore %import\n'])]

def _translate_parser_exception(parse, e):
    pass

def _parse_grammar(text, name, start='start'):
    pass

def _error_repr(error):
    pass

def _search_interactive_parser(interactive_parser, predicate):
    pass

def find_grammar_errors(text: str, start: str='start') -> List[Tuple[UnexpectedInput, str]]:
    pass

def _get_mangle(prefix, aliases, base_mangle=None):
    pass

def _mangle_definition_tree(exp, mangle):
    pass

def _make_rule_tuple(modifiers_tree, name, params, priority_tree, expansions):
    pass

class Definition:

    def __init__(self, is_term, tree, params=(), options=None):
        self.is_term = is_term
        self.tree = tree
        self.params = tuple(params)
        self.options = options

class GrammarBuilder:
    global_keep_all_tokens: bool
    import_paths: List[Union[str, Callable]]
    used_files: Dict[str, str]
    _definitions: Dict[str, Definition]
    _ignore_names: List[str]

    def __init__(self, global_keep_all_tokens: bool=False, import_paths: Optional[List[Union[str, Callable]]]=None, used_files: Optional[Dict[str, str]]=None) -> None:
        self.global_keep_all_tokens = global_keep_all_tokens
        self.import_paths = import_paths or []
        self.used_files = used_files or {}
        self._definitions: Dict[str, Definition] = {}
        self._ignore_names: List[str] = []

    def _grammar_error(self, is_term, msg, *names):
        pass

    def _check_options(self, is_term, options):
        pass

    def _define(self, name, is_term, exp, params=(), options=None, *, override=False):
        pass

    def _extend(self, name, is_term, exp, params=(), options=None):
        pass

    def _ignore(self, exp_or_name):
        pass

    def _unpack_import(self, stmt, grammar_name):
        pass

    def _unpack_definition(self, tree, mangle):
        pass

    def load_grammar(self, grammar_text: str, grammar_name: str='<?>', mangle: Optional[Callable[[str], str]]=None) -> None:
        pass

    def _remove_unused(self, used):
        pass

    def do_import(self, dotted_path: Tuple[str, ...], base_path: Optional[str], aliases: Dict[str, str], base_mangle: Optional[Callable[[str], str]]=None) -> None:
        pass

    def validate(self) -> None:
        pass

    def build(self) -> Grammar:
        pass

def verify_used_files(file_hashes):
    pass

def list_grammar_imports(grammar, import_paths=[]):
    """Returns a list of paths to the lark grammars imported by the given grammar (recursively)"""
    pass

def load_grammar(grammar, source, import_paths, global_keep_all_tokens):
    pass

def sha256_digest(s: str) -> str:
    """Get the sha256 digest of a string

    Supports the `usedforsecurity` argument for Python 3.9+ to allow running on
    a FIPS-enabled system.
    """
    pass