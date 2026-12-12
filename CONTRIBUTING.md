# Contributing to Vehicle Price Predictions

This outlines how to propose a change to Vehicle Price Predictions.

### Fixing typos

Small typos or grammatical errors in documentation may be edited directly using
the GitHub web interface, so long as the changes are made in the _source_ file.

*  YES: you edit the Quarto source file `analysis/vehicle-price-prediction.qmd`.
*  NO: you edit the rendered `analysis/vehicle-price-prediction.html` or `docs/index.html`.

Even a typo fix made in the GitHub web editor needs a branch and a reviewed pull request.
When GitHub asks where to commit, choose **Create a new branch for this commit and start a pull request**,
not "Commit directly to the main branch",
and ask a teammate to review the pull request before it is merged (see the pull request process below).
The published report only changes after someone runs `make all`, which re-renders the report and copies it to `docs/index.html`
(see "Publishing the report").

### Prerequisites

Before you make a substantial pull request, you should always file an issue and
make sure someone from the team agrees that it's a problem. If you've found a
bug, create an associated issue and illustrate the bug with a minimal
[reprex](https://www.tidyverse.org/help/#reprex).

### Setting up the project

We develop in the same Docker container that users run the analysis in,
so everyone uses the same software and package versions.
First follow [How to run the analysis in the README](README.md#how-to-run-the-analysis)
(install Docker, clone the repository, make an ssh key, and download the image).
Run all the commands below from the root of this repository.

### Where to run commands

Some commands run in a terminal on your computer (Terminal on Mac, PowerShell or Git Bash on Windows),
and some run in the terminal inside Positron after you connect to the container.

| Where | Commands |
| --- | --- |
| Terminal on your computer | `docker compose pull`, `docker compose up -d`, `docker compose ps`, `docker compose down`, `docker compose run --rm analysis-env ...`, `ssh-keygen`, and the `git config --global` checks |
| Terminal in Positron (connected to the container) | `uv add ...`, `make all`, `make test`, and your `git` commands for branches, commits and pushes |

Docker Compose commands always run on your computer, because the container cannot start or replace itself.
Inside the container you do not need the `docker compose run --rm analysis-env` prefix.
If you are not sure where you are, the bottom left corner of Positron shows `SSH: localhost:2222` when you are connected to the container.

### Working in the container

We edit and run the code inside the container, by connecting Positron to it over ssh.
Your project folder is shared with the container at `/workspace`,
so a file you change there changes on your computer too.

<details>
<summary><strong>Once, before your first connection</strong></summary>

1. Install [Positron](https://positron.posit.co/download.html) on your computer.
   Its **Remote SSH** feature, which connects to the container, comes built in,
   so you don't need to install an extension.
2. Make sure you followed [How to run the analysis in the README](README.md#how-to-run-the-analysis):
   you have an ssh key at `~/.ssh/id_ed25519.pub` and you ran `docker compose pull`.
3. Check that Git knows who you are on your computer:

   ``` bash
   git config --global user.name
   git config --global user.email
   ```

   The first command should print your name,
   and the second should print the email of your GitHub account.
   If either prints nothing, set your name and email:

   ``` bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

   `docker-compose.yml` shares your `~/.gitconfig` with the container,
   so the commits you make there count as yours.

</details>

<details>
<summary><strong>Each time you work on the project</strong></summary>

1. In a terminal, in the root of this repository, start the container in the background:

   ``` bash
   docker compose up -d
   ```

   `docker compose ps` should list `analysis-env` as running.
2. In Positron, open the Command Palette
   (`Cmd+Shift+P` on Mac, `Ctrl+Shift+P` on Windows).
3. Type and run **Remote SSH: Show Remote Menu**, then pick **Connect to Host**.
4. Type `root@localhost:2222` and press Enter. A new Positron window opens.
   * If it asks for the platform of the remote host, pick **Linux**.
   * If it asks whether you trust the host (a "fingerprint"), click **Continue**.
   * The first time, Positron installs its server inside the container. This can take several minutes.
5. **Open the project folder.**
   The bottom left corner now shows `SSH: localhost:2222`,
   but the Explorer says **No folder opened** and the terminal starts in `/root`,
   which has no project files. That is normal.
   * Click **Open Folder** in the Explorer.
   * Delete what is in the path box at the top of the window, type `/workspace`, and click "ok" (you may need to click "ok" a few times before this works).
   * The window reloads, and the Explorer shows **WORKSPACE [SSH: LOCALHOST:2222]** with the project files.
6. **Pick the Python interpreter** (check this every time).
   * Click the interpreter button at the top right of the window.
     The **Running Interpreter Sessions** menu only lists sessions that are already running
     (such as `/usr/bin/python3`, the container's system Python, which is not the one you want).
   * Click **New Console Session...** and pick
     **Python 3.x (uv: dsci-522-group-17-repository)**,
     with the path `/opt/venv/bin/python`. This is the environment built from `uv.lock`.
     (The name in brackets is the `name` in `pyproject.toml`.)
   * If it isn't in the list, run **Python: Select Interpreter** from the Command Palette,
     choose **Enter interpreter path...** and type `/opt/venv/bin/python`.
   * Don't pick `/workspace/.venv`: that is an environment from your own computer,
     and it doesn't run in the container.
   * To check, run `import sys; print(sys.executable)` in the Console.
     It should print `/opt/venv/bin/python`.
7. Work as usual. The Terminal, the Console and the **Render** button all run inside the container.
8. When you are done, close the Positron window,
   then stop and remove the container in a terminal on your computer:

   ``` bash
   docker compose down
   ```

</details>

<details>
<summary><strong>If it doesn't connect</strong></summary>

* **`~/.ssh/id_ed25519.pub` is a folder:** Docker made it because the key didn't exist yet.
  Run `docker compose down`, delete that folder, make the key
  (see [1. Make an ssh key in the README](README.md#1-make-an-ssh-key)), and start again.
* **`~/.gitconfig` is a folder, or Git in the container doesn't know your name:**
  the same thing happened with your Git settings.
  Run `docker compose down`, delete that folder, set your name and email (see above), and start again.
* **It asks for a password:** the container can't see your key.
  Check that your key is named `id_ed25519.pub`, or change the key path in `docker-compose.yml`.
* **"Remote host identification has changed":** you are using a new image.
  Run `ssh-keygen -R "[localhost]:2222"`, then connect again.
* **GitHub asks you to sign in when you push from the container:**
  if your remote is an HTTPS address (`https://github.com/...`),
  sign in once in the browser window Positron opens. Positron remembers it.
* **`Permission denied (publickey)` when you push or pull from the container:**
  this happens when your remote is an SSH address (`git@github.com:...`),
  and it is different from the browser sign-in above.
  The container cannot see the key that GitHub knows.
  1. In a terminal on your computer, run `ssh-add -l`.
     It should list your GitHub key. If it says there are no identities,
     add your key with `ssh-add ~/.ssh/id_ed25519`
     (on a Mac, `ssh-add --apple-use-keychain ~/.ssh/id_ed25519`), and run `ssh-add -l` again.
  2. On your computer, open the file `~/.ssh/config` (create it if it does not exist)
     and add these lines, so that the connection to the container forwards your key:

     ```
     Host localhost
         ForwardAgent yes
     ```
  3. Disconnect Positron (close the window) and connect again.
  4. In the Positron terminal, run `ssh-add -l`. It should now list the same key.
     Then try `git push` or `git pull` again.
* **Linux laptops:** ssh refuses the key because the file belongs to you, not `root`.
  Remove the `#` from the `StrictModes no` line in the `Dockerfile` and push,
  so the workflow publishes a fixed image.
* **Port 2222 is already in use:** change the first `2222` in `docker-compose.yml`
  to another number (e.g. `2223`), and connect to that port instead.

More detail: [Working in a container over ssh with Positron](https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/containers-ssh-positron.html).

</details>

To re-run the analysis and render the report without opening the container in Positron:

``` bash
docker compose run --rm analysis-env make all
```

`make all` only reruns the steps whose input data or scripts have changed.
To delete everything the analysis made and start again, run `make clean`
(it keeps `docs/`). To run the tests, run `make test`.

### Adding or updating a package

On a new branch, add the package with `uv add <package>==<version>`
(this pins the version in `pyproject.toml` and updates `uv.lock`),
then commit the changed `pyproject.toml` and `uv.lock` together and push them.
GitHub Actions then builds and publishes a new image on Docker Hub,
and commits the new `sha-` tag to the `image:` line of `docker-compose.yml`
on your branch.
When the workflow finishes,
get that commit and download the new image:

``` bash
git pull
docker compose pull
```

Pulling downloads the new image, but it does not replace a container that is already running.
In a terminal on your computer (not in Positron), start the container again with the new image,
then close the Positron window and connect again, as in "Each time you work on the project":

``` bash
docker compose up -d
```

Then merge the branch into `main` in a pull request.
The merge builds the image once more and commits a new tag to `main`.
When that run finishes, everyone runs `git pull` on `main`, `docker compose pull`, and `docker compose up -d` again, and reconnects Positron.

### Publishing the report

The report on GitHub Pages is a copy of the rendered report in `docs/index.html`.
`make all` renders the report and copies it there (its last step is `make publish`).
The rendered `analysis/vehicle-price-prediction.html` is not committed:
it is made by `make all` and listed in `.gitignore`.
After running `make all`, commit and push only `docs/index.html`:

``` bash
docker compose run --rm analysis-env make all
git add docs/index.html
git commit -m "Update the rendered report"
git push
```

Do this on a branch, as described in the pull request process below, and push that branch instead of `main`.
Pushing the branch does not change the published report.
The website only updates after the following steps:

1. Open a pull request from your branch into `main`.
2. A teammate reviews and approves it.
3. Merge it into `main`.
4. Wait a few minutes for GitHub Pages to deploy. You can watch the **pages build and deployment** run in the Actions tab.
5. Open https://ubc-mds-2026-27.github.io/DSCI-522-Vehicle-Price-Predictions/ and check that the new report shows in full, with its figures.

The report is one self-contained HTML file (`embed-resources: true`), so it still shows its figures and styling after you copy it.

### Adding a function and running the tests

Put reusable functions in `src/`, one function per file, and import them in the scripts.
Give each function a docstring that says what it does, its arguments and what it returns.
Write the tests in `tests/test_<function name>.py` with pytest:
at least two tests for normal cases, one for an edge case and one for an error
(wrong input that should stop the function).
Run the tests in the container with `docker compose run --rm analysis-env make test`.

### Pull request process

*  Create a new Git branch for each pull request (PR), starting from an
   up-to-date `main`. Do not commit directly to `main`.
*  Give the branch a short name that describes the work,
   for example `fix-readme-typo` or `add-eda-figure`.
*  Keep each branch small: one independent piece of work per branch.
*  Before opening the PR, run `make clean`, then `make all`, and `make test` in the container
   (for example `docker compose run --rm analysis-env make all`)
   to check that the analysis still runs from start to finish and the tests pass.
*  Open a PR into `main` and describe what changed and why.
   Link the related issue (e.g., "Closes #12").
*  At least one other team member must review and approve the PR before it is merged.
*  New code should follow the [black](https://black.readthedocs.io/en/stable/the_black_code_style/index.html) style.
   To format the code, run `docker compose run --rm analysis-env uvx black scripts src tests`.

### Code of Conduct

Please note that this project is released with a [Contributor Code of
Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to
abide by its terms.

### AI policy
"AI" herein refers to generative AI tools like large language models (LLMs) that can generate, edit, and review software code, create and manipulate images, or generate human-like communication.

#### Responsibility
You are responsible for any code you submit to the Vehicle Price Predictions repositories, regardless of whether it was manually written or generated by AI. You must understand and be able to explain the code you submit as well as the existing related code. It is not acceptable to submit a patch that you cannot understand and explain yourself. In explaining your contribution, do not use AI to automatically generate descriptions.

#### Disclosure
You must disclose whether AI has been used to assist in the development of your pull request. If so, you must document which tool(s) have been used, how they were used, and specify what code or text is AI generated. We will reject any pull request that does not include the disclosure.

#### Code Quality
Code generated by AI can be of low quality. Contributors are expected to submit code of high quality. We will reject pull requests that we consider low-quality or insufficiently reviewed. Do not waste developers' time by submitting code that is fully or mostly generated by AI, and does not meet our standards.

#### Copyright
Copyright is outlined in [`LICENSE.md`](LICENSE.md). Code generated by AI may infringe on copyright and it is the submitter's responsibility to not infringe. We reserve the right to reject any pull requests, AI generated or not, where copyright is in question.

#### Communication
When interacting with developers in any capacity, do not use AI to speak for you, except for translation or grammar editing.

#### AI Agents
The use of an AI agent that writes code and then submits a pull request autonomously is not permitted. A human must check any generated code and submit a pull request according to the 'Responsibility' section above.

### Attribution

These contributing guidelines were adapted from the [DSCI_522_project-template-breast-cancer-predictor contributing guidelines](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/1.0.0/CONTRIBUTING.md) and the [dplyr contributing guidelines](https://github.com/tidyverse/dplyr/blob/main/.github/CONTRIBUTING.md).

The AI guidelines were adapted from the [SciPy AI Policy](https://scipy.github.io/devdocs/dev/conduct/ai_policy.html).
