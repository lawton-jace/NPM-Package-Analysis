"""
NPM Package Extractor Module
Extracts and parses NPM package tarballs
"""

import tarfile
import os
import json
import tempfile
import shutil
from typing import Dict, Optional
from datetime import datetime


class PackageExtractor:
    """Handles extraction and metadata parsing of NPM packages"""
    
    def __init__(self, extract_dir: Optional[str] = None):
        """
        Initialize the package extractor
        
        Args:
            extract_dir: Directory to extract packages to
        """
        self.extract_dir = extract_dir or tempfile.mkdtemp()
        os.makedirs(self.extract_dir, exist_ok=True)
    
    def extract_tarball(self, tarball_path: str, package_name: str, version: str) -> str:
        """
        Extract an NPM package tarball
        
        Args:
            tarball_path: Path to the .tgz file
            package_name: Name of the package
            version: Version of the package
            
        Returns:
            Path to the extracted directory
        """
        safe_name = package_name.replace('/', '_').replace('@', '')
        extract_path = os.path.join(self.extract_dir, f"{safe_name}-{version}")
        
        # Clean up if already exists
        if os.path.exists(extract_path):
            shutil.rmtree(extract_path)
        
        os.makedirs(extract_path, exist_ok=True)
        
        print(f"Extracting {tarball_path} to {extract_path}")
        
        with tarfile.open(tarball_path, 'r:gz') as tar:
            # NPM packages are wrapped in a 'package' directory
            tar.extractall(extract_path)
        
        # The actual content is in the 'package' subdirectory
        package_dir = os.path.join(extract_path, 'package')
        if os.path.exists(package_dir):
            return package_dir
        
        return extract_path
    
    def extract_metadata(self, package_dir: str, version_metadata: dict) -> Dict:
        """
        Extract comprehensive metadata from package
        
        Args:
            package_dir: Path to extracted package directory
            version_metadata: Metadata from NPM registry
            
        Returns:
            Dictionary containing comprehensive metadata
        """
        metadata = {
            'name': version_metadata.get('name', 'Unknown'),
            'version': version_metadata.get('version', 'Unknown'),
            'description': version_metadata.get('description', ''),
            'author': self._parse_author(version_metadata.get('author')),
            'maintainers': version_metadata.get('maintainers', []),
            'contributors': version_metadata.get('contributors', []),
            'license': version_metadata.get('license', 'Unknown'),
            'homepage': version_metadata.get('homepage', ''),
            'repository': self._parse_repository(version_metadata.get('repository')),
            'keywords': version_metadata.get('keywords', []),
            'dependencies': version_metadata.get('dependencies', {}),
            'devDependencies': version_metadata.get('devDependencies', {}),
            'engines': version_metadata.get('engines', {}),
            'dist': version_metadata.get('dist', {}),
            'npm_tarball_hash': version_metadata.get('dist', {}).get('shasum', ''),
            'publish_date': self._parse_date(version_metadata.get('_npmOperationalInternal', {}).get('tmp')),
            'package_dir': package_dir
        }
        
        # Try to read package.json from extracted files for additional info
        package_json_path = os.path.join(package_dir, 'package.json')
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r', encoding='utf-8') as f:
                    local_metadata = json.load(f)
                    # Merge additional fields not in version_metadata
                    metadata['scripts'] = local_metadata.get('scripts', {})
                    metadata['main'] = local_metadata.get('main', '')
                    metadata['types'] = local_metadata.get('types', '')
                    metadata['files'] = local_metadata.get('files', [])
            except Exception as e:
                print(f"Warning: Could not read package.json: {e}")
        
        return metadata
    
    def _parse_author(self, author) -> str:
        """Parse author field which can be string or object"""
        if isinstance(author, str):
            return author
        elif isinstance(author, dict):
            name = author.get('name', '')
            email = author.get('email', '')
            if email:
                return f"{name} <{email}>"
            return name
        return 'Unknown'
    
    def _parse_repository(self, repo) -> str:
        """Parse repository field which can be string or object"""
        if isinstance(repo, str):
            return repo
        elif isinstance(repo, dict):
            repo_type = repo.get('type', '')
            repo_url = repo.get('url', '')
            return f"{repo_type}: {repo_url}" if repo_type else repo_url
        return ''
    
    def _parse_date(self, date_str) -> str:
        """Parse and format date string"""
        if not date_str:
            return 'Unknown'
        try:
            # Try to parse ISO format date
            if isinstance(date_str, str):
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
        except Exception:
            pass
        return str(date_str) if date_str else 'Unknown'
    
    def get_file_list(self, package_dir: str) -> list:
        """
        Get list of all files in the package
        
        Args:
            package_dir: Path to extracted package directory
            
        Returns:
            List of relative file paths
        """
        files = []
        for root, dirs, filenames in os.walk(package_dir):
            # Skip node_modules if present
            if 'node_modules' in dirs:
                dirs.remove('node_modules')
            
            for filename in filenames:
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, package_dir)
                files.append(rel_path)
        
        return sorted(files)
    
    def cleanup(self):
        """Clean up extracted files"""
        if os.path.exists(self.extract_dir):
            shutil.rmtree(self.extract_dir)
