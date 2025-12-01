import time
import os
from datetime import datetime

def follow(file):
    """Follow a file and print new lines as they are added"""
    file.seek(0, 2)  # Go to end of file
    while True:
        line = file.readline()
        if not line:
            time.sleep(0.1)
            continue
        print(line.strip())

def show_stats():
    """Show chat statistics"""
    if not os.path.exists("chat_history.txt"):
        print("No chat history found.")
        return
    
    with open("chat_history.txt", "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    total_messages = len(lines)
    public_messages = len([l for l in lines if "→ Public" in l])
    private_messages = len([l for l in lines if "→" in l and "→ Public" not in l and "→ File" not in l])
    file_transfers = len([l for l in lines if "→ File" in l])
    system_messages = len([l for l in lines if "(System)" in l])
    
    print(f"\n=== Chat Statistics ===")
    print(f"Total messages: {total_messages}")
    print(f"Public messages: {public_messages}")
    print(f"Private messages: {private_messages}")
    print(f"File transfers: {file_transfers}")
    print(f"System messages: {system_messages}")
    print("=" * 25)

if __name__ == "__main__":
    print("=== Enhanced Chat History Monitor ===")
    print("Press Ctrl+C to exit")
    print("=" * 40)
    
    # Show initial stats
    show_stats()
    
    # Create chat history file if it doesn't exist
    if not os.path.exists("chat_history.txt"):
        with open("chat_history.txt", "w", encoding="utf-8") as f:
            f.write(f"{datetime.now().strftime('[%H:%M:%S]')} (System): Chat history started\n")
    
    try:
        with open("chat_history.txt", "r", encoding="utf-8") as f:
            follow(f)
    except KeyboardInterrupt:
        print("\n=== Monitor stopped ===")
        show_stats()
    except Exception as e:
        print(f"Error: {e}")