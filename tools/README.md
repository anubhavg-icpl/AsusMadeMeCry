# Tools Directory

This directory contains the AMI firmware utilities required for creating BIOS backups.

## Included Tools

### 1. Aptio V AMI Firmware Update Utility
**File:** `Aptio_V_AMI_Firmware_Update_Utility.zip`  
**Size:** ~20 MB  
**Purpose:** Create BIOS backups on newer UEFI systems

**Usage:**
```cmd
# Extract the zip file
# Navigate to: afu/afuwin/64/AfuWin64/AfuWin64/
# Run as Administrator:
afuwinx64.exe backup.rom /O
```

### 2. AMIBIOS8 AMI Firmware Update Utility
**File:** `AMIBIOS8_AMI_Firmware_Update_Utility.zip`  
**Size:** ~1.2 MB  
**Purpose:** Create BIOS backups on legacy AMI BIOS systems

## Source

Both utilities are downloaded from:  
**American Megatrends Inc. (AMI)**  
https://www.ami.com/bios-uefi-utilities/

## Command Reference

### Create BIOS Backup
```cmd
afuwinx64.exe backup.rom /O
```
- `backup.rom` - Output filename (can be changed)
- `/O` - Save complete BIOS image including protected regions

### Alternative Commands
```cmd
# Windows 32-bit
afuwin.exe backup.rom /O

# DOS environment
afudos.exe backup.rom /O
```

## Important Notes

⚠️ **Administrator privileges required**  
⚠️ **Backup your current BIOS before modifications**  
⚠️ **The `/O` flag is critical for complete backup**

## Credits

**AMI Firmware Update Utilities**  
© American Megatrends Inc.  
Used under their distribution terms for legitimate BIOS backup purposes

---

**Tool Integration by:** Anubhav Gain  
**Email:** anubhavg@infopercept.com  
**GitHub:** @anubhavg-icpl
