# envdrift

Fast, zero-dependency CLI tool to audit environment variables and detect drift across `.env` files.

## Problems Solved

- Missing environment variables in deployment environments.
- Unsynced `.env.example` templates across team branches.
- Implicit type changes (e.g. port switching from integer to string URL).
- Accidental empty configuration values breaking runtime.

## Installation

Clone repository and run directly:

```bash
git clone https://github.com/Jarotttttt/envdrift.git
cd envdrift
```

No third-party packages required. Python 3.8+ ready.

## Usage

### Compare `.env` with template `.env.example`

```bash
python cli.py .env.example .env
```

### Strict Mode (Exit code 1 on any discrepancy)

Ideal for CI/CD checks:

```bash
python cli.py .env.example .env --strict
```

### Check Types and Empty Values

```bash
python cli.py .env.example .env --check-types --check-empty
```

### JSON Output for Automation

```bash
python cli.py .env.example .env --format json
```

## Test

Run unit tests:

```bash
python -m unittest discover -s . -p "test_*.py"
```

## License

Released under the [MIT License](LICENSE).
