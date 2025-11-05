"""
Unit tests for package_extractor module
"""

import unittest
import os
import tempfile
import shutil
import json
import tarfile
from package_extractor import PackageExtractor


class TestPackageExtractor(unittest.TestCase):
    """Test cases for PackageExtractor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.extract_dir = tempfile.mkdtemp()
        self.extractor = PackageExtractor(extract_dir=self.extract_dir)
        
        # Create a mock tarball
        self.tarball_path = os.path.join(self.test_dir, 'test-package.tgz')
        self._create_mock_tarball()
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        if os.path.exists(self.extract_dir):
            shutil.rmtree(self.extract_dir)
    
    def _create_mock_tarball(self):
        """Create a mock NPM package tarball"""
        # Create temporary package directory
        pkg_dir = os.path.join(self.test_dir, 'package')
        os.makedirs(pkg_dir)
        
        # Create package.json
        package_json = {
            'name': 'test-package',
            'version': '1.0.0',
            'description': 'Test package',
            'main': 'index.js',
            'scripts': {'test': 'echo test'}
        }
        
        with open(os.path.join(pkg_dir, 'package.json'), 'w') as f:
            json.dump(package_json, f)
        
        # Create some files
        with open(os.path.join(pkg_dir, 'index.js'), 'w') as f:
            f.write('module.exports = {};\n')
        
        with open(os.path.join(pkg_dir, 'README.md'), 'w') as f:
            f.write('# Test Package\n')
        
        # Create tarball
        with tarfile.open(self.tarball_path, 'w:gz') as tar:
            tar.add(pkg_dir, arcname='package')
    
    def test_init(self):
        """Test PackageExtractor initialization"""
        self.assertTrue(os.path.exists(self.extract_dir))
        self.assertEqual(self.extractor.extract_dir, self.extract_dir)
    
    def test_extract_tarball(self):
        """Test tarball extraction"""
        extracted_path = self.extractor.extract_tarball(
            self.tarball_path,
            'test-package',
            '1.0.0'
        )
        
        self.assertTrue(os.path.exists(extracted_path))
        self.assertTrue(os.path.isfile(os.path.join(extracted_path, 'package.json')))
        self.assertTrue(os.path.isfile(os.path.join(extracted_path, 'index.js')))
    
    def test_extract_metadata(self):
        """Test metadata extraction"""
        extracted_path = self.extractor.extract_tarball(
            self.tarball_path,
            'test-package',
            '1.0.0'
        )
        
        version_metadata = {
            'name': 'test-package',
            'version': '1.0.0',
            'description': 'Test package',
            'author': 'Test Author',
            'license': 'MIT',
            'dist': {'shasum': 'abc123'}
        }
        
        metadata = self.extractor.extract_metadata(extracted_path, version_metadata)
        
        self.assertEqual(metadata['name'], 'test-package')
        self.assertEqual(metadata['version'], '1.0.0')
        self.assertEqual(metadata['description'], 'Test package')
        self.assertEqual(metadata['author'], 'Test Author')
        self.assertEqual(metadata['license'], 'MIT')
        self.assertEqual(metadata['npm_tarball_hash'], 'abc123')
        self.assertEqual(metadata['main'], 'index.js')
        self.assertIn('scripts', metadata)
    
    def test_parse_author_string(self):
        """Test parsing author as string"""
        result = self.extractor._parse_author('John Doe')
        self.assertEqual(result, 'John Doe')
    
    def test_parse_author_object(self):
        """Test parsing author as object"""
        author = {'name': 'John Doe', 'email': 'john@example.com'}
        result = self.extractor._parse_author(author)
        self.assertEqual(result, 'John Doe <john@example.com>')
    
    def test_parse_author_object_no_email(self):
        """Test parsing author object without email"""
        author = {'name': 'John Doe'}
        result = self.extractor._parse_author(author)
        self.assertEqual(result, 'John Doe')
    
    def test_parse_author_none(self):
        """Test parsing None author"""
        result = self.extractor._parse_author(None)
        self.assertEqual(result, 'Unknown')
    
    def test_parse_repository_string(self):
        """Test parsing repository as string"""
        result = self.extractor._parse_repository('https://github.com/user/repo')
        self.assertEqual(result, 'https://github.com/user/repo')
    
    def test_parse_repository_object(self):
        """Test parsing repository as object"""
        repo = {'type': 'git', 'url': 'https://github.com/user/repo'}
        result = self.extractor._parse_repository(repo)
        self.assertIn('git', result)
        self.assertIn('https://github.com/user/repo', result)
    
    def test_get_file_list(self):
        """Test getting file list"""
        extracted_path = self.extractor.extract_tarball(
            self.tarball_path,
            'test-package',
            '1.0.0'
        )
        
        files = self.extractor.get_file_list(extracted_path)
        
        self.assertIsInstance(files, list)
        self.assertGreater(len(files), 0)
        self.assertTrue(any('package.json' in f for f in files))
        self.assertTrue(any('index.js' in f for f in files))
    
    def test_get_file_list_excludes_node_modules(self):
        """Test that node_modules is excluded from file list"""
        extracted_path = self.extractor.extract_tarball(
            self.tarball_path,
            'test-package',
            '1.0.0'
        )
        
        # Create a node_modules directory
        node_modules = os.path.join(extracted_path, 'node_modules')
        os.makedirs(node_modules)
        with open(os.path.join(node_modules, 'test.js'), 'w') as f:
            f.write('// test')
        
        files = self.extractor.get_file_list(extracted_path)
        
        # node_modules files should not be in the list
        self.assertFalse(any('node_modules' in f for f in files))
    
    def test_cleanup(self):
        """Test cleanup of extracted files"""
        # Create some files first
        test_file = os.path.join(self.extract_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test')
        
        self.extractor.cleanup()
        
        self.assertFalse(os.path.exists(self.extract_dir))


if __name__ == '__main__':
    unittest.main()
