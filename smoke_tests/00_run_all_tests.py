"""
Run All Smoke Tests

Executes all smoke tests in sequence and reports results.
"""

import subprocess
import sys
from pathlib import Path


def run_test(test_name, script_path):
    """Run a single smoke test"""
    print(f"\n{'='*80}")
    print(f"Running: {test_name}")
    print(f"{'='*80}\n")

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=Path(__file__).parent.parent,
            capture_output=False,
            text=True
        )
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to run test: {e}")
        return False


def main():
    """Run all smoke tests"""
    smoke_tests_dir = Path(__file__).parent

    tests = [
        ("Smoke Test 1: Gmail Connection", smoke_tests_dir / "01_test_gmail.py"),
        ("Smoke Test 2: Email Filter", smoke_tests_dir / "02_test_email_filter.py"),
        ("Smoke Test 3: PDF Downloader", smoke_tests_dir / "03_test_pdf_download.py"),
    ]

    print("=" * 80)
    print("FLOWFOLIO SMOKE TESTS")
    print("=" * 80)
    print(f"\nRunning {len(tests)} smoke tests...\n")

    results = []
    for test_name, script_path in tests:
        if not script_path.exists():
            print(f"❌ Test script not found: {script_path}")
            results.append((test_name, False))
            continue

        success = run_test(test_name, script_path)
        results.append((test_name, success))

        if not success:
            print(f"\n⚠️  {test_name} FAILED")
            print("Stopping test execution.")
            break

    # Print summary
    print("\n" + "=" * 80)
    print("SMOKE TEST SUMMARY")
    print("=" * 80)

    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status}: {test_name}")

    passed = sum(1 for _, success in results if success)
    total = len(results)

    print(f"\nTotal: {passed}/{total} passed")

    if passed == total:
        print("\n🎉 All smoke tests passed! Ready to build the pipeline.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Fix issues before proceeding.")

    print("=" * 80)

    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
