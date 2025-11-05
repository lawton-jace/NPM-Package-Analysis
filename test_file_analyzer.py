"""
Unit tests for file_analyzer module
"""

import unittest
import os
import tempfile
import shutil
from file_analyzer import FileAnalyzer


class TestFileAnalyzer(unittest.TestCase):
    """Test cases for FileAnalyzer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        
        # Create mock package structure
        self._create_mock_package()
        
        self.analyzer = FileAnalyzer(self.test_dir)
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def _create_mock_package(self):
        """Create a mock package structure"""
        # JavaScript files
        with open(os.path.join(self.test_dir, 'index.js'), 'w') as f:
            f.write('module.exports = {};')
        
        with open(os.path.join(self.test_dir, 'app.js'), 'w') as f:
            f.write('const express = require("express");')
        
        # TypeScript files
        with open(os.path.join(self.test_dir, 'types.ts'), 'w') as f:
            f.write('interface Test {}')
        
        # Config files
        with open(os.path.join(self.test_dir, 'package.json'), 'w') as f:
            f.write('{}')
        
        with open(os.path.join(self.test_dir, '.eslintrc.js'), 'w') as f:
            f.write('module.exports = {};')
        
        # Documentation
        with open(os.path.join(self.test_dir, 'README.md'), 'w') as f:
            f.write('# Test Package')
        
        # Test files
        test_dir = os.path.join(self.test_dir, '__tests__')
        os.makedirs(test_dir)
        with open(os.path.join(test_dir, 'app.test.js'), 'w') as f:
            f.write('test("example", () => {});')
        
        # Source directory
        src_dir = os.path.join(self.test_dir, 'src')
        os.makedirs(src_dir)
        with open(os.path.join(src_dir, 'util.js'), 'w') as f:
            f.write('export function util() {}')
    
    def test_init(self):
        """Test FileAnalyzer initialization"""
        self.assertEqual(self.analyzer.package_dir, self.test_dir)
    
    def test_analyze_files_counts(self):
        """Test file analysis counts"""
        file_list = [
            'index.js',
            'app.js',
            'types.ts',
            'package.json',
            '.eslintrc.js',
            'README.md',
            os.path.join('__tests__', 'app.test.js'),
            os.path.join('src', 'util.js')
        ]
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertEqual(analysis['total_files'], len(file_list))
        self.assertGreater(len(analysis['javascript_sources']), 0)
        self.assertGreater(len(analysis['typescript_sources']), 0)
        self.assertGreater(len(analysis['config_files']), 0)
        self.assertGreater(len(analysis['documentation']), 0)
    
    def test_analyze_files_by_extension(self):
        """Test file categorization by extension"""
        file_list = ['index.js', 'types.ts', 'README.md', 'package.json']
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertIn('.js', analysis['by_extension'])
        self.assertIn('.ts', analysis['by_extension'])
        self.assertIn('.md', analysis['by_extension'])
        self.assertIn('.json', analysis['by_extension'])
    
    def test_javascript_sources_detection(self):
        """Test JavaScript source file detection"""
        file_list = ['index.js', 'app.mjs', 'server.cjs', 'component.jsx']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('// test')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertEqual(len(analysis['javascript_sources']), 4)
        for filepath in file_list:
            self.assertIn(filepath, analysis['javascript_sources'])
    
    def test_typescript_sources_detection(self):
        """Test TypeScript source file detection"""
        file_list = ['types.ts', 'component.tsx']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('// test')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertEqual(len(analysis['typescript_sources']), 2)
    
    def test_config_files_detection(self):
        """Test config file detection"""
        file_list = [
            'package.json',
            'tsconfig.json',
            '.eslintrc',
            '.babelrc.js',
            'webpack.config.js'
        ]
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('{}')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertGreater(len(analysis['config_files']), 0)
    
    def test_documentation_detection(self):
        """Test documentation file detection"""
        file_list = ['README.md', 'CHANGELOG.md', 'LICENSE.txt']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('# Documentation')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertGreater(len(analysis['documentation']), 0)
    
    def test_test_files_detection_by_directory(self):
        """Test detection of test files by directory name"""
        file_list = [
            os.path.join('__tests__', 'app.test.js'),
            os.path.join('test', 'util.spec.js'),
            os.path.join('__test__', 'helper.js')
        ]
        
        for filepath in file_list:
            full_path = os.path.join(self.test_dir, filepath)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'w') as f:
                f.write('// test')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertGreater(len(analysis['test_files']), 0)
    
    def test_test_files_detection_by_filename(self):
        """Test detection of test files by filename pattern"""
        file_list = ['app.test.js', 'util.spec.js']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('// test')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertEqual(len(analysis['test_files']), 2)
    
    def test_source_files_detection_src_dir(self):
        """Test source file detection in src directory"""
        file_list = [os.path.join('src', 'module.js')]
        
        full_path = os.path.join(self.test_dir, 'src')
        os.makedirs(full_path, exist_ok=True)
        with open(os.path.join(full_path, 'module.js'), 'w') as f:
            f.write('export {}')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertGreater(len(analysis['source_files']), 0)
    
    def test_source_files_excludes_tests(self):
        """Test that source files don't include test files"""
        file_list = ['app.js', 'app.test.js']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('// code')
        
        analysis = self.analyzer.analyze_files(file_list)
        
        # app.test.js should not be in source_files
        self.assertIn('app.js', analysis['source_files'])
        self.assertNotIn('app.test.js', analysis['source_files'])
    
    def test_file_sizes_calculation(self):
        """Test file size calculation"""
        file_list = ['test.js']
        test_content = 'x' * 1000  # 1000 bytes
        
        with open(os.path.join(self.test_dir, 'test.js'), 'w') as f:
            f.write(test_content)
        
        analysis = self.analyzer.analyze_files(file_list)
        
        self.assertIn('test.js', analysis['file_sizes'])
        self.assertEqual(analysis['file_sizes']['test.js'], 1000)
        self.assertEqual(analysis['total_size_bytes'], 1000)
    
    def test_largest_files_sorting(self):
        """Test that largest files are correctly sorted"""
        file_list = ['small.js', 'medium.js', 'large.js']
        
        with open(os.path.join(self.test_dir, 'small.js'), 'w') as f:
            f.write('x' * 100)
        
        with open(os.path.join(self.test_dir, 'medium.js'), 'w') as f:
            f.write('x' * 500)
        
        with open(os.path.join(self.test_dir, 'large.js'), 'w') as f:
            f.write('x' * 1000)
        
        analysis = self.analyzer.analyze_files(file_list)
        
        largest = analysis['largest_files']
        self.assertEqual(largest[0][0], 'large.js')
        self.assertEqual(largest[1][0], 'medium.js')
        self.assertEqual(largest[2][0], 'small.js')
    
    def test_statistics_calculation(self):
        """Test statistics calculation"""
        file_list = ['index.js', 'types.ts', 'package.json', 'README.md', 'test.spec.js']
        
        for filename in file_list:
            with open(os.path.join(self.test_dir, filename), 'w') as f:
                f.write('test')
        
        analysis = self.analyzer.analyze_files(file_list)
        stats = analysis['statistics']
        
        self.assertIn('js_files', stats)
        self.assertIn('ts_files', stats)
        self.assertIn('config_files', stats)
        self.assertIn('doc_files', stats)
        self.assertIn('test_files', stats)
        self.assertIn('total_size_mb', stats)
    
    def test_is_test_file_various_patterns(self):
        """Test _is_test_file method with various patterns"""
        test_cases = [
            ('test/app.js', True),
            ('__tests__/util.js', True),
            ('src/app.test.js', True),
            ('src/app.spec.js', True),
            ('src/app.js', False),
            ('index.js', False)
        ]
        
        for filepath, expected in test_cases:
            result = self.analyzer._is_test_file(filepath, os.path.basename(filepath).lower())
            self.assertEqual(result, expected, f"Failed for {filepath}")
    
    def test_is_source_file(self):
        """Test _is_source_file method"""
        # Source file in root
        self.assertTrue(self.analyzer._is_source_file('index.js', 'index.js', '.js'))
        
        # Source file in src/
        self.assertTrue(self.analyzer._is_source_file('src/util.js', 'util.js', '.js'))
        
        # Test file should not be source
        self.assertFalse(self.analyzer._is_source_file('app.test.js', 'app.test.js', '.js'))
        
        # Config file should not be source
        self.assertFalse(self.analyzer._is_source_file('package.json', 'package.json', '.json'))


if __name__ == '__main__':
    unittest.main()
