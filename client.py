import socket
import threading
import time
import os
from cryptography.fernet import Fernet

HOST = '127.0.0.1'
PORT = 5000

# Get encryption key from user
key = input("Enter the shared secret key: ").encode()
cipher = Fernet(key)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

# Handle server's request for username
prompt = cipher.decrypt(client.recv(1024)).decode()
print(prompt)  # "Enter your username:"
username = input("Enter username: ")
client.send(cipher.encrypt(username.encode()))

# Check if username was accepted
try:
    response = cipher.decrypt(client.recv(1024)).decode()
    if "already taken" in response:
        print(response)
        username = input("Enter new username: ")
        client.send(cipher.encrypt(username.encode()))
except:
    pass  # Username was accepted

print(f"\n=== Connected as {username} ===")
print("Commands:")
print("/msg <username> <message> - Send private message")
print("/file <username> <filename> - Send file to specific user")
print("/file all <filename> - Share file with all users")
print("/users - List online users")
print("/help - Show help")
print("/quit - Leave chat")
print("Emojis: :smile: :heart: :party: :sad: :thumbs: :fire: :rocket: :star: :clap: :laugh:")
print("=" * 50)

typing_timer = None
is_typing = False

def receive():
    while True:
        try:
            message = client.recv(4096)
            if message:
                decrypted = cipher.decrypt(message).decode()
                print(decrypted)
                
                # Handle file requests
                if "[File]" in decrypted and "Accept?" in decrypted:
                    handle_file_request(decrypted)
                    
        except Exception as e:
            print("An error occurred! Disconnected from server.")
            print(f"Error: {e}")
            client.close()
            break

def handle_file_request(message):
    """Handle incoming file requests"""
    print("\n" + "="*50)
    
    # Check if it's a broadcast file (to all users)
    if "with everyone" in message:
        response = input("Do you want to accept this file shared with everyone? (y/n): ").lower().strip()
    else:
        response = input("Do you want to accept this file? (y/n): ").lower().strip()
    
    print("="*50)
    
    if response == 'y':
        # Extract filename from message
        try:
            filename = message.split("'")[1]
            print(f"File '{filename}' accepted. Waiting for file data...")
        except:
            print("Could not parse filename from message")
    else:
        print("File request declined.")

def send_typing_indicator():
    """Send typing indicator to server"""
    global is_typing
    if not is_typing:
        is_typing = True
        try:
            client.send(cipher.encrypt("/typing".encode()))
        except:
            pass

def stop_typing_indicator():
    """Stop typing indicator"""
    global is_typing
    if is_typing:
        is_typing = False
        try:
            client.send(cipher.encrypt("/stop_typing".encode()))
        except:
            pass

def write():
    global typing_timer
    
    while True:
        message = input("")
        
        # Stop typing indicator when user sends message
        stop_typing_indicator()
        
        if message.strip() != "":
            # Send the actual message
            client.send(cipher.encrypt(message.encode()))
            
            # Handle file sending
            if message.startswith("/file"):
                handle_file_sending(message)
            
            # Handle quit
            if message.strip().lower() == "/quit":
                print("You have disconnected from the server.")
                client.close()
                break
        else:
            # User is typing (empty input or just spaces)
            send_typing_indicator()

def handle_file_sending(message):
    """Handle file sending to another user"""
    try:
        parts = message.split(" ", 2)
        if len(parts) < 3:
            print("Usage: /file <username|all> <filename>")
            return
            
        target_user, filename = parts[1], parts[2]
        
        # Check if file exists
        if not os.path.exists(filename):
            print(f"Error: File '{filename}' not found.")
            return
            
        # Check file size (10MB limit)
        file_size = os.path.getsize(filename)
        if file_size > 10 * 1024 * 1024:
            print("Error: File too large. Maximum size: 10MB")
            return
            
        if target_user.lower() == "all":
            print(f"Sharing file '{filename}' ({file_size} bytes) with all users...")
        else:
            print(f"Sending file '{filename}' ({file_size} bytes) to {target_user}...")
        
        # Read and send file data
        with open(filename, "rb") as f:
            file_data = f.read()
        
        # Send file data
        client.send(cipher.encrypt(file_data))
        
        if target_user.lower() == "all":
            print(f"File '{filename}' shared successfully with all users!")
        else:
            print(f"File '{filename}' sent successfully!")
        
    except Exception as e:
        print(f"Error sending file: {e}")

def typing_detector():
    """Detect when user is typing and send typing indicator"""
    global typing_timer
    
    while True:
        try:
            # This is a simple implementation
            # In a real GUI app, you'd detect actual typing events
            time.sleep(0.1)
        except:
            break

# Start threads
receive_thread = threading.Thread(target=receive, daemon=True)
receive_thread.start()

write_thread = threading.Thread(target=write, daemon=True)
write_thread.start()

# Keep main thread alive
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nDisconnecting...")
    client.close()