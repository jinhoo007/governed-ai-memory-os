import psutil
import torch
import logging

logger = logging.getLogger(__name__)

class HardwareProfiler:
    @staticmethod
    def get_system_resources():
        """Detects available RAM, VRAM, and CPU cores."""
        ram_gb = psutil.virtual_memory().total / (1024 ** 3)
        cpu_count = psutil.cpu_count(logical=True)
        
        vram_gb = 0
        gpu_name = "None"
        try:
            if torch.cuda.is_available():
                vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
                gpu_name = torch.cuda.get_device_name(0)
        except Exception as e:
            logger.warning(f"GPU Detection failed: {str(e)}. Proceeding with CPU resources only.")
        
        return {
            "ram_gb": round(ram_gb, 2),
            "vram_gb": round(vram_gb, 2),
            "cpu_count": cpu_count,
            "gpu_name": gpu_name
        }

    @staticmethod
    def determine_profile(resources):
        """Determines the hardware profile based on resources."""
        ram = resources["ram_gb"]
        vram = resources["vram_gb"]
        
        if ram <= 8 and vram <= 4:
            return "LITE"
        elif ram <= 16 and vram <= 8:
            return "PRO"
        else:
            return "ENTERPRISE"

def get_hardware_info():
    profiler = HardwareProfiler()
    resources = profiler.get_system_resources()
    profile = profiler.determine_profile(resources)
    
    logger.info(f"Hardware Profile Detected: {profile} | RAM: {resources['ram_gb']}GB | VRAM: {resources['vram_gb']}GB")
    return {
        "profile": profile,
        "resources": resources
    }
