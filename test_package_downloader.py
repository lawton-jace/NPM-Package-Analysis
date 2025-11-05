"""
Unit tests for package_downloader module
"""

import unittest
import os
import tempfile
import shutil
from unittest.mock import patch, Mock, MagicMock
from package_downloader import PackageDownloader


class TestPackageDownloader(unittest.TestCase):
    """Test cases for PackageDownloader class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_dir = tempfile.mkdtemp()
        self.downloader = PackageDownloader(cache_dir=self.test_dir)
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_init(self):
        """Test PackageDownloader initialization"""
        self.assertTrue(os.path.exists(self.test_dir))
        self.assertEqual(self.downloader.cache_dir, self.test_dir)
    
    @patch('package_downloader.requests.get')
    def test_get_package_metadata_success(self, mock_get):
        """Test successful package metadata retrieval"""
        # Mock response
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'test-package',
            'versions': {'1.0.0': {}},
            'dist-tags': {'latest': '1.0.0'}
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        metadata = self.downloader.get_package_metadata('test-package')
        
        self.assertEqual(metadata['name'], 'test-package')
        mock_get.assert_called_once()
    
    @patch('package_downloader.requests.get')
    def test_get_package_metadata_not_found(self, mock_get):
        """Test package not found error"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("404")
        mock_get.return_value = mock_response
        
        # Should handle 404 gracefully
        mock_get.side_effect = Exception("Package not found")
        
        with self.assertRaises(Exception):
            self.downloader.get_package_metadata('nonexistent-package')
    
    @patch('package_downloader.requests.get')
    def test_download_package_success(self, mock_get):
        """Test successful package download"""
        # Mock metadata request
        metadata_response = Mock()
        metadata_response.json.return_value = {
            'name': 'test-package',
            'versions': {
                '1.0.0': {
                    'version': '1.0.0',
                    'dist': {
                        'tarball': 'https://registry.npmjs.org/test-package/-/test-package-1.0.0.tgz',
                        'shasum': 'abc123'
                    }
                }
            },
            'dist-tags': {'latest': '1.0.0'}
        }
        metadata_response.raise_for_status = Mock()
        
        # Mock tarball download
        tarball_response = Mock()
        tarball_response.iter_content = Mock(return_value=[b'fake tarball data'])
        tarball_response.raise_for_status = Mock()
        
        mock_get.side_effect = [metadata_response, tarball_response]
        
        filepath, version_metadata = self.downloader.download_package('test-package', '1.0.0')
        
        self.assertTrue(os.path.exists(filepath))
        self.assertEqual(version_metadata['version'], '1.0.0')
        self.assertEqual(mock_get.call_count, 2)
    
    @patch('package_downloader.requests.get')
    def test_download_package_latest_version(self, mock_get):
        """Test downloading latest version when no version specified"""
        metadata_response = Mock()
        metadata_response.json.return_value = {
            'name': 'test-package',
            'versions': {
                '1.0.0': {'version': '1.0.0', 'dist': {'tarball': 'http://example.com/pkg.tgz'}},
                '2.0.0': {'version': '2.0.0', 'dist': {'tarball': 'http://example.com/pkg2.tgz'}}
            },
            'dist-tags': {'latest': '2.0.0'}
        }
        metadata_response.raise_for_status = Mock()
        
        tarball_response = Mock()
        tarball_response.iter_content = Mock(return_value=[b'data'])
        tarball_response.raise_for_status = Mock()
        
        mock_get.side_effect = [metadata_response, tarball_response]
        
        filepath, version_metadata = self.downloader.download_package('test-package')
        
        self.assertEqual(version_metadata['version'], '2.0.0')
    
    @patch('package_downloader.requests.get')
    def test_download_package_invalid_version(self, mock_get):
        """Test error when requesting invalid version"""
        metadata_response = Mock()
        metadata_response.json.return_value = {
            'name': 'test-package',
            'versions': {'1.0.0': {}},
            'dist-tags': {'latest': '1.0.0'}
        }
        metadata_response.raise_for_status = Mock()
        mock_get.return_value = metadata_response
        
        with self.assertRaises(ValueError) as context:
            self.downloader.download_package('test-package', '99.99.99')
        
        self.assertIn('not found', str(context.exception))
    
    @patch('package_downloader.requests.get')
    def test_list_available_versions(self, mock_get):
        """Test listing available versions"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'versions': {
                '1.0.0': {},
                '1.0.1': {},
                '2.0.0': {}
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        versions = self.downloader.list_available_versions('test-package')
        
        self.assertEqual(len(versions), 3)
        self.assertIn('1.0.0', versions)
        self.assertIn('2.0.0', versions)
    
    def test_cache_directory_creation(self):
        """Test that cache directory is created"""
        new_cache_dir = os.path.join(self.test_dir, 'new_cache')
        downloader = PackageDownloader(cache_dir=new_cache_dir)
        
        self.assertTrue(os.path.exists(new_cache_dir))


if __name__ == '__main__':
    unittest.main()
