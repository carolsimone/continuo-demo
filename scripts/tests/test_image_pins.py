"""Tests for scripts/image_pins.py, which reads the pins a project image declares."""

import importlib.util
import io
import pathlib
import tempfile
import unittest

_MOD_PATH = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "image_pins.py"
_spec = importlib.util.spec_from_file_location("image_pins", _MOD_PATH)
image_pins = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(image_pins)

_RUNTIME = "ghcr.io/carolsimone/continuo-python-runtime-postgres"
_PROJECT_PY = f"# The python project image.\nFROM {_RUNTIME}:v0.12.0\nCOPY contracts/ /app/contracts/\n"
_UV_TOOL_LIST = "continuo-python-runtime v0.12.0\n- continuo-runtime\n"


def _project_dir(**files: str) -> pathlib.Path:
    """A temporary project directory; the keyword Dockerfile_local writes Dockerfile.local."""
    path = pathlib.Path(tempfile.mkdtemp())
    for name, text in files.items():
        (path / name.replace("_local", ".local")).write_text(text)
    return path


class RuntimeVersionTest(unittest.TestCase):
    def test_reads_the_version_of_the_runtime_base_image(self):
        self.assertEqual(image_pins.runtime_version(_PROJECT_PY), "0.12.0")

    def test_accepts_platform_flag_stage_name_lowercase_keyword_and_crlf(self):
        text = "from --platform=linux/amd64 ghcr.io/carolsimone/continuo-python-runtime-trino:v1.2.3 AS base\r\n"
        self.assertEqual(image_pins.runtime_version(text), "1.2.3")

    def test_refuses_a_tag_that_is_not_an_exact_release(self):
        for tag in ("latest", "v0.12", "0.12.0", "V0.12.0", "v0.12.0-test1", "v0.12.0@sha256:" + "a" * 64):
            with self.subTest(tag=tag):
                with self.assertRaisesRegex(image_pins.PinError, r"continuo-python-runtime-<engine>:v<X\.Y\.Z>"):
                    image_pins.runtime_version(f"FROM {_RUNTIME}:{tag}\n")

    def test_refuses_a_dockerfile_without_the_runtime_base_image(self):
        text = f"FROM python:3.12-slim\n# FROM {_RUNTIME}:v0.12.0\n"
        with self.assertRaisesRegex(image_pins.PinError, "no FROM line names"):
            image_pins.runtime_version(text)

    def test_refuses_two_runtime_base_images(self):
        with self.assertRaisesRegex(image_pins.PinError, "2 FROM lines"):
            image_pins.runtime_version(_PROJECT_PY + f"FROM {_RUNTIME}:v0.11.0\n")


class InstalledRuntimeVersionTest(unittest.TestCase):
    def test_reads_the_runtime_line_among_other_tools(self):
        listing = "black v24.1.0\n- black\n" + _UV_TOOL_LIST
        self.assertEqual(image_pins.installed_runtime_version(listing), "0.12.0")

    def test_is_none_when_the_runtime_is_not_installed(self):
        self.assertIsNone(image_pins.installed_runtime_version("No tools installed\n"))


class RuntimeCommandsTest(unittest.TestCase):
    def test_runtime_version_prints_only_the_version(self):
        out = io.StringIO()
        code = image_pins.main(["runtime-version", str(_project_dir(Dockerfile=_PROJECT_PY))], stdout=out)
        self.assertEqual((code, out.getvalue()), (0, "0.12.0\n"))

    def test_runtime_version_logs_the_reason_and_prints_nothing(self):
        project = _project_dir(Dockerfile=f"FROM {_RUNTIME}:latest\n")
        out = io.StringIO()
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(["runtime-version", str(project)], stdout=out)
        self.assertEqual((code, out.getvalue()), (1, ""))
        self.assertIn(f"{project}/Dockerfile: FROM must name", logs.output[0])

    def test_a_project_without_a_dockerfile_fails(self):
        project = _project_dir()
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(["runtime-version", str(project)], stdout=io.StringIO())
        self.assertEqual(code, 1)
        self.assertIn(f"{project}/Dockerfile: no such file", logs.output[0])

    def test_check_installed_passes_when_the_cli_is_the_image_version(self):
        project = _project_dir(Dockerfile=_PROJECT_PY)
        code = image_pins.main(["check-installed", str(project)], stdin=io.StringIO(_UV_TOOL_LIST))
        self.assertEqual(code, 0)

    def test_check_installed_fails_naming_both_versions(self):
        project = _project_dir(Dockerfile=_PROJECT_PY)
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(
                ["check-installed", str(project)], stdin=io.StringIO("continuo-python-runtime v0.11.0\n")
            )
        self.assertEqual(code, 1)
        self.assertIn("continuo-python-runtime 0.11.0 is installed but", logs.output[0])
        self.assertIn("names 0.12.0", logs.output[0])

    def test_check_installed_fails_when_the_cli_is_missing(self):
        project = _project_dir(Dockerfile=_PROJECT_PY)
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(["check-installed", str(project)], stdin=io.StringIO("No tools installed\n"))
        self.assertEqual(code, 1)
        self.assertIn("continuo-python-runtime is not installed", logs.output[0])


