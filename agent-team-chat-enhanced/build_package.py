#!/usr/bin/env python3
"""
Simple package builder for Agent Team Chat Enhanced

This script creates a distributable package without complex build isolation.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

def run_command(cmd):
    """Run a command and print output"""
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        print(f"Command failed with return code {result.returncode}")
        return False
    return True

def main():
    print("🏗️  Building Agent Team Chat Enhanced Package")
    print("=" * 50)

    # Clean previous builds
    print("🧹 Cleaning previous builds...")
    for dir_name in ["build", "dist", "src/agent_team_chat_enhanced.egg-info"]:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Removed {dir_name}")

    # Try setuptools build first
    print("\n📦 Building with setuptools...")
    success = run_command([sys.executable, "setup.py", "sdist", "bdist_wheel"])

    if not success:
        # Fallback to manual packaging
        print("\n📦 Setuptools failed, trying manual approach...")

        # Create distribution directory
        os.makedirs("dist", exist_ok=True)

        # Create source distribution manually
        print("Creating source distribution...")

        # Use pip to create a wheel
        success = run_command([
            sys.executable, "-m", "pip", "wheel",
            "--no-deps", "--wheel-dir", "dist", "."
        ])

    if success and os.path.exists("dist"):
        print("\n✅ Package built successfully!")
        print("📁 Distribution files:")
        for file in os.listdir("dist"):
            print(f"   {file}")

        print("\n🧪 Testing installation...")

        # Find the wheel file
        wheel_files = [f for f in os.listdir("dist") if f.endswith(".whl")]
        if wheel_files:
            wheel_file = wheel_files[0]
            print(f"Testing wheel: {wheel_file}")

            # Test installation
            test_success = run_command([
                sys.executable, "-m", "pip", "install", "--force-reinstall",
                f"dist/{wheel_file}"
            ])

            if test_success:
                print("✅ Package installation test passed!")

                # Test commands
                print("\n🧪 Testing commands...")

                # Test imports
                import_success = run_command([
                    sys.executable, "-c",
                    "import agent_team_chat; print('✅ Import works')"
                ])

                if import_success:
                    print("✅ All tests passed!")
                    print("\n📋 Package is ready for distribution!")
                    print("\n📤 To upload to PyPI:")
                    print("   pip install twine")
                    print("   twine upload dist/*")

                    return True

    print("❌ Package build failed")
    return False

if __name__ == "__main__":
    sys.exit(0 if main() else 1)