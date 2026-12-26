# Automation setup

These instructions configure the hosted services used by the workflows in
`alexreg/typer-cloup`. Local development uses uv, PDM's build backend, Zensical,
prek, Ruff, mypy, ty, typos, and zizmor. None requires a separate service account.
For uv, the project environment, and the local prek hook, follow the
[development setup instructions](contributing.md#developing).

You need administrator access to the GitHub repository, permission to manage the
`typer-cloup` project on PyPI, and a Cloudflare account. The instructions below
describe setup; adding configuration files alone does not install GitHub Apps,
create a Cloudflare project, or register a PyPI publisher.

Provision the accounts, secrets, and app installations in steps 1–7 first. Then
merge the configuration in step 8 and perform the verification items listed for
each service. This avoids an initial deployment failing because its credentials
have not been added yet.

For each GitHub App, choose either **All repositories** or **Only select
repositories** with `typer-cloup` selected. All repositories also grants the app
its requested access to future repositories. Each repository still needs its own
configuration for the services that use configuration files.

## 1. Prepare GitHub

1. Open [repository Actions settings](https://github.com/alexreg/typer-cloup/settings/actions).
   Enable Actions and allow the actions referenced by the workflows. If you use
   an allowlist, include their dependencies from `.github/workflows/actions.lock`.
2. Keep the default branch as `master`. The workflow files explicitly use that
   branch. The production branch name on Cloudflare is also `master`.
3. Create the following labels under **Issues → Labels**, if missing:
   `breaking`, `security`, `feature`, `bug`, `refactor`, `upgrade`, `docs`,
   `lang-all`, `infra`, `internal`, `release`, `dependencies`, `github_actions`,
   `pre-commit`, and `conflicts`. Existing colors and descriptions can be retained;
   use [upstream's label descriptions](https://github.com/fastapi/typer/labels)
   where available. The `infra` category is supported by Latest Changes even
   though upstream does not currently have that label.
4. Prepare the migration, including the `.github` app configuration files, for
   merging into `master` in step 8. PR Submit and PR Push can be installed now,
   but cannot authorize the new workflows until their configuration is on the
   default branch; a feature-branch-only configuration is insufficient.
5. Keep the default `GITHUB_TOKEN` permission read-only. Individual jobs request
   their required permissions. The PR Submit app creates automated PRs, so a
   personal access token and the global setting allowing Actions to create PRs
   are not required for that operation.
6. The dependency guard follows upstream: it automatically closes PRs changing
   `pyproject.toml` or `uv.lock` from authors outside the maintainer group, except
   Dependabot. For this personal repository, owners and collaborators are
   accepted in addition to organization members. Contributors should raise an
   issue about dependency changes first. Review this policy before enabling the
   scheduled workflow.
7. After the first successful runs, update any required checks in branch rules
   to the actual job names shown on a PR. Prefer the aggregate jobs `check`,
   `docs-all-green`, `pre-commit-alls-green`, and
   `test-redistribute-alls-green`. Require `latest-changes/label` if you want
   release-note categorization enforced before merging.

## 2. Register PyPI Trusted Publishing

1. Sign in to [PyPI](https://pypi.org/) as an owner or maintainer authorized to
   manage publishing for `typer-cloup`.
2. Open **Your projects → typer-cloup → Manage → Publishing**.
3. Add a GitHub publisher with these exact values:

   | Field | Value |
   | --- | --- |
   | Owner | `alexreg` |
   | Repository | `typer-cloup` |
   | Workflow filename | `publish.yml` |
   | Environment | Leave empty |

4. Save the publisher. The workflow already requests `id-token: write` and uses
   `uv publish --trusted-publishing always`. No PyPI password or API token belongs
   in GitHub secrets for this workflow.
5. Verify publishing with the next genuine release, using a new version number.
   Publishing a GitHub release triggers **Publish**; a tag push or saving a draft
   alone does not. Check both the workflow result and the files on the PyPI
   release page. PyPI does not allow replacing an existing distribution filename.

See [PyPI's publisher setup guide](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).
If you later add a GitHub environment, add its exact name to both the workflow
and this publisher registration.

## 3. Create the Cloudflare Pages project

1. Sign in to [Cloudflare](https://dash.cloudflare.com/) and select the account
   that will own the documentation project.
2. Install Node.js with npm if needed. Authenticate Wrangler locally:

   ```console
   npx wrangler@4 login
   ```

3. Create a Direct Upload project, rather than connecting GitHub for a second
   independent build pipeline:

   ```console
   npx wrangler@4 pages project create typer-cloup --production-branch master
   ```

4. Confirm the actual project name and public hostname. The configuration assumes
   project `typer-cloup` and `https://typer-cloup.pages.dev`. If Cloudflare assigns
   another hostname or you choose another name, update `PROJECT_NAME` in
   `.github/workflows/deploy-docs.yml`, `site_domain` in
   `scripts/deploy_docs_status.py`, and the documentation URL in `mkdocs.yml`,
   `pyproject.toml`, `docs/index.md`, and `README.md`. Update other active links
   using that hostname too. Keep historical release notes unchanged.
5. Open the Cloudflare dashboard and select the account containing the Pages
   project. Press **Command-K** on macOS or **Ctrl-K** on Windows/Linux, search
   for **Copy account ID**, and select that result. This copies the account ID,
   not a zone ID or the project name.
6. In **API Tokens → Create Token**, enter a token name such as
   `typer-cloup Pages deployment`. Under **Policies**, select **Start from
   scratch → Start with an Account policy**. Grant **Cloudflare Pages →
   Edit**, scoped to the specific account. No zone-wide DNS permission is needed
   for the workflow's Pages uploads.
7. Open [repository Actions secrets](https://github.com/alexreg/typer-cloup/settings/secrets/actions)
   and add repository secrets:

   | Secret | Value |
   | --- | --- |
   | `CLOUDFLARE_ACCOUNT_ID` | The account ID |
   | `CLOUDFLARE_API_TOKEN` | The token created above |

8. After merging the configuration as described in section 8, run **Build Docs**
   on `master`. Check that it
   uploads `docs-site`, then that **Deploy Docs** completes. Open the deployment
   URL from the Cloudflare step.
9. Push a documentation change to `master` to verify production. Pushes to
   `master` deploy as Cloudflare branch `master`; PR builds deploy under their
   commit SHA and must not replace production. Open a documentation PR and
   verify the preview URL and the bot's preview comment.
10. If you use a custom domain, add it in the Pages project's **Custom domains**
    section, follow Cloudflare's DNS instructions, and then update the active
    documentation URLs to that domain.

The privileged deployment workflow runs trusted default-branch code and uploads
the built static site. PR builds do not receive the Cloudflare token. Follow
[Cloudflare's CI deployment guide](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/)
for account and token setup.

## 4. Install Artifact Viewer

1. Open [Artifact Viewer installation](https://github.com/apps/artifact-viewer/installations/new).
2. Select the `alexreg` account and a repository scope that includes `typer-cloup`.
   Review and approve the requested Actions read access.
3. Ensure `.github/artifact-viewer.yml` is merged into `master`. It exposes only
   `coverage-html` and `coverage-summary` from `.github/workflows/test.yml`.
   These artifacts are public, including reports produced by fork PRs.
4. Run **Test**, open its coverage report link in the job summary, and confirm
   that the HTML report loads. The report's artifact URL is:

   ```text
   https://artifact-viewer.fastapicloud.dev/artifacts/alexreg/typer-cloup/ARTIFACT_ID/
   ```

5. On a PR, verify that **Coverage status** posts the percentage and a report
   link. The combined report must meet upstream's 100% coverage gate. No Smokeshow
   account, authentication key, or new repository secret is
   required. Expired GitHub artifacts will no longer be available to the viewer.

See the [Artifact Viewer documentation](https://github.com/tiangolo/artifact-viewer).

## 5. Install PR Submit

1. Open the [PR Submit app](https://github.com/apps/pr-submit) and install it with
   access to `alexreg/typer-cloup`.
2. Review its requested repository contents and pull-request write permissions.
   Do not add the app to branch-protection or ruleset bypass lists.
3. Confirm `.github/pr-submit.yml` on `master` allows
   `.github/workflows/prepare-release.yml` and
   `.github/workflows/bump-pre-commit-hooks.yml`.
4. Both jobs already request `id-token: write`. No app private key or personal
   token needs to be copied into repository secrets.
5. Test **Bump pre-commit hooks → Run workflow** on `master`. If updates exist,
   it should open or update the bot PR. If none exist, a successful no-change run
   is expected. Confirm the token step succeeds either way.
6. Use **Prepare Release** only when ready to propose a real version bump. Choose
   patch, minor, or major and optionally a release date. It opens a PR containing
   the version and dated release-note heading. Review it before merging.

The configuration and requesting workflow must already be on the default branch;
manual runs require an actor with repository write access. See
[PR Submit's authorization rules](https://github.com/tiangolo/pr-submit).

## 6. Install PR Push and pre-commit.ci lite

1. Install [PR Push](https://github.com/apps/pr-push) with access to
   `alexreg/typer-cloup`. Review its contents/workflows write and pull-request
   read permissions. Do not grant it branch-rule bypass.
2. Confirm `.github/pr-push.yml` on `master` allows
   `.github/workflows/pre-commit.yml`. Its job already requests OIDC permission.
3. Install [pre-commit.ci lite](https://github.com/apps/pre-commit-ci-lite/installations/new)
   for the same repository and review the permissions shown on its installation
   screen. This handles fixes to fork PRs; PR Push handles eligible branches
   within this repository.
4. Disable the previous full pre-commit.ci service for this repository if enabled,
   so it does not run a competing hook/update pipeline.
5. Open a PR from a branch in this repository with a small formatting error.
   The pre-commit job should push an automatic correction using PR Push. Confirm
   that the follow-up check runs on the correction.
6. Test a fork PR separately if you want to verify lite. That workflow must use
   the lite step and must skip requesting a PR Push token. Dependabot is also
   excluded from PR Push by the workflow.

PR Push authorizes only eligible actors and open PRs with matching workflow
configuration; it is not a general write token for arbitrary contributors. See
the [PR Push documentation](https://github.com/tiangolo/pr-push) and
[lite setup instructions](https://github.com/pre-commit-ci/lite-action).

## 7. Install Latest Changes

1. Install [Latest Changes](https://github.com/apps/latest-changes) with access
   to `alexreg/typer-cloup`.
2. Review its contents, pull-request, and commit-status write permissions.
3. Ensure `.github/latest-changes.yml` is present on `master` and
   `docs/release-notes.md` still contains `## Latest Changes`.
4. Give each PR one category label from step 1, or `release` for a release PR.
   Confirm `latest-changes/label` succeeds. Path-based automatic labeling is
   configured for documentation and internal changes; source changes may need
   a manually selected category.
5. Merge an ordinary categorized PR and verify that the app adds its entry under
   `## Latest Changes`. A PR labeled `release` should be skipped.
6. If branch rules prevent direct app commits, add **Latest Changes** to the
   relevant ruleset's bypass list with **Always allow**, as its documentation
   requires. Do this only for Latest Changes, not PR Submit or PR Push.

Existing release-note entries remain intact. New release headings include dates.
The fork does not advertise upstream's AI skill because it describes upstream's
API rather than this fork. See the
[Latest Changes documentation](https://github.com/tiangolo/latest-changes-app).

## 8. Verify releases and retire old integrations

1. Merge the migration and app configuration into `master`. Check **Test**,
   **Build Docs**, and **Deploy Docs**, then perform each service's verification
   steps above. The initial migration does not bump the package version or
   publish a release. Check the optional analytics configuration below before
   deploying if you have not already confirmed its measurement ID.
2. After a release PR is reviewed and merged, verify **Create Draft Release**
   creates a draft targeting that merge commit, with the correct version and
   extracted release notes.
3. Review the draft, then publish it when ready. This is the step that starts
   the PyPI upload. Check **Publish** and the new PyPI release page.
4. After Cloudflare production and preview deployments work, stop the old Netlify
   Git build/deployment integration. Keep the old site until you have arranged
   any redirects or custom-domain transition you need.
5. After confirming their replacements work, remove the obsolete GitHub secrets
   `NETLIFY_AUTH_TOKEN`, `NETLIFY_SITE_ID`, `SMOKESHOW_AUTH_KEY`, `FLIT_USERNAME`,
   and `FLIT_PASSWORD`. Revoke dedicated old service tokens at their provider
   only after checking they are not shared by another project.
6. Dependabot, conflict labeling, Issue Manager, and zizmor run through GitHub
   Actions and need no additional hosted account. Dependabot's updates are now
   monthly with a seven-day cooldown, matching upstream.

## Optional: Google Analytics

The existing analytics property in `mkdocs.yml` is separate from deployment.

1. Sign in to [Google Analytics](https://analytics.google.com/). Create an account
   if needed, then use **Admin → Create → Property** for this documentation site.
2. Under **Data collection and modification → Data streams**, add a **Web**
   stream for the final Cloudflare or custom-domain URL.
3. Copy the stream's measurement ID, beginning with `G-`, into
   `extra.analytics.property` in `mkdocs.yml`. Do not assume the inherited ID
   belongs to your account.
4. Deploy the site, visit it, and verify traffic in GA's realtime report.
   No GitHub secret is required for the public measurement ID.
5. If analytics is unwanted, remove `extra.analytics` instead.

See [Google's setup guide](https://support.google.com/analytics/answer/9304153).
The obsolete Jina QA-bot template has been removed, so it needs no replacement
account or API key.
