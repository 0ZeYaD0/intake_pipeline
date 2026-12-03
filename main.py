from pathlib import Path

from translator.ir_builder import build_data_model
from uml.lexer import Lexer
from uml.parser import Parser


def main() -> None:
    sample_path = Path(__file__).parent / "tests" / "fixtures" / "hospital_enterprise.puml"
    raw_uml = sample_path.read_text(encoding="utf-8")

    tokens = Lexer(raw_uml).tokenize()
    ast = Parser(tokens).parse()
    data_model = build_data_model(ast)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"{sample_path.stem}_ir.json"

    output_path.write_text(data_model.model_dump_json(indent=2), encoding="utf-8")
    print(f"Saved IR to {output_path}")


if __name__ == "__main__":
    main()