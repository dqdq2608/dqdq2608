# Profile installation — dqdq2608

This package replaces the one-image GitHubCard profile with local, theme-aware
terminal graphics, native README content, public metrics and a contribution
snake. No repository has been modified or pushed by the package creator.

## 1. Review the design

- `README.md` is the public profile entry point.
- `assets/terminal-{dark,light}.svg` are custom Catppuccin-inspired headers.
- `assets/metrics-{dark,light}.svg` contain a verified public snapshot dated
  2026-12-31, followed by daily updates.
- `assets/contribution-{dark,light}.svg` are **pending placeholders**, not
  fabricated contribution data. The first successful animation workflow replaces
  them with real contribution-calendar SVGs.
- The stack and learning interests are based on your stated work; adjust any
  wording before publishing. Public repository descriptions were checked against
  their source files; see the evidence section below.

## 2. Install on a review branch (no direct push to main)

Your existing repository is public, named `dqdq2608/dqdq2608`, and uses `main`.
Download and extract the archive outside your existing Git repository. The commands
below assume the extracted folder is `~/Downloads/dqdq2608-profile`; substitute your actual path.

```bash
git clone https://github.com/dqdq2608/dqdq2608.git
cd dqdq2608
git switch -c profile/terminal-redesign

PACKAGE="$HOME/Downloads/dqdq2608-profile"
cp "$PACKAGE/README.md" "$PACKAGE/SETUP.md" "$PACKAGE/.gitignore" .
mkdir -p assets scripts tests .github/workflows
cp "$PACKAGE"/assets/*.svg assets/
cp "$PACKAGE"/scripts/generate_metrics.py scripts/
cp "$PACKAGE"/tests/test_profile.py tests/
cp "$PACKAGE"/.github/workflows/*.yml .github/workflows/

python3 -m unittest discover -s tests -v
git status --short
git diff -- README.md
git add README.md SETUP.md .gitignore assets scripts/generate_metrics.py tests/test_profile.py .github/workflows/
git diff --cached --stat
git diff --cached -- .github/workflows
git commit -m "feat(profile): introduce terminal-themed profile"
```

Inspect the branch before publishing. **Only after you approve**, run:

```bash
git push -u origin profile/terminal-redesign
```

Open a pull request against `main`. Review the rendered README and merge when you
are satisfied. The GitHub profile reflects the README on the default branch,
not the review branch. You can still inspect your branch's README before merging.

Do not overwrite existing workflows or similarly named files without checking
for changes first. The public profile repository contained only `README.md` at
the time of inspection.

## 3. Enable and run the automations

After your PR has been merged, open the repository's **Actions** tab:

1. Run **Validate profile** on `main` and confirm the checks pass.
2. Run **Refresh public metrics** → **Run workflow** → `main`.
3. Run **Generate contribution animation** → **Run workflow** → `main`.
4. Refresh your GitHub profile once both asset-update jobs complete.

The contribution animation uses Platane/snk and its default workflow token;
no additional personal access token is required by default. It shows only the
contribution information GitHub exposes to that token, which may include anonymous
private-contribution aggregates if you have opted to display those on your profile.
Do not add a token with private-repository access merely to populate the graphic.

The update workflows request only `contents: write` and are restricted to the
actual profile repository and its main branch. They commit only their respective
SVGs, never source code, and do not force-push. The built-in token authenticates
each bot commit. They are scheduled after installation and merge, so merging
this package also authorizes daily SVG updates on the default branch.

| Workflow | Schedule (UTC) | Vietnam time (UTC+7) |
| --- | --- | --- |
| Validate profile | PR, pushes to main, manual | on demand |
| Refresh public metrics | 01:17 UTC daily | 08:17 daily |
| Generate contribution animation | 02:43 UTC daily | 09:43 daily |

GitHub can delay or suspend scheduled workflows (for instance, on an inactive
public repository). An explicit manual run is always available when enabled.
The two write workflows share a concurrency group to avoid simultaneous asset
commits. Manual runs should be started one at a time.

