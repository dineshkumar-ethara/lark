from typing import Any, Callable, Dict, Optional, Collection, Union, TYPE_CHECKING
from .exceptions import ConfigurationError, GrammarError, assert_config
from .utils import get_regexp_width, Serialize, TextOrSlice, TextSlice, LarkInput
from .lexer import LexerThread, BasicLexer, ContextualLexer, Lexer
from .parsers import earley, xearley, cyk
from .parsers.lalr_parser import LALR_Parser
from .tree import Tree
from .common import LexerConf, ParserConf, _ParserArgType, _LexerArgType
if TYPE_CHECKING:
    from .parsers.lalr_analysis import ParseTableBase

def _wrap_lexer(lexer_class):
    pass

def _deserialize_parsing_frontend(data, memo, lexer_conf, callbacks, options):
    pass
_parser_creators: 'Dict[str, Callable[[LexerConf, Any, Any], Any]]' = {}

class ParsingFrontend(Serialize):
    __serialize_fields__ = ('lexer_conf', 'parser_conf', 'parser')
    lexer_conf: LexerConf
    parser_conf: ParserConf
    options: Any

    def __init__(self, lexer_conf: LexerConf, parser_conf: ParserConf, options, parser=None):
        self.parser_conf = parser_conf
        self.lexer_conf = lexer_conf
        self.options = options
        if parser:
            self.parser = parser
        else:
            create_parser = _parser_creators.get(parser_conf.parser_type)
            assert create_parser is not None, '{} is not supported in standalone mode'.format(parser_conf.parser_type)
            self.parser = create_parser(lexer_conf, parser_conf, options)
        lexer_type = lexer_conf.lexer_type
        self.skip_lexer = False
        if lexer_type in ('dynamic', 'dynamic_complete'):
            assert lexer_conf.postlex is None
            self.skip_lexer = True
            return
        if isinstance(lexer_type, type):
            assert issubclass(lexer_type, Lexer)
            self.lexer = _wrap_lexer(lexer_type)(lexer_conf)
        elif isinstance(lexer_type, str):
            create_lexer = {'basic': create_basic_lexer, 'contextual': create_contextual_lexer}[lexer_type]
            self.lexer = create_lexer(lexer_conf, self.parser, lexer_conf.postlex, options)
        else:
            raise TypeError('Bad value for lexer_type: {lexer_type}')
        if lexer_conf.postlex:
            self.lexer = PostLexConnector(self.lexer, lexer_conf.postlex)

    def _verify_start(self, start=None):
        pass

    def _make_lexer_thread(self, text: Optional[LarkInput]) -> Union[LarkInput, LexerThread, None]:
        pass

    def parse(self, text: Optional[LarkInput], start=None, on_error=None):
        pass

    def parse_interactive(self, text: Optional[TextOrSlice]=None, start=None):
        pass

def _validate_frontend_args(parser, lexer) -> None:
    pass

def _get_lexer_callbacks(transformer, terminals):
    pass

class PostLexConnector:

    def __init__(self, lexer, postlexer):
        self.lexer = lexer
        self.postlexer = postlexer

    def lex(self, lexer_state, parser_state):
        pass

def create_basic_lexer(lexer_conf, parser, postlex, options) -> BasicLexer:
    pass

def create_contextual_lexer(lexer_conf: LexerConf, parser, postlex, options) -> ContextualLexer:
    pass

def create_lalr_parser(lexer_conf: LexerConf, parser_conf: ParserConf, options=None) -> LALR_Parser:
    pass
_parser_creators['lalr'] = create_lalr_parser

class EarleyRegexpMatcher:

    def __init__(self, lexer_conf):
        self.regexps = {}
        for t in lexer_conf.terminals:
            regexp = t.pattern.to_regexp()
            try:
                width = get_regexp_width(regexp)[0]
            except ValueError:
                raise GrammarError('Bad regexp in token %s: %s' % (t.name, regexp))
            else:
                if width == 0:
                    raise GrammarError("Dynamic Earley doesn't allow zero-width regexps", t)
            if lexer_conf.use_bytes:
                regexp = regexp.encode('utf-8')
            self.regexps[t.name] = lexer_conf.re_module.compile(regexp, lexer_conf.g_regex_flags)

    def match(self, term, text, index=0):
        pass

def create_earley_parser__dynamic(lexer_conf: LexerConf, parser_conf: ParserConf, **kw):
    pass

def _match_earley_basic(term, token):
    pass

def create_earley_parser__basic(lexer_conf: LexerConf, parser_conf: ParserConf, **kw):
    pass

def create_earley_parser(lexer_conf: LexerConf, parser_conf: ParserConf, options) -> earley.Parser:
    pass

class CYK_FrontEnd:

    def __init__(self, lexer_conf, parser_conf, options=None):
        self.parser = cyk.Parser(parser_conf.rules)
        self.callbacks = parser_conf.callbacks

    def parse(self, lexer_thread, start):
        pass

    def _transform(self, tree):
        pass

    def _apply_callback(self, tree):
        pass
_parser_creators['earley'] = create_earley_parser
_parser_creators['cyk'] = CYK_FrontEnd

def _construct_parsing_frontend(parser_type: _ParserArgType, lexer_type: _LexerArgType, lexer_conf, parser_conf, options):
    pass