# Enhanced Chat Server

A secure, feature-rich chat server with private messaging, file sharing, and message encryption.

## Features

- **Private & Public Chat**: Send messages to all users or specific users
- **File Sharing**: Send files up to 10MB to specific users or share with all users
- **Message Encryption**: All messages are encrypted using Fernet encryption
- **Typing Indicators**: See when other users are typing
- **Emoji Support**: Use emoji codes like `:smile:`, `:heart:`, `:fire:`, etc.
- **User Management**: List online users, unique usernames
- **Chat History**: All messages are logged with timestamps

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Server

1. Run the server:
```bash
python server.py
```

2. Copy the encryption key that appears in the server output
3. The server will start listening on `127.0.0.1:5000`

### Connecting Clients

1. Run the client:
```bash
python client.py
```

2. Enter the encryption key when prompted
3. Enter your username
4. Start chatting!

### Monitoring Chat

To monitor all chat activity in real-time:
```bash
python monitor.py
```

## Commands

### Client Commands

- `/msg <username> <message>` - Send private message
- `/file <username> <filename>` - Send file to specific user
- `/file all <filename>` - Share file with all users
- `/users` - List online users
- `/help` - Show help
- `/quit` - Leave chat

### Emoji Codes

- `:smile:` 😃
- `:heart:` ❤️
- `:party:` 🎉
- `:sad:` 😢
- `:thumbs:` 👍
- `:fire:` 🔥
- `:rocket:` 🚀
- `:star:` ⭐
- `:clap:` 👏
- `:laugh:` 😂

## File Sharing

### Send to Specific User:
1. Use `/file <username> <filename>` to send a file to a specific user
2. The recipient will be asked to accept the file
3. Files are saved with sender's name prefix

### Share with All Users:
1. Use `/file all <filename>` to share a file with everyone
2. All users will be asked to accept the file
3. Files are saved with sender's name prefix

### General Rules:
- Maximum file size: 10MB
- All files are encrypted during transfer
- Files are saved as `received_<sender>_<filename>`

## Security Features

- All messages are encrypted using Fernet encryption
- Each session uses a unique encryption key
- Private messages are only visible to sender and recipient
- File transfers are encrypted

## Example Usage

```
=== Connected as Alice ===
Commands:
/msg <username> <message> - Send private message
/file <username> <filename> - Send file
/users - List online users
/help - Show help
/quit - Leave chat
Emojis: :smile: :heart: :party: :sad: :thumbs: :fire: :rocket: :star: :clap: :laugh:
==================================================

Hello everyone! :smile:
[12:34:56] Alice: Hello everyone! 😃

/msg Bob Hey Bob, how are you?
[12:35:12] [Private] You → Bob: Hey Bob, how are you?

/file Bob document.pdf
Sending file 'document.pdf' (1024 bytes) to Bob...
File 'document.pdf' sent successfully!

/file all presentation.pptx
Sharing file 'presentation.pptx' (2048 bytes) with all users...
File 'presentation.pptx' shared successfully with all users!
```

## Troubleshooting

- **Connection refused**: Make sure the server is running
- **Username taken**: Choose a different username
- **File not found**: Check the file path and name
- **File too large**: Files must be under 10MB
- **Encryption error**: Make sure you're using the correct key

## Technical Details

- **Protocol**: TCP sockets
- **Encryption**: Fernet (AES 128 in CBC mode)
- **Port**: 5000
- **Max file size**: 10MB
- **Threading**: Each client runs in a separate thread
