import subprocess
import json
import plistlib
from collections import namedtuple
from typing import List, Dict, Optional

class MacDiskManager:
    """macOS-specific disk management with APFS support"""
    
    def __init__(self):
        self.DiskInfo = namedtuple('DiskInfo', [
            'device_path',
            'name',
            'size',
            'free_space',
            'filesystem',
            'mount_point',
            'is_physical',
            'is_mountable',
            'uuid',
            'smart_status',
            'disk_type'
        ])
    
    def get_all_storage_devices(self) -> List[Dict]:
        """Get all storage devices with complete information"""
        try:
            # Get physical disks first
            physical_disks = self._get_physical_disks()
            
            # Get APFS containers and volumes
            apfs_containers = self._get_apfs_containers()
            apfs_volumes = self._get_apfs_volumes()
            
            # Get traditional volumes (HFS+, etc)
            traditional_volumes = self._get_traditional_volumes()
            
            # Combine all results
            return physical_disks + apfs_containers + apfs_volumes + traditional_volumes
            
        except Exception as e:
            print(f"Error getting storage devices: {e}")
            return []

    def _get_physical_disks(self) -> List[Dict]:
        """Get physical disk information"""
        try:
            result = subprocess.run(
                ['diskutil', 'list', '-plist'],
                capture_output=True,
                check=True
            )
            disks_plist = plistlib.loads(result.stdout)
            
            physical_disks = []
            for disk_id in disks_plist.get('WholeDisks', []):
                disk_info = self._get_disk_detail(disk_id)
                if disk_info:
                    physical_disks.append({
                        'device_path': f"/dev/{disk_id}",
                        'name': disk_info.get('MediaName', disk_id),
                        'size': disk_info.get('TotalSize', 0),
                        'filesystem': '',
                        'mount_point': '',
                        'is_physical': True,
                        'is_mountable': False,
                        'uuid': '',
                        'smart_status': disk_info.get('SMARTStatus', 'Unknown'),
                        'disk_type': 'PHYSICAL'
                    })
            return physical_disks
        except Exception as e:
            print(f"Error getting physical disks: {e}")
            return []

    def _get_apfs_containers(self) -> List[Dict]:
        """Get APFS container information"""
        try:
            result = subprocess.run(
                ['diskutil', 'apfs', 'list', '-plist'],
                capture_output=True,
                check=True
            )
            containers_plist = plistlib.loads(result.stdout)
            
            apfs_containers = []
            for container in containers_plist.get('Containers', []):
                container_info = {
                    'device_path': container.get('ContainerReference', ''),
                    'name': container.get('DesignatedPhysicalStore', ''),
                    'size': container.get('CapacityCeiling', 0),
                    'filesystem': 'APFS',
                    'mount_point': '',
                    'is_physical': False,
                    'is_mountable': False,
                    'uuid': container.get('ContainerUUID', ''),
                    'smart_status': 'N/A',
                    'disk_type': 'APFS_CONTAINER'
                }
                apfs_containers.append(container_info)
            return apfs_containers
        except Exception as e:
            print(f"Error getting APFS containers: {e}")
            return []

    def _get_apfs_volumes(self) -> List[Dict]:
        """Get APFS volume information"""
        try:
            result = subprocess.run(
                ['system_profiler', 'SPStorageDataType', '-json'],
                capture_output=True,
                check=True,
                text=True
            )
            storage_info = json.loads(result.stdout)
            
            apfs_volumes = []
            for volume in storage_info.get('SPStorageDataType', []):
                if volume.get('file_system') == 'APFS':
                    volume_info = {
                        'device_path': f"/dev/{volume.get('bsd_name', '')}",
                        'name': volume.get('_name', ''),
                        'size': volume.get('size_in_bytes', 0),
                        'free_space': volume.get('free_space_in_bytes', 0),
                        'filesystem': 'APFS',
                        'mount_point': volume.get('mount_point', ''),
                        'is_physical': False,
                        'is_mountable': volume.get('writable', 'no') == 'yes',
                        'uuid': volume.get('volume_uuid', ''),
                        'smart_status': volume.get('physical_drive', {}).get('smart_status', 'Unknown'),
                        'disk_type': 'APFS_VOLUME'
                    }
                    apfs_volumes.append(volume_info)
            return apfs_volumes
        except Exception as e:
            print(f"Error getting APFS volumes: {e}")
            return []

    def _get_traditional_volumes(self) -> List[Dict]:
        """Get traditional volumes (HFS+, etc)"""
        try:
            result = subprocess.run(
                ['diskutil', 'list', '-plist'],
                capture_output=True,
                check=True
            )
            disks_plist = plistlib.loads(result.stdout)
            
            traditional_volumes = []
            for entry in disks_plist.get('AllDisksAndPartitions', []):
                for partition in entry.get('Partitions', []):
                    if partition.get('Content') not in ['Apple_APFS', 'Apple_APFS_Recovery']:
                        part_id = partition.get('DeviceIdentifier', '')
                        part_info = self._get_disk_detail(part_id)
                        if part_info:
                            traditional_volumes.append({
                                'device_path': f"/dev/{part_id}",
                                'name': part_info.get('VolumeName', part_id),
                                'size': part_info.get('TotalSize', 0),
                                'free_space': part_info.get('VolumeFreeSpace', 0),
                                'filesystem': part_info.get('FilesystemName', ''),
                                'mount_point': part_info.get('MountPoint', ''),
                                'is_physical': False,
                                'is_mountable': part_info.get('Writable', False),
                                'uuid': part_info.get('VolumeUUID', ''),
                                'smart_status': 'N/A',
                                'disk_type': 'TRADITIONAL'
                            })
            return traditional_volumes
        except Exception as e:
            print(f"Error getting traditional volumes: {e}")
            return []

    def _get_disk_detail(self, disk_id: str) -> Optional[Dict]:
        """Get detailed information for a specific disk"""
        try:
            result = subprocess.run(
                ['diskutil', 'info', '-plist', disk_id],
                capture_output=True,
                check=True
            )
            return plistlib.loads(result.stdout)
        except:
            return None

    def format_size(self, size_bytes: int) -> str:
        """Format size in human-readable units"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"