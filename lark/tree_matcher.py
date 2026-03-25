"""Tree matcher based on Lark grammar"""
import re
from typing import List, Dict
from collections import defaultdict
from . import Tree, Token, Lark
from .common import ParserConf
from .exceptions import ConfigurationError
from .parsers import earley
from .grammar import Rule, Terminal, NonTerminal

def is_discarded_terminal(t):
    pass

class _MakeTreeMatch:

    def __init__(self, name, expansion):
        self.name = name
        self.expansion = expansion

    def __call__(self, args):
        t = Tree(self.name, args)
        t.meta.match_tree = True
        t.meta.orig_expansion = self.expansion
        return t

def _best_from_group(seq, group_key, cmp_key):
    pass

def _best_rules_from_group(rules: List[Rule]) -> List[Rule]:
    pass

def _match(term, token):
    pass

def make_recons_rule(origin, expansion, old_expansion):
    pass

def make_recons_rule_to_term(origin, term):
    pass

def parse_rulename(s):
    """Parse rule names that may contain a template syntax (like rule{a, b, ...})"""
    pass

class ChildrenLexer:

    def __init__(self, children):
        self.children = children

    def lex(self, parser_state):
        pass

class TreeMatcher:
    """Match the elements of a tree node, based on an ontology
    provided by a Lark grammar.

    Supports templates and inlined rules (`rule{a, b,..}` and `_rule`)

    Initialize with an instance of Lark.
    """
    rules_for_root: Dict[str, List[Rule]]
    rules: List[Rule]
    parser: Lark

    def __init__(self, parser: Lark):
        assert not parser.options.maybe_placeholders
        if parser.options.postlex and parser.options.postlex.always_accept:
            if not hasattr(parser, 'grammar'):
                raise ConfigurationError('Source grammar not available from cached parser, use cache_grammar=True' if parser.options.cache else 'Source grammar not available!')
            self.tokens, rules, _extra = parser.grammar.compile(parser.options.start, set())
        else:
            self.tokens = list(parser.terminals)
            rules = list(parser.rules)
        self.rules_for_root = defaultdict(list)
        self.rules = list(self._build_recons_rules(rules))
        self.rules.reverse()
        self.rules = _best_rules_from_group(self.rules)
        self.parser = parser
        self._parser_cache: Dict[str, earley.Parser] = {}

    def _build_recons_rules(self, rules: List[Rule]):
        """Convert tree-parsing/construction rules to tree-matching rules"""
        pass

    def match_tree(self, tree: Tree, rulename: str) -> Tree:
        """Match the elements of `tree` to the symbols of rule `rulename`.

        Parameters:
            tree (Tree): the tree node to match
            rulename (str): The expected full rule name (including template args)

        Returns:
            Tree: an unreduced tree that matches `rulename`

        Raises:
            UnexpectedToken: If no match was found.

        Note:
            It's the callers' responsibility to match the tree recursively.
        """
        pass