"""A small, reproducible sales pipeline."""


def main() -> None:
    import argparse

    from hw_3 import calculate, generate, summarize

    stages = {
        "generate": generate.main,
        "calculate": calculate.main,
        "summarize": summarize.main,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    stages[args.stage]()
