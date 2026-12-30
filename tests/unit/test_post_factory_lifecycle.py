import json
from pathlib import Path

import allure
import pytest

pytestmark = pytest.mark.unit

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def run_post_scenario(pytester):
    pytester.makeini(f"[pytest]\npythonpath = {PROJECT_ROOT}\n")
    # Import the actual fixture; only the service is replaced in the child pytest run.
    pytester.makeconftest(
        """
        import json
        from pathlib import Path

        import pytest
        import requests

        from models.post import Post
        from tests.conftest import post_factory

        SCENARIO = json.loads(Path("scenario.json").read_text(encoding="utf-8"))
        CREATED = []
        DELETED = []
        ORIGINAL_ERRORS = []

        class FakePostsService:
            def create_post(self, post):
                post_id = 101 + len(CREATED)
                CREATED.append(post_id)
                return Post(
                    id=post_id, user_id=post.user_id, title=post.title, body=post.body
                )

            def delete_post(self, post_id):
                DELETED.append(post_id)
                if post_id in SCENARIO["error_ids"]:
                    error = requests.RequestException(f"Cannot delete {post_id}")
                    ORIGINAL_ERRORS.append(error)
                    raise error

        @pytest.fixture
        def posts_service():
            return FakePostsService()

        def pytest_runtest_makereport(item, call):
            if call.when != "teardown":
                return
            error = call.excinfo.value if call.excinfo else None
            exceptions = error.exceptions if isinstance(error, ExceptionGroup) else ()
            report = {
                "created": CREATED,
                "deleted": DELETED,
                "cleanup_error_type": type(error).__name__ if error else None,
                "cleanup_messages": [str(exc) for exc in exceptions],
                "original_errors_preserved": (
                    len(exceptions) == len(ORIGINAL_ERRORS)
                    and all(exc is original for exc, original in zip(exceptions, ORIGINAL_ERRORS))
                ),
            }
            Path("lifecycle.json").write_text(json.dumps(report), encoding="utf-8")
        """
    )
    pytester.makepyfile(
        test_scenario="""
        import json
        from pathlib import Path

        def test_created_posts(post_factory):
            posts = [
                post_factory(title=f"Post {index}", body="Body", user_id=7)
                for index in range(3)
            ]
            assert [post.id for post in posts] == [101, 102, 103]
            scenario = json.loads(Path("scenario.json").read_text(encoding="utf-8"))
            assert not scenario["fail_test"], "Intentional test failure"
        """
    )

    def run(*, fail_test=False, error_ids=()):
        scenario = {"fail_test": fail_test, "error_ids": error_ids}
        (pytester.path / "scenario.json").write_text(json.dumps(scenario), encoding="utf-8")
        result = pytester.runpytest_subprocess("-q", timeout=15)
        report = json.loads((pytester.path / "lifecycle.json").read_text(encoding="utf-8"))
        return result, report

    return run


@allure.feature("Post fixtures")
@allure.story("Resource cleanup")
@pytest.mark.parametrize("fail_test", [False, True], ids=["successful-test", "failed-test"])
def test_posts_are_deleted_after_test(run_post_scenario, fail_test):
    result, report = run_post_scenario(fail_test=fail_test)

    result.assert_outcomes(passed=int(not fail_test), failed=int(fail_test))
    assert report["created"] == [101, 102, 103]
    assert report["deleted"] == [101, 102, 103]
    assert report["cleanup_error_type"] is None


@allure.feature("Post fixtures")
@allure.story("Cleanup errors")
def test_cleanup_attempts_all_deletions_and_groups_errors(run_post_scenario):
    result, report = run_post_scenario(error_ids=[101, 102])

    result.assert_outcomes(passed=1, errors=1)
    assert report["created"] == [101, 102, 103]
    assert report["deleted"] == [101, 102, 103]
    assert report["cleanup_error_type"] == "ExceptionGroup"
    assert report["cleanup_messages"] == ["Cannot delete 101", "Cannot delete 102"]
    assert report["original_errors_preserved"] is True
