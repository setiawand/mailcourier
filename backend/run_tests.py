#!/usr/bin/env python3
"""
Test runner script for MailCourier backend tests.

This script provides a convenient way to run all tests with proper configuration
and reporting. It supports various test execution modes and generates coverage reports.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py --verbose          # Run with verbose output
    python run_tests.py --coverage         # Run with coverage report
    python run_tests.py --module auth      # Run specific test module
    python run_tests.py --fast             # Run without coverage (faster)
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed")
        print(f"Error: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False
    except FileNotFoundError:
        print(f"✗ Command not found: {cmd[0]}")
        print("Make sure pytest is installed: pip install pytest pytest-cov pytest-asyncio")
        return False


def install_dependencies():
    """Install test dependencies if not already installed."""
    dependencies = [
        "pytest>=7.0.0",
        "pytest-cov>=4.0.0",
        "pytest-asyncio>=0.21.0",
        "httpx>=0.24.0",  # For TestClient
        "faker>=18.0.0",  # For generating test data
    ]
    
    print("Installing test dependencies...")
    for dep in dependencies:
        cmd = [sys.executable, "-m", "pip", "install", dep]
        if not run_command(cmd, f"Installing {dep}"):
            return False
    return True


def run_tests(args):
    """Run the test suite with specified options."""
    # Base pytest command
    cmd = [sys.executable, "-m", "pytest"]
    
    # Add test directory
    cmd.append("tests/")
    
    # Add verbose flag if requested
    if args.verbose:
        cmd.extend(["-v", "-s"])
    
    # Add coverage if requested
    if args.coverage and not args.fast:
        cmd.extend([
            "--cov=app",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-fail-under=80"
        ])
    
    # Add specific module if requested
    if args.module:
        cmd[-1] = f"tests/test_{args.module}.py"
    
    # Add other pytest options
    cmd.extend([
        "--tb=short",  # Shorter traceback format
        "--strict-markers",  # Strict marker checking
        "-ra",  # Show all test results
    ])
    
    # Set environment variables for testing
    env = os.environ.copy()
    env.update({
        "TESTING": "1",
        "DATABASE_URL": "sqlite:///./test.db",
        "SECRET_KEY": "test-secret-key-for-testing-only",
        "REDIS_URL": "redis://localhost:6379/1",  # Use different Redis DB for tests
    })
    
    print(f"\nRunning tests with command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, env=env, cwd=backend_dir)
        return result.returncode == 0
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        return False
    except Exception as e:
        print(f"\nError running tests: {e}")
        return False


def generate_coverage_report():
    """Generate and display coverage report."""
    coverage_dir = backend_dir / "htmlcov"
    if coverage_dir.exists():
        print(f"\n📊 Coverage report generated at: {coverage_dir / 'index.html'}")
        print("Open this file in your browser to view detailed coverage information.")
        return True
    return False


def check_test_environment():
    """Check if the test environment is properly set up."""
    print("Checking test environment...")
    
    # Check if we're in the right directory
    if not (backend_dir / "app").exists():
        print("✗ Error: Not in the backend directory or app/ folder not found")
        return False
    
    # Check if tests directory exists
    if not (backend_dir / "tests").exists():
        print("✗ Error: tests/ directory not found")
        return False
    
    # Check if conftest.py exists
    if not (backend_dir / "tests" / "conftest.py").exists():
        print("✗ Error: tests/conftest.py not found")
        return False
    
    print("✓ Test environment looks good")
    return True


def main():
    """Main function to run tests."""
    parser = argparse.ArgumentParser(
        description="Run MailCourier backend tests",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_tests.py                    # Run all tests
  python run_tests.py --verbose          # Run with verbose output
  python run_tests.py --coverage         # Run with coverage report
  python run_tests.py --module auth      # Run only authentication tests
  python run_tests.py --fast             # Run without coverage (faster)
  python run_tests.py --install-deps     # Install test dependencies
        """
    )
    
    parser.add_argument(
        "--verbose", "-v", 
        action="store_true", 
        help="Run tests with verbose output"
    )
    parser.add_argument(
        "--coverage", "-c", 
        action="store_true", 
        help="Generate coverage report"
    )
    parser.add_argument(
        "--module", "-m", 
        type=str, 
        help="Run specific test module (e.g., 'auth', 'subscribers', 'campaigns')"
    )
    parser.add_argument(
        "--fast", "-f", 
        action="store_true", 
        help="Run tests without coverage (faster execution)"
    )
    parser.add_argument(
        "--install-deps", 
        action="store_true", 
        help="Install test dependencies"
    )
    
    args = parser.parse_args()
    
    print("🧪 MailCourier Backend Test Runner")
    print("=" * 40)
    
    # Install dependencies if requested
    if args.install_deps:
        if not install_dependencies():
            sys.exit(1)
        print("\n✓ Dependencies installed successfully")
        return
    
    # Check test environment
    if not check_test_environment():
        sys.exit(1)
    
    # Run tests
    success = run_tests(args)
    
    # Generate coverage report if requested and tests passed
    if success and args.coverage and not args.fast:
        generate_coverage_report()
    
    # Print summary
    print("\n" + "=" * 40)
    if success:
        print("✅ All tests passed!")
        if args.coverage and not args.fast:
            print("📊 Coverage report generated")
    else:
        print("❌ Some tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()