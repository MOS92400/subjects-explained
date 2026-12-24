"""Which lines of shipping.py do the tests actually run? No library needed."""
import io
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).parent
TARGET = str(HERE / "shipping.py")


def main():
    sys.path.insert(0, str(HERE))
    seen = set()

    def trace(frame, event, arg):
        if frame.f_code.co_filename == TARGET:
            if event == "line":
                seen.add(frame.f_lineno)
            return trace
        return None

    sys.settrace(trace)
    tests = unittest.defaultTestLoader.loadTestsFromName("test_shipping")
    unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(tests)
    sys.settrace(None)

    lines = (HERE / "shipping.py").read_text().splitlines()
    runnable, missed, inside_text = [], [], False
    for number, text in enumerate(lines, 1):
        stripped = text.strip()
        # A docstring can run over several lines, and none of them is code.
        marks = stripped.count('"""') + stripped.count("'''")
        if inside_text:
            if marks:
                inside_text = False
            continue
        if marks == 1:
            inside_text = True
            continue
        if not stripped or stripped.startswith(("#", '"""', "'''", "@")) \
                or stripped.startswith(("import ", "from ", "class ", "def ")):
            continue
        runnable.append(number)
        if number not in seen:
            missed.append((number, stripped))

    covered = len(runnable) - len(missed)
    print(f"{covered} of {len(runnable)} lines run by the tests "
          f"({covered / len(runnable):.0%})")
    if missed:
        print("\nNever run:")
        for number, text in missed:
            print(f"  {number:>4}  {text}")
    else:
        print("Every line is run at least once.")
    print("\nA line that runs is not a line that is checked. Coverage tells you where")
    print("the tests do not reach, never that the ones you have are any good.")


if __name__ == "__main__":
    main()
