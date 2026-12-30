# AWS Deadline Cloud for Blender Development

This package has two active branches:

- `mainline` -- For active development. This branch is not intended to be consumed by other packages. Any commit to this branch may break APIs, dependencies, and so on, and thus break any consumer without notice.
- `release` -- The official release of the package intended for consumers. Any breaking releases will be accompanied with an increase to this package's interface version.

The deadline.blender_adaptor package is an adaptor that renders blender scenes through the blender executable. It uses the Open Job Description adaptor_runtime and supports job stickiness.

## Build / Test / Release

### Automatic release bumps

The weekly release workflow creates a release PR when semantic-release finds a
version bump. Non-breaking `feat`, `fix`, `refactor`, and `perf` commits trigger a
patch release. Routine `chore` commits, including test and release-tool dependency
updates, do not trigger a release; breaking changes still trigger a version bump.

For an intentional maintenance release, dispatch **Release: Bump** with
`force_version_bump` set to `patch`, and add release notes to the generated PR.

### Build the package

```bash
hatch build
```

### Build the installer
```bash
hatch run installer:build-installer --local-dev --platform <PLATFORM> [--install-builder-path <PATH> --output-dir <DIR>]
```

Run `hatch run installer:build-installer --help` to see the full list of arguments.

### Run tests

```bash
hatch run test
```

### Run linting

```bash
hatch run lint
```

### Run formatting

```bash
hatch run fmt
```

### Run tests for all supported Python versions

```bash
hatch run all:test
```

### Test a local installer
```bash
hatch run test-installer
```

### Run Integration Tests

#### Local Integration Tests

1. If you can run `blender` from your terminal or on Windows/MacOS you did a default Blender install,
   the tests will find Blender automatically. Otherwise, set the environment variable `BLENDER_EXECUTABLE`
   to the location of your Blender application.
1. **On Windows**: Install `pywin32` into Blender's python environment manually.
   ```bash
    # Git Bash
    pip install -r requirements-integ-testing.txt --python-version=<3.10 | 3.11> --only-binary=:all: --target <BLENDER_INSTALL_LOCATION>/<3.6 | 4.2>/python/lib/site-packages/
    ```
1. Run `hatch run integ:test`

#### CI Integration Tests (integ-ci environment)

The `integ-ci` hatch environment is designed for automated testing in CI/CD pipelines with multiple Blender versions.

**Environment Variables:**
- `BLENDER_VERSION`: Set automatically by the hatch matrix.
- `DEPENDENCY_BUCKET`: S3 bucket name containing Blender installers (required for setup script unless using `--public-urls`).

**Usage:**
```bash
hatch build # The package must be built first
hatch run integ-ci:setup 
hatch run integ-ci:test

# Setup from public Blender downloads (with checksum verification)
hatch run integ-ci:setup --public-urls

# Setup with X11/Xvfb on Linux
hatch run integ-ci:setup --install-x11
```

**Setup Script Options:**
- `--public-urls`: Download from blender.org instead of S3 with SHA256 checksum verification
- `--install-x11`: Install X11 libraries and start Xvfb on Linux (for headless rendering)
- `--versions`: Specify Blender versions to install (e.g., `4.5.13 4.2.23`)
- `--python-version`: Specify Python version for pip installs (e.g., `3.11`).

The `pipeline/setup-runner.py` script downloads and installs Blender versions, then installs the submitter addon.

#### Submitter GUI Tests (integ-gui environment)

`test/integ_gui/` launches real Blender with this repo's submitter add-on and opens the submitter dialog. It drives the dialog with [xa11y](https://github.com/xa11y/xa11y) and submits a job to an in-process mock Deadline Cloud backend. No AWS account is needed. The **Submitter GUI Tests** workflow (`submitter_gui_tests.yml`) runs it on Linux, macOS and Windows for every mainline push, for pull requests that touch the submitter or the test, and for every release: Release: Prepare runs it against the release tag and builds installers only if it passes.

To run it locally:

1. Get Blender. To use the same installer as CI, download it with `fetch_blender.py`, which checks the SHA-256 digests in `pipeline/setup-runner.py`:
   ```bash
   python test/integ_gui/fetch_blender.py 5.2.1 linux-x64 /tmp/blender.tar.xz   # or windows-x64, macos-arm64
   ```
