from pathlib import Path

from translator.ir_builder import build_data_model
from uml.lexer import Lexer
from uml.parser import Parser


def main() -> None:
    sample_path = Path("tests/fixtures/uml/ecommerce.puml")
    raw_uml = sample_path.read_text(encoding="utf-8")

    tokens = Lexer(raw_uml).tokenize()
    ast = Parser(tokens).parse()
    data_model = build_data_model(ast)

    print(data_model.model_dump_json(indent=2))


if __name__ == "__main__":
    main()