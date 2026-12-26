# Maintaining Typer-Cloup

## Development and checks

Follow the [contributor guide](../docs/contributing.md) for local uv and prek
setup. Run `uv run bash scripts/lint.sh` and `uv run bash scripts/test.sh` before
submitting changes. CI also tests minimum dependencies and source distributions,
and requires 100% combined coverage.

Commit `uv.lock` with dependency changes. After changing action references,
regenerate `.github/workflows/actions.lock` with `gh actions-lock` and commit it.

## Documentation hosting

Zensical builds the site. [Build Docs](workflows/build-docs.yml) uploads the
`docs-site` artifact; [Deploy Docs](workflows/deploy-docs.yml) deploys it to
Cloudflare Pages using trusted default-branch code.

The GitHub default branch and Cloudflare production branch are both `master`.
The Pages project is `typer-cloup`, with public URL
<https://typer-cloup.pages.dev>. PR builds receive preview deployments.

Required repository Actions secrets:

| Secret | Purpose |
| --- | --- |
| `CLOUDFLARE_ACCOUNT_ID` | Account containing the Pages project |
| `CLOUDFLARE_API_TOKEN` | Token with Cloudflare Pages Edit permission for that account |

If hosting changes, update the deployment workflow, `site_domain` in
`scripts/deploy_docs_status.py`, and active documentation URLs together.

## GitHub Apps

Installations must include this repository. OIDC authorization uses configuration
and workflow definitions on `master`.

| App | Configuration and purpose |
| --- | --- |
| [Artifact Viewer](https://github.com/tiangolo/artifact-viewer) | [artifact-viewer.yml](artifact-viewer.yml) publishes allowlisted coverage artifacts |
| [PR Submit](https://github.com/tiangolo/pr-submit) | [pr-submit.yml](pr-submit.yml) authorizes release and hook-update PR creation |
| [PR Push](https://github.com/tiangolo/pr-push) | [pr-push.yml](pr-push.yml) authorizes formatting fixes on eligible repository PR branches |
| [pre-commit.ci lite](https://github.com/pre-commit-ci/lite-action) | Applies formatting fixes to fork PRs |
| [Latest Changes](https://github.com/tiangolo/latest-changes-app) | [latest-changes.yml](latest-changes.yml) categorizes merged PRs into release notes |

Artifact Viewer exposes the allowlisted reports publicly. PR Submit and PR Push
use short-lived tokens rather than stored app keys. Keep both off branch-rule
bypass lists. Latest Changes needs direct access to update release notes; if
branch rules block it, configure a bypass for that app as its documentation
describes. Each PR needs one release-note category label, or `release`.

The dependency guard closes dependency-changing PRs from outside the maintainer
group, except Dependabot. Owners, organization members, and collaborators are
accepted. Dependabot checks monthly with a seven-day cooldown.

## Releases

1. Ensure `docs/release-notes.md` contains the changes to release.
2. Run **Prepare Release** on `master`, choosing a version bump and optional date.
   Review the generated version and release-note changes in its PR.
3. Merge the PR with the `release` label. **Create Draft Release** creates a draft
   targeting that merge commit and extracts its release notes.
4. Review and publish the draft. This triggers **Publish**, which builds with
   uv/PDM and uploads to PyPI using Trusted Publishing. Check the workflow and
   the new version's files on PyPI.

The PyPI `typer-cloup` project must trust GitHub owner `alexreg`, repository
`typer-cloup`, workflow `publish.yml`, with no environment specified. The workflow
requests `id-token: write`; no PyPI password or API-token secret is needed.
Tag pushes alone do not publish packages, and PyPI cannot replace existing files.