_DBT = (
    "FROM python:3.12-slim\n"
    'RUN pip install --no-cache-dir "dbt-core==1.12.0b1" "dbt-postgres==1.10.0" '
    '"dbt-adapters==1.24.5" "dbt-common==1.39.0"\n'
    "USER 1000:1000\n"
)
_DBT_TODAY = 'FROM python:3.12-slim\nUSER 1000:1000\nRUN pip install --no-cache-dir "dbt-core==1.12.0b1" "dbt-postgres==1.10.0"\n'
_PINS = {"dbt-core": "1.12.0b1", "dbt-postgres": "1.10.0", "dbt-adapters": "1.24.5", "dbt-common": "1.39.0"}


class DbtPinsTest(unittest.TestCase):
    def test_reads_every_pinned_dbt_package(self):
        self.assertEqual(image_pins.dbt_pins(_DBT), _PINS)

    def test_reads_an_instruction_continued_over_several_lines(self):
        text = (
            "RUN pip install --no-cache-dir \\\r\n"
            "    dbt-core==1.12.0b1 \\\n"
            '    "dbt-postgres==1.10.0" \\\n'
            "    'dbt-adapters==1.24.5' dbt-common==1.39.0\n"
        )
        self.assertEqual(image_pins.dbt_pins(text), _PINS)

    def test_leaves_out_a_package_the_instruction_does_not_install(self):
        self.assertEqual(image_pins.dbt_pins(_DBT_TODAY), {"dbt-core": "1.12.0b1", "dbt-postgres": "1.10.0"})

    def test_refuses_a_package_not_pinned_with_double_equals(self):
        for spec in (
            "dbt-adapters>=1.24.5",
            "dbt-adapters",
            "dbt-adapters~=1.24",
            "dbt-adapters==1.24.*",
            "dbt-adapters==${ADAPTERS}",
        ):
            with self.subTest(spec=spec):
                with self.assertRaises(image_pins.PinError) as caught:
                    image_pins.dbt_pins(_DBT_TODAY.rstrip("\n") + f' "{spec}"\n')
                self.assertEqual(str(caught.exception), f"dbt-adapters must be pinned with == (got '{spec}')")

    def test_refuses_a_package_pinned_twice(self):
        text = _DBT_TODAY.rstrip("\n") + ' "dbt-postgres==1.9.0"\n'
        with self.assertRaises(image_pins.PinError) as caught:
            image_pins.dbt_pins(text)
        self.assertEqual(
            str(caught.exception), "dbt-postgres is pinned twice (got 'dbt-postgres==1.10.0' and 'dbt-postgres==1.9.0')"
        )

    def test_refuses_a_dockerfile_that_installs_no_dbt(self):
        with self.assertRaisesRegex(image_pins.PinError, "no RUN pip install instruction installs dbt-core"):
            image_pins.dbt_pins("FROM python:3.12-slim\nRUN pip install --no-cache-dir pyyaml==6.0.3\n")


_NO_USER = "names no USER, so the image runs as root: add USER 1000:1000 (a number other than 0)"


