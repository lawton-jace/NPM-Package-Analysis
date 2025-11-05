"""
Version Diff Module
Compares different versions of NPM packages
"""

import os
from typing import Dict, List, Set, Tuple
from difflib import SequenceMatcher


class VersionDiff:
    """Handles comparison between package versions"""
    
    def __init__(self):
        """Initialize the version diff analyzer"""
        pass
    
    def compare_versions(self, 
                        old_files: Dict[str, Dict[str, str]], 
                        new_files: Dict[str, Dict[str, str]],
                        old_analysis: Dict = None,
                        new_analysis: Dict = None) -> Dict:
        """
        Compare two versions of a package
        
        Args:
            old_files: Hash dictionary from old version {filepath: {algo: hash}}
            new_files: Hash dictionary from new version {filepath: {algo: hash}}
            old_analysis: Optional file analysis from old version
            new_analysis: Optional file analysis from new version
            
        Returns:
            Dictionary containing comprehensive diff information
        """
        old_set = set(old_files.keys())
        new_set = set(new_files.keys())
        
        # Identify changes
        added_files = new_set - old_set
        removed_files = old_set - new_set
        common_files = old_set & new_set
        
        # Find modified files (files with different hashes)
        modified_files = []
        for filepath in common_files:
            # Compare hashes (use first available algorithm)
            old_hash = self._get_first_hash(old_files[filepath])
            new_hash = self._get_first_hash(new_files[filepath])
            
            if old_hash != new_hash:
                modified_files.append(filepath)
        
        unchanged_files = [f for f in common_files if f not in modified_files]
        
        diff_result = {
            'added_files': sorted(list(added_files)),
            'removed_files': sorted(list(removed_files)),
            'modified_files': sorted(modified_files),
            'unchanged_files': sorted(unchanged_files),
            'summary': {
                'total_added': len(added_files),
                'total_removed': len(removed_files),
                'total_modified': len(modified_files),
                'total_unchanged': len(unchanged_files),
                'total_changes': len(added_files) + len(removed_files) + len(modified_files)
            }
        }
        
        # Categorize changes by file type
        diff_result['changes_by_type'] = self._categorize_changes(
            added_files, removed_files, modified_files
        )
        
        # Analyze JavaScript source changes
        diff_result['javascript_changes'] = self._analyze_js_changes(
            added_files, removed_files, modified_files
        )
        
        # Compare file sizes if analysis provided
        if old_analysis and new_analysis:
            diff_result['size_comparison'] = self._compare_sizes(
                old_analysis, new_analysis
            )
        
        return diff_result
    
    def _get_first_hash(self, hash_dict: Dict[str, str]) -> str:
        """Get the first available hash from hash dictionary"""
        for algo in ['sha256', 'sha1', 'md5']:
            if algo in hash_dict and hash_dict[algo]:
                return hash_dict[algo]
        return ''
    
    def _categorize_changes(self, 
                           added: Set[str], 
                           removed: Set[str], 
                           modified: List[str]) -> Dict:
        """Categorize changes by file type"""
        categories = {
            'javascript': {'added': [], 'removed': [], 'modified': []},
            'typescript': {'added': [], 'removed': [], 'modified': []},
            'config': {'added': [], 'removed': [], 'modified': []},
            'documentation': {'added': [], 'removed': [], 'modified': []},
            'other': {'added': [], 'removed': [], 'modified': []}
        }
        
        js_exts = {'.js', '.mjs', '.cjs', '.jsx'}
        ts_exts = {'.ts', '.tsx'}
        config_exts = {'.json', '.yml', '.yaml', '.toml'}
        doc_exts = {'.md', '.txt', '.rst'}
        
        def categorize_file(filepath: str) -> str:
            _, ext = os.path.splitext(filepath)
            ext = ext.lower()
            
            if ext in js_exts:
                return 'javascript'
            elif ext in ts_exts:
                return 'typescript'
            elif ext in config_exts or 'config' in filepath.lower():
                return 'config'
            elif ext in doc_exts or any(doc in filepath.lower() for doc in ['readme', 'license', 'changelog']):
                return 'documentation'
            else:
                return 'other'
        
        for filepath in added:
            category = categorize_file(filepath)
            categories[category]['added'].append(filepath)
        
        for filepath in removed:
            category = categorize_file(filepath)
            categories[category]['removed'].append(filepath)
        
        for filepath in modified:
            category = categorize_file(filepath)
            categories[category]['modified'].append(filepath)
        
        return categories
    
    def _analyze_js_changes(self, 
                           added: Set[str], 
                           removed: Set[str], 
                           modified: List[str]) -> Dict:
        """Analyze JavaScript/TypeScript specific changes"""
        js_exts = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx'}
        
        js_added = [f for f in added if os.path.splitext(f)[1].lower() in js_exts]
        js_removed = [f for f in removed if os.path.splitext(f)[1].lower() in js_exts]
        js_modified = [f for f in modified if os.path.splitext(f)[1].lower() in js_exts]
        
        return {
            'added_sources': sorted(js_added),
            'removed_sources': sorted(js_removed),
            'modified_sources': sorted(js_modified),
            'total_js_changes': len(js_added) + len(js_removed) + len(js_modified),
            'new_modules': len(js_added),
            'deleted_modules': len(js_removed),
            'updated_modules': len(js_modified)
        }
    
    def _compare_sizes(self, old_analysis: Dict, new_analysis: Dict) -> Dict:
        """Compare package sizes between versions"""
        old_size = old_analysis.get('total_size_bytes', 0)
        new_size = new_analysis.get('total_size_bytes', 0)
        
        size_diff = new_size - old_size
        percent_change = (size_diff / old_size * 100) if old_size > 0 else 0
        
        return {
            'old_size_bytes': old_size,
            'new_size_bytes': new_size,
            'old_size_mb': old_size / (1024 * 1024),
            'new_size_mb': new_size / (1024 * 1024),
            'size_difference_bytes': size_diff,
            'size_difference_mb': size_diff / (1024 * 1024),
            'percent_change': percent_change,
            'increased': size_diff > 0
        }
    
    def compare_file_content(self, old_path: str, new_path: str) -> Dict:
        """
        Compare content of two files
        
        Args:
            old_path: Path to old version of file
            new_path: Path to new version of file
            
        Returns:
            Dictionary with comparison details
        """
        try:
            with open(old_path, 'r', encoding='utf-8', errors='ignore') as f:
                old_lines = f.readlines()
            
            with open(new_path, 'r', encoding='utf-8', errors='ignore') as f:
                new_lines = f.readlines()
            
            # Calculate similarity ratio
            matcher = SequenceMatcher(None, old_lines, new_lines)
            similarity = matcher.ratio()
            
            # Get line differences
            old_line_count = len(old_lines)
            new_line_count = len(new_lines)
            line_diff = new_line_count - old_line_count
            
            return {
                'old_lines': old_line_count,
                'new_lines': new_line_count,
                'lines_added': line_diff if line_diff > 0 else 0,
                'lines_removed': abs(line_diff) if line_diff < 0 else 0,
                'similarity_ratio': similarity,
                'percent_changed': (1 - similarity) * 100
            }
        except Exception as e:
            return {
                'error': str(e),
                'old_lines': 0,
                'new_lines': 0,
                'similarity_ratio': 0
            }
    
    def get_important_changes(self, diff_result: Dict) -> List[Dict]:
        """
        Extract the most important changes from diff result
        
        Args:
            diff_result: Result from compare_versions
            
        Returns:
            List of important change descriptions
        """
        important = []
        
        js_changes = diff_result.get('javascript_changes', {})
        
        # New JavaScript modules
        if js_changes.get('new_modules', 0) > 0:
            important.append({
                'type': 'new_modules',
                'severity': 'high',
                'description': f"{js_changes['new_modules']} new JavaScript/TypeScript module(s) added",
                'files': js_changes.get('added_sources', [])[:5]  # Top 5
            })
        
        # Deleted modules
        if js_changes.get('deleted_modules', 0) > 0:
            important.append({
                'type': 'deleted_modules',
                'severity': 'high',
                'description': f"{js_changes['deleted_modules']} JavaScript/TypeScript module(s) removed",
                'files': js_changes.get('removed_sources', [])[:5]
            })
        
        # Modified modules
        if js_changes.get('updated_modules', 0) > 0:
            important.append({
                'type': 'modified_modules',
                'severity': 'medium',
                'description': f"{js_changes['updated_modules']} JavaScript/TypeScript module(s) modified",
                'files': js_changes.get('modified_sources', [])[:5]
            })
        
        # Size changes
        if 'size_comparison' in diff_result:
            size_comp = diff_result['size_comparison']
            if abs(size_comp['percent_change']) > 10:  # More than 10% change
                important.append({
                    'type': 'size_change',
                    'severity': 'medium',
                    'description': f"Package size changed by {size_comp['percent_change']:.1f}%",
                    'details': size_comp
                })
        
        return important
