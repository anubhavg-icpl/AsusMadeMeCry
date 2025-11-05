# ASUS BIOS Password Recovery Tool

Professional tool for recovering UEFI/BIOS passwords on ASUS laptops.

## Quick Start

```bash
# 1. Create BIOS backup (Windows, run as Administrator)
afuwinx64.exe backup.rom /O

# 2. Recover password
python3 AMITSEDecrypt.py backup.rom
```

## Requirements
- Python 3.6+
- Administrator/Root access
- AMI BIOS firmware

## Support
- ASUS TUF series
- ASUS Zenbook series
- Other AMI BIOS laptops

For detailed instructions, see [README.md](README.md)

---
**Author:** Anubhav Gain | anubhavg@infopercept.com
