# -*- coding: utf-8 -*-
"""Pure Python Portable Executable (PE) header and CLR metadata reader.
Safely inspects compiled C# SMAPI DLLs without external dependencies.
"""
import struct
from pathlib import Path
from typing import Optional, List, Dict

class PEBinaryInspector:
    """Inspects PE / .NET assembly headers to extract assembly metadata."""

    @classmethod
    def inspect_dll(cls, file_path: Path) -> Dict[str, any]:
        result = {
            "is_valid_pe": False,
            "is_dotnet": False,
            "machine_type": "UNKNOWN",
            "referenced_assemblies": [],
            "error": None
        }
        if not file_path.exists() or file_path.stat().st_size < 512:
            return result

        try:
            with open(file_path, "rb") as f:
                data = f.read(4096)  # Read initial header chunks

            # Check DOS MZ signature
            if data[:2] != b"MZ":
                return result

            # Offset to PE header is at 0x3C (4 bytes unsigned int)
            pe_offset = struct.unpack("<I", data[0x3C:0x40])[0]
            if pe_offset + 24 > len(data):
                return result

            # Check PE signature 'PE\0\0'
            if data[pe_offset:pe_offset + 4] != b"PE\0\0":
                return result

            result["is_valid_pe"] = True
            
            # Read COFF Header (20 bytes after PE signature)
            machine = struct.unpack("<H", data[pe_offset + 4:pe_offset + 6])[0]
            if machine == 0x014c:
                result["machine_type"] = "x86 (32-bit)"
            elif machine == 0x8664:
                result["machine_type"] = "x64 (64-bit)"

            # Check Optional Header Magic (0x10b = PE32, 0x20b = PE32+)
            opt_magic = struct.unpack("<H", data[pe_offset + 24:pe_offset + 26])[0]
            
            # CLR Data Directory is at index 14 of data directories
            clr_dir_offset = pe_offset + 24 + (208 if opt_magic == 0x10b else 224)
            if clr_dir_offset + 8 <= len(data):
                clr_rva, clr_size = struct.unpack("<II", data[clr_dir_offset:clr_dir_offset + 8])
                if clr_rva != 0 and clr_size != 0:
                    result["is_dotnet"] = True

            # Quick string scan for standard SMAPI referenced assemblies
            with open(file_path, "rb") as f:
                full_content = f.read(min(file_path.stat().st_size, 5 * 1024 * 1024))
            
            known_references = [
                b"StardewModdingAPI",
                b"StardewValley",
                b"0Harmony",
                b"SpaceCore",
                b"Microsoft.Xna.Framework",
                b"MonoGame.Framework"
            ]
            for ref in known_references:
                if ref in full_content:
                    result["referenced_assemblies"].append(ref.decode("utf-8"))

        except Exception as e:
            result["error"] = str(e)

        return result
