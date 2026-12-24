"""Local interactive execution only. No Python sandbox is implied."""
import io
import sys
from contextlib import redirect_stdout


class Executor:
    def run(self, code: str, context: dict):
        if not sys.stdin or not sys.stdin.isatty():
            raise PermissionError("Generated Python requires an interactive terminal.")
        print("Review the proposed Python. It runs with your local permissions.")
        for line in code.splitlines():
            print(ascii(line))
        if input("Type RUN to execute or press Enter to cancel: ").strip() != "RUN":
            raise PermissionError("Execution cancelled.")
        output = io.StringIO()
        try:
            with redirect_stdout(output):
                exec(code, {}, context)
        except Exception as error:
            return f"Execution failed ({type(error).__name__})"
        return output.getvalue() or "Execution completed."
