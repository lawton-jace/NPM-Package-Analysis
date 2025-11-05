"""
NPM Package Downloader Module
Downloads NPM packages from the registry
"""

import requests
import os
import tempfile
from typing import Optional, Tuple
import json


class PackageDownloader:
    """Handles downloading NPM packages from the registry"""
    
    NPM_REGISTRY = "https://registry.npmjs.org"
    
    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize the package downloader
        
        Args:
            cache_dir: Directory to cache downloaded packages
        """
        self.cache_dir = cache_dir or tempfile.gettempdir()
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def get_package_metadata(self, package_name: str) -> dict:
        """
        Fetch package metadata from NPM registry
        
        Args:
            package_name: Name of the NPM package
            
        Returns:
            Dictionary containing package metadata
            
        Raises:
            ValueError: If package not found
            requests.RequestException: If network error occurs
        """
        url = f"{self.NPM_REGISTRY}/{package_name}"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise ValueError(f"Package '{package_name}' not found in NPM registry")
            raise
    
    def download_package(self, package_name: str, version: Optional[str] = None) -> Tuple[str, dict]:
        """
        Download an NPM package tarball
        
        Args:
            package_name: Name of the NPM package
            version: Specific version to download (defaults to latest)
            
        Returns:
            Tuple of (filepath to downloaded tarball, version metadata)
            
        Raises:
            ValueError: If package or version not found
            requests.RequestException: If download fails
        """
        # Get package metadata
        metadata = self.get_package_metadata(package_name)
        
        # Determine version to download
        if version is None:
            version = metadata['dist-tags']['latest']
        
        if version not in metadata['versions']:
            available_versions = list(metadata['versions'].keys())
            raise ValueError(
                f"Version '{version}' not found. Available versions: {', '.join(available_versions[:10])}"
            )
        
        version_metadata = metadata['versions'][version]
        tarball_url = version_metadata['dist']['tarball']
        
        # Download the tarball
        safe_name = package_name.replace('/', '_').replace('@', '')
        output_path = os.path.join(self.cache_dir, f"{safe_name}-{version}.tgz")
        
        # Check if already cached
        if os.path.exists(output_path):
            print(f"Using cached package: {output_path}")
            return output_path, version_metadata
        
        print(f"Downloading {package_name}@{version} from {tarball_url}")
        response = requests.get(tarball_url, timeout=60, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Downloaded to: {output_path}")
        return output_path, version_metadata
    
    def list_available_versions(self, package_name: str) -> list:
        """
        List all available versions of a package
        
        Args:
            package_name: Name of the NPM package
            
        Returns:
            List of version strings
        """
        metadata = self.get_package_metadata(package_name)
        return list(metadata['versions'].keys())
