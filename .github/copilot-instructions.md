# Repository Copilot Instructions

These instructions apply to all Copilot-assisted changes in this repository.

## Required Workflow

1. Always create and use a branch before making or pushing changes.
2. Follow the repository file and folder structure defined in `README.md` and `CONTRIBUTING.md`.
3. Open a Pull Request for all branch changes.
4. Ensure a Copilot agent review is requested automatically when a Pull Request is created.
5. Never push directly to `main`. Administrators also merge through a Pull Request.
6. Commit with the contributor's GitHub noreply address or another email verified on their GitHub account, so commits link to their profile.
7. When adding or changing a project, keep its `demo.json` in step with the README, run `node catalog/build.mjs`, and commit the files it regenerates: the `README.md` catalogue table and the `devcontainer.json` files under `.devcontainer/`. Never edit those generated files by hand.

## Audience

- `README.md` and the catalogue website are for everyone. Don't add contributor instructions there. The home page has one invitation, for Microsoft employees, which links to `CONTRIBUTING.md`; don't add others.
- `CONTRIBUTING.md` is for Microsoft employees, the only people who can add projects.

## Ownership

- Hanif Tadjik (@Hanifff) owns this repository and the demo catalogue, whoever contributes.
- Contributors are credited as the authors of their demos (`author` in `demo.json`), never as owners.
- Never grant contributors admin or maintain access, add them to the admins team, `.github/CODEOWNERS` or the ruleset bypass list, or change who approves pull requests.

## Pull Request and Branch Rules

- Branch-first workflow is mandatory for all contributors.
- Pull Requests are mandatory for changes from any non-admin branch.
- Copilot review must be part of the PR creation flow.
- Nobody pushes directly to `main`; administrators may bypass review rules only when merging a Pull Request.

## Maintainer Setup Notes

The `protect-main` ruleset enforces these policies on `main`, and `.github/CODEOWNERS` makes the repository administrators the required reviewers.

Reference documentation:
https://docs.github.com/en/copilot/how-tos/configure-custom-instructions-in-your-ide/add-repository-instructions-in-your-ide
