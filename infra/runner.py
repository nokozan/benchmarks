import subprocess
import os

LANGS = ["python", "go", "rust"]


def run(cmd, cwd=None):
    print(f"Running command: {cmd} in {cwd or os.getcwd()}")
    print(f"Environment: { ' '.join(cmd) }")
    subprocess.run(cmd, cwd=cwd, check=True)


def run_simple_tests():
    for lang in LANGS:
        test_dir = os.path.join("tests", "simple", lang)
        if lang == "python":
            run(["python", "hello.py"], cwd=test_dir)
        elif lang == "go":
            run(["go", "run", "hello.go"], cwd=test_dir)
        elif lang == "rust":
            run(["rustc", "hello.rs"], cwd=test_dir)
            run(["./hello"], cwd=test_dir)


if __name__ == "__main__":
    run_simple_tests()
