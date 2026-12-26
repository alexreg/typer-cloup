# Contributing

First, you might want to see the basic ways to [help Typer and get help](help-typer.md){.internal-link target=_blank}.

## Developing

If you already cloned the repository and you know that you need to deep dive in the code, here are some guidelines to set up your environment.

### Set up with uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```console
uv sync --locked
```

This creates `.venv`, installs the project in editable mode, and installs the
locked development, test, and documentation dependencies. The Python version is
selected from `.python-version`. As in upstream Typer, the package build backend
is `pdm-backend`; uv installs it automatically when building the project.

Run commands with `uv run` to use this environment. Changes to the local
`typer_cloup` source take effect without reinstalling the project.

To install only test or documentation dependencies, use
`uv sync --locked --no-dev --group tests` or
`uv sync --locked --no-dev --group docs`. After selecting a group, use
`uv run --no-sync` to run commands without restoring the default development
group.

### Format

There is a script that you can run that will format and clean all your code:

```console
uv run bash scripts/format.sh
```

It will also auto-sort all your imports.

Run `uv run bash scripts/lint.sh` to check formatting, lint rules, and types.
The pre-commit workflow runs the existing hooks with prek; locally, use
`uv run prek run --all-files`.

Install the local Git hook with `uv run prek install --force` to replace an
older pre-commit runner. The upstream hook configuration uses prek's
`language: unsupported` entries.

## Docs

The documentation uses [Zensical](https://zensical.org/).

All the documentation is in Markdown format in the directory `./docs`.

Many of the tutorials have blocks of code.

In most of the cases, these blocks of code are actual complete applications that can be run as is.

In fact, those blocks of code are not written inside the Markdown, they are Python files in the `./docs_src/` directory.

And those Python files are included/injected in the documentation when generating the site.

### Docs for tests

Most of the tests actually run against the example source files in the documentation.

This helps making sure that:

* The documentation is up to date.
* The documentation examples can be run as is.
* Most of the features are covered by the documentation, ensured by test coverage.

During local development, there is a script that builds the site and checks for any changes, live-reloading:

```console
uv run bash scripts/docs-live.sh
```

It will serve the documentation on `http://127.0.0.1:8008`.

That way, you can edit the documentation/source files and see the changes live.

## Tests

There is a script that you can run locally to test all the code and generate coverage reports in HTML:

```console
uv run bash scripts/test-cov-html.sh
```

This command generates a directory `./htmlcov/`, if you open the file `./htmlcov/index.html` in your browser, you can explore interactively the regions of code that are covered by the tests, and notice if there is any region missing.

## Automation

The workflows follow upstream Typer, adapted to the `typer_cloup` package and
its Click/Cloup implementation. Documentation is built with Zensical and deployed
to Cloudflare Pages; coverage reports use Artifact Viewer. PR Submit, PR Push,
pre-commit.ci lite, and Latest Changes provide PR and release-note automation.

Follow [Automation setup](automation.md) for the complete service installation,
permissions, secret names, verification, and retirement of old integrations.
The configuration must be merged into `master` before the OIDC-backed GitHub
Apps can authorize it.

Tests exercise current and minimum direct dependencies; other jobs use `uv.lock`.
Run `uv lock` after dependency edits and `gh actions-lock` after action-reference
changes. Commit the generated lockfiles alongside their configuration changes.
