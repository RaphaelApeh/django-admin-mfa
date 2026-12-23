# Contributing 

Thank you for considering contributing to django-admin-mfa! Your contributions help make this project better.

Whether you're fixing a bug, improving documentation, suggesting a feature, or submitting code, all contributions are welcome.

## Getting Started 

1. Fork the repository.

2. Clone your fork:

```sh
git clone https://github.com/your-username/django-admin-mfa.git
cd django-admin-mfa 
```

## Create a virtual environment:

```bash
# uv
uv sync
# or python venv
python -m venv .venv 
```

## Activate the virtual environment:

```sh
# Windows
.venv\scripts\activate
# other
source .venv/bin/activate 
```

## Install the development dependencies:

```sh
pip install -e ".[dev]"
```

## Create a new branch:

```sh
git checkout -b feature/my-feature
```

Make your changes.

Add or update tests where necessary.

Ensure your changes follow the existing project structure and coding style.

## Run the test suite before submitting your changes.

Running Tests 

Run the test suite using:

```sh
python runtest.py test
```

Make sure all tests pass before opening a pull request.

## Build documentation

Build documentation locally.

```sh
make doc
```

## Reporting Bugs 

If you find a bug, please open a GitHub issue.
If you discover a security vulnerability, please avoid reporting it in a public GitHub issue. Contact the project maintainer privately so the issue can be investigated responsibly.

## Code of Conduct 

Be respectful, constructive, and welcoming to other contributors. Treat everyone with kindness and help maintain a friendly development environment.

Thank you for contributing to django-admin-mfa! ❤️