class UserProblemTest(unittest.TestCase):
    def test_a_user_named_by_a_number_other_than_0_passes(self):
        for user in ("1000", "1000:1000", "65532:65532", "1000:dbt", "10"):
            with self.subTest(user=user):
                self.assertIsNone(image_pins.user_problem(f"FROM python:3.12-slim\nUSER {user}\n"))

    def test_an_image_with_no_user_runs_as_root(self):
        self.assertEqual(image_pins.user_problem("FROM python:3.12-slim\nRUN true\n"), _NO_USER)

    def test_a_user_named_by_name_cannot_be_checked(self):
        for user, uid in (("dbt", "dbt"), ("dbt:dbt", "dbt"), ("${UID}", "${UID}"), ("１０００", "１０００")):
            with self.subTest(user=user):
                self.assertEqual(
                    image_pins.user_problem(f"FROM python:3.12-slim\nUSER {user}\n"),
                    f'names its user "{uid}" by name, so Kubernetes cannot check it is not root: '
                    "name it by number (USER 1000:1000)",
                )

    def test_user_0_runs_as_root(self):
        for user in ("0", "0:0", "00", "0:1000"):
            with self.subTest(user=user):
                self.assertEqual(
                    image_pins.user_problem(f"FROM python:3.12-slim\nUSER {user}\n"),
                    f"runs as root (USER {user}): name a user by number, a number other than 0 (USER 1000:1000)",
                )

    def test_the_last_user_wins(self):
        self.assertIsNone(image_pins.user_problem("FROM python:3.12-slim\nUSER 0\nRUN pip install x\nUSER 1000\n"))
        self.assertIn("runs as root", image_pins.user_problem("FROM python:3.12-slim\nUSER 1000\nUSER 0\n"))

    def test_only_the_last_stage_counts(self):
        # A builder stage's user is not the image's user: the final FROM starts again from root.
        text = "FROM python:3.12-slim AS build\nUSER 1000\nFROM python:3.12-slim\nCOPY --from=build /a /a\n"
        self.assertEqual(image_pins.user_problem(text), _NO_USER)

    def test_reads_a_lowercase_keyword_and_crlf(self):
        self.assertIsNone(image_pins.user_problem("from python:3.12-slim\r\nuser 1000:1000\r\n"))

    def test_a_comment_that_names_a_user_is_not_a_user(self):
        self.assertEqual(image_pins.user_problem("FROM python:3.12-slim\n# USER 1000\n"), _NO_USER)


class CheckDbtProjectTest(unittest.TestCase):
    def test_a_project_whose_dockerfiles_pin_the_same_versions_passes(self):
        self.assertEqual(image_pins.check_dbt_project(_project_dir(Dockerfile=_DBT, Dockerfile_local=_DBT)), [])

    def test_reports_each_missing_pin_of_each_dockerfile(self):
        project = _project_dir(Dockerfile=_DBT_TODAY, Dockerfile_local=_DBT_TODAY)
        self.assertEqual(
            image_pins.check_dbt_project(project),
            [
                f'{project}/Dockerfile: dbt-adapters is not pinned (add "dbt-adapters==<version>")',
                f'{project}/Dockerfile: dbt-common is not pinned (add "dbt-common==<version>")',
                f'{project}/Dockerfile.local: dbt-adapters is not pinned (add "dbt-adapters==<version>")',
                f'{project}/Dockerfile.local: dbt-common is not pinned (add "dbt-common==<version>")',
            ],
        )

    def test_reports_dockerfiles_that_disagree(self):
        local = _DBT.replace("dbt-adapters==1.24.5", "dbt-adapters==1.24.4")
        project = _project_dir(Dockerfile=_DBT, Dockerfile_local=local)
        self.assertEqual(
            image_pins.check_dbt_project(project),
            [f"{project}/Dockerfile.local pins dbt-adapters==1.24.4 but {project}/Dockerfile pins dbt-adapters==1.24.5"],
        )

    def test_a_project_without_a_dockerfile_fails(self):
        project = _project_dir(Dockerfile_local=_DBT)
        self.assertEqual(image_pins.check_dbt_project(project), [f"{project}/Dockerfile: no such file"])

    def test_reports_each_dockerfile_whose_image_runs_as_root(self):
        root = _DBT.replace("USER 1000:1000\n", "")
        project = _project_dir(Dockerfile=root, Dockerfile_local=root.replace("python:3.12-slim\n", "python:3.12-slim\nUSER dbt\n"))
        self.assertEqual(
            image_pins.check_dbt_project(project),
            [
                f"{project}/Dockerfile: {_NO_USER}",
                f'{project}/Dockerfile.local: names its user "dbt" by name, so Kubernetes cannot check it is not root: '
                "name it by number (USER 1000:1000)",
            ],
        )

    def test_check_dbt_logs_the_pins_and_passes(self):
        project = _project_dir(Dockerfile=_DBT)
        with self.assertLogs("image_pins", "INFO") as logs:
            self.assertEqual(image_pins.main(["check-dbt", str(project)]), 0)
        self.assertIn(
            f"{project} pins dbt-core==1.12.0b1 dbt-postgres==1.10.0 dbt-adapters==1.24.5 dbt-common==1.39.0",
            logs.output[-1],
        )

    def test_check_dbt_logs_every_problem_and_fails(self):
        project = _project_dir(Dockerfile=_DBT_TODAY)
        with self.assertLogs("image_pins", "ERROR") as logs:
            self.assertEqual(image_pins.main(["check-dbt", str(project)]), 1)
        self.assertEqual(len(logs.output), 2)


