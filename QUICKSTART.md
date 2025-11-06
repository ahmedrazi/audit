# Quick Start Guide - Simple Compliance Checker
# ============================================

## 1. INSTALLATION

First, install ciscoconfparse2:

```bash
pip install ciscoconfparse2
```

## 2. BASIC USAGE

Run compliance check on a single config file:

```bash
python simple_compliance_checker.py sample-config-good.txt
```

## 3. TEST WITH SAMPLE FILES

### Test with compliant config:
```bash
python simple_compliance_checker.py sample-config-good.txt
```

Expected: Most checks should PASS ✓

### Test with non-compliant config:
```bash
python simple_compliance_checker.py sample-config-bad.txt
```

Expected: Several checks should FAIL ✗

## 4. WHAT IT CHECKS

The checker validates:

✓ SSH Version 2 is configured
✓ HTTP server is disabled  
✓ Password encryption is enabled
✓ VTY lines only allow SSH (not telnet)
✓ VTY lines have exec timeout
✓ Logging servers are configured
✓ SNMP community is not 'public' or 'private'
✓ Interfaces have descriptions

## 5. UNDERSTANDING OUTPUT

```
✓ PASS  - Compliant with policy
✗ FAIL  - Non-compliant, needs attention
⚠ WARN  - Warning, should be reviewed
```

## 6. ADDING YOUR OWN CHECKS

Edit `simple_compliance_checker.py` and add a new method:

```python
def check_your_rule(self):
    """Check your custom compliance rule"""
    objs = self.parse.find_objects(r'^your pattern here')
    
    if objs:
        self.results.append(('✓ PASS', 'Your Check', 'Details'))
        return True
    else:
        self.results.append(('✗ FAIL', 'Your Check', 'Details'))
        return False
```

Then add it to `run_all_checks()`:

```python
def run_all_checks(self):
    # ... existing checks ...
    self.check_your_rule()  # Add this line
    # ...
```

## 7. COMMON PATTERNS

### Find specific configuration:
```python
objs = self.parse.find_objects(r'^ip ssh version 2')
```

### Check all interfaces:
```python
interfaces = self.parse.find_objects(r'^interface')
for intf in interfaces:
    # Check each interface
```

### Find missing child configs:
```python
bad_intfs = self.parse.find_objects_w_missing_children(
    parentspec=r'^interface',
    childspec=r'description'
)
```

### Check VTY/line configs:
```python
vty_lines = self.parse.find_objects(r'^line vty')
for vty in vty_lines:
    children = vty.re_search_children(r'transport input')
```

## 8. PROCESSING MULTIPLE FILES

Create a simple batch script:

```bash
#!/bin/bash
# check_all.sh

for config in configs/*.txt; do
    echo "Checking $config..."
    python simple_compliance_checker.py "$config"
done
```

## 9. NEXT STEPS

- Customize checks for your environment
- Add more compliance rules
- Export results to CSV/JSON
- Integrate with monitoring systems
- Schedule regular compliance scans

## 10. TROUBLESHOOTING

**Error: No module named 'ciscoconfparse2'**
```bash
pip install ciscoconfparse2
```

**Error: File not found**
```bash
# Check file path
ls -l your-config.txt
# Use full path
python simple_compliance_checker.py /full/path/to/config.txt
```

**No objects found**
- Check regex pattern matches your config syntax
- View actual config lines to verify format
- Test pattern with: `grep "pattern" config.txt`

## EXAMPLE SESSION

```bash
$ pip install ciscoconfparse2
Successfully installed ciscoconfparse2

$ python simple_compliance_checker.py sample-config-good.txt

======================================================================
Running Compliance Checks: sample-config-good.txt
======================================================================

Status     Check                     Details                            
----------------------------------------------------------------------
✓ PASS     SSH Version 2             SSH v2 is configured               
✓ PASS     HTTP Server               HTTP server is disabled            
✓ PASS     Password Encryption       Password encryption enabled        
✓ PASS     VTY Lines                 All VTY lines use SSH only         
✓ PASS     VTY Timeout               All VTY lines have timeout         
✓ PASS     Logging                   1 logging server(s) configured     
✓ PASS     SNMP Community            No weak community strings          
⚠ WARN     Interface Descriptions    1 interface(s) missing descriptions

======================================================================
Summary: 7 Passed | 0 Failed | 1 Warnings | 8 Total
======================================================================
```

That's it! You now have a simple, precise compliance checker using ciscoconfparse2.
