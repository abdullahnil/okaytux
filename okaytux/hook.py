"""Claude Code runs this at each hook. It hands the event to the program that started Claude Code."""
import socket
import sys

with socket.socket(socket.AF_UNIX) as connection:
    connection.connect(sys.argv[1])
    connection.sendall(sys.stdin.buffer.read())
