from .tokens import Token, TokenType

class LexerError(Exception):
    """Raised when the lexer encounters an unexpected character or unterminated string."""
    pass

KEYWORDS: dict[str, TokenType] = {
    "class": TokenType.CLASS,
    "interface": TokenType.INTERFACE,
    "enum": TokenType.ENUM,
    "abstract": TokenType.ABSTRACT,
}
SINGLE_CHAR_TOKENS: dict[str, TokenType] = {
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    ":": TokenType.COLON,
    ",": TokenType.COMMA,
}

# Ordered longest-first so multi-char arrows match before shorter ones
ARROWS: tuple[str, ...] = (
    "--|>", "<|--", "..|>", "<|..",
    "-->", "<--", "..>", "<..",
    "*--", "--*", "o--", "--o",
    "--", "..",
)

VISIBILITY_CHARS = {"+", "-", "#", "~"}


class Lexer:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1

    def _peek(self, offset: int = 0) -> str | None:
        idx = self.pos + offset
        if idx < len(self.text):
            return self.text[idx]
        return None

    def _advance(self) -> str:
        ch = self.text[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _match_arrow(self) -> str | None:
        for arrow in ARROWS:
            if self.text.startswith(arrow, self.pos):
                return arrow
        return None

    def _read_string(self) -> Token:
        start_line, start_col = self.line, self.col
        self._advance()
        chars: list[str] = []

        while (ch := self._peek()) is not None and ch != '"':
            if ch == "\n":
                raise LexerError(f"Unterminated string at line {start_line}, col {start_col}")
            chars.append(self._advance())

        if self._peek() is None:
            raise LexerError(f"Unterminated string at line {start_line}, col {start_col}")

        self._advance()  # consume closing "
        return Token(TokenType.STRING, "".join(chars), start_line, start_col)

    def _read_directive(self) -> Token:
        start_line, start_col = self.line, self.col
        chars: list[str] = [self._advance()]  # consume @
        while (ch := self._peek()) is not None and ch.isalpha():
            chars.append(self._advance())

        word = "".join(chars)
        if word == "@startuml":
            return Token(TokenType.STARTUML, word, start_line, start_col)
        if word == "@enduml":
            return Token(TokenType.ENDUML, word, start_line, start_col)
        raise LexerError(f"Unknown directive '{word}' at line {start_line}, col {start_col}")

    def _read_word(self) -> Token:
        start_line, start_col = self.line, self.col
        chars: list[str] = []
        while (ch := self._peek()) is not None and (ch.isalnum() or ch in ("_", "<", ">", "[", "]")):
            chars.append(self._advance())

        word = "".join(chars)
        token_type = KEYWORDS.get(word, TokenType.IDENTIFIER)
        return Token(token_type, word, start_line, start_col)

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []

        while (ch := self._peek()) is not None:
            # Skip horizontal whitespace
            if ch in (" ", "\t", "\r"):
                self._advance()
                continue

            # Skip PlantUML single-line comments
            if ch == "'":
                while (c := self._peek()) is not None and c != "\n":
                    self._advance()
                continue

            # Newlines
            if ch == "\n":
                start_line, start_col = self.line, self.col
                self._advance()
                tokens.append(Token(TokenType.NEWLINE, "\n", start_line, start_col))
                continue

            # Directives (@startuml / @enduml)
            if ch == "@":
                tokens.append(self._read_directive())
                continue

            # Quoted strings ("0..*", "1")
            if ch == '"':
                tokens.append(self._read_string())
                continue

            # Arrows (checked BEFORE visibility so '-' in '-->' isn't misread)
            if (arrow := self._match_arrow()) is not None:
                start_line, start_col = self.line, self.col
                for _ in arrow:
                    self._advance()
                tokens.append(Token(TokenType.ARROW, arrow, start_line, start_col))
                continue

            # Visibility modifiers (+, -, #, ~)
            if ch in VISIBILITY_CHARS:
                start_line, start_col = self.line, self.col
                self._advance()
                tokens.append(Token(TokenType.VISIBILITY, ch, start_line, start_col))
                continue

            # Single-character punctuation
            if ch in SINGLE_CHAR_TOKENS:
                start_line, start_col = self.line, self.col
                self._advance()
                tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, start_line, start_col))
                continue

            # Identifiers and keywords
            if ch.isalpha() or ch == "_":
                tokens.append(self._read_word())
                continue

            raise LexerError(f"Unexpected character '{ch}' at line {self.line}, col {self.col}")

        tokens.append(Token(TokenType.EOF, "", self.line, self.col))
        return tokens