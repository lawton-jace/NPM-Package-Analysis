"""
File Analyzer Module
Analyzes file types and categorizes JavaScript source files
"""

import os
import mimetypes
from typing import Dict, List, Set
from collections import defaultdict


class FileAnalyzer:
    """Analyzes files in NPM packages"""
    
    # JavaScript and related extensions
    JS_EXTENSIONS = {'.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx', '.json'}
    
    # Common NPM source file patterns
    SOURCE_PATTERNS = {
        'index.js', 'index.mjs', 'index.cjs', 'index.ts',
        'main.js', 'app.js', 'server.js', 'client.js'
    }
    
    # Config and metadata files
    CONFIG_FILES = {
        'package.json', 'tsconfig.json', 'jsconfig.json',
        '.eslintrc', '.eslintrc.js', '.eslintrc.json',
        '.babelrc', '.babelrc.js', '.babelrc.json',
        'webpack.config.js', 'rollup.config.js',
        '.npmignore', '.gitignore', 'README.md', 'LICENSE'
    }
    
    def __init__(self, package_dir: str):
        """
        Initialize the file analyzer
        
        Args:
            package_dir: Path to the extracted package directory
        """
        self.package_dir = package_dir
        mimetypes.init()
    
    def analyze_files(self, file_list: List[str]) -> Dict:
        """
        Analyze all files in the package
        
        Args:
            file_list: List of relative file paths
            
        Returns:
            Dictionary with comprehensive file analysis
        """
        analysis = {
            'total_files': len(file_list),
            'by_extension': defaultdict(int),
            'by_category': defaultdict(list),
            'javascript_sources': [],
            'typescript_sources': [],
            'config_files': [],
            'documentation': [],
            'test_files': [],
            'source_files': [],
            'file_sizes': {},
            'largest_files': [],
            'total_size_bytes': 0
        }
        
        file_sizes = []
        
        for filepath in file_list:
            full_path = os.path.join(self.package_dir, filepath)
            
            if not os.path.exists(full_path) or os.path.isdir(full_path):
                continue
            
            # Get file extension
            _, ext = os.path.splitext(filepath)
            ext = ext.lower()
            analysis['by_extension'][ext if ext else '(no extension)'] += 1
            
            # Get file size
            try:
                size = os.path.getsize(full_path)
                analysis['file_sizes'][filepath] = size
                analysis['total_size_bytes'] += size
                file_sizes.append((filepath, size))
            except Exception as e:
                print(f"Error getting size for {filepath}: {e}")
                analysis['file_sizes'][filepath] = 0
            
            # Categorize file
            filename = os.path.basename(filepath)
            filename_lower = filename.lower()
            
            # JavaScript/TypeScript sources
            if ext in self.JS_EXTENSIONS:
                if ext in {'.js', '.mjs', '.cjs', '.jsx'}:
                    analysis['javascript_sources'].append(filepath)
                    analysis['by_category']['javascript'].append(filepath)
                elif ext in {'.ts', '.tsx'}:
                    analysis['typescript_sources'].append(filepath)
                    analysis['by_category']['typescript'].append(filepath)
            
            # Config files
            if filename in self.CONFIG_FILES or filename_lower in self.CONFIG_FILES:
                analysis['config_files'].append(filepath)
                analysis['by_category']['config'].append(filepath)
            
            # Documentation
            if ext in {'.md', '.txt', '.rst'} or filename_lower in {'readme', 'changelog', 'license', 'contributing'}:
                analysis['documentation'].append(filepath)
                analysis['by_category']['documentation'].append(filepath)
            
            # Test files
            if self._is_test_file(filepath, filename_lower):
                analysis['test_files'].append(filepath)
                analysis['by_category']['tests'].append(filepath)
            
            # Source files (main implementation)
            if self._is_source_file(filepath, filename, ext):
                analysis['source_files'].append(filepath)
                analysis['by_category']['source'].append(filepath)
        
        # Get largest files
        analysis['largest_files'] = sorted(file_sizes, key=lambda x: x[1], reverse=True)[:20]
        
        # Calculate summary statistics
        analysis['statistics'] = {
            'js_files': len(analysis['javascript_sources']),
            'ts_files': len(analysis['typescript_sources']),
            'config_files': len(analysis['config_files']),
            'doc_files': len(analysis['documentation']),
            'test_files': len(analysis['test_files']),
            'source_files': len(analysis['source_files']),
            'total_size_mb': analysis['total_size_bytes'] / (1024 * 1024)
        }
        
        return analysis
    
    def _is_test_file(self, filepath: str, filename_lower: str) -> bool:
        """Determine if file is a test file"""
        test_indicators = ['test', 'spec', '__tests__', '__test__']
        
        # Check directory - normalize path separators
        # Replace forward slashes with os.sep to handle cross-platform paths
        normalized_path = filepath.replace('/', os.sep).replace('\\', os.sep)
        parts = normalized_path.split(os.sep)
        for part in parts:
            if part.lower() in test_indicators:
                return True
        
        # Check filename
        for indicator in test_indicators:
            if indicator in filename_lower:
                return True
        
        return False
    
    def _is_source_file(self, filepath: str, filename: str, ext: str) -> bool:
        """Determine if file is a main source file"""
        # Must be JS/TS
        if ext not in self.JS_EXTENSIONS:
            return False
        
        # Exclude tests
        if self._is_test_file(filepath, filename.lower()):
            return False
        
        # Exclude config files
        if filename in self.CONFIG_FILES:
            return False
        
        # Check if in src directory or root
        parts = filepath.split(os.sep)
        
        # Files in src/, lib/, dist/ are usually source
        if any(part in {'src', 'lib', 'dist', 'source'} for part in parts):
            return True
        
        # Entry point patterns
        if filename in self.SOURCE_PATTERNS:
            return True
        
        # Files in root (not in subdirs) that are JS/TS
        if len(parts) == 1:
            return True
        
        return False
    
    def get_javascript_modules(self) -> List[Dict]:
        """
        Get detailed information about JavaScript/TypeScript modules
        
        Returns:
            List of module information dictionaries
        """
        modules = []
        
        # Combine JS and TS sources
        all_sources = []
        for filepath in os.listdir(self.package_dir):
            full_path = os.path.join(self.package_dir, filepath)
            if os.path.isfile(full_path):
                all_sources.append(filepath)
        
        for filepath in all_sources:
            _, ext = os.path.splitext(filepath)
            if ext.lower() not in self.JS_EXTENSIONS:
                continue
            
            full_path = os.path.join(self.package_dir, filepath)
            
            module_info = {
                'path': filepath,
                'type': self._get_module_type(ext),
                'size': os.path.getsize(full_path) if os.path.exists(full_path) else 0,
                'is_entry_point': os.path.basename(filepath) in self.SOURCE_PATTERNS,
                'is_test': self._is_test_file(filepath, filepath.lower())
            }
            
            # Try to detect module format
            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(1024)  # Read first 1KB
                    module_info['uses_import'] = 'import ' in content or 'import(' in content
                    module_info['uses_require'] = 'require(' in content
                    module_info['uses_export'] = 'export ' in content or 'module.exports' in content
            except Exception:
                pass
            
            modules.append(module_info)
        
        return modules
    
    def _get_module_type(self, ext: str) -> str:
        """Get human-readable module type"""
        ext_map = {
            '.js': 'JavaScript',
            '.mjs': 'ES Module',
            '.cjs': 'CommonJS',
            '.jsx': 'React JSX',
            '.ts': 'TypeScript',
            '.tsx': 'TypeScript React',
            '.json': 'JSON'
        }
        return ext_map.get(ext.lower(), 'Unknown')
    
    def get_file_type_summary(self, analysis: Dict) -> Dict:
        """
        Get a summary of file types
        
        Args:
            analysis: Analysis dictionary from analyze_files
            
        Returns:
            Summarized file type information
        """
        summary = {
            'extensions': dict(analysis['by_extension']),
            'categories': {k: len(v) for k, v in analysis['by_category'].items()},
            'top_extensions': []
        }
        
        # Get top extensions by count
        sorted_exts = sorted(
            analysis['by_extension'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        summary['top_extensions'] = sorted_exts[:10]
        
        return summary