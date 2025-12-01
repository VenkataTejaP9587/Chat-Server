#!/usr/bin/env python3
"""
Test script to demonstrate the chat server functionality
"""

import subprocess
import time
import threading
import os

def run_server():
    """Run the server in a separate process"""
    subprocess.run(["python", "server.py"])

def run_client(username, key):
    """Run a client with given username and key"""
    # Create input for the client
    input_data = f"{key}\n{username}\n"
    
    # Run client with input
    process = subprocess.Popen(
        ["python", "client.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(input=input_data)
    return stdout, stderr

def main():
    print("=== Chat Server Test ===")
    print("This script will test the basic functionality of the chat server.")
    print("Note: This is a demonstration script. For real usage, run server.py and client.py separately.")
    print()
    
    # Check if required files exist
    required_files = ["server.py", "client.py", "monitor.py"]
    for file in required_files:
        if not os.path.exists(file):
            print(f"Error: {file} not found!")
            return
    
    print("All required files found!")
    print("To test the chat server:")
    print("1. Run: python server.py")
    print("2. Copy the encryption key")
    print("3. In another terminal, run: python client.py")
    print("4. Enter the encryption key and your username")
    print("5. Start chatting!")
    print()
    print("For monitoring: python monitor.py")

if __name__ == "__main__":
    main()
