"""
Demonstration script for Porto Taxi EDA Analysis
===============================================

This script demonstrates how to run the EDA analysis on the Porto taxi dataset.
It includes setup instructions and example usage.

Usage:
    python demo_eda.py

Author: Generated for TDT4225 Assignment 2
Date: October 2025
"""

import os
import sys

def check_dependencies():
    """Check if required packages are installed."""
    required_packages = ['pandas', 'numpy', 'matplotlib', 'seaborn']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_packages():
    """Install required packages."""
    print("📦 Installing required packages...")
    print("   Run: pip install -r requirements.txt")
    print("   Or manually: pip install pandas numpy matplotlib seaborn")

def check_data_file():
    """Check if the porto.csv file exists."""
    return os.path.exists('porto.csv')

def main():
    """Main demonstration function."""
    print("🚕 Porto Taxi Dataset EDA - Demo Setup")
    print("=" * 45)
    
    # Check data file
    if not check_data_file():
        print("❌ ERROR: porto.csv file not found!")
        print("   Please ensure the porto.csv file is in the current directory.")
        return False
    else:
        print("✅ Data file found: porto.csv")
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        install_packages()
        return False
    else:
        print("✅ All required packages are installed")
    
    print("\n📊 Available EDA Scripts:")
    print("1. porto_eda.py - Comprehensive analysis (full-featured)")
    print("2. porto_eda_quick.py - Quick analysis (faster, smaller sample)")
    
    print("\n🚀 Running Quick EDA Analysis...")
    print("=" * 45)
    
    # Import and run the quick analysis
    try:
        from porto_eda_quick import analyze_porto_dataset
        analyze_porto_dataset(sample_size=10000)  # Small sample for demo
        
        print("\n🎉 Demo completed successfully!")
        print("\n📝 Next Steps:")
        print("1. For full analysis: python porto_eda.py")
        print("2. For quick analysis: python porto_eda_quick.py")
        print("3. Check generated visualizations (PNG files)")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Please install missing packages first")
        return False
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)