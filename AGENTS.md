# AGENTS.md

## Project overview

Password Policy Auditor is a Python project that audits local Windows password policies against a configurable security baseline.

The program is read-only. It must never modify Windows security settings or collect actual passwords.

## Project structure

- `config/`: Contains the security baseline.
- `docs/`: Contains project documentation and flowcharts.
- `src/password_auditor/`: Contains the application source code.
- `tests/`: Contains automated tests.
- `README.md`: Installation and usage instructions.
- `VISION.md`: Long-term project vision.

## Coding standards

- Use Python 3.12 or later.
- Write clear and descriptive function and variable names.
- Use English for code, comments and documentation.
- Follow PEP 8 where practical.
- Add docstrings to important functions.
- Handle errors with clear error messages.
- Avoid unnecessary dependencies.

## Security guardrails

- Never collect, store or display actual user passwords.
- Never modify Windows security settings.
- Only read the local security policy.
- Never execute destructive system commands.
- Validate configuration files before using them.
- Require administrator privileges when necessary.

## Testing

- Use pytest for automated tests.
- Run tests before submitting code changes.
- Test both successful and unsuccessful scenarios.
- Do not claim tests passed unless they have actually been executed.

## AI agent instructions

- Explain proposed changes before making major modifications.
- Keep changes focused on the project requirements.
- Do not add unnecessary features.
- Update README.md when functionality or usage changes.
- Never invent test results or documentation.
- Follow all security guardrails.