_PINS_LIST = ["dbt-core==1.12.0b1", "dbt-postgres==1.10.0", "dbt-adapters==1.24.5", "dbt-common==1.39.0"]


class DbtRequirementsTest(unittest.TestCase):
    def test_lists_the_pins_in_dbt_packages_order(self):
        # The Dockerfile names the packages in another order; the list follows DBT_PACKAGES.
        text = 'RUN pip install "dbt-common==1.39.0" "dbt-adapters==1.24.5" "dbt-postgres==1.10.0" "dbt-core==1.12.0b1"\n'
        self.assertEqual(image_pins.dbt_requirements(text), _PINS_LIST)

    def test_lists_the_pins_of_the_project_image(self):
        self.assertEqual(image_pins.dbt_requirements(_DBT), _PINS_LIST)

    def test_leaves_out_a_package_the_instruction_does_not_install(self):
        self.assertEqual(image_pins.dbt_requirements(_DBT_TODAY), ["dbt-core==1.12.0b1", "dbt-postgres==1.10.0"])

    def test_refuses_a_loose_pin(self):
        for spec in ("dbt-adapters>=1.24.5", "dbt-adapters", "dbt-adapters~=1.24", "dbt-adapters==1.24.*"):
            with self.subTest(spec=spec):
                with self.assertRaises(image_pins.PinError) as caught:
                    image_pins.dbt_requirements(_DBT_TODAY.rstrip("\n") + f' "{spec}"\n')
                self.assertEqual(str(caught.exception), f"dbt-adapters must be pinned with == (got '{spec}')")

    def test_refuses_a_dockerfile_that_installs_no_dbt(self):
        with self.assertRaisesRegex(image_pins.PinError, "no RUN pip install instruction installs dbt-core"):
            image_pins.dbt_requirements("FROM python:3.12-slim\n")


class DbtRequirementsCommandTest(unittest.TestCase):
    def test_prints_one_requirement_per_line_and_nothing_else(self):
        out = io.StringIO()
        code = image_pins.main(["dbt-requirements", str(_project_dir(Dockerfile=_DBT))], stdout=out)
        self.assertEqual((code, out.getvalue()), (0, "".join(f"{pin}\n" for pin in _PINS_LIST)))

    def test_reads_the_dockerfile_alone_not_the_local_one(self):
        local = _DBT.replace("dbt-adapters==1.24.5", "dbt-adapters==1.24.4")
        out = io.StringIO()
        code = image_pins.main(
            ["dbt-requirements", str(_project_dir(Dockerfile=_DBT, Dockerfile_local=local))], stdout=out
        )
        self.assertEqual((code, out.getvalue()), (0, "".join(f"{pin}\n" for pin in _PINS_LIST)))

    def test_a_loose_pin_logs_the_reason_and_prints_nothing(self):
        project = _project_dir(Dockerfile=_DBT.replace("dbt-common==1.39.0", "dbt-common>=1.39.0"))
        out = io.StringIO()
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(["dbt-requirements", str(project)], stdout=out)
        self.assertEqual((code, out.getvalue()), (1, ""))
        self.assertEqual(
            logs.output, [f"ERROR:image_pins:{project}/Dockerfile: dbt-common must be pinned with == (got 'dbt-common>=1.39.0')"]
        )

    def test_a_project_without_a_dockerfile_fails_and_prints_nothing(self):
        project = _project_dir()
        out = io.StringIO()
        with self.assertLogs("image_pins", "ERROR") as logs:
            code = image_pins.main(["dbt-requirements", str(project)], stdout=out)
        self.assertEqual((code, out.getvalue()), (1, ""))
        self.assertEqual(logs.output, [f"ERROR:image_pins:{project}/Dockerfile: no such file"])


_REPO = pathlib.Path(__file__).resolve().parents[2]


class EveryDbtProjectOfTheRepositoryTest(unittest.TestCase):
    """ci.yml checks only the project a pull request changes; this checks every dbt project at once."""

    def test_every_dbt_project_passes_check_dbt(self):
        projects = sorted(path.parent for path in (_REPO / "projects").glob("*/dbt_project.yml"))
        self.assertTrue(projects, "no dbt project under projects/")
        for project in projects:
            with self.subTest(project=project.name):
                self.assertEqual(image_pins.check_dbt_project(project), [])
