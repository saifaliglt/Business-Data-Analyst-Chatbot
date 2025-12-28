"""
Setup Validation Script
Validates that all components are properly installed and configured
"""

import sys
import os

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required. Current version:", sys.version)
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'fastapi', 'uvicorn', 'pandas', 'numpy', 
        'plotly', 'streamlit', 'sqlalchemy', 'pydantic', 'requests'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} NOT installed")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    return True

def check_data_files():
    """Check if data files exist"""
    db_path = 'data/sample_data.db'
    if os.path.exists(db_path):
        print(f"✅ Database found: {db_path}")
        return True
    else:
        print(f"❌ Database not found: {db_path}")
        print("Run: python data/generate_sample_data.py")
        return False

def check_project_structure():
    """Check if project structure is correct"""
    required_dirs = [
        'analytics', 'api', 'data', 'frontend', 
        'nlp', 'utils', 'visualization'
    ]
    
    missing_dirs = []
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✅ Directory exists: {dir_name}/")
        else:
            print(f"❌ Directory missing: {dir_name}/")
            missing_dirs.append(dir_name)
    
    if missing_dirs:
        return False
    return True

def check_key_files():
    """Check if key files exist"""
    key_files = [
        'api/main.py',
        'frontend/app.py',
        'nlp/query_router.py',
        'data/generate_sample_data.py',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    for file_path in key_files:
        if os.path.exists(file_path):
            print(f"✅ File exists: {file_path}")
        else:
            print(f"❌ File missing: {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        return False
    return True

def main():
    """Run all validation checks"""
    print("=" * 60)
    print("Business & Data Analyst Chatbot - Setup Validation")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Project Structure", check_project_structure),
        ("Key Files", check_key_files),
        ("Dependencies", check_dependencies),
        ("Data Files", check_data_files),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 Checking {name}...")
        result = check_func()
        results.append((name, result))
    
    print("\n" + "=" * 60)
    print("Validation Summary")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_passed = False
    
    print()
    if all_passed:
        print("🎉 All checks passed! Setup is complete.")
        print("\nNext steps:")
        print("1. Start backend: uvicorn api.main:app --reload --port 8000")
        print("2. Start frontend: streamlit run frontend/app.py")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

