#!/usr/bin/env python3
"""
Porto Data Processing Runner

This script provides a simple interface to run the data cleaning pipeline
with proper sequencing and error handling.
"""

import sys
import subprocess
import time
from pathlib import Path


def run_command(description: str, command: list, check_output: bool = False):
    """
    Run a command with proper error handling and user feedback.
    
    Args:
        description: Human-readable description of the command
        command: List of command arguments
        check_output: Whether to capture and return output
    """
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print('='*60)
    
    try:
        if check_output:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            return result.stdout
        else:
            subprocess.run(command, check=True)
            print(f"✓ {description} completed successfully")
            return None
    
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed with exit code {e.returncode}")
        if hasattr(e, 'stderr') and e.stderr:
            print(f"Error: {e.stderr}")
        return None
    except FileNotFoundError:
        print(f"✗ Command not found: {' '.join(command)}")
        return None


def check_prerequisites():
    """Check if all required files and dependencies are available."""
    print("Checking prerequisites...")
    
    # Check if CSV file exists
    csv_path = Path("porto.csv")
    if not csv_path.exists():
        print("✗ porto.csv not found in current directory")
        return False
    else:
        print(f"✓ Found porto.csv ({csv_path.stat().st_size / (1024*1024):.1f} MB)")
    
    # Check if Python scripts exist
    required_scripts = [
        "porto_data_analyzer.py",
        "porto_test_cleaner.py", 
        "porto_data_cleaner.py",
        "DbConnector_Docker.py"
    ]
    
    for script in required_scripts:
        if not Path(script).exists():
            print(f"✗ Required script not found: {script}")
            return False
        else:
            print(f"✓ Found {script}")
    
    # Check if Docker is running (optional check)
    docker_result = run_command("Checking Docker status", ["docker", "ps"], check_output=True)
    if docker_result is None:
        print("⚠ Docker may not be running - ensure database is accessible")
    else:
        print("✓ Docker is running")
    
    return True


def main():
    """Main execution function."""
    print("Porto Data Processing Pipeline")
    print("=" * 40)
    
    if not check_prerequisites():
        print("\n✗ Prerequisites check failed. Please fix the issues above.")
        sys.exit(1)
    
    print("\n✓ All prerequisites satisfied")
    
    # Ask user for confirmation
    print("\nThis pipeline will:")
    print("1. Analyze the porto.csv data structure")
    print("2. Test database connectivity and schema")
    print("3. Process and insert ALL data (may take hours)")
    
    response = input("\nDo you want to continue? (y/N): ").strip().lower()
    if response not in ['y', 'yes']:
        print("Operation cancelled by user.")
        sys.exit(0)
    
    start_time = time.time()
    
    # Step 1: Data Analysis
    print("\n" + "="*60)
    print("PHASE 1: DATA ANALYSIS")
    print("="*60)
    
    result = run_command(
        "Analyzing data structure and quality",
        [sys.executable, "porto_data_analyzer.py"]
    )
    
    if result is None:
        print("⚠ Data analysis failed, but continuing...")
    
    input("\nPress Enter to continue to database testing...")
    
    # Step 2: Database Testing
    print("\n" + "="*60)
    print("PHASE 2: DATABASE TESTING")
    print("="*60)
    
    result = run_command(
        "Testing database schema and connectivity",
        [sys.executable, "porto_test_cleaner.py"]
    )
    
    if result is None:
        print("✗ Database testing failed. Please check your database setup.")
        response = input("Continue anyway? (y/N): ").strip().lower()
        if response not in ['y', 'yes']:
            sys.exit(1)
    
    input("\nPress Enter to continue to full data processing...")
    
    # Step 3: Full Data Processing
    print("\n" + "="*60)
    print("PHASE 3: FULL DATA PROCESSING")
    print("="*60)
    print("⚠ This step processes ~1.7M records and may take several hours")
    print("⚠ You can interrupt with Ctrl+C if needed")
    
    final_confirm = input("Start full processing? (y/N): ").strip().lower()
    if final_confirm not in ['y', 'yes']:
        print("Full processing cancelled by user.")
        sys.exit(0)
    
    processing_start = time.time()
    
    result = run_command(
        "Processing and inserting all Porto data",
        [sys.executable, "porto_data_cleaner.py"]
    )
    
    processing_time = time.time() - processing_start
    total_time = time.time() - start_time
    
    # Summary
    print("\n" + "="*60)
    print("PIPELINE SUMMARY")
    print("="*60)
    
    if result is None:
        print("✗ Data processing completed with errors")
    else:
        print("✓ Data processing completed successfully")
    
    print(f"Processing time: {processing_time/60:.1f} minutes")
    print(f"Total pipeline time: {total_time/60:.1f} minutes")
    
    print("\nNext steps:")
    print("- Run database queries to validate data")
    print("- Check the final statistics output")
    print("- Consider running EDA scripts for analysis")


def quick_test():
    """Run only the testing phases without full data processing."""
    print("Porto Data Pipeline - Quick Test Mode")
    print("=" * 40)
    
    if not check_prerequisites():
        print("\n✗ Prerequisites check failed.")
        sys.exit(1)
    
    # Data Analysis
    run_command(
        "Analyzing sample data",
        [sys.executable, "porto_data_analyzer.py"]
    )
    
    # Database Testing
    run_command(
        "Testing database connectivity",
        [sys.executable, "porto_test_cleaner.py"]
    )
    
    print("\n✓ Quick test completed")
    print("Run with --full flag for complete processing")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        quick_test()
    else:
        main()