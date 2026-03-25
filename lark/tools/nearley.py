"""Converts Nearley grammars to Lark"""
import os.path
import sys
import codecs
import argparse
from lark import Lark, Transformer, v_args
nearley_grammar = '\n    start: (ruledef|directive)+\n\n    directive: "@" NAME (STRING|NAME)\n             | "@" JS  -> js_code\n    ruledef: NAME "->" expansions\n           | NAME REGEXP "->" expansions -> macro\n    expansions: expansion ("|" expansion)*\n\n    expansion: expr+ js\n\n    ?expr: item (":" /[+*?]/)?\n\n    ?item: rule|string|regexp|null\n         | "(" expansions ")"\n\n    rule: NAME\n    string: STRING\n    regexp: REGEXP\n    null: "null"\n    JS: /{%.*?%}/s\n    js: JS?\n\n    NAME: /[a-zA-Z_$]\\w*/\n    COMMENT: /#[^\\n]*/\n    REGEXP: /\\[.*?\\]/\n\n    STRING: _STRING "i"?\n\n    %import common.ESCAPED_STRING -> _STRING\n    %import common.WS\n    %ignore WS\n    %ignore COMMENT\n\n    '
nearley_grammar_parser = Lark(nearley_grammar, parser='earley', lexer='basic')

def _get_rulename(name):
    pass

@v_args(inline=True)
class NearleyToLark(Transformer):

    def __init__(self):
        self._count = 0
        self.extra_rules = {}
        self.extra_rules_rev = {}
        self.alias_js_code = {}

    def _new_function(self, code):
        pass

    def _extra_rule(self, rule):
        pass

    def rule(self, name):
        pass

    def ruledef(self, name, exps):
        pass

    def expr(self, item, op):
        pass

    def regexp(self, r):
        pass

    def null(self):
        pass

    def string(self, s):
        pass

    def expansion(self, *x):
        pass

    def expansions(self, *x):
        pass

    def start(self, *rules):
        pass

def _nearley_to_lark(g, builtin_path, n2l, js_code, folder_path, includes):
    pass

def create_code_for_nearley_grammar(g, start, builtin_path, folder_path, es6=False):
    pass

def main(fn, start, nearley_lib, es6=False):
    pass

def get_arg_parser():
    pass
if __name__ == '__main__':
    parser = get_arg_parser()
    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)
    args = parser.parse_args()
    print(main(fn=args.nearley_grammar, start=args.start_rule, nearley_lib=args.nearley_lib, es6=args.es6))