If GitHub refuses a bot push because branch protection requires PRs, keep branch
protection intact. Either use manual updates on a review branch or adapt the
workflow to open asset-only PRs with your explicit approval. Do not relax your
repository rules just for cosmetic profile updates.

## 4. Customize the theme

| File | Editing guidance |
| --- | --- |
| `README.md` | Update your interests, project descriptions and stack. Keep links in standard Markdown. |
| `assets/terminal-*.svg` | Change the name, tagline, colors or terminal animation in both themes. |
| `scripts/generate_metrics.py` | Adjust the metric palette or SVG layout via `THEMES` and `render()`. |
| `.github/workflows/contribution.yml` | Adjust snake and heatmap colors; use URL-encoded hex colors. |

The README uses GitHub's supported `picture`/source color-scheme syntax.
The dark version is the fallback. The header cursor animation runs three times
then stops and honors reduced-motion preferences when supported by the client.
The contribution snake is a looping animation; to remove it, delete its picture
block from the README and disable the contribution workflow.

No images are loaded from third-party stat servers during normal profile visits.
The only external code dependency for animation is the pinned Platane action.
The metrics generator uses Python's standard library and the public GitHub REST
API, without access tokens.

The metrics are intentionally based on public repos you own (no forks and no
profile repo); archived repos are counted in the collection but excluded from
the recent-push metric. Recent pushes cover the as-of date plus its preceding 89
UTC calendar days. Language counts use GitHub's primary language field once per
repository and omit repositories without a detected language. This is a project
overview, not a measure of skill or contribution size.

To regenerate metrics locally (requires network):

```bash
python3 scripts/generate_metrics.py --user dqdq2608
python3 -m unittest discover -s tests -v
```

If the API is rate-limited or unavailable, the generation step fails before it
writes the files; the previously committed assets remain on your profile. The
daily workflow usually requires only one public REST API request for this account.
If a workflow run fails, check the step log. After the error is corrected,
re-run the workflow and wait for GitHub's image cache to refresh.

## 5. Verification and source evidence

Inspected on 2026-12-31 using GitHub's public repository data:

- [Profile README](https://github.com/dqdq2608/dqdq2608/blob/main/README.md):
  previously consisted of one GitHubCard image.
- [claude-ai-workflow README](https://github.com/dqdq2608/claude-ai-workflow/blob/main/README.md):
  documents approval gates, independent reviews, hybrid orchestration, cost tracking,
  model policies, and dependency-aware parallel execution.
- [dotfiles configuration guide](https://github.com/dqdq2608/dotfiles/blob/main/.config/README.md):
  Kitty + tmux, Catppuccin Mocha; repository tree also includes Zsh and a Neovim submodule.
- [composer-pet composer manifest](https://github.com/dqdq2608/composer-pet/blob/master/composer.json)
  and [PetPrinter](https://github.com/dqdq2608/composer-pet/blob/master/src/PetPrinter.php):
  PHP 8.2 library, Laravel provider, simple display helper; not presented as a finished product.
- [AlgorithmsI-Princeton](https://github.com/dqdq2608/AlgorithmsI-Princeton) and
  [personal_scripts](https://github.com/dqdq2608/personal_scripts) currently contain
  only minimal README content, so they are omitted from the featured showcase.
- [GitHub Actions token permissions](https://docs.github.com/en/actions/concepts/security/github_token),
  [theme-aware images](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#specifying-the-theme-an-image-is-shown-to),
  and [Platane/snk documentation](https://github.com/Platane/snk/tree/v3) inform the workflow design.

Local tests validate the metrics rules, SVG XML, local README asset paths and
section navigation. The upstream action input schema and pinned tag commits
were checked. The hosted workflows and actual contribution snake cannot be
verified until you install the package and run the workflows, and GitHub's
rendered profile has not been changed or previewed.
