"""
NPM Package Analyzer - Main Script
Comprehensive NPM package analysis tool
"""

import sys
import argparse
import os
from typing import Optional

from package_downloader import PackageDownloader
from package_extractor import PackageExtractor
from hash_calculator import HashCalculator
from file_analyzer import FileAnalyzer
from version_diff import VersionDiff
from report_generator import ReportGenerator
from code_diff import CodeDiff


class NPMPackageAnalyzer:
    """Main orchestrator for NPM package analysis"""
    
    def __init__(self, cache_dir: str = './npm_cache', output_dir: str = './reports'):
        """
        Initialize the analyzer
        
        Args:
            cache_dir: Directory to cache downloaded packages
            output_dir: Directory to save reports
        """
        self.cache_dir = cache_dir
        self.output_dir = output_dir
        
        # Initialize components
        self.downloader = PackageDownloader(cache_dir=cache_dir)
        self.extractor = PackageExtractor()
        self.hash_calculator = HashCalculator()
        self.version_diff = VersionDiff()
        self.report_generator = ReportGenerator(output_dir=output_dir)
        self.code_diff = CodeDiff()
        
        # Create directories
        os.makedirs(cache_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)
    
    def analyze_package(self, 
                       package_name: str, 
                       version: Optional[str] = None,
                       compare_with: Optional[str] = None) -> str:
        """
        Analyze an NPM package and generate report
        
        Args:
            package_name: Name of the NPM package
            version: Specific version (defaults to latest)
            compare_with: Optional version to compare against
            
        Returns:
            Path to generated report
        """
        print(f"\n{'='*60}")
        print(f"Analyzing NPM Package: {package_name}")
        print(f"{'='*60}\n")
        
        # Step 1: Download package
        print("[1/7] Downloading package...")
        tarball_path, version_metadata = self.downloader.download_package(package_name, version)
        current_version = version_metadata['version']
        
        # Step 2: Extract package
        print("[2/7] Extracting package...")
        package_dir = self.extractor.extract_tarball(tarball_path, package_name, current_version)
        
        # Step 3: Extract metadata
        print("[3/7] Extracting metadata...")
        metadata = self.extractor.extract_metadata(package_dir, version_metadata)
        self._print_metadata_summary(metadata)
        
        # Step 4: Get file list
        print("[4/7] Scanning files...")
        file_list = self.extractor.get_file_list(package_dir)
        print(f"Found {len(file_list)} files")
        
        # Step 5: Calculate hashes
        print("[5/7] Calculating file hashes...")
        file_hashes = self.hash_calculator.calculate_directory_hashes(
            package_dir, 
            file_list,
            algorithms=['sha256', 'sha1']
        )
        
        # Verify package hash
        npm_hash = metadata.get('npm_tarball_hash', '')
        if npm_hash:
            print(f"NPM Package Hash: {npm_hash}")
        
        # Step 6: Analyze files
        print("[6/7] Analyzing file types and JavaScript modules...")
        analyzer = FileAnalyzer(package_dir)
        file_analysis = analyzer.analyze_files(file_list)
        self._print_analysis_summary(file_analysis)
        
        # Step 7: Compare versions if requested
        diff_result = None
        old_metadata = None
        
        if compare_with:
            print(f"\n[7/7] Comparing with version {compare_with}...")
            try:
                old_metadata, old_analysis, old_hashes, old_package_dir = self._analyze_version(
                    package_name, 
                    compare_with,
                    return_package_dir=True
                )
                
                diff_result = self.version_diff.compare_versions(
                    old_hashes,
                    file_hashes,
                    old_analysis,
                    file_analysis
                )
                
                # Get important changes
                diff_result['important_changes'] = self.version_diff.get_important_changes(diff_result)
                
                # Generate code diffs for modified and added source files
                print("Generating source code diffs...")
                code_diffs = self.code_diff.generate_file_diffs(
                    old_package_dir,
                    package_dir,
                    diff_result.get('modified_files', []),
                    diff_result.get('added_files', [])
                )
                
                if code_diffs:
                    diff_result['code_diffs'] = code_diffs
                    diff_result['code_diff_summary'] = self.code_diff.get_diff_summary(code_diffs)
                    print(f"Generated diffs for {len(code_diffs)} source files")
                
                self._print_diff_summary(diff_result)
            except Exception as e:
                print(f"Error comparing versions: {e}")
        else:
            print("[7/7] No version comparison requested")
        
        # Generate report
        print("\nGenerating HTML dashboard...")
        report_path = self.report_generator.generate_dashboard(
            metadata,
            file_analysis,
            file_hashes,
            diff_result,
            old_metadata
        )
        
        print(f"\n{'='*60}")
        print("Analysis Complete!")
        print(f"{'='*60}")
        print(f"\n📊 Dashboard: {os.path.abspath(report_path)}")
        
        return report_path
    
    def _analyze_version(self, package_name: str, version: str, return_package_dir: bool = False):
        """Helper to analyze a specific version"""
        tarball_path, version_metadata = self.downloader.download_package(package_name, version)
        package_dir = self.extractor.extract_tarball(tarball_path, package_name, version)
        metadata = self.extractor.extract_metadata(package_dir, version_metadata)
        file_list = self.extractor.get_file_list(package_dir)
        file_hashes = self.hash_calculator.calculate_directory_hashes(package_dir, file_list)
        analyzer = FileAnalyzer(package_dir)
        file_analysis = analyzer.analyze_files(file_list)
        
        if return_package_dir:
            return metadata, file_analysis, file_hashes, package_dir
        return metadata, file_analysis, file_hashes
    
    def _print_metadata_summary(self, metadata: dict):
        """Print metadata summary"""
        print(f"\nPackage: {metadata['name']}")
        print(f"Version: {metadata['version']}")
        print(f"Author: {metadata['author']}")
        print(f"License: {metadata['license']}")
        print(f"Description: {metadata['description'][:100]}...")
    
    def _print_analysis_summary(self, analysis: dict):
        """Print file analysis summary"""
        stats = analysis.get('statistics', {})
        print(f"\nFile Analysis:")
        print(f"  Total Files: {analysis['total_files']}")
        print(f"  JavaScript: {stats.get('js_files', 0)}")
        print(f"  TypeScript: {stats.get('ts_files', 0)}")
        print(f"  Config: {stats.get('config_files', 0)}")
        print(f"  Tests: {stats.get('test_files', 0)}")
        print(f"  Total Size: {stats.get('total_size_mb', 0):.2f} MB")
    
    def _print_diff_summary(self, diff: dict):
        """Print version diff summary"""
        summary = diff.get('summary', {})
        print(f"\nVersion Diff:")
        print(f"  Files Added: {summary.get('total_added', 0)}")
        print(f"  Files Removed: {summary.get('total_removed', 0)}")
        print(f"  Files Modified: {summary.get('total_modified', 0)}")
        print(f"  Total Changes: {summary.get('total_changes', 0)}")
        
        js_changes = diff.get('javascript_changes', {})
        if js_changes.get('total_js_changes', 0) > 0:
            print(f"\nJavaScript Changes:")
            print(f"  New Modules: {js_changes.get('new_modules', 0)}")
            print(f"  Deleted Modules: {js_changes.get('deleted_modules', 0)}")
            print(f"  Updated Modules: {js_changes.get('updated_modules', 0)}")
        
        code_diff_summary = diff.get('code_diff_summary', {})
        if code_diff_summary:
            print(f"\nSource Code Changes:")
            print(f"  Files with diffs: {code_diff_summary.get('total_files_changed', 0)}")
            print(f"  Lines added: +{code_diff_summary.get('total_lines_added', 0)}")
            print(f"  Lines removed: -{code_diff_summary.get('total_lines_removed', 0)}")
    
    def list_versions(self, package_name: str):
        """List all available versions of a package"""
        print(f"\nFetching versions for {package_name}...")
        versions = self.downloader.list_available_versions(package_name)
        
        print(f"\nAvailable versions ({len(versions)}):")
        # Show last 20 versions
        for version in versions[-20:]:
            print(f"  - {version}")
        
        if len(versions) > 20:
            print(f"\n  ... and {len(versions) - 20} older versions")
        
        return versions


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='NPM Package Analyzer - Comprehensive package analysis tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze latest version of a package
  python main.py analyze lodash
  
  # Analyze specific version
  python main.py analyze lodash --version 4.17.21
  
  # Compare two versions
  python main.py analyze lodash --version 4.17.21 --compare-with 4.17.20
  
  # List available versions
  python main.py list-versions lodash
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze an NPM package')
    analyze_parser.add_argument('package', help='NPM package name')
    analyze_parser.add_argument('--version', '-v', help='Specific version to analyze')
    analyze_parser.add_argument('--compare-with', '-c', help='Version to compare against')
    analyze_parser.add_argument('--cache-dir', default='./npm_cache', help='Cache directory')
    analyze_parser.add_argument('--output-dir', default='./reports', help='Output directory')
    
    # List versions command
    list_parser = subparsers.add_parser('list-versions', help='List available versions')
    list_parser.add_argument('package', help='NPM package name')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        if args.command == 'analyze':
            analyzer = NPMPackageAnalyzer(
                cache_dir=args.cache_dir,
                output_dir=args.output_dir
            )
            analyzer.analyze_package(
                args.package,
                version=args.version,
                compare_with=args.compare_with
            )
        
        elif args.command == 'list-versions':
            analyzer = NPMPackageAnalyzer()
            analyzer.list_versions(args.package)
        
        return 0
    
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())