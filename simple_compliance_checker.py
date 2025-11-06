#!/usr/bin/env python3
"""
Simple Network Compliance Checker using CiscoConfParse2
========================================================

Basic compliance checks for Cisco network devices.
Easy to understand and extend.

Requirements:
    pip install ciscoconfparse2

Usage:
    python simple_compliance_checker.py config.txt
"""

from ciscoconfparse2 import CiscoConfParse
import sys
from pathlib import Path


class SimpleComplianceChecker:
    """Simple compliance checker using ciscoconfparse2"""
    
    def __init__(self, config_file):
        """Initialize with config file path"""
        self.config_file = config_file
        self.parse = CiscoConfParse(config_file, syntax='ios')
        self.results = []
    
    def check_ssh_version(self):
        """Check if SSH version 2 is configured"""
        objs = self.parse.find_objects(r'^ip ssh version 2')
        
        if objs:
            self.results.append(('✓ PASS', 'SSH Version 2', 'SSH v2 is configured'))
            return True
        else:
            self.results.append(('✗ FAIL', 'SSH Version 2', 'SSH v2 is NOT configured'))
            return False
    
    def check_http_server_disabled(self):
        """Check if HTTP server is disabled"""
        objs = self.parse.find_objects(r'^no ip http server')
        
        if objs:
            self.results.append(('✓ PASS', 'HTTP Server', 'HTTP server is disabled'))
            return True
        else:
            self.results.append(('✗ FAIL', 'HTTP Server', 'HTTP server may be enabled'))
            return False
    
    def check_password_encryption(self):
        """Check if password encryption is enabled"""
        objs = self.parse.find_objects(r'^service password-encryption')
        
        if objs:
            self.results.append(('✓ PASS', 'Password Encryption', 'Password encryption enabled'))
            return True
        else:
            self.results.append(('✗ FAIL', 'Password Encryption', 'Password encryption NOT enabled'))
            return False
    
    def check_vty_ssh_only(self):
        """Check if VTY lines only allow SSH (no telnet)"""
        vty_lines = self.parse.find_objects(r'^line vty')
        
        if not vty_lines:
            self.results.append(('⚠ WARN', 'VTY Lines', 'No VTY lines found'))
            return False
        
        all_secure = True
        for vty in vty_lines:
            transport = vty.re_search_children(r'transport input')
            
            if not transport:
                self.results.append(('✗ FAIL', f'VTY {vty.text}', 'No transport input configured'))
                all_secure = False
            elif 'ssh' in transport[0].text and 'telnet' not in transport[0].text:
                continue  # This VTY is secure
            else:
                self.results.append(('✗ FAIL', f'VTY {vty.text}', 'Allows telnet (insecure)'))
                all_secure = False
        
        if all_secure:
            self.results.append(('✓ PASS', 'VTY Lines', 'All VTY lines use SSH only'))
        
        return all_secure
    
    def check_vty_timeout(self):
        """Check if VTY lines have exec timeout configured"""
        vty_lines = self.parse.find_objects(r'^line vty')
        
        if not vty_lines:
            return False
        
        all_have_timeout = True
        for vty in vty_lines:
            timeout = vty.re_search_children(r'exec-timeout')
            
            if not timeout:
                self.results.append(('✗ FAIL', f'VTY {vty.text}', 'No exec-timeout configured'))
                all_have_timeout = False
        
        if all_have_timeout:
            self.results.append(('✓ PASS', 'VTY Timeout', 'All VTY lines have timeout'))
        
        return all_have_timeout
    
    def check_logging_configured(self):
        """Check if logging is configured"""
        logging_host = self.parse.find_objects(r'^logging host')
        
        if logging_host:
            self.results.append(('✓ PASS', 'Logging', f'{len(logging_host)} logging server(s) configured'))
            return True
        else:
            self.results.append(('✗ FAIL', 'Logging', 'No logging servers configured'))
            return False
    
    def check_snmp_community_not_public(self):
        """Check if SNMP community is not 'public' or 'private'"""
        snmp_community = self.parse.find_objects(r'^snmp-server community')
        
        weak_communities = []
        for comm in snmp_community:
            if 'public' in comm.text.lower() or 'private' in comm.text.lower():
                weak_communities.append(comm.text)
        
        if weak_communities:
            self.results.append(('✗ FAIL', 'SNMP Community', f'Weak community strings found: {len(weak_communities)}'))
            return False
        elif snmp_community:
            self.results.append(('✓ PASS', 'SNMP Community', 'No weak community strings'))
            return True
        else:
            self.results.append(('⚠ WARN', 'SNMP Community', 'No SNMP configured'))
            return True
    
    def check_interfaces_have_description(self):
        """Check if all interfaces have descriptions"""
        # Find all interfaces
        interfaces = self.parse.find_objects(r'^interface')
        
        interfaces_without_desc = []
        
        for intf in interfaces:
            # Skip Loopback and Null interfaces
            if 'Loopback' in intf.text or 'Null' in intf.text:
                continue
            
            # Check if this interface has a description
            description = intf.re_search_children(r'description')
            
            if not description:
                interfaces_without_desc.append(intf.text)
        
        if interfaces_without_desc:
            self.results.append(('⚠ WARN', 'Interface Descriptions', 
                               f'{len(interfaces_without_desc)} interface(s) missing descriptions'))
            return False
        else:
            self.results.append(('✓ PASS', 'Interface Descriptions', 
                               'All interfaces have descriptions'))
            return True
    
    def run_all_checks(self):
        """Run all compliance checks"""
        print(f"\n{'='*70}")
        print(f"Running Compliance Checks: {Path(self.config_file).name}")
        print(f"{'='*70}\n")
        
        # Run all checks
        self.check_ssh_version()
        self.check_http_server_disabled()
        self.check_password_encryption()
        self.check_vty_ssh_only()
        self.check_vty_timeout()
        self.check_logging_configured()
        self.check_snmp_community_not_public()
        self.check_interfaces_have_description()
        
        # Display results
        self.display_results()
        
        return self.results
    
    def display_results(self):
        """Display check results in a formatted table"""
        print(f"\n{'Status':<10} {'Check':<25} {'Details':<35}")
        print(f"{'-'*70}")
        
        for status, check, details in self.results:
            print(f"{status:<10} {check:<25} {details:<35}")
        
        # Summary
        passed = sum(1 for r in self.results if r[0] == '✓ PASS')
        failed = sum(1 for r in self.results if r[0] == '✗ FAIL')
        warned = sum(1 for r in self.results if r[0] == '⚠ WARN')
        total = len(self.results)
        
        print(f"\n{'='*70}")
        print(f"Summary: {passed} Passed | {failed} Failed | {warned} Warnings | {total} Total")
        print(f"{'='*70}\n")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage: python simple_compliance_checker.py <config_file>")
        print("\nExample:")
        print("  python simple_compliance_checker.py router-config.txt")
        sys.exit(1)
    
    config_file = sys.argv[1]
    
    # Check if file exists
    if not Path(config_file).exists():
        print(f"Error: File '{config_file}' not found")
        sys.exit(1)
    
    # Run compliance checks
    checker = SimpleComplianceChecker(config_file)
    checker.run_all_checks()


if __name__ == '__main__':
    main()
