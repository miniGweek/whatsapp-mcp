from pathlib import Path


def test_gitignore_excludes_local_env_files_but_keeps_example():
    gitignore = Path(".gitignore").read_text()

    assert ".env\n" in gitignore
    assert ".env.*\n" in gitignore
    assert "!.env.example\n" in gitignore
