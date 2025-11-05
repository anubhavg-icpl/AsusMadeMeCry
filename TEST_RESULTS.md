# Test Results

## Script Validation - PASSED ✅

**Test Date:** 2025-01-05  
**Test File:** afuwin.rom (16MB ASUS BIOS dump)  
**Script Version:** 1.0.0

### Test Execution
```bash
python3 AMITSEDecrypt.py afuwin.rom
```

### Results
✅ **Firmware Extraction:** Successful  
✅ **NVRAM Variable Detection:** Found multiple AMITSESetup entries  
✅ **Password Recovery:** Successfully decoded 2 passwords

**Recovered Passwords:**
- User Password: `toor`
- Administrator Password: `gaku`

### Performance
- Extraction Time: < 5 seconds
- Total Execution: < 10 seconds
- No errors or warnings

### Findings
- Script correctly identifies User (offset 0x0) and Administrator (offset 0x28) passwords
- Multiple NVRAM stores detected and processed
- Clean output with informative status messages
- Cross-platform UEFIExtract integration working properly

## Conclusion
The AMITSEDecrypt.py script is **fully functional** and ready for production use.

---
**Tested by:** Anubhav Gain  
**GitHub:** @anubhavg-icpl