1. Set `BLENDER_EXECUTABLE` to the Blender executable.
1. Pick a Python with the same major.minor as Blender's bundled Python, because Blender loads the test environment's packages. That's 3.11 for Blender 4.2–5.0 and 3.13 for 5.1 and later (`BLENDER_PYTHON_VERSIONS` in `pipeline/setup-runner.py`). The test stops early if they don't match.
1. Run the test from a desktop session that exposes accessibility:
   - **macOS**: grant your terminal and Blender the Accessibility permission (System Settings > Privacy & Security > Accessibility).
   - **Windows**: run it from an interactive desktop session.
   - **Linux**: either of the above, or headless under Xvfb with AT-SPI. Qt also needs `libxcb-cursor`.
   ```bash
   HATCH_PYTHON=python3.13 hatch run integ-gui:test

   # Headless Linux:
   dbus-run-session -- bash -c '
     Xvfb :99 -screen 0 1920x1080x24 -ac & export DISPLAY=:99; sleep 1
     export QT_ACCESSIBILITY=1 QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1
     /usr/libexec/at-spi-bus-launcher --launch-immediately & sleep 1
     /usr/libexec/at-spi2-registryd & sleep 1
     HATCH_PYTHON=python3.13 hatch run integ-gui:test'
   ```

On failure the test saves a screenshot, the accessibility tree and Blender's output to `GUI_TEST_ARTIFACT_DIR`, or to a pytest temporary directory if that isn't set. CI uploads them as a workflow artifact.

### Manual Installation

These instructions make the following assumptions:
  * You have a [git clone of this repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository#cloning-a-repository)
  * You have `pip` available in your terminal

1. Set-up development environment:
    - `pip install --upgrade -r requirements-development.txt`
1. Install addon in Blender
    - run `hatch build` in your local git repository
    - `cp -r src/deadline/blender_submitter/addons/ ~/DeadlineCloudSubmitter/Submitters/Blender/python/addons`
1. Install addon dependencies:
    - For Blender 3.6-4.0 (uses python 3.10):
        - Windows: `pip install --python-version 3.10 --only-binary=:all: "deadline-cloud-for-blender[gui]" blender-qt-stylesheet -t %USERPROFILE%\DeadlineCloudSubmitter\Submitters\Blender\python\modules`
        - Linux/macOS: `pip install --python-version 3.10 --only-binary=:all: "deadline-cloud-for-blender[gui]" blender-qt-stylesheet -t ~/DeadlineCloudSubmitter/Submitters/Blender/python/modules`
    - For Blender 4.1-4.5 (uses python 3.11):
        - Windows: `pip install --python-version 3.11 --only-binary=:all: "deadline-cloud-for-blender[gui]" blender-qt-stylesheet -t %USERPROFILE%\DeadlineCloudSubmitter\Submitters\Blender\python\modules`
        - Linux/macOS: `pip install --python-version 3.11 --only-binary=:all: "deadline-cloud-for-blender[gui]" blender-qt-stylesheet -t ~/DeadlineCloudSubmitter/Submitters/Blender/python/modules`
1. Add a script directory in Blender by "Edit" > "Preferences" > "File Paths" > "Script Directories"
    * Windows: `%USERPROFILE%\DeadlineCloudSubmitter\Submitters\Blender\python`
    * Linux/macOS: `~/DeadlineCloudSubmitter/Submitters/Blender/python`

    Or run this script from Blender

    ```
    import bpy
    from os.path import expanduser, normpath
    bpy.ops.preferences.script_directory_add(directory=expanduser(normpath('~/DeadlineCloudSubmitter/Submitters/Blender/python')))
    ```
1. Restart Blender - changes to the script directory won't take effect until Blender has been restarted.

#### Experimental: Build and install a portable Blender add-on
There's an alternative packaging method for the add-on that's simpler to build and install.
1. Build the package with `hatch build`
1. From the repo root, run `hatch run build-addon`. The script will generate a portable Blender add-on under `dist_extras/deadline-cloud-blender-addon.zip`.
2. Go to Blender, click the Edit menu, select Preferences..., click the Add-ons tab, click the downward facing arrow in the upper right, then click Install from Disk... Select the zip file from the previous step.
3. The add-on is now installed! You can the new Submit to AWS Deadline Cloud option in the Render menu.

The `script/build_addon.py` script enables the add-on to be installed and updated inside Blender. The script generates a native Blender add-on `deadline-cloud-blender-addon.zip` which is a zip file with a specific structure. The zip contains a `blender_manifest.toml` file which describes the plug-in and a `wheels/` directory that contains the submitter dependencies. In addition to add-on itself, the script generates an `index.json` file which is a Blender extensions repository index. The index describes the available add-ons and where to download them. If the the addon and index are hosted on the web and if the index's URL is added to Blender as an extensions repository, Blender will present the add-on in the list of installable extensions.

See [Blender's extension docs](https://docs.blender.org/manual/en/latest/advanced/extensions/getting_started.html) for more detail. See the README.md for instructions on using this repo's releases as a Blender extension repository.

#### Usage

This repository comes with the addon: `deadline_cloud_blender_submitter`

You can enable this in "Edit" menu > "Preferences" menu item > "addons" tab.

## Deadline Cloud for Blender Adaptor

The deadline-cloud-for-blender Adaptor supports Linux, macOS and Windows.

### Installation

Build a wheel with `hatch build` and install it as a normal Python package.
